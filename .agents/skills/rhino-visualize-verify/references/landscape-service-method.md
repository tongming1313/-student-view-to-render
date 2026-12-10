# Landscape Service Method

## Service boundary

Use this method for landscape students, landscape architects, and small design teams that already have a chosen scheme and a fixed view. Upgrade the base view into a realistic presentation image for design comparison, review, or competition layout.

The workflow may inspect a `.3dm` or `.blend` and render a fixed base view, then perform an image material study. It does not create a new scheme, edit source geometry, calculate quantities, provide construction guidance, or certify a design.

Building exteriors remain part of the landscape scene as context or landscape structure. A separate interior-design workflow is outside this Skill.

## Inputs

Required:

- a source image, normally a fixed Rhino Perspective view, or a read-only `.3dm`/`.blend`;
- the requested material, lighting, weather, planting, or people change;
- a confirmed view and revision when multiple base images exist;
- the input pixel dimensions;
- a writable output folder.

Optional:

- `底图清单.txt` for the filename-to-view/revision mapping;
- material references or approved plant photographs;
- project region or climate belt;
- target resolution when the user explicitly requests a size different from the source.

Read `底图清单.txt` when it exists. Resolve plan, section, elevation, AXO, or perspective by that list rather than by filename guessing. If several sources could match and no list resolves them, stop and ask.

For model input, inspect and render a base PNG with `references/model-input.md` before applying any image-generation prompt.

For an image that already contains materials, textures, leaves, wood grain, paving joints, or a previous render, use `material-upgrade-existing.md`. White-model default material replacement applies only to untextured sources.

For a watercolor Plan, Elevation, Section, or experimental AXO, use `atmospheric-watercolor-ortho.md`. Keep it separate from the photoreal Perspective route and require a clean UI-free style reference.

## Fixed defaults

User instructions override these defaults. Record every override.

### Lighting and season

- Default: restrained golden-hour afternoon.
- Alternative material-study light: clear midday.
- Alternative atmosphere light: soft morning or overcast.
- Default season: autumn.
- Plan and Section: neutral, even illumination; no atmosphere light.

White-model image input with no user material or lighting keywords overrides this section and uses `references/white-model-defaults.md`: summer solstice 14:00, thin cloud, cool soft daylight.

### Planting

Use the project region:

- Temperate: deciduous broadleaf trees, evergreen conifers, naturalistic shrubs, ornamental grasses, and perennial groundcover.
- Subtropical: evergreen broadleaf trees, subtropical shrubs, shade-tolerant groundcover, and limited climbers.
- Arid/semi-arid: drought-adapted trees and shrubs, succulents, dry grasses, and gravel groundcover.

If the region is missing, default to temperate and disclose the assumption. Preserve existing tree-trunk positions, planting-area boundaries, density, and canopy openings.

Plan never receives new background trees. For subject-only Section, Elevation,
Perspective, and AXO inputs with blank surroundings, use the conditional tree counts in
[background-tree-policy.md](background-tree-policy.md): Section 3–5, Elevation 5–7,
Perspective 5–7, AXO 3–5. Use the same count for watercolor versions of that view.

### People

If the source already contains people, preserve their count, position, approximate pose, scale, occlusion, grouping, and activity. Do not add, remove, move, or rearrange them unless the user explicitly requests it.

When the source has no people, these ranges may be used as restrained entourage:

| View | Default range | Behavior |
|---|---:|---|
| Plan | 3–6 | Top-view activity mix; walking, standing, family, stroller, and commuting |
| Section | 0 | No people |
| Elevation | 1–3 | Low-presence; do not block the facade |
| Perspective | 3–8 | Walking, talking, resting, or passing naturally |
| AXO | 1–2 | Low-presence activity |

Default to everyday casual contemporary clothing, natural candid poses, mixed ages and body types, and no fashion pose.

Use [people-silhouettes-template.md](people-silhouettes-template.md) as the shared
activity/silhouette reference. Preserve each figure's aspect ratio and scale adults,
children, strollers, luggage, and umbrellas individually. Do not paste side-view
silhouettes directly into a Plan.

When the user explicitly requests changes to existing people, preserve the locked relationships and allow only the requested appearance or activity change.

## Spatial reading

When a color legend exists, treat it as explicit spatial data. For the platform-study convention:

- pink = building exterior;
- cyan = road;
- green = planting zone;
- tree trunks stay inside the supplied planting logic, with trunks on both sides of the central planting.

This convention is task-specific. Never apply it to another drawing without a confirmed legend.

## Workflow

### 1. Establish source authority

Record the exact source path, view, revision, dimensions, and hash. Record the `底图清单.txt` entry when present.

Completion: one source is the geometric authority and all competing versions are resolved.

### 2. Render a base view when the input is 3D

Inspect the model, match its hash and camera to the manifest, and render a base PNG without changing the source.

Completion: the base PNG exists, opens at the required dimensions, and its model/camera/render reports pass.

### 3. Write the preservation contract

List locked camera, crop, silhouette, building components, openings, road/water/platform relationships, tree positions, and fixed objects. List allowed visual changes separately.

Completion: every requested change maps to a named surface or visual variable.

### 4. Select look

Choose light, season, climate planting, weather, and people count. Each item has one value or is explicitly unused.

Completion: lighting, weather, plants, clothing, and ground response agree.

### 5. Generate one strong image

Use a verified image-conditioned tool and the prompt contract. Upload only required files after approval. Keep the source unchanged.

Completion: a real PNG is saved to `output/run-01.png`; a tool failure is not reported as a render.

### 6. Enforce output size

For a 2048×1536 source, the final PNG must be 2048×1536. Use another size only after explicit user request.

Completion: Pillow reads the final output and reports the requested dimensions.

### 7. Verify and report

Run the comparison script, inspect the actual PNG, and complete `verification.md`. Any fixed-geometry drift is a failure.

Completion: every applicable check is `Pass`, `Fail`, or `Unverifiable`, and the report names unresolved risks.

## Failure policy

- Missing source or view mapping: stop and list the missing item.
- Conflicting revisions or views: stop for confirmation.
- No callable image-conditioned tool: stop generation and provide the blocker.
- Wrong output size: failure.
- Moved geometry, opening, component, road, water edge, tree trunk, or camera: restart from the original source.
- Three failures on the same invariant: stop and report.
- Attractive image with design drift: failure.

## Executable openings

Landscape:

> Use the fixed Rhino perspective as the only geometry and camera authority. Apply the approved stone and glass materials, golden-hour light, autumn planting, and restrained everyday people, then verify the path, platform, water edge, tree positions, and exact input dimensions.

Alternative:

> Use the fixed plan as the geometry authority. Keep neutral uniform illumination, preserve every path and planting boundary, and verify that no building footprint, opening, or site connection moves.
