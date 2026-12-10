"""Capture paired Rhino calibration/clean PNGs through MCP run_python.

The MCP caller must define RHINO_CAPTURE_CONFIG before executing this file. The editor
injects __rhino_doc__. Prefer a disposable Rhino slot. The guarded existing-slot mode
requires a saved, unmodified source plus a byte-identical project backup.
"""

from __future__ import annotations

import json
import os
import hashlib

import Rhino
import System
from System.Drawing import Color
from System.Drawing.Imaging import ImageFormat


ROD_HEIGHT_M = 1.8
LAYER_NAME = "__SCALE_CALIBRATION_1P8M__"


def _vec(value):
    return [round(value.X, 6), round(value.Y, 6), round(value.Z, 6)]


def _same_camera(left, right, tolerance=1e-6):
    for key in ("location", "target", "up"):
        if any(abs(a - b) > tolerance for a, b in zip(left[key], right[key])):
            return False
    return abs(left["lens_length"] - right["lens_length"]) <= tolerance


def _active_objects(doc):
    return list(doc.Objects)


def _active_layers(doc):
    return [layer for layer in doc.Layers if not layer.IsDeleted]


def _sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _normalized_path(path):
    return os.path.normcase(os.path.abspath(path))


def _source_guard(doc, cfg):
    mode = str(cfg.get("execution_mode") or "disposable")
    if mode not in ("disposable", "existing-slot"):
        raise RuntimeError("execution_mode must be disposable or existing-slot")
    guard = {"execution_mode": mode}
    if mode == "disposable":
        source_path = cfg.get("source_path")
        if source_path:
            if not os.path.isfile(source_path):
                raise RuntimeError("Source file does not exist: " + str(source_path))
            source_hash = _sha256_file(source_path)
            expected = cfg.get("source_sha256")
            if expected and source_hash.lower() != str(expected).lower():
                raise RuntimeError("Source SHA256 differs from the expected value")
            guard.update({"source_path": source_path, "source_sha256": source_hash})
        return guard

    required = ("source_path", "source_sha256", "backup_path", "backup_sha256")
    missing = [key for key in required if not cfg.get(key)]
    if missing:
        raise RuntimeError("existing-slot mode requires: " + ", ".join(missing))
    snapshot_mode = bool(cfg.get("source_is_mcp_snapshot"))
    if snapshot_mode:
        for key in ("snapshot_object_count", "snapshot_layer_count"):
            if key not in cfg:
                raise RuntimeError("MCP-snapshot mode requires: " + key)
        if len(_active_objects(doc)) != int(cfg["snapshot_object_count"]):
            raise RuntimeError("Active object count changed after MCP snapshot")
        if len(_active_layers(doc)) != int(cfg["snapshot_layer_count"]):
            raise RuntimeError("Active layer count changed after MCP snapshot")
    else:
        if bool(doc.Modified):
            raise RuntimeError("Existing-slot fallback requires an unmodified saved document")
        if not doc.Path:
            raise RuntimeError("Existing-slot fallback requires a saved document path")
        if _normalized_path(doc.Path) != _normalized_path(str(cfg["source_path"])):
            raise RuntimeError("Active Rhino document path does not match source_path")
    if not os.path.isfile(str(cfg["source_path"])):
        raise RuntimeError("Source file does not exist: " + str(cfg["source_path"]))
    if not os.path.isfile(str(cfg["backup_path"])):
        raise RuntimeError("Backup file does not exist: " + str(cfg["backup_path"]))
    source_hash = _sha256_file(str(cfg["source_path"]))
    backup_hash = _sha256_file(str(cfg["backup_path"]))
    if source_hash.lower() != str(cfg["source_sha256"]).lower():
        raise RuntimeError("Source SHA256 differs from the recorded source hash")
    if backup_hash.lower() != str(cfg["backup_sha256"]).lower():
        raise RuntimeError("Backup SHA256 differs from the recorded backup hash")
    if source_hash != backup_hash:
        raise RuntimeError("Backup is not byte-identical to the source")
    guard.update(
        {
            "source_path": str(cfg["source_path"]),
            "source_sha256": source_hash,
            "backup_path": str(cfg["backup_path"]),
            "backup_sha256": backup_hash,
            "source_is_mcp_snapshot": snapshot_mode,
            "document_path_at_capture": doc.Path,
            "document_modified_at_capture": bool(doc.Modified),
        }
    )
    return guard


