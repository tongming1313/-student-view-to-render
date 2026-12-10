#!/usr/bin/env python3
"""
Rhino Visualize & Verify — turn a fixed source view into a photorealistic material study.

Calls OpenAI GPT Image (gpt-image-2) over the REST API (no SDK).
  - With --image  → /v1/images/edits      (preserves the uploaded design)
  - Without       → /v1/images/generations (text-only, from scratch)

Usage:
  python3 render.py --image sketch.png --prompt "..." [--aspect auto] [--out DIR_OR_FILE]
  python3 render.py --image sketch.png --plan image-edit-plan.json [--aspect auto]
  python3 render.py --image a.png b.png --prompt "..."      # design first, style refs after
  python3 render.py --prompt "..."                          # text-only, no reference

Aspect:
  --aspect auto (DEFAULT) derives the API request size from the first input image and, after the
  response arrives, resizes the PNG to the exact source pixel dimensions with Pillow. This is
  load-bearing: the skill's preservation contract forbids re-framing or silently changing output
  size. Only pass an explicit ratio when the user asks to reframe.

API facts (probed 2026-07-11, gpt-image-2):
  - width and height must each be divisible by 16
  - longest edge <= 3840
  - quality: low | medium | high | auto

Key: $OPENAI_API_KEY. No key is bundled with this skill.
"""

import argparse
import base64
import binascii
import http.client
import io
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

EDITS = "https://api.openai.com/v1/images/edits"
GENERATIONS = "https://api.openai.com/v1/images/generations"
DEFAULT_MODEL = "gpt-image-2"
QUALITIES = {"low", "medium", "high", "auto"}
MAX_EDGE_HARD = 3840          # API limit
DEFAULT_MAX_EDGE = 1536       # text-only default; image input defaults to its native edge
MAX_IMAGES = 14
MAX_INPUT_BYTES = 50 * 1024 * 1024
SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

RATIOS = {  # explicit reframes only
    "1:1": (1, 1), "16:9": (16, 9), "9:16": (9, 16),
    "4:3": (4, 3), "3:4": (3, 4), "3:2": (3, 2), "2:3": (2, 3),
}


def get_key():
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        sys.exit(
            "ERROR: OPENAI_API_KEY is not set.\n"
            "  PowerShell: $env:OPENAI_API_KEY='sk-...'\n"
            "Get one at https://platform.openai.com/api-keys — no key is bundled with this skill."
        )
    return key


def snap16(n):
    """Round to the nearest multiple of 16, minimum 16."""
    return max(16, int(round(n / 16.0)) * 16)


def input_size(path):
    """(w, h) of an image — Pillow if present, else a minimal PNG/JPEG header parse."""
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        pass
    with open(path, "rb") as f:
        head = f.read(32)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            import struct
            w, h = struct.unpack(">II", head[16:24])
            return w, h
        f.seek(0)
        data = f.read()
    if data[:2] == b"\xff\xd8":  # JPEG: walk the SOF marker
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            m = data[i + 1]
            if m in (0xC0, 0xC1, 0xC2, 0xC3):
                h = (data[i + 5] << 8) | data[i + 6]
                w = (data[i + 7] << 8) | data[i + 8]
                return w, h
            i += 2 + ((data[i + 2] << 8) | data[i + 3])
    return None


def resolve_size(aspect, image_paths, max_edge):
    """Return the API size. Exact source pixels are restored after generation."""
    if aspect == "auto":
        if not image_paths:
            edge = max_edge or DEFAULT_MAX_EDGE
            return f"{snap16(edge)}x{snap16(edge)}"  # text-only: square default
        size = input_size(image_paths[0])
        if not size:
            sys.exit(
                f"ERROR: cannot read dimensions for {image_paths[0]}; refusing to silently re-crop.\n"
                "Install Pillow or pass the documented aspect explicitly."
            )
        w, h = size
        if max_edge is None:
            max_edge = min(max(w, h), MAX_EDGE_HARD)
    else:
        if aspect not in RATIOS:
            sys.exit(f"ERROR: --aspect must be 'auto' or one of {sorted(RATIOS)}")
        w, h = RATIOS[aspect]
        if max_edge is None:
            max_edge = DEFAULT_MAX_EDGE

    scale = max_edge / float(max(w, h))
    return f"{snap16(w * scale)}x{snap16(h * scale)}"


