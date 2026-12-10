# Verification

Verify the actual output file and inspect the image against the source. Record every applicable item as `Pass`, `Fail`, or `Unverifiable`.

Apply [execution-evidence.md](execution-evidence.md). A readable returned PNG, an actual tool record, and before/after evidence for any correction are completion gates, not optional notes.

The image-edit plan must record `Source mode`, `Change mode`, and `Upgraded categories`. A plan with `status: needs-user-input` blocks generation.

## File and audit

- Source file still exists and is unchanged.
- Output exists at `output/run-01.png` or the approved escaped name.
- Pillow opens the output as a valid image and reports its dimensions.
- Width and height equal the first source image unless another size was explicitly approved.
- Provider, model, prompt, input hashes, output hash, and attempt count are recorded when available.

## Model-to-base audit

For `.3dm` or `.blend` input, first verify the deterministic base stage:

- source model hash before and after rendering is identical;
- the `底图清单.txt` model hash matches when supplied;
- selected view and camera are the approved ones;
- Clay or Scene mode is recorded;
- render engine and output dimensions are recorded;
- the staged `.blend` and base PNG exist;
- `rhino-report.json`, `blender-report.json`, and `model-to-base-report.json` exist;
- the base PNG opens and is not empty;
- Section was not invented without a confirmed clipping plane or camera.

Any failed model-stage check blocks image generation.

## Comparison tools

```powershell
& $py scripts/compare_views.py 'input\source-view.png' 'output\run-01.png' --out-dir '检查结果'
```

Inspect:

- `report.png` for source, result, and coarse difference;
- `source_edges_overlay.png` for camera, crop, silhouette, and component drift;
- `difference_heatmap.png` for unexpected change clusters;
- `mask_leakage.png` only when an approved edit mask exists;
- `summary.json` for dimensions and advisory metrics.

Pixel difference is not a structural detector. Material and lighting changes legitimately alter many pixels. Use it to catch drift, then inspect the named relationships visually.

## Source-to-output checklist

For 3D input, run two comparisons:

1. approved reference image versus deterministic base PNG;
2. deterministic base PNG versus final generated PNG.

### Fixed-camera modeling lock

- Every recognized modeled object remains present with the same object count.
- Positions, dimensions, proportions, rotations, transforms, and silhouette are unchanged.
- No wall, roof, floor, opening, stair, railing, road, platform, step, terrain, water edge, tree, furniture, fixed object, or site slab was added, deleted, moved, scaled, rotated, or reshaped.
- The source `.3dm`/`.blend` hash remains unchanged.
- A staged `.blend` contains only approved material, light, and camera-setting changes; modeled geometry, transforms, modeled-object count, and layer relationships are unchanged. Renderer helper lights/cameras are separately identified.
- Existing vegetation may change season or appearance but not geometry, position, or count.
- People are entourage only and do not replace modeled content.
- Uncertain modeled content is marked `Unverifiable` and remains visually unchanged.
- If an explicit modeling change was requested, it was not executed inside the image workflow.

Any modeled-content change is a critical failure even when the image is visually better.

### Ordered spatial relationships

Record the inventory from `spatial-relations.md` before generation and check it against the output.

Landscape and mixed scenes, in order:

- shoreline or water-edge contour;
- road/path intersections and site connections;
- building, platform, and hard-edge boundaries;
- every visible tree-trunk position and count;
- terrain, retaining, and ground-level relationships.

Interior and mixed scenes, in order:

- exterior walls and enclosure boundary;
- door/window openings, frames, and visible depth;
- column grid and structural supports;
- furniture positions and their relationships;
- floor, ceiling, level changes, and visible slab/soffit surfaces.

Section basis must be recorded as `confirmed`, `not required for visible-surface study`, or `Pending data`. One perspective does not prove hidden section geometry. Any invented hidden slab, wall thickness, room depth, clear height, foundation, or cut profile is a failure. If formal output depends on missing section data, stop before final generation.

### Camera and composition

- The same perspective, projection, camera height, horizon, crop, and source scale.
- The subject occupies the same relative frame position and area.
- Vertical edges and parallel lines retain the same convergence.

### Atmospheric watercolor orthographic

Run these checks only when `Style template: atmospheric-watercolor-ortho`:

- `View type` is Plan, Elevation, Section, or AXO, and the source is the approved base.
- Plan is top orthographic; Elevation is parallel with a horizontal ground datum; Section uses the confirmed cut; AXO is parallel and marked experimental.
- Watercolor wash, mist, paper grain, softened line edges, and canopy blobs are visible without dissolving structural linework.
- Every major building footprint shows visible watercolor pigment, tonal layering, or paper texture.
- Clean white building fills, untouched source gray fills, or vegetation-only watercolor styling fail the template.
- Building outlines, parapets, openings, heights, ground contacts, and shadow directions remain fixed while surface pigment changes.
- The output is not a photoreal render, golden-hour perspective, street view, or disguised long-lens AXO.
- Site boundary, road/path topology, building footprint, openings, furniture supports, tree trunks, planting footprints, Section cut/levels, and occlusion remain fixed.
- North arrow, scale bar, dimensions, bilingual labels, grid, and all source annotations are unchanged; no synthetic measurement text appears.
- No reference layout, building, tree, label, logo, watermark, or UI is copied into the design.
- AXO cannot receive a stable `Pass` verdict until its separate project test suite is approved.

