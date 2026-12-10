"""Batch-capture verified Rhino view families through MCP run_python.

Define RHINO_NAMED_CAPTURE_CONFIG before executing this file. The editor injects
__rhino_doc__. Explicit manifest/config cameras take precedence over named views.
"""

from __future__ import annotations

import hashlib
import json
import os
import re

import Rhino
from System.Drawing.Imaging import ImageFormat


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def parse_manifest(path):
    text = open(path, "r", encoding="utf-8-sig").read()
    model_path_match = re.search(r"(?m)^模型路径[：:]\s*(.+?)\s*$", text)
    model_hash_match = re.search(r"(?m)^模型 SHA256[：:]\s*([A-Fa-f0-9]{64})\s*$", text)
    entries = {}
    pattern = re.compile(r"(?ms)^\s*(\d{2})\s*\n(.*?)(?=^\s*\d{2}\s*\n|\Z)")
    for number, body in pattern.findall(text):
        fields = {}
        for line in body.splitlines():
            match = re.match(r"^\s*([^：:]+)[：:]\s*(.+?)\s*$", line)
            if match:
                fields[match.group(1).strip()] = match.group(2).strip()
        if "文件名" in fields:
            fields["编号"] = number
            entries[fields["文件名"]] = fields
    return {
        "root": os.path.dirname(os.path.abspath(path)),
        "model_path": model_path_match.group(1).strip() if model_path_match else None,
        "model_sha256": model_hash_match.group(1).upper() if model_hash_match else None,
        "entries": entries,
    }


def vector_from_text(text):
    values = [float(value) for value in re.findall(r"-?\d+(?:\.\d+)?", text)]
    if len(values) != 3:
        raise RuntimeError("Expected an XYZ triplet: " + text)
    return Rhino.Geometry.Vector3d(*values)


def point_from_text(text):
    value = vector_from_text(text)
    return Rhino.Geometry.Point3d(value.X, value.Y, value.Z)


def manifest_camera(entry):
    position = entry.get("相机位置 (X,Y,Z)")
    target = entry.get("相机目标 (X,Y,Z)")
    up = entry.get("相机上方向")
    lens = entry.get("35mm 等效焦距")
    if not all((position, target, up, lens)):
        return None
    return {
        "projection": "perspective",
        "location": point_from_text(position),
        "target": point_from_text(target),
        "up": vector_from_text(up),
        "lens_length": float(re.search(r"-?\d+(?:\.\d+)?", lens).group(0)),
        "source": "manifest",
    }


def explicit_camera(spec):
    camera = spec.get("camera") or {}
    required = ("location", "target", "up")
    if not all(key in camera for key in required):
        raise RuntimeError("Explicit camera needs location, target, and up")
    return {
        "projection": camera.get("projection", "parallel"),
        "location": Rhino.Geometry.Point3d(*[float(v) for v in camera["location"]]),
        "target": Rhino.Geometry.Point3d(*[float(v) for v in camera["target"]]),
        "up": Rhino.Geometry.Vector3d(*[float(v) for v in camera["up"]]),
        "lens_length": float(camera["lens_length"]) if camera.get("lens_length") else None,
        "source": "explicit-config",
    }


def visible_bounds(doc):
    bounds = Rhino.Geometry.BoundingBox.Empty
    for obj in doc.Objects:
        if obj.IsDeleted:
            continue
        layer = doc.Layers[obj.Attributes.LayerIndex]
        if layer.IsDeleted or not layer.IsVisible:
            continue
        bounds.Union(obj.Geometry.GetBoundingBox(True))
    if not bounds.IsValid:
        raise RuntimeError("No visible object bounds")
    return bounds


def resolve_reference(manifest, filename):
    for candidate in (
        os.path.join(manifest["root"], filename),
        os.path.join(manifest["root"], "input", filename),
    ):
        if os.path.isfile(candidate):
            return os.path.abspath(candidate)
    return None


def camera_record(view):
    viewport = view.ActiveViewport
    return {
        "name": viewport.Name,
        "projection": "perspective" if viewport.IsPerspectiveProjection else "parallel",
        "location": [
            round(viewport.CameraLocation.X, 6),
            round(viewport.CameraLocation.Y, 6),
            round(viewport.CameraLocation.Z, 6),
        ],
        "target": [
            round(viewport.CameraTarget.X, 6),
            round(viewport.CameraTarget.Y, 6),
            round(viewport.CameraTarget.Z, 6),
        ],
        "up": [
            round(viewport.CameraUp.X, 6),
            round(viewport.CameraUp.Y, 6),
            round(viewport.CameraUp.Z, 6),
        ],
        "lens_length": round(viewport.Camera35mmLensLength, 6),
        "display_mode": str(viewport.DisplayMode.EnglishName),
    }


