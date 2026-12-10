# Environment Enrichment

Use environment enrichment to turn a white-model or empty-backdrop source into a believable site presentation without remodeling the supplied design.

## Trigger

- White model / clay source: environment enrichment is enabled by default.
- Existing-material or already-rendered image: disabled by default; enable only when the user explicitly asks.
- Explicit `lighting-only`: environment enrichment is disabled.
- User asks to retain the studio void: set environment mode to `none`.
- Subject-only image with blank surroundings: follow [background-tree-policy.md](background-tree-policy.md).

Plan never receives additional background trees. Only existing planting footprints are
retained and styled. Section, Elevation, Perspective, and AXO may receive the conditional
tree counts in the linked policy when the visible surroundings are blank.

## Allowed additions

- on eligible non-Plan views with blank surroundings, 5–7 background trees for
  Elevation/Perspective, 3–5 for Section/AXO, following
  [background-tree-policy.md](background-tree-policy.md);
- shrubs, ornamental grasses, and low planting only where enrichment rules permit;
- a layered foreground planting edge and, when appropriate, lawn or low planting continuity;
- one restrained pedestrian path or paving extension on visible empty ground or an exterior
  margin, with an optional thin low flush edge;
- distant, low-contrast landscape context;
- restrained people when the source has none, using the approved view ranges.

These additions are visual entourage, not a change to the source model.

## Locked content

- Building and structure massing, silhouette, floors, roofs, openings, glass, frames, stairs, and columns;
- existing site slab outline, thickness, elevation, steps, platform edges, and modeled paths;
- existing vegetation footprint, trunk position, canopy outline, height, spread, and count;
- camera, crop, horizon, perspective, projection, and subject scale;
- any source-visible fixed object or material-region boundary.

Do not copy into the scene:

- buildings, pavilions, canopy structures, furniture, tents, logos, text, or other objects visible in the environment/style reference;
- a new skyline attached to the site;
- infinite ground or an extruded podium that changes the modeled site base.

## Environment reference

An environment/style reference image controls only:

- sky and light character;
- planting palette and density;
- ground or path appearance;
- atmosphere and color grading;
- optional everyday-people character.

It must not override source geometry or contribute its own architecture. Both the source image and environment reference should be passed to the image tool when supported, with the source declared first and authoritative.

## Required prompt clause

```text
Environment enrichment is enabled for a white-model or empty-backdrop source.
Add a coherent background tree layer and a visible layered foreground planting edge. Add one
restrained pedestrian path or paving extension on visible empty ground or an exterior margin.
A thin low flush edge is allowed, but no tall curb, raised deck, road, or second ground.
Add restrained people only when the source has none. Preserve the exact building silhouette,
openings, glass, steps, platform, modeled site-slab outline and elevation, existing planting
footprint, circulation, camera, crop, horizon, and occlusion. Use the environment reference
only for sky, light, planting character, ground finish, and atmosphere; do not copy its
buildings, structures, furniture, logos, or text. Do not create infinite ground, a new podium,
or architecture attached to the model.
```

## Completion checks

- Environment additions are visible when enrichment was enabled; an unchanged empty backdrop is a failure.
- The default foreground is not left bare: a visible layered planting edge is present.
- Plan adds no new background trees.
- On eligible Section, Elevation, Perspective, and AXO views, background trees follow the
  view-specific counts and form a coherent layer without covering the subject.
- Any path is restrained and subordinate; it is not a road, tall curb, raised deck, or second ground.
- Added foreground composition does not cover the model's main facade, entrances, steps, or circulation.
- Building silhouette, openings, glass, steps, platform, slab outline, and thickness are unchanged.
- Existing vegetation positions, canopy outline, and count remain unchanged.
- No reference-image structure, furniture, logo, or text is copied.
- People are added only when appropriate and never hide key geometry.
- Camera, crop, horizon, and exact output size match the source.
- Mature generated trees have a restrained 18–22 m visual target; this is not a measured dimension unless existing modeled tree geometry supplies it.

Record:

```text
Environment mode:
Environment reference:
Scene additions:
Added-content regions:
Source-model preservation:
Environment delta result:
Verdict:
```