def _camera(view):
    vp = view.ActiveViewport
    return {
        "name": vp.Name,
        "projection": "perspective" if vp.IsPerspectiveProjection else "parallel",
        "location": _vec(vp.CameraLocation),
        "target": _vec(vp.CameraTarget),
        "up": _vec(vp.CameraUp),
        "lens_length": round(vp.Camera35mmLensLength, 6),
    }


def _capture(view, width, height, path):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    vp = view.ActiveViewport
    grid = vp.ConstructionGridVisible
    axes = vp.ConstructionAxesVisible
    world_axes = vp.WorldAxesVisible
    try:
        vp.ConstructionGridVisible = False
        vp.ConstructionAxesVisible = False
        vp.WorldAxesVisible = False
        view.Redraw()
        bitmap = view.CaptureToBitmap(System.Drawing.Size(int(width), int(height)))
    finally:
        vp.ConstructionGridVisible = grid
        vp.ConstructionAxesVisible = axes
        vp.WorldAxesVisible = world_axes
        view.Redraw()
    if bitmap is None:
        raise RuntimeError("Rhino returned no capture bitmap")
    bitmap.Save(path, ImageFormat.Png)
    return {
        "path": path,
        "width": int(bitmap.Width),
        "height": int(bitmap.Height),
        "bytes": os.path.getsize(path),
    }


def _add_rod(doc, layer_index, rod, camera_location):
    base = Rhino.Geometry.Point3d(float(rod["x"]), float(rod["y"]), float(rod["z"]))
    top = Rhino.Geometry.Point3d(base.X, base.Y, base.Z + ROD_HEIGHT_M)
    radius = float(rod.get("radius") or max(0.03, base.DistanceTo(camera_location) * 0.0015))
    base_circle = Rhino.Geometry.Circle(
        Rhino.Geometry.Plane(base, Rhino.Geometry.Vector3d.ZAxis), radius
    )
    top_circle = Rhino.Geometry.Circle(
        Rhino.Geometry.Plane(top, Rhino.Geometry.Vector3d.ZAxis), radius
    )
    ids = [
        doc.Objects.AddLine(Rhino.Geometry.Line(base, top)),
        doc.Objects.AddCircle(base_circle),
        doc.Objects.AddCircle(top_circle),
    ]
    label_offset = max(radius * 3.0, 0.15)
    ground_dot = Rhino.Geometry.TextDot(
        "G", Rhino.Geometry.Point3d(base.X + label_offset, base.Y, base.Z)
    )
    top_dot = Rhino.Geometry.TextDot(
        "T 1.8",
        Rhino.Geometry.Point3d(top.X + label_offset, top.Y, top.Z),
    )
    ids.append(doc.Objects.AddTextDot(ground_dot))
    ids.append(doc.Objects.AddTextDot(top_dot))
    tick = max(radius * 2.0, 0.10)
    for point in (base, top):
        ids.append(
            doc.Objects.AddLine(
                Rhino.Geometry.Point3d(point.X - tick, point.Y, point.Z),
                Rhino.Geometry.Point3d(point.X + tick, point.Y, point.Z),
            )
        )
        ids.append(
            doc.Objects.AddLine(
                Rhino.Geometry.Point3d(point.X, point.Y - tick, point.Z),
                Rhino.Geometry.Point3d(point.X, point.Y + tick, point.Z),
            )
        )
    for object_id in ids:
        if object_id == System.Guid.Empty:
            raise RuntimeError("Failed to create temporary scale geometry")
        attributes = doc.Objects.FindId(object_id).Attributes.Duplicate()
        attributes.LayerIndex = layer_index
        attributes.Name = "__SCALE_ROD_1P8M__"
        attributes.ObjectColor = Color.Magenta
        attributes.ColorSource = Rhino.DocObjects.ObjectColorSource.ColorFromObject
        if not doc.Objects.ModifyAttributes(object_id, attributes, True):
            raise RuntimeError("Failed to assign temporary scale attributes")
    return [str(object_id) for object_id in ids]


