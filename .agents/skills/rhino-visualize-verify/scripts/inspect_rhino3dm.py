#!/usr/bin/env python3
"""Inspect a Rhino .3dm without modifying it."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parent.parent
VENDOR = SKILL_ROOT / "assets" / "rhino" / "rhino3dm" / "runtime312"
sys.path.insert(0, str(VENDOR))

import rhino3dm as r3  # noqa: E402


def item_value(value):
    return value() if callable(value) else value


def xyz(point) -> list[float]:
    return [
        round(float(point.X), 6),
        round(float(point.Y), 6),
        round(float(point.Z), 6),
    ]


def color_values(color) -> list[int] | None:
    if color is None:
        return None
    return [
        int(getattr(color, "R", 0)),
        int(getattr(color, "G", 0)),
        int(getattr(color, "B", 0)),
        int(getattr(color, "A", 255)),
    ]


def read_model(source: Path) -> dict:
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    model = r3.File3dm.Read(str(source))
    if model is None:
        raise RuntimeError(f"Could not read {source}")

    views = []
    for view in model.Views:
        viewport = view.Viewport
        views.append(
            {
                "name": view.Name,
                "camera_location": xyz(viewport.CameraLocation),
                "camera_target": xyz(viewport.TargetPoint),
                "camera_up": xyz(viewport.CameraUp),
                "lens_35mm": float(item_value(viewport.Camera35mmLensLength)),
                "perspective": bool(item_value(viewport.IsPerspectiveProjection)),
                "parallel": bool(item_value(viewport.IsParallelProjection)),
                "target_distance": float(viewport.TargetDistance(False)),
            }
        )

    object_types = Counter()
    layer_types: dict[int, Counter] = defaultdict(Counter)
    layer_materials: dict[int, Counter] = defaultdict(Counter)
    material_sources = Counter()
    material_indexes = Counter()
    minimum = [float("inf")] * 3
    maximum = [float("-inf")] * 3

    for obj in model.Objects:
        geometry_type = type(obj.Geometry).__name__
        object_types[geometry_type] += 1
        attributes = obj.Attributes
        if attributes:
            layer_types[attributes.LayerIndex][geometry_type] += 1
            material_sources[str(attributes.MaterialSource)] += 1
            material_indexes[int(attributes.MaterialIndex)] += 1
            if int(attributes.MaterialIndex) >= 0:
                layer_materials[attributes.LayerIndex][
                    int(attributes.MaterialIndex)
                ] += 1
        try:
            bounds = obj.Geometry.GetBoundingBox()
            for index, coordinate in enumerate(
                (bounds.Min.X, bounds.Min.Y, bounds.Min.Z)
            ):
                minimum[index] = min(minimum[index], float(coordinate))
            for index, coordinate in enumerate(
                (bounds.Max.X, bounds.Max.Y, bounds.Max.Z)
            ):
                maximum[index] = max(maximum[index], float(coordinate))
        except Exception:
            pass

    materials = []
    for index, material in enumerate(model.Materials):
        materials.append(
            {
                "index": index,
                "name": material.Name,
                "shader_type": str(getattr(material, "ShaderType", None)),
                "diffuse_color_rgba": color_values(
                    getattr(material, "DiffuseColor", None)
                ),
                "transparency": getattr(material, "Transparency", None),
                "shine": getattr(material, "Shine", None),
                "index_of_refraction": getattr(
                    material, "IndexOfRefraction", None
                ),
            }
        )

    layers = []
    for layer in model.Layers:
        layers.append(
            {
                "index": layer.Index,
                "name": layer.Name,
                "visible": bool(layer.Visible),
                "object_types": dict(layer_types.get(layer.Index, {})),
                "material_indexes": dict(layer_materials.get(layer.Index, {})),
            }
        )

    return {
        "reader": "rhino3dm",
        "reader_version": getattr(r3, "__version__", "unknown"),
        "input": str(source),
        "sha256": digest,
        "units": str(model.Settings.ModelUnitSystem),
        "tolerance": float(model.Settings.ModelAbsoluteTolerance),
        "created": str(model.Created),
        "last_edited": str(model.LastEdited),
        "views": views,
        "named_views": [view.Name for view in model.NamedViews],
        "object_count": len(model.Objects),
        "object_types": dict(object_types),
        "material_count": len(materials),
        "materials": materials,
        "material_sources": dict(material_sources),
        "material_indexes": {
            str(index): count for index, count in sorted(material_indexes.items())
        },
        "layers": layers,
        "bounds": {"min": minimum, "max": maximum},
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect Rhino layers, materials, units, bounds, and cameras."
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    source = args.input.resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    result = read_model(source)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        output = args.output.resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