### Architectural linewatercolor

Check this section when `Style template: architectural-linewatercolor`:

- the requested view has its own approved base or a verified 3D-generated base;
- projection and camera match the source; Perspective was not converted to AXO and
  AXO lines do not converge;
- fine gray-green linework remains crisp enough to read structure and annotations;
- buildings use restrained near-white/pale fills and only source-established floor bands;
- vegetation uses pale mint line/cluster language rather than photoreal foliage;
- water and paving remain inside source footprints and use the approved restrained palette;
- stone stipple or cut-edge hatch appears only where the source already shows a cut face;
- soft ambient modeling is present without a dramatic sun, long cast shadows, reflections,
  golden-hour grading, or PBR texture;
- `atmosphere: none` has no mist or wash bloom; `subtle` adds restrained paper/wash depth;
  `strong` adds visible cool-gray mist without obscuring structure;
- people, vehicles, lamps, furniture, and labels remain fixed; no entourage is invented;
- the output passes as an architectural line-and-wash illustration, not a photoreal render
  and not a loose atmospheric sketch.

### Multi-view set

Run this section only when two or more views were explicitly requested:

- the number of valid outputs equals the requested view count;
- each view was generated from its own approved design base;
- no design view was used as a style reference for another view;
- no outputs were composited into one image;
- each output has the dimensions of its own source;
- each output records its own style template and atmosphere level when applicable;
- Plan, Elevation, Section, and AXO keep their independently confirmed projection;
- a Back/Front elevation was not relabeled as Section without a cut plane or other confirmed basis;
- a perspective cutaway was not relabeled as parallel AXO;
- shared levels and spatial facts agree across views without adding a feature to a view
  where the source does not show it;
- every view passes its own structural and style checks;
- any failed view makes the set-level verdict `Fail`.

### Architecture

- Massing and outer silhouette unchanged.
- Floor count, storey proportions, roof form, and cantilevers unchanged.
- Building footprint, walls, columns, structural supports, and stairs unchanged.
- Door/window/opening count, shape, size, spacing, and visible interior depth unchanged.
- Balconies, railings, canopies, frames, and other components unchanged.

### Landscape and site

- Roads, paths, platforms, steps, terrain, water edge, shoreline, and site connections unchanged.
- Existing tree-trunk positions, diameter, occlusion, and count unchanged.
- Planting-block boundaries and major canopy openings unchanged.
- Benches, supports, lights, and fixed furniture unchanged unless explicitly edited.
- When tree crowns or trunks drift, record the affected positions, revise the preservation constraints, and produce a before/after comparison before retrying.

### Background and ground (white model or clay source)

- Empty black, studio, or transparent backdrop did not become a new mass, wall, cliff, or extruded podium.
- If sky was used, it occupies only former empty-backdrop pixels; horizon and crop are unchanged.
- Site slab or platform outline, thickness, and elevation match the source.
- Existing green, path, or water footprints were not added, deleted, or moved.
- Cyan/teal or similar edge linework was not converted into a new solid volume.
- No infinite ground unless the user explicitly requested it.

### Environment enrichment

- `Environment mode` and `Scene additions` are recorded.
- When enrichment is enabled, background/foreground planting, lawn, path/context, or approved people are visibly added.
- An unchanged blank backdrop after `environment-enrich` is a failure.
- When valid foreground or exterior-margin ground exists, foreground planting forms a
  visible layered edge; one token shrub or a bare foreground is not enough.
- Background trees form a coherent layer behind the modeled silhouette without covering it.
- Any added path is a restrained surface treatment on visible empty ground or an exterior
  margin, not a road, raised deck, new slab, or second ground; a thin low flush edge is allowed.
- Added foreground composition does not cover the principal facade, entrance, steps, source
  furniture, or circulation.
- The modeled slab, podium, platform, steps, glass, building silhouette, existing planting footprints, camera, crop, and horizon remain unchanged.
- Environment reference contributes only sky, light, planting character, ground finish, and atmosphere.
- No reference-image buildings, canopy structures, furniture, logos, or text are copied into the scene.
- `lighting-only` contains no scene additions.

### Conditional background trees

- Plan adds no background trees; only existing planted areas and tree footprints remain.
- A non-Plan view receives new trees only when the original surroundings are blank and no
  existing site landscape or built context is present.
- Section adds 3–5 background trees behind the cut only; no cut trunk, root, or invented
  ground profile may appear.
- Elevation and Perspective add 5–7 trees; AXO adds 3–5.
- Watercolor versions use the count of the underlying view and do not add another batch.
- The total count, depth layering, 18–22 m visual scale, ground contact, and absence of
  subject/annotation occlusion pass verification.

