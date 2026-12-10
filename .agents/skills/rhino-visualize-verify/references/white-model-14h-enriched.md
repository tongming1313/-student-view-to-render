# White-Model Global Default: 14:00 Cool-Light Enriched

Use this preset as the global default for every white-model source:

```text
--source-mode white-model --white-model-preset 14h-enriched
```

It extends the general white-model defaults. The user may explicitly select
`--white-model-preset default` to opt out for a particular task.

## Visual intent

- summer solstice, 14:00, thin high cloud, cool soft daylight;
- gentle sun and soft-edged shadows;
- no strong warm sunset and no golden-hour grade unless the user explicitly requests it;
- pale stone or concrete on existing solid masses;
- clear architectural glass only where the source already shows transparent curtain walls;
- timber on existing furniture;
- pale paving on the existing ground;
- background sky and trees behind the modeled silhouette;
- visible layered foreground planting in originally empty/backdrop or already empty margins;
- a continuous background tree layer behind the modeled silhouette on eligible non-Plan views.

## Source-geometry lock

```text
Preserve every source-visible building, structure, canopy, stair, opening, platform,
road, path, water edge, planting footprint, furniture item, and ground contact.
If a curved stepped landform made from wave terraces is present, treat it as one
continuous source surface: preserve its terrace count, curves, heights, edges, and
ground contact, and never turn it into a vertical boundary wall, retaining wall,
raised fascia, enclosed side volume, or dark-faced wall.
```

Also preserve:

- visible glass volumes, mullions, rails, canopy, and supporting structure;
- only furniture already present in the source;
- camera, crop, perspective, silhouette, and occlusion.

Do not add chairs, tables, lighting fixtures, glass bays, or structural masses.

## People policy

If the source contains people, preserve their count, position, scale, pose, grouping,
occlusion, and activity. If it has no people, use the view-specific allowance in
[rhino-capture-people.md](rhino-capture-people.md):

- Plan: 3–6 top-view figures;
- Elevation: 1–3 figures;
- Section: none by default;
- Perspective: 3–8 depth-correct figures;
- AXO: 1–2 figures.

The human proportions and scale checks are mandatory. Use
[people-silhouettes-template.md](people-silhouettes-template.md) as the activity and
silhouette reference. Do not stretch figures or paste side-view silhouettes into a plan.

## Background and ground

- Replace empty black or transparent backdrop with a pale cool 14:00 sky.
- Follow [background-tree-policy.md](background-tree-policy.md): Plan adds no trees;
  Section adds 3–5; Elevation and Perspective add 5–7; AXO adds 3–5.
- Background trees may appear only in blank surroundings, behind the modeled silhouette,
  and must not cover its outline.
- No roads, intersections, parking areas, vehicles, a second ground, or an
  infinite ground beneath the model.
- Use the fixed foreground template below. Keep it restrained and subordinate to the
  architecture.

### Fixed foreground template

- one pedestrian path about 2-3 m wide, entering from a lower corner and following the
  source ground perspective;
- one or two low planting beds about 0.8-1.5 m wide along the path or foreground edge;
- shrubs and grasses mainly 0.3-1.2 m high; small trees only at frame edges, never a
  dense forest;
- an optional thin flush curb up to about 0.10 m, but no tall curb, plinth, retaining
  wall, or raised deck;
- the path, beds, and curb may occupy visible ground surfaces, but must not change the
  modeled slab outline, elevation, steps, glass, furniture, entrance, or circulation;
- do not cover the facade, glass elevation, wave terraces, source furniture, or primary
  path connections;
- foreground planting must form a visible layered edge, while the background forms a
  moderate continuous tree layer.

## Required prompt clause

```text
Global preset: white-model-14h-enriched.
Use 14:00 thin-cloud cool daylight and soft-edged shadows; do not switch to golden hour.
If the source contains a curved stepped landform formed by wave terraces, treat it as one
continuous landform and ground surface, not a vertical boundary wall, retaining wall,
raised fascia, or enclosed side volume. Preserve every terrace count, curve, height, edge,
and ground contact. Preserve all source glass, mullions, rails, canopy, furniture, stairs,
platforms, openings, and structural elements exactly. Do not add furniture or new
structural elements.
Replace empty backdrop only with pale cool sky and background trees behind the silhouette.
Keep people if present; when no people exist, use only the view-specific people allowance
and silhouette template. In Plan, use true top-view markers with correct shoulder width
and footprint. In Elevation, Section, AXO, or Perspective, use same-depth scale anchors.
Preserve adult, child, stroller, luggage, and umbrella proportions with uniform scaling.
Do not stretch figures or scale a family as one bitmap; do not block the principal
facade, entrance, terraces, water edge, stairs, or circulation.
No roads, intersections, parking, vehicles, second ground, or infinite ground.
Use one restrained pedestrian path about 2-3 m wide, one or two low planting beds about
0.8-1.5 m wide, and at most a thin flush curb about 0.10 m high. Foreground plants should
be mainly 0.3-1.2 m tall; small trees stay at the edges and must not become a forest.
Keep these additions on visible ground without changing the slab outline, elevation,
steps, glass, furniture, entrance, or circulation.
Foreground planting must form a visible layered edge, and background trees must form a
continuous layer behind the silhouette.
```

## Acceptance

- Default light is 14:00 cool daylight, not golden hour.
- Every source-visible modeled element remains fixed in position, size, count, shape,
  and occlusion.
- If a wave-terrace landform is present, it remains a continuous curved stepped surface
  with its terrace count, curves, heights, and ground contact.
- Glass, mullions, rails, canopy, stairs, platforms, openings, and source furniture remain fixed.
- Empty backdrop becomes sky only; background trees sit behind the silhouette.
- No road, parking, vehicle, second ground, or infinite ground appears.
- The fixed foreground template is recognizable: one 2-3 m path, one or two low
  0.8-1.5 m planting beds, and no more than a thin 0.10 m flush curb.
- Foreground planting forms a visible layered edge; a single token shrub or completely
  bare foreground is a failure.
- Added people respect the view-specific count and are consistent with a same-depth
  door, railing, stair, storey, table, stool, or 1.80 m calibration rod.
- Human silhouettes are uniformly scaled, anatomically plausible, and grounded; children
  and family members are not scaled as a single bitmap.
- If the source has people, their relationships remain fixed; otherwise only the
  view-specific allowance may be added.
