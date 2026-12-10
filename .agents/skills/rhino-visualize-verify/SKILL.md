---
name: rhino-visualize-verify
description: Turn Rhino .3dm models, Blender .blend scenes, fixed Rhino views, white-model screenshots, or clearly annotated landscape/architectural images into photorealistic studies, atmospheric watercolor drawings, or architectural line-and-wash views. Use bundled Blender or Rhino MCP to verify cameras and base views, then verify the actual PNG for projection, model hash, crop, silhouette, openings, components, site relationships, annotations, and exact dimensions. Do not use for new 3D modeling, engineering calculations, or inventing unseen views.
---

# Rhino Visualize & Verify

Use one preservation-first workflow. A `.3dm` or `.blend` may first produce a deterministic base PNG; an existing image may enter directly. The base image then goes into an image-generation tool, and the real PNG is checked against it. The source remains the geometry, camera, and framing authority; the generated image is a material-and-atmosphere proposal.

## Preflight

Require:

1. A local source image, Rhino `.3dm`, or Blender `.blend`.
2. The requested material, lighting, weather, planting, or people change; an untextured white model with no keywords triggers the global white-model default.
3. A confirmed view and revision when several drawings or versions exist.
4. A writable output directory.
5. For 3D input: a callable Blender executable, the matching `底图清单.txt`, and a supported view/camera.
6. For final photoreal generation: an image-generation or image-editing capability that is actually callable now.
7. A scene-type and spatial-relationship inventory following [references/spatial-relations.md](references/spatial-relations.md).
8. A confirmed section basis whenever the requested formal output depends on hidden section geometry.
9. One requested final view. Capture only that view unless the user explicitly asks for a multi-view set.

For an explicitly requested multi-view set, read [references/multiview-set.md](references/multiview-set.md). Treat every view as a separate single-view run with its own approved base, plan, output, comparison, and verdict. Never place multiple design views in one image-edit call or composite them into one output.

For 3D input, read [references/model-input.md](references/model-input.md). Do not assume that Rhino MCP, Blender, or a renderer works merely because an app is installed. Verify the executable, source hash, selected camera, render engine, output file, and actual PNG dimensions.

When assigning materials, read [references/material-assignment.md](references/material-assignment.md). Use existing material assignments or explicit object IDs/selections. Layer names and object names are never semantic evidence.

Classify the image before generation:

- **White model / clay / untextured massing**: use [references/white-model-defaults.md](references/white-model-defaults.md).
- **Existing material, texture, color-coded, or previously rendered image**: use [references/material-upgrade-existing.md](references/material-upgrade-existing.md). Do not apply the white-model fallback.

For every white-model source, use `--white-model-preset 14h-enriched` as the global default and read [references/white-model-14h-enriched.md](references/white-model-14h-enriched.md). It applies 14:00 cool light and restrained foreground planting/path enrichment. Follow [references/background-tree-policy.md](references/background-tree-policy.md): Plan adds no trees; blank-background Section 3-5, Elevation 5-7, Perspective 5-7, and AXO 3-5. Follow the view-specific people rules in [references/rhino-capture-people.md](references/rhino-capture-people.md): Plan 3-6, Elevation 1-3, Section none by default, Perspective 3-8, and AXO 1-2. Preserve every source-specific geometry type; the curved wave-terrace lock applies only when that landform actually exists. Users may explicitly choose `--white-model-preset default` to opt out.

Write the preservation contract before generation:

```text
Source role:
Source mode: white-model | existing-material
White-model preset: 14h-enriched (global default) | default (opt-out) | not applicable
Change mode: lighting-only | material-upgrade | lighting+material-upgrade | white-model-defaults | style-render
View type: plan | elevation | section | axo | perspective
Style template: photoreal | atmospheric-watercolor-ortho | architectural-linewatercolor
Style references:
Projection confirmed:
View stability: stable | experimental
Upgraded categories: none | vegetation, timber, paving, stone, glass, metal, people
Environment mode: none | enrich
Scene additions: none | vegetation, people, context
Scene type: landscape | architecture | interior | mixed landscape/architecture
Relationship order and evidence:
Section basis: confirmed | not required for visible-surface study | Pending data
Scale anchors: people, door, railing, stair, storey, tree (18–22 m nominal 20 m), 1.8 m scale rod
Locked camera, crop, projection, and scale:
Locked silhouette, openings, components, and site relationships:
Fixed-camera modeling lock: every identified modeled object remains unchanged
Requested material or lighting change:
Allowed visual variables:
Exclusions:
Exact output dimensions:
Maximum paid attempts: 1 unless the user approved more
```

