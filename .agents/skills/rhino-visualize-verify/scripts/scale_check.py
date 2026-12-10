#!/usr/bin/env python3
"""Estimate a person's scale from one measured image-space anchor."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ANCHORS = (
    "door",
    "railing",
    "stair",
    "storey",
    "tree",
    "scale-rod",
    "table",
    "stool",
    "other",
)
SOURCES = ("modeled-measured", "generated", "assumed")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Estimate adult height from person and anchor pixel heights. "
            "Absolute scale is verifiable only for same-depth modeled/measured anchors."
        )
    )
    parser.add_argument("--person-top", type=float, required=True)
    parser.add_argument("--person-bottom", type=float, required=True)
    parser.add_argument("--anchor-name", choices=ANCHORS, required=True)
    parser.add_argument("--anchor-top", type=float, required=True)
    parser.add_argument("--anchor-bottom", type=float, required=True)
    parser.add_argument("--anchor-height-m", type=float, required=True)
    parser.add_argument("--anchor-source", choices=SOURCES, required=True)
    parser.add_argument(
        "--same-depth",
        action="store_true",
        help="Person and anchor share comparable ground depth and perspective.",
    )
    parser.add_argument("--person-min-m", type=float, default=1.6)
    parser.add_argument("--person-max-m", type=float, default=1.8)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    person_px = abs(args.person_bottom - args.person_top)
    anchor_px = abs(args.anchor_bottom - args.anchor_top)
    if person_px <= 0 or anchor_px <= 0 or args.anchor_height_m <= 0:
        raise SystemExit("ERROR: pixels and anchor height must be positive")

    estimated = person_px / anchor_px * args.anchor_height_m
    reasons = []
    if not args.same_depth:
        reasons.append("person and anchor are not at comparable ground depth")
    if args.anchor_source != "modeled-measured":
        reasons.append(
            f"anchor source is {args.anchor_source}, not a modeled/measured dimension"
        )
    if args.anchor_name == "tree" and args.anchor_source == "generated":
        reasons.append("AI-generated tree height is a visual target, not a metric measurement")

    absolute_verifiable = not reasons
    if absolute_verifiable:
        status = "Pass" if args.person_min_m <= estimated <= args.person_max_m else "Fail"
    else:
        status = "Unverifiable"

    result = {
        "person_pixel_height": round(person_px, 3),
        "anchor_name": args.anchor_name,
        "anchor_pixel_height": round(anchor_px, 3),
        "anchor_height_m": args.anchor_height_m,
        "anchor_source": args.anchor_source,
        "same_depth": args.same_depth,
        "estimated_person_height_m": round(estimated, 3),
        "accepted_person_range_m": [args.person_min_m, args.person_max_m],
        "absolute_scale_verifiable": absolute_verifiable,
        "status": status,
        "reasons": reasons,
        "advisory": (
            "Pixel measurements don't prove 3D height. Use same-depth anchors, "
            "perspective-corrected Rhino projection, or mark the scale unverifiable."
        ),
    }
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        output = args.output.resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if status == "Pass" else 1 if status == "Fail" else 2


if __name__ == "__main__":
    raise SystemExit(main())