def resolve_outfile(out, overwrite=False):
    default_dir = os.path.expanduser("~/Downloads/arch-renders")
    out = os.path.expanduser(out) if out else default_dir
    is_dir = out.endswith(os.sep) or os.path.isdir(out) or not os.path.splitext(out)[1]
    if is_dir:
        os.makedirs(out, exist_ok=True)
        return os.path.join(out, f"render-{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}.png")
    if os.path.splitext(out)[1].lower() != ".png":
        sys.exit("ERROR: --out file must use the .png extension")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    if os.path.exists(out) and not overwrite:
        sys.exit("ERROR: output exists; choose another path or pass --overwrite")
    return out


def restore_exact_size(path, size):
    """Resize the generated PNG to the immutable source pixel dimensions."""
    if not size:
        return None
    try:
        from PIL import Image
    except ImportError:
        actual = input_size(path)
        if actual != size:
            sys.exit(
                "ERROR: Pillow is required to restore the exact source output size "
                f"({actual[0]}x{actual[1]} -> {size[0]}x{size[1]})."
            )
        return actual

    with Image.open(path) as image:
        actual = image.size
        if actual == size:
            return actual
        converted = image.convert("RGBA" if image.mode in ("RGBA", "LA", "P") else "RGB")
        resized = converted.resize(size, Image.Resampling.LANCZOS)
        resized.save(path, format="PNG", optimize=True)
    return size


def multipart(fields, files):
    """Build a multipart/form-data body (no external deps)."""
    boundary = uuid.uuid4().hex
    buf = io.BytesIO()
    for k, v in fields.items():
        buf.write(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    for k, path in files:
        mime = mimetypes.guess_type(path)[0] or "image/png"
        name = os.path.basename(path)
        buf.write(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"; "
                  f"filename=\"{name}\"\r\nContent-Type: {mime}\r\n\r\n".encode())
        with open(path, "rb") as f:
            buf.write(f.read())
        buf.write(b"\r\n")
    buf.write(f"--{boundary}--\r\n".encode())
    return buf.getvalue(), f"multipart/form-data; boundary={boundary}"


def read_stream(resp):
    """Consume image-generation SSE events and return the completed image payload."""
    final = None
    for raw in resp:
        line = raw.decode("utf-8", "ignore").strip()
        if not line.startswith("data:"):
            continue
        payload = line[5:].strip()
        if not payload or payload == "[DONE]":
            continue
        try:
            event = json.loads(payload)
        except ValueError:
            continue
        event_type = event.get("type", "")
        if event_type.endswith(".partial_image"):
            print(f"  partial {event.get('partial_image_index', 0) + 1}", file=sys.stderr)
        elif event_type.endswith(".completed"):
            final = event
        elif event_type == "error":
            message = (event.get("error") or {}).get("message") or json.dumps(event)[:400]
            sys.exit(f"ERROR: OpenAI streamed an error\n{message}")
    if not final:
        sys.exit("ERROR: stream ended without a completed image")
    return {"data": [final]}


def call(url, body, content_type, key, stream=False):
    # A generation POST may consume credits even when the client never receives the response.
    # Never retry it automatically unless the provider exposes verified idempotency for this endpoint.
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": content_type},
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            if stream:
                return read_stream(resp)
            return json.loads(resp.read().decode())
    except (http.client.RemoteDisconnected, ConnectionError) as e:
        sys.exit(
            "ERROR: generation status is unknown; no automatic retry was made to avoid a "
            f"duplicate charge ({type(e).__name__}). Check provider history before authorizing "
            "another attempt."
        )
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "ignore")
        try:
            msg = json.loads(detail)["error"]["message"]
        except Exception:
            msg = detail[:600]
        hint = ""
        if e.code == 429:
            hint = "\nHINT: no automatic retry was made; check rate limits and billing."
        elif e.code >= 500:
            hint = ("\nHINT: request status may be ambiguous. Check provider history before "
                    "authorizing another paid attempt.")
        elif e.code == 400 and "safety" in msg.lower():
            hint = "\nHINT: prompt was refused. Simplify it and re-run only with authorization."
        sys.exit(f"ERROR: OpenAI API HTTP {e.code}\n{msg}{hint}")
    except urllib.error.URLError as e:
        sys.exit(
            "ERROR: generation status is unknown; no automatic retry was made to avoid a "
            f"duplicate charge. Network detail: {e.reason}"
        )


