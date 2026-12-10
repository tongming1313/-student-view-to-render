# Final Image Provider

The final PNG stage is provider-neutral. Keep the workflow and prompts portable while requiring real image output.

## Required capability

A final provider must:

- accept the approved source image;
- accept a text instruction and optional material/region references;
- return a real raster image;
- preserve or explicitly resize to the source dimensions;
- allow manual quality and structural verification after download.

## Adapter order

1. A native image-editing tool exposed in the current session.
2. `scripts/render.py` when its provider key and upload approval are available.
3. Another verified image-conditioned provider with local-file output.

## DeepSeek boundary

DeepSeek can take text and image input and produce text. It can inspect the source, identify visible constraints, or draft a prompt. Its API does not output an image.

Use DeepSeek only as:

```text
source inspection -> protected relationships -> image-generation prompt
```

The returned prompt still needs an actual image-output provider.

## Provider-neutral report

Record:

```text
Provider and model actually used:
Input files uploaded:
Image-editing endpoint/tool:
Output file:
Actual pixel dimensions:
Attempt count:
Verification verdict:
```

If no image-output provider is callable, stop and report the blocker. Do not substitute a text response, prompt, code drawing, or recolored screenshot for a PNG.