def apply_camera(view, camera, bounds):
    viewport = view.ActiveViewport
    viewport.SetCameraLocation(camera["location"], False)
    viewport.SetCameraTarget(camera["target"], False)
    viewport.CameraUp = camera["up"]
    if camera["projection"] == "perspective":
        viewport.ChangeToPerspectiveProjection(False, 0.0)
        if camera.get("lens_length") is not None:
            viewport.Camera35mmLensLength = camera["lens_length"]
    else:
        viewport.ChangeToParallelProjection(True)
        if bounds is not None:
            viewport.ZoomBoundingBox(bounds)
    view.Redraw()


def derived_bounds_camera(mode, bounds):
    center = bounds.Center
    span = max(bounds.Diagonal.X, bounds.Diagonal.Y, bounds.Diagonal.Z)
    if mode == "top-bounds":
        return {
            "projection": "parallel",
            "location": Rhino.Geometry.Point3d(center.X, center.Y, bounds.Max.Z + span * 2.0),
            "target": center,
            "up": Rhino.Geometry.Vector3d(0, 1, 0),
            "lens_length": None,
            "source": "derived-top-bounds",
        }
    if mode == "north-elevation-bounds":
        return {
            "projection": "parallel",
            "location": Rhino.Geometry.Point3d(center.X, bounds.Max.Y + span * 2.0, center.Z),
            "target": center,
            "up": Rhino.Geometry.Vector3d(0, 0, 1),
            "lens_length": None,
            "source": "derived-north-elevation-bounds",
        }
    raise RuntimeError("Unknown derived camera mode: " + mode)


def capture_view(view, path, width, height):
    capture = Rhino.Display.ViewCapture()
    capture.Width = int(width)
    capture.Height = int(height)
    capture.TransparentBackground = True
    capture.DrawGrid = False
    capture.DrawAxes = False
    capture.DrawGridAxes = False
    bitmap = capture.CaptureToBitmap(view)
    if bitmap is None:
        raise RuntimeError("Rhino returned no capture bitmap")
    bitmap.Save(path, ImageFormat.Png)
    return {
        "path": path,
        "width": int(bitmap.Width),
        "height": int(bitmap.Height),
        "bytes": os.path.getsize(path),
        "sha256": file_sha256(path),
    }