### White-model preset `14h-enriched`

Apply these checks by default when `white_model_preset: 14h-enriched`:

- left continuous white curved stepped landform keeps every source wave-terrace curve,
  count, height, and ground contact;
- no tall left boundary wall, retaining wall, fascia, enclosed side volume, or dark
  vertical inner face appears;
- curved glass, vertical mullions, top rails, canopy, and occlusion remain fixed;
- furniture contains only source round pedestal tables and cylindrical stools; no chair
  with a back or extra table appears;
- source people remain fixed; if none exist, the view-specific allowance is followed:
  Plan 3-6 top-view figures, Elevation 1-3, Section none by default, Perspective 3-8,
  and AXO 1-2; figures do not block the principal facade, terraces, entrance, or circulation;
- empty backdrop becomes sky only, with background trees behind the modeled silhouette;
- no road, intersection, parking, vehicle, second ground, or infinite ground appears;
- the fixed foreground template uses one roughly 2-3 m pedestrian path and one or two
  roughly 0.8-1.5 m low planting beds, with no more than a thin approximately 0.10 m
  flush curb;
- foreground shrubs/grasses mostly read at 0.3-1.2 m and do not become an exaggerated
  forest;
- the path, beds, and curb do not change the modeled slab outline, elevation, steps,
  glass, furniture, entrance, or circulation.

### Platform study additions

When this specific project convention applies, also check:

- platform-to-shore connection contour;
- walkway outer edge;
- every visible bench support/leg and spacing;
- all three tree trunks and their screen-space occlusion;
- cyan road, green planting, and pink building zones follow the supplied legend.

### Material response

- Requested material is visibly present only in approved regions.
- The source mode is recorded as white model or existing material/rendered image.
- The change mode and upgraded categories match the user's request and the plan file.
- In existing-material mode, the approved regions show a visible material upgrade, not only changed lighting, shadows, or color grading.
- Vegetation shows clustered leaf structure and bark response where requested, while canopy and trunk footprints remain locked.
- Timber shows continuous boards, grain direction, joints, roughness, and edge wear where requested, while bench and step geometry remain locked.
- Flat billboard foliage, wallpaper wood grain, or unchanged proxy texture in a requested upgrade region is a material failure.
- Every material assignment is traceable to an existing source material or an explicit `rhid`/selection-set target.
- Layer names, object names, proxy colors, and wireframe density were not used to infer semantic materials.
- Missing object IDs, duplicate assignments, and conflicting materials are reported.
- Unmapped surfaces remain unmodified or follow an explicitly approved fallback.
- Texture scale, direction, joint spacing, roughness, reflection, and edge detail are plausible.
- Stone and concrete do not read as repeated wallpaper.
- Glass is transparent and reflective in a physical way, not black or mirror-perfect.
- Weathering and wetness follow gravity, exposure, and contact.

### Light and weather

- One coherent sun direction, shadow direction, and sky condition.
- The requested lighting preset and exposure, white-balance, sample, and denoising settings are recorded when Scene mode is used.
- Shadows correspond to fixed geometry and do not float.
- Wet paving is darker before showing reflections.
- Rain, snow, fog, wind, and puddles follow `visual-weather-lexicon.md`.
- Planting season, clothing, and weather agree.

### People and artifacts

- Existing people retain count, position, scale, approximate pose, grouping, and occlusion unless explicitly changed.
- Existing people were not rearranged into a different scene activity.
- If the source had no people, added figures follow the view-appropriate range and do not obscure key geometry.
- People do not block the principal facade, opening, path, or structural relationship.
- Anatomy, scale, feet contact, and occlusion are credible.
- Use `scale_check.py` when person and anchor pixel coordinates are available.
- The image-edit plan records the selected scale anchor, source, and metric-proof eligibility, and the final prompt contains the scale contract.
- Human height is checked against same-depth modeled/measured door, railing, stair, storey, tree, or scale-rod anchors.
- Adult height accepted range is 1.60–1.80 m; generated trees use an 18–22 m visual target but are not metric proof.
- Missing trees make only the tree item `Pass / Not applicable`; other anchors remain applicable.
- If no applicable scale anchor exists, human absolute scale is `Unverifiable` rather than automatically passing.
- A person visibly above a storey/door or below half a railing, or without proper ground contact, fails scale.
- No fake text, fabricated dimensions, logo, watermark, or invented sign.
- No obvious repeated texture or AI duplication artifact.

## Verdict

- `Pass`: file integrity, exact size, requested material, and every applicable fixed relationship pass.
- `Pass with limitations`: file and requested material pass, no visible critical drift, but one or more items cannot be verified from the image alone.
- `Fail`: invalid file, wrong size, requested material absent, any noticeable drift in camera or modeled content, or any unauthorized modeling change.

End with:

```text
Verdict: Pass | Pass with limitations | Fail
Critical failures: none | [list]
Unverifiable items: none | [list]
Camera/geometry checks still required: none | [list]
```

Never state that an image model proves dimensional identity or that generated appearance equals assigned PBR maps.