def main():
    ap = argparse.ArgumentParser(description="Architectural render via OpenAI GPT Image")
    ap.add_argument("--image", nargs="*", default=[],
                    help="Input image(s). The DESIGN first; style references after. Omit for text-only.")
    ap.add_argument("--prompt", help="The architectural render prompt")
    ap.add_argument(
        "--plan",
        help="JSON from image_edit_plan.py; replaces --prompt and records change mode.",
    )
    ap.add_argument("--aspect", default="auto",
                    help="'auto' (default) keeps the input's framing. Override ONLY to reframe.")
    ap.add_argument("--quality", default="high", choices=sorted(QUALITIES))
    ap.add_argument("--max-edge", type=int, default=None,
                    help=("API longest edge in px. Default: first input's native edge, "
                          f"capped at {MAX_EDGE_HARD}; text-only uses {DEFAULT_MAX_EDGE}."))
    ap.add_argument("--out", default="", help="Output dir or file (default ~/Downloads/arch-renders/)")
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"Model id (default {DEFAULT_MODEL})")
    ap.add_argument("--dry-run", action="store_true",
                    help="Validate inputs and print the planned request without calling the API")
    ap.add_argument("--overwrite", action="store_true", help="Allow replacing an explicit output file")
    ap.add_argument("--no-stream", action="store_true",
                    help="Disable SSE partial-image streaming")
    ap.add_argument("--partial-images", type=int, default=2, choices=[1, 2, 3],
                    help="Number of streamed partial images (default: 2)")
    args = ap.parse_args()

    if bool(args.prompt) == bool(args.plan):
        sys.exit("ERROR: provide exactly one of --prompt or --plan")
    plan = None
    if args.plan:
        plan_path = os.path.abspath(os.path.expanduser(args.plan))
        try:
            with open(plan_path, "r", encoding="utf-8") as handle:
                plan = json.load(handle)
        except (OSError, ValueError) as error:
            sys.exit(f"ERROR: cannot read --plan JSON: {error}")
        if plan.get("status") != "ready" or not plan.get("prompt"):
            questions = plan.get("questions") or []
            sys.exit(
                "ERROR: image edit plan is not ready"
                + (f"\nQuestions: {json.dumps(questions, ensure_ascii=False)}" if questions else "")
            )
        args.prompt = plan["prompt"]
        if not args.image:
            sys.exit("ERROR: --plan requires at least one --image source")
        if plan.get("style_template") in {
            "atmospheric-watercolor-ortho",
            "architectural-linewatercolor",
        }:
            planned_refs = [
                os.path.abspath(os.path.expanduser(item["path"]))
                for item in (plan.get("style_references") or [])
            ]
            supplied_refs = [
                os.path.abspath(os.path.expanduser(path)) for path in args.image[1:]
            ]
            if supplied_refs != planned_refs:
                sys.exit(
                    "ERROR: --image must be the design base first, then exactly the "
                    "planned --style-reference files in the recorded order"
                )

    if args.max_edge is not None and not 16 <= args.max_edge <= MAX_EDGE_HARD:
        sys.exit(f"ERROR: --max-edge must be 16..{MAX_EDGE_HARD}")
    if len(args.image) > MAX_IMAGES:
        sys.exit(f"ERROR: at most {MAX_IMAGES} input images are supported")
    total_bytes = 0
    for p in args.image:
        if not os.path.isfile(p):
            sys.exit(f"ERROR: input image not found: {p}")
        if os.path.splitext(p)[1].lower() not in SUPPORTED_EXTENSIONS:
            sys.exit(f"ERROR: unsupported image format: {p}")
        total_bytes += os.path.getsize(p)
    if total_bytes > MAX_INPUT_BYTES:
        sys.exit(f"ERROR: total input size exceeds {MAX_INPUT_BYTES // (1024 * 1024)} MB")

    exact_size = None
    if args.aspect == "auto" and args.image:
        exact_size = input_size(args.image[0])
    size = resolve_size(args.aspect, args.image, args.max_edge)
    api_size = tuple(int(part) for part in size.split("x"))
    if args.dry_run:
        dry_run = {
            "provider": "openai",
            "endpoint": "edits" if args.image else "generations",
            "model": args.model,
            "size": size,
            "exact_output_size": list(exact_size) if exact_size else None,
            "post_resize_required": bool(exact_size and api_size != exact_size),
            "quality": args.quality,
            "input_count": len(args.image),
            "input_bytes": total_bytes,
            "paid_attempts": 0,
        }
        if plan:
            dry_run["edit_plan"] = {
                "source_mode": plan.get("source_mode"),
                "white_model_preset": plan.get("white_model_preset"),
                "change_mode": plan.get("change_mode"),
                "upgraded_categories": plan.get("upgraded_categories"),
                "material_delta_required": plan.get("material_delta_required"),
                "environment_mode": plan.get("environment_mode"),
                "scene_additions": plan.get("scene_additions"),
                "foreground_template": plan.get("foreground_template"),
                "environment_delta_required": plan.get("environment_delta_required"),
                "people_policy": plan.get("people_policy"),
                "added_people_count_range": plan.get("added_people_count_range"),
                "view_type": plan.get("view_type"),
                "style_template": plan.get("style_template"),
                "atmosphere": plan.get("atmosphere"),
                "lighting_mode": plan.get("lighting_mode"),
                "style_references": plan.get("style_references"),
                "style_reference_approved": plan.get("style_reference_approved"),
                "projection_confirmed": plan.get("projection_confirmed"),
                "orthographic_lock": plan.get("orthographic_lock"),
                "annotation_mode": plan.get("annotation_mode"),
                "view_stability": plan.get("view_stability"),
                "section_basis": plan.get("section_basis"),
                "input_policy": plan.get("input_policy"),
                "required_design_images": plan.get("required_design_images"),
                "view_bundle_required": plan.get("view_bundle_required"),
                "scale_anchor": plan.get("scale_anchor"),
                "scale_anchor_height_m": plan.get("scale_anchor_height_m"),
                "scale_anchor_source": plan.get("scale_anchor_source"),
                "scale_anchor_metric_proof": plan.get("scale_anchor_metric_proof"),
            }
        print(json.dumps(dry_run, indent=2))
        return

    key = get_key()

    stream = not args.no_stream
    fields = {"model": args.model, "prompt": args.prompt, "size": size, "quality": args.quality}
    if args.image:
        if stream:
            fields.update(stream="true", partial_images=str(args.partial_images))
        body, ctype = multipart(fields, [("image[]", p) for p in args.image])
        resp = call(EDITS, body, ctype, key, stream=stream)
    else:
        if stream:
            fields.update(stream=True, partial_images=args.partial_images)
        resp = call(GENERATIONS, json.dumps(fields).encode(), "application/json", key, stream=stream)

    data = (resp.get("data") or [{}])[0]
    b64 = data.get("b64_json")
    if not b64:
        sys.exit(f"ERROR: no image returned.\n{json.dumps(resp)[:600]}")

    outfile = resolve_outfile(args.out, args.overwrite)
    with open(outfile, "wb") as f:
        try:
            f.write(base64.b64decode(b64, validate=True))
        except (ValueError, binascii.Error) as e:
            sys.exit(f"ERROR: invalid image payload returned by API: {e}")
    actual_size = restore_exact_size(outfile, exact_size)
    if exact_size and actual_size != exact_size:
        sys.exit(
            f"ERROR: output size {actual_size!r} does not match source {exact_size!r}; "
            "the file was kept for diagnosis but is not deliverable."
        )
    print(outfile)
    print(f"{size} · quality={args.quality} · {args.model}"
          + (" · exact source pixel size restored" if args.aspect == "auto" and args.image else ""),
          file=sys.stderr)


if __name__ == "__main__":
    main()
