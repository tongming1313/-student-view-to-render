"""Inspect a Rhino/Blender scene and optionally render one fixed view.

Run inside Blender:
blender -b --factory-startup --python blender_model.py -- ...
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

import addon_utils
import bpy


RUNTIME_DIR = Path(__file__).resolve().parent.parent / "assets" / "rhino" / "rhino3dm" / "runtime313"
if RUNTIME_DIR.is_dir() and str(RUNTIME_DIR) not in sys.path:
    sys.path.insert(0, str(RUNTIME_DIR))


def script_args():
    return sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--view")
    parser.add_argument("--camera")
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--mode", choices=["auto", "clay", "scene"], default="auto")
    parser.add_argument("--engine")
    parser.add_argument("--material-map")
    parser.add_argument(
        "--lighting-preset",
        choices=["none", "1400-soft-cloud"],
        default="1400-soft-cloud",
    )
    parser.add_argument("--sun-strength", type=float, default=2.5)
    parser.add_argument("--sun-elevation-deg", type=float, default=58.0)
    parser.add_argument("--sun-azimuth-deg", type=float, default=-35.0)
    parser.add_argument("--world-strength", type=float, default=0.65)
    parser.add_argument("--world-color", default="#D1DCE8")
    parser.add_argument("--exposure", type=float, default=0.0)
    parser.add_argument("--white-balance-temperature", type=float, default=6500.0)
    parser.add_argument("--white-balance-tint", type=float, default=10.0)
    parser.add_argument("--samples", type=int, default=64)
    parser.add_argument("--no-denoise", action="store_true")
    parser.add_argument("--render-out")
    parser.add_argument("--staged-blend")
    parser.add_argument("--report-out", required=True)
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args(script_args())


def find_camera(name):
    if not name:
        return None
    normalized = name.casefold()
    candidates = {normalized, f"rhinoview_{normalized}".casefold()}
    for obj in bpy.context.scene.objects:
        if obj.type == "CAMERA" and obj.name.casefold() in candidates:
            return obj
    return None


def select_camera(requested):
    scene = bpy.context.scene
    if requested:
        camera = find_camera(requested)
        if camera is None:
            available = [obj.name for obj in scene.objects if obj.type == "CAMERA"]
            raise RuntimeError(
                f"Requested camera {requested!r} was not found. Available cameras: {available}"
            )
    else:
        camera = scene.camera
        if camera is None:
            camera = next(
                (obj for obj in scene.objects if obj.type == "CAMERA"), None
            )
    if camera is None:
        raise RuntimeError("Scene contains no authored camera")
    scene.camera = camera
    return camera


def import_3dm(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    module = "bl_ext.user_default.import_3dm"
    if not addon_utils.check(module)[1]:
        result = bpy.ops.preferences.addon_enable(module=module)
        if "FINISHED" not in result:
            raise RuntimeError(f"Could not enable {module}: {result}")
    result = bpy.ops.import_3dm.some_data(
        filepath=str(path),
        import_hidden_objects=False,
        import_hidden_layers=False,
        import_layers_as_empties=True,
        import_annotations=False,
        import_curves=True,
        import_meshes=True,
        import_subd=True,
        import_extrusions=True,
        import_brep=True,
        import_pointset=False,
        import_views=True,
        import_named_views=True,
        import_groups=True,
        import_nested_groups=True,
        import_instances=True,
        link_materials_to="DATA",
        update_materials=True,
        merge_by_distance=False,
    )
    if "FINISHED" not in result:
        raise RuntimeError(f"Rhino import failed: {result}")


def choose_mode(mode, material_map):
    if mode != "auto":
        return mode
    if material_map:
        return "scene"
    named_materials = {
        mat.name.casefold()
        for mat in bpy.data.materials
        if mat.name.casefold() not in {"default", "material"}
    }
    has_material_slots = any(
        obj.type == "MESH" and any(slot.material for slot in obj.material_slots)
        for obj in bpy.context.scene.objects
    )
    return "scene" if named_materials and has_material_slots else "clay"


def hex_to_linear_rgba(value):
    value = value.strip().lstrip("#")
    if len(value) != 6:
        raise ValueError(f"Expected #RRGGBB color, got {value!r}")
    channels = [int(value[index : index + 2], 16) / 255.0 for index in (0, 2, 4)]

    def linear(channel):
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4

    return (*[linear(channel) for channel in channels], 1.0)


def set_principled_input(node, name, value):
    socket = node.inputs.get(name)
    if socket is not None:
        socket.default_value = value


def get_or_create_material(name, spec):
    material = bpy.data.materials.get(name)
    if material is None:
        if not spec.get("create_if_missing", True):
            raise RuntimeError(f"Material {name!r} is missing and creation is disabled")
        material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    principled = next((node for node in nodes if node.type == "BSDF_PRINCIPLED"), None)
    if principled is None:
        principled = nodes.new("ShaderNodeBsdfPrincipled")
        output = next((node for node in nodes if node.type == "OUTPUT_MATERIAL"), None)
        if output is None:
            output = nodes.new("ShaderNodeOutputMaterial")
        links.new(principled.outputs["BSDF"], output.inputs["Surface"])

    if "base_color" in spec:
        set_principled_input(principled, "Base Color", hex_to_linear_rgba(spec["base_color"]))
    for key, socket in (
        ("metallic", "Metallic"),
        ("roughness", "Roughness"),
        ("ior", "IOR"),
        ("transmission", "Transmission Weight"),
        ("specular", "Specular IOR Level"),
    ):
        if key in spec:
            set_principled_input(principled, socket, float(spec[key]))
    return material


def load_material_map(path):
    map_path = Path(path).resolve()
    data = json.loads(map_path.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1:
        raise ValueError("Material map schema_version must be 1")
    if not isinstance(data.get("materials", {}), dict):
        raise ValueError("Material map 'materials' must be an object")
    if not isinstance(data.get("assignments", []), list):
        raise ValueError("Material map 'assignments' must be an array")
    data["_path"] = str(map_path)
    data["_sha256"] = hashlib.sha256(map_path.read_bytes()).hexdigest()
    return data


def assign_materials(material_map):
    scene = bpy.context.scene
    definitions = material_map.get("materials", {})
    assignments = material_map.get("assignments", [])
    if not assignments:
        raise RuntimeError(
            "Material map has no explicit assignments; use Clay or provide rhino_ids/blender_objects"
        )

    materials = {
        name: get_or_create_material(name, spec)
        for name, spec in definitions.items()
    }
    objects = list(scene.objects)
    by_rhid = {}
    by_name = {}
    for obj in objects:
        rhid = str(obj.get("rhid", "")).lower()
        if rhid:
            by_rhid.setdefault(rhid, []).append(obj)
        by_name[obj.name] = obj

    matched = {}
    assigned = []
    missing = []
    conflicts = []
    for item in assignments:
        material_name = item.get("material")
        if material_name not in materials:
            raise RuntimeError(f"Assignment references undefined material {material_name!r}")
        targets = []
        for rhid in item.get("rhino_ids", []):
            key = str(rhid).lower()
            found = by_rhid.get(key, [])
            if not found:
                missing.append({"kind": "rhino_id", "value": key, "material": material_name})
            targets.extend(found)
        for object_name in item.get("blender_objects", []):
            found = by_name.get(str(object_name))
            if found is None:
                missing.append(
                    {"kind": "blender_object", "value": object_name, "material": material_name}
                )
            else:
                targets.append(found)
        for obj in dict.fromkeys(targets):
            previous = matched.get(obj.name)
            if previous and previous != material_name:
                conflicts.append(
                    {
                        "object": obj.name,
                        "rhid": obj.get("rhid"),
                        "materials": [previous, material_name],
                    }
                )
            matched[obj.name] = material_name
            assigned.append(
                {
                    "object": obj.name,
                    "rhid": obj.get("rhid"),
                    "material": material_name,
                }
            )

    if not assigned:
        raise RuntimeError("Material map matched no objects")
    if missing:
        raise RuntimeError(
            f"Material map contains {len(missing)} unresolved target(s); fix the map before rendering"
        )
    if conflicts:
        raise RuntimeError(
            f"Material map contains {len(conflicts)} assignment conflict(s); fix the map before rendering"
        )

    for entry in assigned:
        obj = by_name[entry["object"]]
        material = materials[entry["material"]]
        data = getattr(obj, "data", None)
        if data is None or not hasattr(data, "materials"):
            continue
        data.materials.clear()
        data.materials.append(material)
        for polygon in getattr(data, "polygons", []):
            polygon.material_index = 0

    fallback_name = material_map.get("fallback_material")
    fallback_assigned = 0
    if fallback_name:
        if fallback_name not in materials:
            raise RuntimeError(f"Undefined fallback material {fallback_name!r}")
        for obj in objects:
            if obj.name in matched or obj.type not in {"MESH", "CURVE", "SURFACE", "FONT"}:
                continue
            data = getattr(obj, "data", None)
            if data is None or not hasattr(data, "materials"):
                continue
            has_material = any(slot.material for slot in getattr(obj, "material_slots", []))
            if material_map.get("preserve_existing", True) and has_material:
                continue
            data.materials.clear()
            data.materials.append(materials[fallback_name])
            for polygon in getattr(data, "polygons", []):
                polygon.material_index = 0
            fallback_assigned += 1

    return {
        "map_path": material_map["_path"],
        "map_sha256": material_map["_sha256"],
        "assignments_requested": len(assignments),
        "objects_assigned": len(assigned),
        "assigned": assigned,
        "missing_targets": missing,
        "conflicts": conflicts,
        "fallback_material": fallback_name,
        "fallback_assigned": fallback_assigned,
        "preserve_existing": bool(material_map.get("preserve_existing", True)),
    }


def configure_lighting(scene, args, engine):
    if args.lighting_preset == "none":
        return {"preset": "none"}
    world = scene.world
    if world is None:
        world = bpy.data.worlds.new("VisualizeVerify_World")
        scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    if background is None:
        background = world.node_tree.nodes.new("ShaderNodeBackground")
    background.inputs["Color"].default_value = hex_to_linear_rgba(args.world_color)
    background.inputs["Strength"].default_value = args.world_strength

    sun = bpy.data.objects.get("VisualizeVerify_Sun")
    if sun is None:
        data = bpy.data.lights.new("VisualizeVerify_Sun", type="SUN")
        sun = bpy.data.objects.new("VisualizeVerify_Sun", data)
        scene.collection.objects.link(sun)
    sun.data.energy = args.sun_strength
    sun.data.angle = math.radians(8.0)
    sun.rotation_euler = (
        math.radians(90.0 - args.sun_elevation_deg),
        0.0,
        math.radians(args.sun_azimuth_deg),
    )

    scene.view_settings.exposure = args.exposure
    try:
        scene.view_settings.use_white_balance = True
        scene.view_settings.white_balance_temperature = args.white_balance_temperature
        scene.view_settings.white_balance_tint = args.white_balance_tint
    except Exception:
        pass

    samples_applied = None
    if engine == "BLENDER_EEVEE":
        try:
            scene.eevee.taa_render_samples = args.samples
            samples_applied = scene.eevee.taa_render_samples
        except Exception:
            pass
    if engine == "CYCLES":
        try:
            scene.cycles.samples = args.samples
            scene.cycles.use_denoising = not args.no_denoise
            samples_applied = scene.cycles.samples
        except Exception:
            pass
    return {
        "preset": "1400-soft-cloud",
        "world_color": args.world_color,
        "world_strength": args.world_strength,
        "sun_strength": args.sun_strength,
        "sun_elevation_deg": args.sun_elevation_deg,
        "sun_azimuth_deg": args.sun_azimuth_deg,
        "exposure": args.exposure,
        "white_balance_temperature": args.white_balance_temperature,
        "white_balance_tint": args.white_balance_tint,
        "samples_requested": args.samples,
        "samples_applied": samples_applied,
        "denoise": not args.no_denoise,
        "helper_sun": sun.name,
    }


def set_render_engine(scene, mode, engine):
    if engine:
        scene.render.engine = engine
        return scene.render.engine
    if mode == "clay":
        scene.render.engine = "BLENDER_WORKBENCH"
    else:
        candidates = ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES")
        for candidate in candidates:
            try:
                scene.render.engine = candidate
                break
            except Exception:
                continue
    return scene.render.engine


def configure_clay(scene):
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "SINGLE"
    shading.single_color = (0.74, 0.74, 0.72)
    try:
        shading.show_shadows = True
        shading.shadow_intensity = 0.25
        shading.show_cavity = True
        shading.cavity_type = "WORLD"
        shading.show_specular_highlight = True
    except Exception:
        pass


def material_summary():
    materials = []
    for material in bpy.data.materials:
        nodes = getattr(getattr(material, "node_tree", None), "nodes", [])
        materials.append(
            {
                "name": material.name,
                "users": material.users,
                "node_types": sorted({node.type for node in nodes}),
            }
        )
    images = []
    for image in bpy.data.images:
        if image.type != "IMAGE":
            continue
        images.append(
            {
                "name": image.name,
                "filepath": bpy.path.abspath(image.filepath),
                "packed": image.packed_file is not None,
                "size": list(image.size),
            }
        )
    return materials, images


def scene_summary(camera, mode, engine, lighting):
    scene = bpy.context.scene
    types = Counter(obj.type for obj in scene.objects)
    materials, images = material_summary()
    cameras = []
    for obj in scene.objects:
        if obj.type != "CAMERA":
            continue
        euler = [round(float(v), 6) for v in obj.rotation_euler]
        cameras.append(
            {
                "name": obj.name,
                "location": [round(float(v), 6) for v in obj.location],
                "rotation_euler": euler,
                "lens_mm": round(float(obj.data.lens), 6),
                "type": obj.data.type,
                "ortho_scale": round(float(obj.data.ortho_scale), 6),
            }
        )
    mesh_objects = []
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        mesh_objects.append(
            {
                "name": obj.name,
                "rhid": str(obj.get("rhid", "")),
                "materials": [
                    slot.material.name if slot.material else None
                    for slot in obj.material_slots
                ],
                "vertices": len(obj.data.vertices),
                "polygons": len(obj.data.polygons),
            }
        )
    return {
        "file": bpy.data.filepath,
        "blender": bpy.app.version_string,
        "mode": mode,
        "engine": engine,
        "object_count": len(scene.objects),
        "object_types": dict(types),
        "mesh_count": types.get("MESH", 0),
        "curve_count": types.get("CURVE", 0),
        "mesh_objects": mesh_objects,
        "materials": materials,
        "images": images,
        "cameras": cameras,
        "active_camera": camera.name,
        "lighting": lighting,
        "units": {
            "system": scene.unit_settings.system,
            "scale_length": scene.unit_settings.scale_length,
            "length_unit": scene.unit_settings.length_unit,
        },
        "resolution": [
            scene.render.resolution_x,
            scene.render.resolution_y,
            scene.render.resolution_percentage,
        ],
        "film_transparent": bool(scene.render.film_transparent),
        "color_management": {
            "view_transform": scene.view_settings.view_transform,
            "look": scene.view_settings.look,
            "exposure": scene.view_settings.exposure,
            "use_white_balance": bool(
                getattr(scene.view_settings, "use_white_balance", False)
            ),
            "white_balance_temperature": float(
                getattr(scene.view_settings, "white_balance_temperature", 0.0)
            ),
            "white_balance_tint": float(
                getattr(scene.view_settings, "white_balance_tint", 0.0)
            ),
        },
    }


def main():
    args = parse_args()
    source = Path(args.input).resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    render_out = Path(args.render_out).resolve() if args.render_out else None
    staged_blend = (
        Path(args.staged_blend).resolve() if args.staged_blend else None
    )
    report_out = Path(args.report_out).resolve()
    for path in (render_out, staged_blend, report_out):
        if path and path.exists() and not args.overwrite:
            raise FileExistsError(path)

    if source.suffix.lower() == ".3dm":
        import_3dm(source)
    elif source.suffix.lower() == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False)
    else:
        raise ValueError(f"Unsupported model type: {source.suffix}")

    scene = bpy.context.scene
    material_map = load_material_map(args.material_map) if args.material_map else None
    mode = choose_mode(args.mode, material_map)
    camera = select_camera(args.camera or args.view)

    if (args.width is None) != (args.height is None):
        raise ValueError("--width and --height must be supplied together")
    if args.width is not None:
        scene.render.resolution_x = args.width
        scene.render.resolution_y = args.height
        scene.render.resolution_percentage = 100

    engine = set_render_engine(scene, mode, args.engine)
    material_assignment = None
    if material_map:
        material_assignment = assign_materials(material_map)
    lighting = (
        configure_lighting(scene, args, engine)
        if mode == "scene"
        else {"preset": "not-applicable-in-clay"}
    )
    if mode == "clay":
        configure_clay(scene)

    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 15

    if staged_blend:
        staged_blend.parent.mkdir(parents=True, exist_ok=True)
        try:
            bpy.context.preferences.filepaths.file_preview_type = "NONE"
        except Exception:
            pass
        bpy.ops.wm.save_as_mainfile(
            filepath=str(staged_blend), compress=True, copy=True
        )

    if render_out:
        render_out.parent.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(render_out)
        bpy.ops.render.render(write_still=True)
        if not render_out.is_file() or render_out.stat().st_size == 0:
            raise RuntimeError(f"Render output missing or empty: {render_out}")

    result = scene_summary(camera, mode, engine, lighting)
    result["input"] = str(source)
    result["staged_blend"] = str(staged_blend) if staged_blend else None
    result["render_out"] = str(render_out) if render_out else None
    result["material_assignment"] = material_assignment
    report_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("MODEL_RENDER=" + json.dumps(
        {
            "mode": mode,
            "engine": engine,
            "camera": camera.name,
            "resolution": result["resolution"],
            "render_out": result["render_out"],
        },
        ensure_ascii=False,
    ))


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        import traceback
        traceback.print_exc()
        raise SystemExit(1)
