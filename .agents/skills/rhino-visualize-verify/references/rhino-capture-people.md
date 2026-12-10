# Rhino Fixed-View Capture and People

## Default source route

For this project, use a Rhino program capture of the approved fixed view as the source image. Do not require Blender or ComfyUI for this route.

1. Open the approved Rhino model and fixed view.
2. Confirm the active viewport, camera, projection, crop, and model revision.
3. Capture the viewport or use Rhino's view-capture command.
4. Save a new PNG without overwriting the approved reference.
5. Open the PNG and verify its dimensions and framing.
6. Pass that PNG to the image-generation stage.

If automated Rhino capture is unavailable, a manual Rhino capture is valid. Do not claim that Codex executed a Rhino screenshot unless an actual capture command returned and saved the file.

## Capture acceptance

- The model revision matches the approved version.
- The camera and viewport are the fixed approved view.
- The image is a readable PNG.
- Dimensions match the corresponding approved base image unless the user explicitly requests another size.
- No UI panels, cursor, selection outlines, or viewport widgets are visible unless intentionally accepted.
- The source model and approved image remain unchanged.

## Existing people

If people are already present in the source, treat these as locked image relationships:

- person count;
- position and scale;
- approximate pose;
- occlusion with buildings, planting, furniture, and other people;
- scene activity and grouping.

Do not add, remove, move, re-pose, or rearrange them unless the user explicitly authorizes that change.

When the user explicitly asks to make existing people more realistic, improve anatomy, clothing, materials, lighting, and photographic realism while preserving count, position, approximate pose, scale, and occlusion.

## Missing people

When the source has no people, add a restrained entourage according to the approved view defaults:

| View | Added people |
|---|---:|
| Plan | 1–3 low-presence figures |
| Section | none |
| Elevation | 1–3 figures that do not block the facade |
| Perspective | 3–8 naturally active figures |
| AXO | 1–2 low-presence figures |

Use everyday clothing, mixed ages and body types, natural candid activity, and credible contact with the ground. Do not use people to hide geometry, openings, path junctions, or fixed objects.

## Scale anchors

All scale anchors are peers:

- adult 1.60–1.80 m;
- round table top 0.75 m nominal and cylindrical stool 0.45 m nominal when the current
  project uses them as visible proportion anchors;
- door 2.00–2.20 m;
- railing 1.00–1.10 m;
- stair riser 0.15–0.18 m;
- storey 3.00–4.00 m;
- mature tree about 18–22 m, nominal 20 m;
- temporary scale rod 1.80 m.

If trees are absent, mark `Tree scale: Pass / Not applicable`; do not skip door, railing, stair, storey, or scale-rod checks. AI-generated trees are not metric evidence. Use [scale-check.md](scale-check.md) for the assisted pixel check.

For white-model captures with live Rhino MCP, create a paired calibration PNG and clean PNG from the same camera. Add a temporary 1.800 m rod on the intended ground plane in a disposable slot, capture the calibration PNG, remove only that temporary geometry, verify the camera and object counts, then capture the clean generation source. Place one rod per distinct person depth or use perspective correction. Existing-material sources never receive an automatic rod.

## Prompt clause

```text
Existing people are locked in count, position, scale, approximate pose, occlusion,
and scene activity. Improve realism only if explicitly requested, without changing
those relationships or rearranging the activity. If the source has no people, add
restrained, natural everyday users appropriate to the view, with credible scale,
ground contact, clothing, and occlusion; do not place them over key openings,
structures, paths, or fixed objects.
```