If the source is color-coded or annotated, use its supplied legend as explicit spatial data. Never infer a project version, view direction, or legend from a filename.

For Plan, Elevation, Section, or AXO with the `atmospheric-watercolor-ortho` template, read [references/atmospheric-watercolor-ortho.md](references/atmospheric-watercolor-ortho.md). This is a separate style route. It requires an approved orthographic/parallel base, explicit projection confirmation, clean UI-free style references, locked annotations, and view-specific validation. AXO is experimental until independently validated. Do not apply it to Perspective or use it to infer an unseen orthographic view.

For `architectural-linewatercolor`, read [references/architectural-linewatercolor.md](references/architectural-linewatercolor.md). It may style any supported view with a valid base, but it never supplies missing geometry. If the user requests only the style without naming a view, ask which view to create. The template defaults to `atmosphere: subtle`; `none`, `subtle`, and `strong` modify paper grain, wash depth, and mist only.

For a one-image watercolor request, use one design base image plus one primary style reference. Do not capture Plan, Elevation, Perspective, Section, or AXO together unless each view is itself a requested deliverable. Reuse an accepted base image for additional weather, material, or color variants while the camera and model version remain unchanged.

Before assigning materials, build the ordered spatial inventory. For landscape and mixed scenes, identify shoreline/water edge, road and path intersections, building and platform boundaries, every visible tree-trunk position, and terrain/level relationships first. For interior and mixed scenes, identify exterior walls, door/window openings, column grid, furniture relationships, and floor/ceiling surfaces first. Preserve screen-space order and occlusion.

One perspective does not prove hidden section geometry. Mark hidden floor slabs, wall thickness, clear height, foundation, cut profile, and room depth as `Section basis: Pending data` when no cut line, clipping plane, modeled section, approved section image, or dimensions exist. A visible-surface material study may proceed with those hidden relationships `Unverifiable`; a formal section or any output that depends on the hidden geometry must stop until the basis is supplied.

Before any actual render, read [references/execution-evidence.md](references/execution-evidence.md) and apply its evidence gate. A source-view absence, tool failure, missing returned file, or unresolved fixed-object drift blocks completion.

## Fixed-camera modeling lock

When the camera is fixed, every modeled object that can be identified in the source is locked. This includes buildings, structures, walls, roofs, columns, beams, stairs, railings, openings, roads, platforms, steps, terrain, water bodies, existing vegetation, furniture, fixed site objects, and the site slab.

Preserve every locked object's position, dimensions, proportions, rotation, object count, geometry, material-region boundary, and occlusion order. Recognition of an object strengthens the lock; it never grants permission to remodel it.

The approved variables are visual only:

- material, texture, roughness, reflection, transmission, and weathering;
- light, shadow, sky, weather, atmospheric depth, and color grade;
- seasonal appearance of already-modeled vegetation;
- explicitly requested people that are entourage, not replacements for modeled content.
- environment-enrichment additions in originally empty/backdrop regions: background/foreground vegetation, lawn continuity, subtle path/paving extension, distant context, and optional people.

For `white-model-defaults`, the approved scene-completion template may add one restrained
pedestrian path, a layered low planting edge, and a thin low flush edge on visible empty
ground or an exterior margin. These are visual additions only; they must not cover the
principal facade, entrance, steps, source furniture, or circulation, and must not change
the modeled slab outline or elevation.

Environment additions are not modeled content and may never alter the source model's silhouette, slab, steps, platform edges, existing planting footprint, or occlusion. Read [references/environment-enrichment.md](references/environment-enrichment.md) whenever enrichment is enabled.

If people already appear in the source, preserve their count, position, scale, approximate pose, occlusion, grouping, and scene activity. Improve their realism only when the user explicitly requests it, while keeping those relationships fixed. If the source has no people, add a restrained view-appropriate entourage according to [references/rhino-capture-people.md](references/rhino-capture-people.md); do not rearrange the scene around them.

Check human scale with [references/scale-check.md](references/scale-check.md) and `scripts/scale_check.py`. Trees, doors, railings, stairs, storey heights, and 1.8 m scale rods are peer anchors. A missing tree is `Pass / Not applicable` for the tree item only; other anchors still apply. Generated trees are visual targets, not measured proof.

