# Architectural Linewatercolor

Use the `architectural-linewatercolor` template for clean architectural
line-and-wash drawings. It is not a photoreal render and not the full atmospheric
watercolor template.

## Applicability

- Any supported view type may use it: Plan, Elevation, Section, AXO, or Perspective.
- The view must already have an approved image base, or a 3D source with a confirmed
  camera from which a base can be rendered.
- AXO requires a confirmed parallel axonometric base.
- Section requires a confirmed cut/clipping basis.
- If the user asks only for "this style" without naming a view, ask which view to make.
  Do not choose AXO automatically.
- The template is optional and never replaces the existing photoreal or
  `atmospheric-watercolor-ortho` templates.

## Visual language

Use one coherent illustration style:

- off-white paper background;
- fine dark gray-green ink outlines;
- near-white and pale-gray building fills;
- horizontal floor bands only where the source already shows floors;
- pale mint foliage with fine branches, small grouped leaf marks, and restrained
  canopy texture;
- pale aqua water with sparse line textures;
- pale gray, beige, cream, and mint paving zones;
- fine stone stipple or section hatching only on already visible ground/cut faces;
- small linear people, vehicles, lamps, railings, and other existing entourage;
- in subject-only images with blank surroundings, background trees according to
  [background-tree-policy.md](background-tree-policy.md);
- soft ambient modeling controlled by the `atmosphere` parameter.

Do not introduce realistic glass, strong reflections, PBR materials, golden-hour light,
long cast shadows, photographic depth of field, or texture maps.

## Atmosphere levels

`atmosphere: none`

- crisp linework and flat pale color;
- no mist, wash bloom, paper grain, or atmospheric fade;
- preserve all geometry and annotations.

`atmosphere: subtle` (default)

- very light paper grain and restrained pigment variation;
- soft tonal depth in recesses and under canopies;
- no visible fog bands and no material loss;
- structural lines remain crisp.

`atmosphere: strong`

- visible dilute cool-gray watercolor mist in background or landscape depth;
- stronger soft wash variation and paper texture;
- structural lines, openings, levels, annotations, and fixed edges remain crisp;
- no photographic fog, volumetric light, or geometry obscuration.

## Light

Use restrained ambient light so massing, stairs, canopies, and level changes remain
readable. Add only soft local shading. Do not add a dramatic sun direction, long shadows,
specular response, or interior lighting.

## Locked content

- camera, projection, crop, source dimensions, and axis orientation;
- building footprints, heights, floor count, roofs, walls, openings, columns, stairs,
  canopies, cables, supports, and railings;
- site boundary, slab/cut edge, elevation datum, paths, water edges, planting footprints,
  tree trunks, people, vehicles, furniture, and occlusion;
- labels, levels, dimensions, North arrow, scale bar, and every other annotation.

`Locked` means the geometry and relationships remain fixed. It does not prevent the
approved line-and-wash color treatment inside existing surfaces.

## Required prompt clause

```text
Render Image 1 as a refined architectural line-and-wash illustration using
architectural-linewatercolor. Use an off-white paper ground, fine dark gray-green ink
outlines, near-white and pale-gray building fills, existing horizontal floor bands,
pale mint vegetation with fine branches and grouped leaf marks, pale aqua water, and
restrained mineral paving tones. Add fine stone stipple or section hatch only to cut
edges already visible in Image 1. Preserve every source boundary, opening, level,
annotation, object, and occlusion. Use soft ambient modeling only; no photoreal PBR,
glass reflections, golden-hour light, long cast shadows, new context, or invented detail.
```

Append the selected atmosphere clause:

```text
atmosphere none: keep crisp linework and clean flat color with no mist or wash bloom
atmosphere subtle: use very light paper grain, restrained pigment variation, and soft local depth
atmosphere strong: use visible dilute cool-gray wash and mist in background depth while keeping all structure crisp
```

## Generation

```powershell
$py = 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1203-760-0_26.1203.760.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe'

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

Run `render.py` with Image 1 as the only design base and the recorded style reference
files after it. In a multi-view set, execute each view separately and may choose the
same or a different approved style template per view.

## Acceptance

- output is a valid PNG at the exact source dimensions;
- view projection and camera remain unchanged;
- linework is crisp enough to read structure and annotations;
- buildings use the approved near-white/pale fill and existing floor bands;
- vegetation is pale mint and linear, not a dark photoreal canopy;
- cut-edge stipple/hatching exists only where the source shows a cut face;
- soft ambient modeling is present when requested, without long shadows or reflections;
- no invented windows, floors, roads, vehicles, labels, or context; background trees are
  allowed only by [background-tree-policy.md](background-tree-policy.md);
- no copied layout or content from the style reference;
- `none`, `subtle`, and `strong` atmosphere visibly match their definitions;
- existing people and vehicles remain fixed unless explicitly changed.
