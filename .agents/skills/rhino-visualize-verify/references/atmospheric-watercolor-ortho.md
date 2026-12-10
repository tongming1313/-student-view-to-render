# Atmospheric Watercolor Orthographic Template

Use this separate style template for `Plan`, `Elevation`, `Section`, and experimental `AXO` images. It does not replace the photoreal Perspective, material-upgrade, PBR, or weather workflows.

## Required inputs

- one approved Rhino orthographic base image of the requested view;
- explicit confirmation that the camera/projection is the approved base;
- for Section, a confirmed cut line or clipping plane and viewing direction;
- at least one clean style reference with no chat UI, watermark, cursor, or unrelated interface;
- the same input dimensions required for the final PNG;
- a view-specific design authority: linework, boundaries, annotations, levels, and occlusion.

The default deliverable uses exactly one approved base image and one primary clean style reference. Additional style references are optional only when each has a distinct role. Do not capture or upload the other drawing types for a single-view request.

Recommended clean reference names:

```text
style-ref-plan.png
style-ref-elevation.png
style-ref-section.png
style-ref-axo.png
```

The current chat screenshots establish only visual intent. They are not bundled as formal style assets.

`architectural-linewatercolor` is a separate template for crisp line-and-wash drawings.
Both templates coexist. Use this atmospheric template when soft mist and dissolved washes
should dominate; use the linewatercolor template when structure and ink linework should
remain dominant. A view selects one template; the atmospheric template is not deleted or
overridden.

## Single-view policy

- One request produces one view type by default.
- A Plan request needs one Plan base; it never requires Elevation, Perspective, Section, or AXO.
- A Perspective request does not need an orthographic set.
- Reuse the same base image for additional color, watercolor density, weather, or atmosphere variants.
- Capture a replacement base only when the model version, camera, crop, or view type changes.
- AXO and Section remain separate because they require their own projection or cut basis.

For an explicitly requested multi-view set, read [multiview-set.md](multiview-set.md).
Generate each view in a separate single-view call. Do not pass another design view as a
style reference and do not combine the three or four outputs into one image.

## View rules

| View | Required source | Camera/projection lock | Stability |
|---|---|---|---|
| Plan | Top orthographic linework or approved plan | vertical downward, no perspective | stable |
| Elevation | Front or named-direction orthographic linework | horizontal sightline, parallel edges, one ground datum | stable |
| Section | confirmed cut line/clipping plane and viewing direction | perpendicular orthographic section camera | stable |
| AXO | approved parallel axonometric base | parallel projection, supplied axis and visible-face set | experimental |

Never obtain Plan, Elevation, Section, or AXO by asking image AI to infer a hidden camera from a Perspective. If the correct base is missing, stop.

## Allowed style changes

- restrained transparent watercolor washes and layered pigment;
- soft cool-gray mist and depth fade;
- paper grain and subtle pigment granulation;
- softened hand-painted line edges;
- rounded watercolor canopy blobs on existing tree/plant footprints;
- when the source is subject-only with blank surroundings, new background trees for
  Section, Elevation, and AXO according to [background-tree-policy.md](background-tree-policy.md);
- muted tonal differentiation of existing material regions.
- transparent watercolor pigment inside every existing building footprint and roof polygon,
  using restrained warm-gray, pale stone, muted blue-gray and limited pale-violet washes;
- paper grain, pigment granulation and soft edge bleed inside architecture while retaining
  the exact building outline and openings.

## Locked content

- exact view type and orthographic projection;
- crop, camera, ground datum, horizontal/vertical alignment, and source dimensions;
- site boundary, shoreline, roads, paths, platforms, building footprint, openings, structure, steps, railings, furniture supports, and all tree-trunk positions;
- Section cut line, visible cut faces, construction thickness, and ground levels;
- North arrow, scale bar, grid, bilingual labels, dimensions, and every other annotation;
- existing people count, position, approximate pose, grouping, and occlusion.

`Locked geometry` means the outline, position, openings, levels and occlusion stay fixed.
It does not mean the building surface must remain blank white. Watercolor treatment is
required on architecture as well as vegetation and ground.

## Forbidden changes

- perspective street scenes or receding elevation edges;
- photoreal PBR, golden-hour lighting, wet asphalt, or cinematic atmosphere;
- invented rooms, slabs, foundations, hidden cut geometry, site areas, or trees except
  the explicitly authorized blank-background trees in [background-tree-policy.md](background-tree-policy.md);
- new or altered North arrows, scale bars, labels, dimensions, or measurement text;
- copying the reference drawing's layout, buildings, paths, trees, annotations, or text;
- UI panels, cursors, watermarks, logos, fake signatures, or paper mockup borders.

## People defaults

| View | New people |
|---|---:|
| Plan | 3–6 top-view figures in a restrained activity mix |
| Elevation | 1–3 figures that do not block the facade |
| Section | none |
| AXO | 1–2 low-presence figures |

Preserve existing people exactly unless the user explicitly requests a change.
Use [people-silhouettes-template.md](people-silhouettes-template.md) for activity
selection and human-proportion checks. Plan figures use true top-view markers rather
than side-view silhouettes; human absolute scale is not inferred from the Plan body.

## Generation contract

Use `scripts/image_edit_plan.py`:

```powershell
$py = 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1203-760-0_26.1203.760.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe'
& $py scripts/image_edit_plan.py `
  --source-mode existing-material `
  --request '水彩正投影平面，保留全部线稿和标注' `
  --view-type plan `
  --style-template atmospheric-watercolor-ortho `
  --style-reference 'assets\style-ref-plan.png' `
  --style-reference-approved `
  --projection-confirmed `
  --output 'output\watercolor-plan-plan.json'
```

Then provide Image 1 as the design base and each `style_references` file after it in `render.py --image`.

For a multi-view set, repeat the full plan and render step once per requested view. Each
render call receives only that view's design base and the approved style references.

For an untextured white-model base, use `--source-mode white-model --environment-mode none`
unless the user explicitly authorizes new entourage or environment content. The watercolor
template itself must not move, add, or redesign the supplied geometry.

## Acceptance

Record `Pass`, `Fail`, or `Unverifiable` for:

- output is a readable PNG at exact source dimensions;
- camera type matches Plan/Elevation/Section/AXO and is not a disguised perspective;
- every source line and site/building relationship remains aligned;
- Section cut and levels match confirmed basis;
- annotations are unchanged and contain no fabricated measurements;
- tree trunks and planting footprints did not move;
- watercolor treatment is visibly present without dissolving structural linework;
- every major building footprint shows visible watercolor pigment or paper texture;
- clean white building fills, grayscale-only architecture, or vegetation-only styling fail;
- building boundaries, parapets, openings and shadows remain fixed despite the wash;
- no copied reference layout, new geometry, UI, logo, watermark, or fake text;
- Plan contains no added background trees; eligible non-Plan views follow the conditional
  background-tree count and preserve the principal subject and Section cut;
- AXO remains experimental until independent tests pass.
- each requested multi-view output passes independently; the set fails if any view fails;
- transparent, white, or empty drawing backgrounds remain paper or blank unless an
  atmospheric sky was explicitly requested;
