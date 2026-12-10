#!/usr/bin/env python3
"""Render a fixed base view from a .3dm or .blend without modifying the source."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

from inspect_rhino3dm import read_model


SKILL_ROOT = Path(__file__).resolve().parent.parent
BLENDER_SCRIPT = SKILL_ROOT / "scripts" / "blender_model.py"
EXTENSIONS = SKILL_ROOT / "assets" / "rhino" / "blender-user-extensions"
SCRIPTS = SKILL_ROOT / "assets" / "rhino" / "blender-user-scripts"
BLENDER_RUNTIME = SKILL_ROOT / "assets" / "rhino" / "rhino3dm" / "runtime313"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_base_list(path: Path) -> dict:
    text = path.read_text(encoding="utf-8-sig")
    model_hash = re.search(r"模型 SHA256[：:]\s*([A-Fa-f0-9]{64})", text)
    relation_text = re.split(
        r"(?m)^\s*(?:颜色与景观关系|后续出图规则)\s*$",
        text,
        maxsplit=1,
    )[0]
    entries = []
    pattern = re.compile(r"(?ms)^\s*(\d{2})\s*\n(.*?)(?=^\s*\d{2}\s*\n|\Z)")
    for number, body in pattern.findall(relation_text):
        fields = {}
        for line in body.splitlines():
            match = re.match(r"^\s*([^：:]+)[：:]\s*(.+?)\s*$", line)
            if match:
                fields[match.group(1).strip()] = match.group(2).strip()
        if "文件名" in fields:
            fields["编号"] = number
            entries.append(fields)
    return {
        "path": str(path.resolve()),
        "sha256": sha256(path),
        "model_sha256": model_hash.group(1).upper() if model_hash else None,
        "entries": entries,
    }


def select_entry(entries: list[dict], requested: str) -> dict | None:
    if not requested:
        return None
    key = Path(requested).stem.casefold()
    scored = []
    for entry in entries:
        filename = Path(entry["文件名"]).stem.casefold()
        kind = entry.get("图种", "").casefold()
        score = 0
        if filename == key:
            score += 4
        if key in filename:
            score += 2
        if key in kind:
            score += 1
        if "辅助" in kind:
            score -= 1
        if score:
            scored.append((score, entry))
    return max(scored, key=lambda pair: pair[0])[1] if scored else None


def resolve_base_image(base_list: Path, entry: dict | None) -> Path | None:
    if not entry:
        return None
    name = entry["文件名"]
    for candidate in (
        base_list.parent / name,
        base_list.parent / "input" / name,
    ):
        if candidate.is_file():
            return candidate.resolve()
    return None


def camera_for_entry(
    entry: dict | None, section_confirmed: bool, axo_confirmed: bool
) -> str | None:
    if not entry:
        return None
    kind = entry.get("图种", "").casefold()
    filename = Path(entry["文件名"]).stem.casefold()
    if "plan" in kind or "平面" in kind or filename == "plan":
        return "Top"
    if "section" in kind or "剖面" in kind or filename == "section":
        if not section_confirmed:
            raise RuntimeError(
                "Section base requires a confirmed clipping plane or section camera. "
                "Pass --section-confirmed and an explicit --camera, or use Section.png."
            )
        return None
    if "elevation" in kind or "立面" in kind or "front" in filename:
        return "Front"
    if "axo" in kind or "axonometric" in kind or "轴测" in kind or filename == "axo":
        if not axo_confirmed:
            raise RuntimeError(
                "AXO base requires --axo-confirmed and an explicit parallel-view --camera."
            )
        return None
    if "perspective" in kind or "透视" in kind or filename == "perspective":
        return "Perspective"
    return None


def view_type_for_entry(entry: dict | None, requested: str | None) -> str | None:
    text = " ".join(
        part
        for part in (
            requested or "",
            (entry or {}).get("图种", ""),
            (entry or {}).get("文件名", ""),
        )
        if part
    ).casefold()
    for view_type, terms in (
        ("section", ("section", "剖面")),
        ("elevation", ("elevation", "立面")),
        ("plan", ("plan", "平面")),
        ("axo", ("axo", "axonometric", "轴测")),
        ("perspective", ("perspective", "透视")),
    ):
        if any(term in text for term in terms):
            return view_type
    return None


def find_blender(explicit: str | None) -> Path:
    candidates = [
        explicit,
        os.environ.get("BLENDER_EXE"),
        r"D:\steam\steamapps\common\Blender\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender\blender.exe",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return Path(candidate).resolve()
    raise FileNotFoundError("Blender executable not found; pass --blender")


def run_blender(args, view: str | None, width: int | None, height: int | None, report_dir: Path):
    blender = find_blender(args.blender)
    report_dir.mkdir(parents=True, exist_ok=True)
    render_out = args.output.resolve()
    staged_blend = report_dir / f"{args.input.stem}-{view or 'camera'}-{args.mode}.blend"
    blender_report = report_dir / "blender-report.json"
    command = [
        str(blender),
        "--background",
        "--factory-startup",
        "--python",
        str(BLENDER_SCRIPT),
        "--",
        "--input",
        str(args.input.resolve()),
        "--mode",
        args.mode,
        "--render-out",
        str(render_out),
        "--staged-blend",
        str(staged_blend.resolve()),
        "--report-out",
        str(blender_report.resolve()),
    ]
    if view:
        command.extend(["--camera", view])
    if width is not None:
        command.extend(["--width", str(width), "--height", str(height)])
    if args.engine:
        command.extend(["--engine", args.engine])
    if args.material_map:
        command.extend(["--material-map", str(args.material_map.resolve())])
    command.extend(
        [
            "--lighting-preset",
            args.lighting_preset,
            "--sun-strength",
            str(args.sun_strength),
            "--sun-elevation-deg",
            str(args.sun_elevation_deg),
            "--sun-azimuth-deg",
            str(args.sun_azimuth_deg),
            "--world-strength",
            str(args.world_strength),
            "--world-color",
            args.world_color,
            "--exposure",
            str(args.exposure),
            "--white-balance-temperature",
            str(args.white_balance_temperature),
            "--white-balance-tint",
            str(args.white_balance_tint),
            "--samples",
            str(args.samples),
        ]
    )
    if args.no_denoise:
        command.append("--no-denoise")
    if args.overwrite:
        command.append("--overwrite")

    env = os.environ.copy()
    env["BLENDER_USER_EXTENSIONS"] = str(EXTENSIONS)
    env["BLENDER_USER_SCRIPTS"] = str(SCRIPTS)
    python_paths = [str(BLENDER_RUNTIME)]
    if env.get("PYTHONPATH"):
        python_paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(python_paths)
    completed = subprocess.run(
        command,
        cwd=str(SKILL_ROOT),
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )
    if completed.stdout:
        print(completed.stdout, end="")
    if completed.stderr:
        print(completed.stderr, end="", file=sys.stderr)
    if completed.returncode:
        raise RuntimeError(f"Blender exited with code {completed.returncode}")
    return blender, blender_report, staged_blend


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render one fixed Rhino/Blender view to an actual PNG."
    )
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--view", help="Approved view or base-list filename")
    parser.add_argument("--camera", help="Exact Blender camera name")
    parser.add_argument(
        "--section-confirmed",
        action="store_true",
        help="Confirm that the supplied section camera/clipping setup is authoritative.",
    )
    parser.add_argument(
        "--axo-confirmed",
        action="store_true",
        help="Confirm that the supplied camera is the approved parallel AXO view.",
    )
    parser.add_argument("--base-list", type=Path)
    parser.add_argument("--reports", type=Path)
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--mode", choices=["auto", "clay", "scene"], default="auto")
    parser.add_argument("--engine")
    parser.add_argument("--material-map", type=Path)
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
    parser.add_argument("--blender")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    source = args.input.resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    if source.suffix.lower() not in {".3dm", ".blend"}:
        raise ValueError("Model input must be .3dm or .blend")
    output = args.output.resolve()
    if output.exists() and not args.overwrite:
        raise FileExistsError(output)
    report_dir = (
        args.reports.resolve()
        if args.reports
        else SKILL_ROOT.parent.parent / "work" / "model-render"
    )
    source_hash_before = sha256(source)
    if args.material_map:
        args.material_map = args.material_map.resolve()
        if not args.material_map.is_file():
            raise FileNotFoundError(args.material_map)
        if args.mode == "clay":
            raise RuntimeError("Material maps require --mode scene or --mode auto")

    base_data = None
    entry = None
    base_image = None
    if args.base_list:
        base_list = args.base_list.resolve()
        base_data = parse_base_list(base_list)
        entry = select_entry(base_data["entries"], args.view or "")
        base_image = resolve_base_image(base_list, entry)
        if entry and base_data["model_sha256"]:
            if source.suffix.lower() == ".3dm" and source_hash_before.upper() != base_data["model_sha256"]:
                raise RuntimeError(
                    "Model SHA256 does not match 底图清单.txt; stop before rendering."
                )

    width, height = args.width, args.height
    if base_image and width is None:
        with Image.open(base_image) as image:
            width, height = image.size
    if (width is None) != (height is None):
        raise ValueError("--width and --height must be supplied together")

    view = args.camera
    if view is None:
        view = (
            camera_for_entry(entry, args.section_confirmed, args.axo_confirmed)
            if entry
            else args.view
        )
    if entry and "section" in entry.get("图种", "").casefold() and not args.camera:
        raise RuntimeError(
            "Section render requires an explicit --camera after --section-confirmed."
        )
    entry_kind = entry.get("图种", "").casefold() if entry else ""
    entry_name = Path(entry.get("文件名", "")).stem.casefold() if entry else ""
    if entry and (
        "axo" in entry_kind
        or "axonometric" in entry_kind
        or entry_name == "axo"
    ):
        if not args.axo_confirmed or not args.camera:
            raise RuntimeError(
                "AXO render requires --axo-confirmed and an explicit parallel-view --camera."
            )
    if source.suffix.lower() == ".3dm" and width is None:
        raise RuntimeError(
            "A .3dm render needs target width/height or a base-list image with known pixels"
        )
    report_dir.mkdir(parents=True, exist_ok=True)
    plan = {
        "source": str(source),
        "source_sha256": source_hash_before,
        "base_list": str(args.base_list.resolve()) if args.base_list else None,
        "base_list_entry": entry,
        "base_image": str(base_image) if base_image else None,
        "camera": view,
        "view_type": view_type_for_entry(entry, args.view),
        "projection_confirmation": {
            "section_confirmed": bool(args.section_confirmed),
            "axo_confirmed": bool(args.axo_confirmed),
        },
        "mode": args.mode,
        "material_map": str(args.material_map) if args.material_map else None,
        "material_map_sha256": sha256(args.material_map) if args.material_map else None,
        "lighting_preset": args.lighting_preset,
        "engine": args.engine,
        "resolution": [width, height],
        "output": str(output),
        "report_dir": str(report_dir),
    }
    if args.dry_run:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0

    if source.suffix.lower() == ".3dm":
        rhino_report = report_dir / "rhino-report.json"
        rhino_result = read_model(source)
        rhino_report.write_text(
            json.dumps(rhino_result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        plan["rhino_report"] = str(rhino_report)

    blender, blender_report, staged_blend = run_blender(
        args, view, width, height, report_dir
    )
    source_hash_after = sha256(source)
    if source_hash_after != source_hash_before:
        raise RuntimeError("Source model changed during rendering")
    if not output.is_file():
        raise RuntimeError(f"PNG missing: {output}")
    with Image.open(output) as image:
        if image.format != "PNG":
            raise RuntimeError(f"Output is not PNG: {image.format}")
        actual_size = image.size
    if width is not None and actual_size != (width, height):
        raise RuntimeError(
            f"Rendered size {actual_size} does not match requested {(width, height)}"
        )
    blender_data = json.loads(blender_report.read_text(encoding="utf-8"))
    final_report = {
        **plan,
        "source_unchanged": True,
        "source_sha256_after": source_hash_after,
        "blender": str(blender),
        "blender_report": str(blender_report),
        "staged_blend": str(staged_blend),
        "output_size": list(actual_size),
        "render_executed": bool(blender_data.get("render_out")),
        "blender_scene": blender_data,
    }
    final_report_path = report_dir / "model-to-base-report.json"
    final_report_path.parent.mkdir(parents=True, exist_ok=True)
    final_report_path.write_text(
        json.dumps(final_report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(output)
    print(final_report_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