The original `.3dm` or `.blend` remains immutable. A staged `.blend` may receive materials, lights, and camera settings, but its modeled geometry, transforms, modeled-object count, and layer relationships must remain unchanged. Helper lights or cameras added by the renderer must be identified and are not modeled content.

If the user requests a modeled object to be added, deleted, moved, scaled, rotated, reshaped, or otherwise redesigned, stop the image workflow and state that this requires a separate modeling step. Do not hide a modeling change inside image generation.

Treat uncertain content as locked. Mark it `Unverifiable` when it cannot be checked; do not let the image model reinterpret it.

## Source route

- **Rhino fixed-view capture**: capture the approved view in Rhino and continue with Fixed-image execution. This is the default route; Blender and ComfyUI are not prerequisites. When live Rhino MCP is available and the user requests it, use the two-pass calibration/clean-capture workflow in [references/rhino-mcp-optional.md](references/rhino-mcp-optional.md). If a new disposable slot cannot be spawned, the guarded saved-document backup/reopen fallback is allowed only under the conditions in that reference.
- **Existing image**: continue with Fixed-image execution.
- **Existing material or previously rendered image**: read [references/material-upgrade-existing.md](references/material-upgrade-existing.md); upgrade only the approved material categories while preserving existing material families.
- **Rhino `.3dm` or Blender `.blend`**: inspect the model, select the confirmed view/camera, and render a base PNG with [scripts/model_to_base.py](scripts/model_to_base.py). The source stays immutable. The base PNG becomes the source for image generation.
- **White-model image with no preset**: use the user's global `14h-enriched` default and read [references/white-model-14h-enriched.md](references/white-model-14h-enriched.md). It enables `environment-enrich` by default: complete materials, 14:00 light, layered foreground planting, background tree layer, one restrained path/paving extension on visible empty ground or exterior margins, and restrained people when none exist; preserve the modeled building, slab outline/elevation, and circulation.
- **Generic white-model opt-out**: use `--white-model-preset default` only when the user asks for the general white-model treatment or the enriched default is unsuitable.
- **Atmospheric watercolor orthographic**: use only for approved Plan, Elevation, Section, or experimental AXO bases. Preserve linework, projection, annotations, levels, and occlusion; apply style-only washes, mist, paper grain, and canopy blobs. Section requires confirmed cut basis.
- **Architectural linewatercolor**: use for an approved Plan, Elevation, Section, AXO, or Perspective base. Apply crisp gray-green linework, restrained pale fills, mint vegetation, fine cut-edge texture, and soft ambient modeling. It is optional and does not replace the other templates.

For this project, `Perspective.png`, `plan.png`, and `Elevation.png` map to Perspective, Top, and Front model views. A Section render requires a confirmed clipping plane or an explicit section camera; otherwise use the approved `Section.png` and stop rather than invent the cut. AXO requires an approved parallel-view base plus an explicit confirmed camera; it has no automatic camera invention.

Single-view is the default: if the user requests only Plan, do not capture Elevation, Perspective, Section, or AXO. If only Perspective is requested, do not create the orthographic set. A multi-view batch is a separate explicit deliverable.

For a multi-view batch, create a separate generation plan and render call for each requested view. A design view is never a style reference for another design view. Any failed view fails the set; do not hide it with a passing view or composite.

Example 3D preflight:

```powershell
$py = 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1203-760-0_26.1203.760.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe'
& $py scripts/model_to_base.py --input 'input\model.3dm' --base-list '底图清单.txt' --view Perspective --output 'work\model-render\base-perspective.png' --reports 'work\model-render\perspective' --mode auto --dry-run
```

Remove `--dry-run` only after the model hash, base-list entry, camera, mode, resolution, Blender path, and writable output all pass. Use `--mode clay` for geometry/base screenshots and `--mode scene` when imported materials and scene lighting must be preserved.

For explicit object-level materials:

```powershell
& $py scripts/model_to_base.py --input 'input\model.3dm' --base-list '底图清单.txt' --view Perspective --material-map 'work\materials\project-map.json' --output 'work\model-render\material-scene.png' --reports 'work\model-render\material-scene' --mode scene --lighting-preset 1400-soft-cloud --samples 64
```

## Generation route

Use the first available route that can operate on the supplied image:

