#!/usr/bin/env python3
"""Create visual comparison aids for a source view and a generated result."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageStat


def load_rgb(path: Path) -> Image.Image:
    with Image.open(path) as image:
        return image.convert("RGB")


def resize_to(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    if image.size == size:
        return image.copy()
    return image.resize(size, Image.Resampling.LANCZOS)


def label(image: Image.Image, text: str) -> Image.Image:
    result = image.copy()
    draw = ImageDraw.Draw(result)
    draw.rectangle((0, 0, min(result.width, max(180, len(text) * 8)), 24), fill="black")
    draw.text((8, 6), text, fill="white")
    return result


def make_report(source: Image.Image, result: Image.Image, effect: Image.Image) -> Image.Image:
    panels = [
        label(source, "SOURCE"),
        label(result, "RESULT"),
        label(effect, "ABS DIFFERENCE"),
    ]
    gap = 12
    width = sum(panel.width for panel in panels) + gap * (len(panels) - 1)
    height = max(panel.height for panel in panels)
    canvas = Image.new("RGB", (width, height), "#202020")
    x = 0
    for panel in panels:
        canvas.paste(panel, (x, 0))
        x += panel.width + gap
    return canvas


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate overlay, difference, and optional mask-leakage aids."
    )
    parser.add_argument("source", type=Path)
    parser.add_argument("result", type=Path)
    parser.add_argument("--mask", type=Path, help="White/opaque pixels are allowed to change.")
    parser.add_argument("--out-dir", type=Path, default=Path("check"))
    args = parser.parse_args()

    source = load_rgb(args.source)
    original_result = load_rgb(args.result)
    result = resize_to(original_result, source.size)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    source_gray = source.convert("L")
    source_edges = source_gray.filter(ImageFilter.FIND_EDGES)
    source_edges = source_edges.point(lambda value: 255 if value >= 36 else 0)
    source_edges = source_edges.filter(ImageFilter.MaxFilter(3))

    overlay = result.copy()
    overlay.paste("#ff2020", mask=source_edges)
    overlay.save(args.out_dir / "source_edges_overlay.png")

    difference = ImageChops.difference(source, result)
    difference_gray = difference.convert("L")
    difference_heatmap = ImageOps.colorize(
        ImageOps.autocontrast(difference_gray),
        black="#000000",
        white="#fff432",
    )
    difference_heatmap.save(args.out_dir / "difference_heatmap.png")
    make_report(source, result, difference_heatmap).save(args.out_dir / "report.png")

    source_aspect = source.width / source.height
    result_aspect = original_result.width / original_result.height
    summary: dict[str, object] = {
        "source_size": list(source.size),
        "result_size": list(original_result.size),
        "aspect_ratio_delta": round(abs(source_aspect - result_aspect), 6),
        "same_aspect_ratio": abs(source_aspect - result_aspect) <= 0.002,
        "mean_absolute_difference": round(
            ImageStat.Stat(difference_gray).mean[0], 3
        ),
        "advisory_only": (
            "Metrics cannot count openings, prove occlusion order, or validate dimensions. "
            "Use the structural checklist and inspect the overlay."
        ),
    }

    if args.mask:
        with Image.open(args.mask) as mask_image:
            allowed_mask = mask_image.convert("L").resize(
                source.size, Image.Resampling.NEAREST
            )
        allowed_mask = allowed_mask.point(lambda value: 255 if value >= 16 else 0)
        outside_mask = ImageOps.invert(allowed_mask)

        leakage = Image.new("RGB", source.size, "black")
        leakage.paste(difference, mask=outside_mask)
        leakage.save(args.out_dir / "mask_leakage.png")

        outside_difference = ImageChops.multiply(difference_gray, outside_mask)
        mask_area = ImageStat.Stat(outside_mask).sum[0] / 255
        outside_change_sum = ImageStat.Stat(outside_difference).sum[0]
        summary["mask"] = {
            "outside_allowlist_pixels": int(mask_area),
            "mean_difference_outside_allowlist": round(
                outside_change_sum / mask_area if mask_area else 0, 3
            ),
        }

    (args.out_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
