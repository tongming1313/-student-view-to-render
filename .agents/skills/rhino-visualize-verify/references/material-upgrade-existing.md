# Existing-Material and Rendered-Image Upgrade

Use this mode when the source already contains recognizable materials, textures, proxies with colors, or a previous Rhino/Blender render. Do not apply the white-model fallback to this input.

Environment enrichment is disabled by default for this mode. Use it only when explicitly requested and follow `environment-enrichment.md`.

## Source classification

Classify the source before writing the prompt:

| Source type | Evidence | Mode |
|---|---|---|
| White model / clay | Untextured neutral surfaces, white/pink massing, no material family visible | `white-model-defaults.md` |
| Existing material image | Visible foliage texture, wood grain, paving joints, glass/metal response, color-coded materials, or previous render | this reference |

If classification is ambiguous, preserve the existing material identity and ask for the target material. Do not silently repaint the whole scene.

## Preservation rule

The existing design, camera, geometry, object count, opening layout, and site relationships remain locked. Material upgrade changes appearance only.

Preserve each known material family unless the user explicitly changes it. Existing plants stay plants, timber stays timber, paving stays paving, and glass/metal keep their role.

## Photoreal material upgrade

When the user asks for a photorealistic result, upgrade the visible stylized/proxy materials rather than changing only light or color grade:

Executable planning rule:

- only the weather/time is named: `lighting+material-upgrade`;
- photorealism or material upgrade is named: `material-upgrade`;
- only lighting is named: `lighting-only`;
- ambiguous request: stop and ask the three questions from `image_edit_plan.py`.

Use `scripts/image_edit_plan.py` to write `Source mode`, `Change mode`, and `Upgraded categories` before generation.

### Vegetation

```text
replace billboard or flat card foliage with naturally clustered leaves,
varied leaf scale and orientation, subtle translucency and color variation,
believable branch structure and bark, soft wind response,
preserve the exact canopy silhouette, trunk positions, height, spread, count, and occlusion
```

Do not replace a tree with a different species or move/reshape the canopy unless explicitly requested.

### Timber furniture, steps, and decking

```text
continuous outdoor timber boards, grain running along each board, visible narrow board joints,
medium roughness, subtle edge wear and weathering, natural color variation,
preserve bench, step, and platform geometry exactly
```

Do not turn timber into stone, concrete, or a flat printed image. Do not add or move boards beyond the existing footprint.

### Paving, stone, and concrete

Preserve the existing family and joint layout. Improve aggregate, surface pores, edge wear, roughness, and reflected-light response without changing paving outlines or elevation.

### Glass and metal

Preserve opening and frame geometry. Glass becomes more physically transparent/reflective; metal gets a plausible finish and edge response, without mirror-perfect or plastic results.

### People

Existing people retain count, position, scale, approximate pose, grouping, occlusion, and scene activity. Improve realism only when the user explicitly requests it.

The executable category name is `people`. It is prompt-and-verification based; it does not imply semantic person segmentation or a Blender PBR material.

## Prompt structure

```text
This is an existing-material image, not a white model.
Preserve every existing material family and all fixed geometry.
Upgrade the approved stylized materials to photorealistic response:
[vegetation / timber / paving / stone / metal / glass / people].
Keep the same camera, silhouette, object count, positions, openings,
trunk and canopy footprints, board and step geometry, and occlusion.
Do not replace materials outside the requested categories.
```

Required negative clause:

```text
no flat billboard foliage, no wallpaper wood grain, no material-family substitution,
no new objects, no moved or reshaped vegetation, no changed bench or step geometry,
no camera or crop change, no text, no watermark
```

## Material delta check

Create local side-by-side crops of:

- tree crown and bark;
- bench seat and supporting wood;
- steps/platform timber;
- paving and stone;
- glass and metal.

If the task requested a material upgrade but the relevant region still has the same flat texture, missing grain/joints, or unchanged surface response, mark the material `Fail`. Lighting or color grading alone is not material completion.

## Report

Record:

```text
Source classification:
Change mode:
Existing material families:
Upgraded categories:
Preserved material families:
Local material crops:
Materially changed: yes | no | partial
Verdict:
```