- A native image-generation/image-editing tool exposed in the current session.
- [scripts/render.py](scripts/render.py), when `OPENAI_API_KEY` exists and the user has approved the external upload and paid attempt.
- Another verified image-conditioned provider that preserves the input dimensions and supports local-file outputs.

Before paid execution, state the provider, files uploaded, output destination, model when known, and maximum attempt count. Never expose secrets.

Keep the final PNG provider replaceable. Use [references/image-provider.md](references/image-provider.md); a text/vision-only provider such as DeepSeek may analyze the source or draft the prompt, but it cannot satisfy the image-output stage.

Before image generation, create a machine-readable plan with [scripts/image_edit_plan.py](scripts/image_edit_plan.py). A weather-only request for an existing-material image defaults to `lighting+material-upgrade`; an explicitly light-only request stays `lighting-only`. If the request is ambiguous, the planner returns three questions and generation stops.

For white-model input, the planner enables `environment-enrich` automatically with `Scene additions: vegetation, people, context`. Existing-material images default to `Environment mode: none`.

The planner also injects the human-scale contract into the final generation prompt. For a white-model live-Rhino run, create a paired calibration capture with a temporary 1.8 m rod (`--scale-anchor scale-rod --scale-anchor-height-m 1.8`) on a disposable/temporary layer, then create a clean capture from the same camera without the rod. The clean capture is the generation source; the calibration capture supplies the local pixel metric. Use one rod per distinct target depth or perspective correction. Existing-material images do not receive an automatic rod; use a same-depth modeled/measured anchor or record human scale as `Unverifiable`.

```powershell
& $py scripts/image_edit_plan.py --source-mode existing-material --request '黄金时刻，提升真实材质' --categories vegetation timber paving stone glass metal people --scale-anchor door --scale-anchor-height-m 2.1 --output 'output\run-01-plan.json'
& $py scripts/render.py --image 'input\source-view.png' --plan 'output\run-01-plan.json' --out 'output\run-01.png' --dry-run
```

For the global white-model default:

```powershell
& $py scripts/image_edit_plan.py `
  --source-mode white-model `
  --request '白模默认后处理' `
  --view-type perspective `
  --output 'output\white-model-14h-plan.json'
```

Use `--white-model-preset default` only when the user explicitly requests the generic
white-model template instead of the global default.

For a watercolor orthographic drawing:

```powershell
& $py scripts/image_edit_plan.py `
  --source-mode existing-material `
  --request '水彩正投影平面，保留线稿和全部标注' `
  --view-type plan `
  --style-template atmospheric-watercolor-ortho `
  --style-reference 'assets\style-ref-plan.png' `
  --style-reference-approved `
  --projection-confirmed `
  --section-basis not-required `
  --output 'output\watercolor-plan-plan.json'
& $py scripts/render.py `
  --image 'input\plan-base.png' 'assets\style-ref-plan.png' `
  --plan 'output\watercolor-plan-plan.json' `
  --out 'output\watercolor-plan-01.png' --dry-run
```

For architectural line-and-wash:

```powershell
& $py scripts/image_edit_plan.py `
  --source-mode existing-material `
  --request '建筑轴测线稿淡彩，轻微环境明暗' `
  --view-type axo `
  --style-template architectural-linewatercolor `
  --atmosphere subtle `
  --style-reference 'assets\style-ref-axo.png' `
  --style-reference-approved `
  --projection-confirmed `
  --output 'output\axo-linewatercolor-plan.json'
