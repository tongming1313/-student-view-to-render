"""Verify that Rhino reopened the approved backup through MCP run_python.

Define RHINO_RESTORE_EXPECTATION before executing this file. The editor injects
__rhino_doc__.
"""

from __future__ import annotations

import hashlib
import json
import os


def _sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _vec(value):
    return [round(value.X, 6), round(value.Y, 6), round(value.Z, 6)]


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


def main():
    cfg = globals().get("RHINO_RESTORE_EXPECTATION")
    if not isinstance(cfg, dict):
        raise RuntimeError("Define RHINO_RESTORE_EXPECTATION before executing this script")
    for key in (
        "backup_path",
        "backup_sha256",
        "expected_object_count",
        "expected_layer_count",
        "expected_view",
        "report_json",
    ):
        if key not in cfg:
            raise RuntimeError("Missing RHINO_RESTORE_EXPECTATION key: " + key)

    doc = __rhino_doc__
    backup_path = os.path.abspath(str(cfg["backup_path"]))
    if not os.path.isfile(backup_path):
        raise RuntimeError("Backup file does not exist: " + backup_path)
    if not doc.Path:
        raise RuntimeError("Reopened Rhino document has no file path")
    if os.path.normcase(os.path.abspath(doc.Path)) != os.path.normcase(backup_path):
        raise RuntimeError("Reopened document path does not match the backup")
    if bool(doc.Modified):
        raise RuntimeError("Reopened backup is unexpectedly modified")
    opened_hash = _sha256_file(doc.Path)
    if opened_hash.lower() != str(cfg["backup_sha256"]).lower():
        raise RuntimeError("Reopened document SHA256 differs from the backup hash")

    objects = len([obj for obj in doc.Objects if not obj.IsDeleted])
    layers = len([layer for layer in doc.Layers if not layer.IsDeleted])
    if objects != int(cfg["expected_object_count"]):
        raise RuntimeError("Reopened active object count differs from expectation")
    if layers != int(cfg["expected_layer_count"]):
        raise RuntimeError("Reopened active layer count differs from expectation")

    view = doc.Views.Find(str(cfg["expected_view"]), False)
    if view is None:
        raise RuntimeError("Expected view not found: " + str(cfg["expected_view"]))
    camera = _camera(view)
    expected_camera = cfg.get("expected_camera")
    if expected_camera:
        for key in ("location", "target", "up"):
            if any(
                abs(float(a) - float(b)) > 1e-5
                for a, b in zip(camera[key], expected_camera[key])
            ):
                raise RuntimeError("Reopened camera differs at: " + key)
        if abs(camera["lens_length"] - float(expected_camera["lens_length"])) > 1e-6:
            raise RuntimeError("Reopened camera lens length differs")

    report = {
        "status": "Pass",
        "document_path": doc.Path,
        "document_sha256": opened_hash,
        "document_modified": bool(doc.Modified),
        "object_count": objects,
        "layer_count": layers,
        "view": camera,
        "expected_backup_path": backup_path,
        "expected_backup_sha256": str(cfg["backup_sha256"]).lower(),
    }
    parent = os.path.dirname(str(cfg["report_json"]))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(str(cfg["report_json"]), "w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return report


RHINO_RESTORE_RESULT = main()