def main():
    cfg = globals().get("RHINO_CAPTURE_CONFIG")
    if not isinstance(cfg, dict):
        raise RuntimeError("Define RHINO_CAPTURE_CONFIG before executing this script")
    for key in ("view", "width", "height", "calibration_png", "clean_png", "report_json"):
        if key not in cfg:
            raise RuntimeError("Missing RHINO_CAPTURE_CONFIG key: " + key)
    rods = cfg.get("rods") or []
    if not rods:
        raise RuntimeError("At least one calibrated rod location is required")

    doc = __rhino_doc__
    source_guard_before = _source_guard(doc, cfg)
    view = doc.Views.Find(str(cfg["view"]), True)
    if view is None:
        raise RuntimeError("Rhino view not found: " + str(cfg["view"]))
    existing_layer = doc.Layers.FindName(LAYER_NAME)
    if existing_layer is not None and not existing_layer.IsDeleted:
        raise RuntimeError("Temporary layer already exists: " + LAYER_NAME)

    before_objects = len(_active_objects(doc))
    before_layers = len(_active_layers(doc))
    before_camera = _camera(view)
    layer_index = doc.Layers.Add(LAYER_NAME, Color.Magenta)
    if layer_index < 0:
        raise RuntimeError("Failed to create temporary scale layer")

    created_ids = []
    report = {
        "source_doc_path": doc.Path,
        "view": str(cfg["view"]),
        "width": int(cfg["width"]),
        "height": int(cfg["height"]),
        "rod_height_m": ROD_HEIGHT_M,
        "rods": rods,
        "camera_before": before_camera,
        "object_count_before": before_objects,
        "layer_count_before": before_layers,
        "source_guard_before": source_guard_before,
        "document_modified_before": bool(doc.Modified),
    }
    try:
        for rod in rods:
            created_ids.extend(
                _add_rod(doc, layer_index, rod, view.ActiveViewport.CameraLocation)
            )
        doc.Views.Redraw()
        report["calibration"] = _capture(
            view, int(cfg["width"]), int(cfg["height"]), str(cfg["calibration_png"])
        )
    finally:
        for object_id in created_ids:
            doc.Objects.Delete(System.Guid(object_id), True)
        remaining = any(
            obj.Attributes.LayerIndex == layer_index for obj in _active_objects(doc)
        )
        if not remaining:
            doc.Layers.Delete(layer_index, True)
        doc.Views.Redraw()

    after_cleanup_objects = len(_active_objects(doc))
    after_cleanup_layers = len(_active_layers(doc))
    after_cleanup_camera = _camera(view)
    temp_layer = doc.Layers.FindName(LAYER_NAME)
    report.update(
        {
            "cleanup": {
                "temporary_object_ids": created_ids,
                "object_count_after_cleanup": after_cleanup_objects,
                "layer_count_after_cleanup": after_cleanup_layers,
                "temporary_layer_exists": temp_layer is not None and not temp_layer.IsDeleted,
                "camera_restored": _same_camera(before_camera, after_cleanup_camera),
                "document_modified_after_cleanup": bool(doc.Modified),
            }
        }
    )
    if after_cleanup_objects != before_objects or after_cleanup_layers != before_layers:
        raise RuntimeError("Temporary calibration cleanup changed document counts")
    if not report["cleanup"]["camera_restored"]:
        raise RuntimeError("Camera changed during temporary calibration cleanup")

    report["clean"] = _capture(
        view, int(cfg["width"]), int(cfg["height"]), str(cfg["clean_png"])
    )
    report["camera_after"] = _camera(view)
    if source_guard_before.get("source_path"):
        source_hash_after = _sha256_file(source_guard_before["source_path"])
        report["source_guard_after"] = {
            "source_sha256": source_hash_after,
            "unchanged": source_hash_after
            == source_guard_before["source_sha256"],
        }
        if not report["source_guard_after"]["unchanged"]:
            raise RuntimeError("Source file hash changed during capture")
    report["status"] = "Pass"
    report_parent = os.path.dirname(str(cfg["report_json"]))
    if report_parent:
        os.makedirs(report_parent, exist_ok=True)
    with open(str(cfg["report_json"]), "w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return report


RHINO_CAPTURE_RESULT = main()