```

The first `--image` is the only design base. Additional images are the recorded style references only. Do not include unrequested alternate views in the same generation call.

If no image-conditioned tool is callable, stop with the exact missing capability and produce a copy-ready prompt. A recolored screenshot, SVG tracing, HTML mockup, or code-drawn approximation is not a successful render.

Build the final prompt with [references/prompt-contract.md](references/prompt-contract.md). Read these only for the relevant task:

- [references/pbr-material-response.md](references/pbr-material-response.md) for stone, glass, concrete, wood, metal, paving, water, and weathering.
- [references/visual-weather-lexicon.md](references/visual-weather-lexicon.md) for daylight, seasonal, rain, snow, fog, wind, puddle, and time-sequence language.
- [references/landscape-service-method.md](references/landscape-service-method.md) for landscape defaults, view-specific people rules, and regional planting templates.
- [references/atmospheric-watercolor-ortho.md](references/atmospheric-watercolor-ortho.md) for Plan/Elevation/Section/AXO projection locks, clean style references, allowed watercolor effects, and acceptance checks.
- [references/architectural-linewatercolor.md](references/architectural-linewatercolor.md) for architectural line-and-wash style, atmosphere levels, palette, cut-edge treatment, and acceptance checks.
- [references/multiview-set.md](references/multiview-set.md) when the user explicitly requests two or more views of the same design as a set.
- [references/architectural-visualization.md](references/architectural-visualization.md) for building massing and facade preservation.
- [references/texture-materials.md](references/texture-materials.md) when using a material reference or the local TextureLabs metadata.
- [references/model-input.md](references/model-input.md) for `.3dm`/`.blend` inspection, camera selection, base rendering, and failure gates.
- [references/rhino-mcp-optional.md](references/rhino-mcp-optional.md) only when the user explicitly wants a live Rhino viewport connection.
- [assets/rhino/scripts/two_pass_scale_capture.py](assets/rhino/scripts/two_pass_scale_capture.py) for the live-Rhino calibration PNG, clean PNG, camera metadata, and cleanup audit.
- [assets/rhino/scripts/verify_reopened_backup.py](assets/rhino/scripts/verify_reopened_backup.py) for post-reopen path, hash, count, view, and camera verification.
- [assets/rhino/scripts/capture_named_views.py](assets/rhino/scripts/capture_named_views.py) for guarded batch capture of explicitly requested named views after the manifest, source hash, cameras, and output dimensions are confirmed.
- [references/spatial-relations.md](references/spatial-relations.md) for ordered landscape/interior landmarks and the missing-section gate.
- [references/white-model-defaults.md](references/white-model-defaults.md) for untextured inputs without material or lighting keywords.
- [references/white-model-14h-enriched.md](references/white-model-14h-enriched.md) for the global 14:00 cool-light default, conditional source-geometry lock, restrained fixed foreground path/planting template, and view-specific people policy.
- [references/execution-evidence.md](references/execution-evidence.md) for the minimum condition/action/evidence chain and drift-correction record.
- [references/material-assignment.md](references/material-assignment.md) for object-ID material maps, conflicts, fallback, and no-name inference.
- [references/image-provider.md](references/image-provider.md) for provider-neutral final image generation and capability gates.
- [references/rhino-capture-people.md](references/rhino-capture-people.md) for Rhino capture acceptance and fixed/added people rules.
- [references/people-silhouettes-template.md](references/people-silhouettes-template.md) for the user's shared people-silhouette atlas, view-specific activity mix, and proportion checks.
- [references/material-upgrade-existing.md](references/material-upgrade-existing.md) for differentiating white models from already-textured/rendered sources and upgrading foliage, timber, and other materials.
- [scripts/image_edit_plan.py](scripts/image_edit_plan.py) for the executable source/change-mode decision, category defaults, and three-question ambiguity gate.
- [references/environment-enrichment.md](references/environment-enrichment.md) for white-model default scene enrichment, reference-image role, allowed additions, and failure checks.
- [references/background-tree-policy.md](references/background-tree-policy.md) for the Plan tree exclusion and conditional Section/Elevation/Perspective/AXO background-tree counts.
- [references/scale-check.md](references/scale-check.md) and [scripts/scale_check.py](scripts/scale_check.py) for peer scale anchors, tree-height checks, and human-scale verdicts.

## Fixed-image execution

Save the first accepted result as `output/run-01.png`. Never overwrite an existing result; use `run-02.png`, `run-03.png`, and so on. Keep the source unchanged.

For an input image, the output width and height must exactly equal the first source image unless the user explicitly requests another size. `render.py --aspect auto` requests the source aspect and restores the exact source pixel dimensions with Pillow after generation.

Use one strong attempt by default. A structurally failed result does not authorize a new paid attempt; report the failure and request approval for a corrective attempt. Stop after three structural failures on the same invariant.

Example dry-run:

```powershell
$py = 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1203-760-0_26.1203.760.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe'
& $py scripts/render.py --image 'input\source-view.png' --prompt '<FINAL PROMPT>' --aspect auto --out 'output\run-01.png' --dry-run
```

Remove `--dry-run` only after capability, input, output-size, upload, and paid-attempt gates pass.

If the image-generation tool is unavailable but a 3D source is present, render the verified base PNG and stop. Do not substitute the base render for the requested photoreal result.

## Verify

Open the output itself. Do not judge from a thumbnail, JSON summary, or provider success response.

Run:

```powershell
& $py scripts/compare_views.py 'input\source-view.png' 'output\run-01.png' --out-dir '检查结果'
```

Inspect `report.png`, `source_edges_overlay.png`, and `difference_heatmap.png`. Metrics are supporting evidence only; structural relationships require visual review.

For model input, first compare the generated base view with its approved reference (`Perspective.png`, `plan.png`, or `Elevation.png`). Then compare the final generated image against the base PNG. Keep both reports.

Use [references/verification.md](references/verification.md) and record every applicable item as `Pass`, `Fail`, or `Unverifiable`. At minimum verify:

- file opens as a valid PNG and has the exact source dimensions;
- camera, crop, projection, scale, and source silhouette;
- Plan/Elevation/Section/AXO projection matches the confirmed orthographic type; Perspective is not used as a substitute;
- a multi-view set contains exactly the requested number of independently generated views; no view is composited with another, and every view passes on its own source;
- watercolor style changes only washes, mist, paper grain, line softness, and existing-plant silhouettes while linework and annotations remain fixed;
- architectural linewatercolor keeps structure and annotations crisp, uses only restrained pale fills and soft ambient modeling, and matches the selected `none/subtle/strong` atmosphere rule;
- every major building footprint receives visible watercolor pigment or paper texture; untouched white architecture is a failure;
- the ordered shoreline/road/building/trunk/terrain or wall/opening/grid/furniture/floor relationships are preserved;
- hidden section information is either supported by confirmed basis or recorded `Pending data/Unverifiable`, never invented;
- visible masses, openings, structural lines, and supporting components;
- paths, water edges, platforms, steps, and site connections;
- empty backdrop, site-slab outline and thickness, existing planting or water footprints, and horizon, using the background and ground checks in [references/white-model-defaults.md](references/white-model-defaults.md);
- when environment enrichment is enabled, added planting/path/context remains inside originally empty regions and does not cover the model or alter its silhouette;
- human scale passes when an applicable same-depth measured anchor supports 1.6–1.8 m; without an applicable anchor it is `Unverifiable`; tree absence is only `Not applicable`;
- existing tree positions and vegetation-block boundaries;
- requested material is visibly changed and physically plausible;
- for existing-material images, the approved material regions show a real material upgrade rather than only a light or color change;
- every recognized modeled object keeps its original position, size, rotation, count, shape, and occlusion;
- no fixed object moves, disappears, duplicates, or changes shape;
- no fake text, watermark, invented structure, or material spill.

Reject an attractive image when any fixed relationship drifts. Never claim pixel equivalence, dimensional accuracy, real PBR-map assignment, or a guaranteed geometry match from an image model.

## Deliver

Report:

- source path, project/view, and exact input dimensions;
- model source hash, selected camera, render mode/engine, staged blend, and base PNG report for 3D input;
- material-map hash, assigned/missing/conflicting objects, and lighting/settings report when Scene mode is used;
- source mode, change mode, upgraded categories, and material-delta result from the image-edit plan;
- white-model preset, foreground template, people policy, and added-people range when applicable;
- view type, style template, atmosphere and lighting mode when applicable, projection confirmation, style-reference hashes, annotation lock, and AXO stability result;
- requested multi-view set, per-view projection/classification, passing views, failed views, and set-level verdict;
- environment mode, reference image, scene additions, added-content regions, and environment-delta result;
- scene type, ordered landscape/interior relationship inventory, and `Section basis` result;
- live Rhino calibration/clean PNGs, capture report, cleanup counts, camera-consistency result, source/backup hashes, and backup-reopen result when MCP capture is used;
- scale anchor used, estimated person height, and human/tree scale verdicts;
- provider/model actually used, or the missing-tool blocker;
- final prompt and approved change scope;
- output PNG path and actual pixel dimensions;
- comparison-report path;
- fixed-camera modeling-lock result and every `Unverifiable` modeled object;
- `Pass`, `Pass with limitations`, or `Fail`;
- failed or unverifiable fixed relationships;
- that the image is a visual material study, not a dimensionally validated Rhino model.

The OpenAI renderer and prompt framework are derived from `dakhlallah/arch-render`; its MIT notice is preserved in [LICENSE-ARCH-RENDER.txt](LICENSE-ARCH-RENDER.txt).