def main():
    cfg = globals().get("RHINO_NAMED_CAPTURE_CONFIG")
    if not isinstance(cfg, dict):
        raise RuntimeError("Define RHINO_NAMED_CAPTURE_CONFIG before executing this script")
    for key in ("manifest_path", "out_dir", "captures"):
        if key not in cfg:
            raise RuntimeError("Missing RHINO_NAMED_CAPTURE_CONFIG key: " + key)

    doc = __rhino_doc__
    manifest_path = os.path.abspath(str(cfg["manifest_path"]))
    manifest = parse_manifest(manifest_path)
    expected_model = (
        os.path.abspath(os.path.join(manifest["root"], manifest["model_path"]))
        if manifest.get("model_path")
        else None
    )
    if not doc.Path:
        raise RuntimeError("Active Rhino document has no saved path")
    if expected_model and os.path.normcase(os.path.abspath(doc.Path)) != os.path.normcase(expected_model):
        raise RuntimeError("Active Rhino document does not match the manifest model path")
    source_hash_before = file_sha256(doc.Path)
    if manifest.get("model_sha256") and source_hash_before != manifest["model_sha256"]:
        raise RuntimeError("Active model SHA256 does not match the manifest")

    width = int(cfg.get("width") or 2048)
    height = int(cfg.get("height") or 1536)
    os.makedirs(str(cfg["out_dir"]), exist_ok=True)
    bounds = visible_bounds(doc)
    approved = set(cfg.get("approved_entries") or [])
    report = {
        "source_path": doc.Path,
        "source_sha256_before": source_hash_before,
        "source_modified_before": bool(doc.Modified),
        "manifest_path": manifest_path,
        "manifest_model_hash": manifest.get("model_sha256"),
        "width": width,
        "height": height,
        "visible_bounds": {
            "min": [round(bounds.Min.X, 6), round(bounds.Min.Y, 6), round(bounds.Min.Z, 6)],
            "max": [round(bounds.Max.X, 6), round(bounds.Max.Y, 6), round(bounds.Max.Z, 6)],
        },
        "captures": [],
    }

    for spec in cfg["captures"]:
        entry_name = spec.get("entry_filename")
        entry = manifest["entries"].get(entry_name)
        if entry is None:
            raise RuntimeError("Manifest entry not found: " + str(entry_name))
        output_name = spec.get("output") or (os.path.splitext(entry_name)[0] + "-rhino.png")
        output_path = os.path.join(str(cfg["out_dir"]), output_name)
        reference_path = resolve_reference(manifest, entry_name)
        reference_exists = reference_path is not None
        capture = {
            "view_type": spec.get("view_type"),
            "entry_filename": entry_name,
            "reference_path": reference_path,
            "reference_available": reference_exists,
            "design_approval": (
                "approved-reference-supplied"
                if entry_name in approved and reference_exists
                else "pending-manual-review"
            ),
            "camera_priority": spec.get("camera_mode", "named"),
        }
        mode = spec.get("camera_mode", "named")
        if mode == "skip":
            capture.update(
                {
                    "capture_status": "skipped",
                    "reason": spec.get("reason") or "No confirmed camera",
                }
            )
            report["captures"].append(capture)
            continue

        view_name = spec.get("view") or {
            "plan": "Top",
            "elevation": "Front",
            "perspective": "Perspective",
        }.get(spec.get("view_type"), "Perspective")
        view = doc.Views.Find(view_name, True)
        if view is None:
            raise RuntimeError("Rhino view not found: " + view_name)
        viewport = view.ActiveViewport
        original = (
            viewport.CameraLocation,
            viewport.CameraTarget,
            viewport.CameraUp,
            viewport.Camera35mmLensLength,
            viewport.IsPerspectiveProjection,
            viewport.DisplayMode,
            viewport.ConstructionGridVisible,
            viewport.ConstructionAxesVisible,
            viewport.WorldAxesVisible,
        )
        try:
            if mode == "manifest":
                camera = manifest_camera(entry)
                if camera is None:
                    raise RuntimeError("No explicit camera in manifest entry: " + entry_name)
            elif mode == "explicit":
                camera = explicit_camera(spec)
            elif mode in ("top-bounds", "north-elevation-bounds"):
                camera = derived_bounds_camera(mode, bounds)
            elif mode == "named":
                camera = None
            else:
                raise RuntimeError("Unknown camera_mode: " + mode)

            if camera is not None:
                apply_camera(view, camera, bounds if camera["projection"] == "parallel" else None)
            viewport.DisplayMode = Rhino.Display.DisplayModeDescription.FindByName(
                spec.get("display_mode") or "Shaded"
            )
            viewport.ConstructionGridVisible = False
            viewport.ConstructionAxesVisible = False
            viewport.WorldAxesVisible = False
            view.Redraw()
            capture["camera_source"] = camera["source"] if camera else "named-view"
            capture["camera"] = camera_record(view)
            capture["file"] = capture_view(view, output_path, width, height)
            capture["capture_status"] = "captured"
        finally:
            location, target, up, lens, perspective, display, grid, axes, world_axes = original
            if perspective:
                viewport.ChangeToPerspectiveProjection(False, 0.0)
            else:
                viewport.ChangeToParallelProjection(False)
            viewport.SetCameraLocation(location, False)
            viewport.SetCameraTarget(target, False)
            viewport.CameraUp = up
            viewport.Camera35mmLensLength = lens
            viewport.DisplayMode = display
            viewport.ConstructionGridVisible = grid
            viewport.ConstructionAxesVisible = axes
            viewport.WorldAxesVisible = world_axes
            view.Redraw()
        report["captures"].append(capture)

    source_hash_after = file_sha256(doc.Path)
    report["source_sha256_after"] = source_hash_after
    report["source_unchanged"] = source_hash_before == source_hash_after
    if not report["source_modified_before"] and report["source_unchanged"]:
        doc.Modified = False
    report["source_modified_after"] = bool(doc.Modified)
    report["status"] = "Pass" if report["source_unchanged"] else "Fail"
    report_path = os.path.join(
        str(cfg["out_dir"]), str(cfg.get("report_name") or "named-view-capture-report.json")
    )
    with open(report_path, "w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return report


RHINO_NAMED_CAPTURE_RESULT = main()
