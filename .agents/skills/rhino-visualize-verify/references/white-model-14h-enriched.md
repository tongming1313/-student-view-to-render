# White-Model 14:00 Cool-Light Enriched Preset

Use this project-specific preset only when explicitly selected with:

```text
--source-mode white-model --white-model-preset 14h-enriched
```

It extends the general white-model defaults. It does not change the default preset
for other projects.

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
- a continuous background tree layer behind the modeled silhouette.

## Current-project geometry lock

```text
The left white curved stepped landform is one continuous source surface made from
the visible wave terraces. It descends toward the foreground ground. Preserve its
terrace count, curves, heights, edges, and ground contact. Never turn it into a
vertical boundary wall, retaining wall, raised fascia, enclosed side volume, or
wall with a dark inner face.
```

Also preserve:

- the curved glass volume, vertical mullions, and top rails;
- the canopy and any visible structure;
- only furniture visible in the source: round pedestal tables and cylindrical stools;
- camera, crop, perspective, silhouette, and occlusion.

Do not add chairs with backs, extra tables, new glass bays, or new structural masses.

## People policy

- If the source contains people, preserve their count, position, scale, pose, grouping,
  occlusion, and activity.
- If the source contains no people, adding 2-4 restrained figures is allowed when this
  preset is enriched.
- The 2-4 range is an added-entourage setting, not a lock and not a requirement to place
  more people than the view can support.
- Place added figures in the middle ground, not as oversized figures in the immediate
  foreground.
- Use a same-depth visible round table top (nominal 0.75 m) or cylindrical stool
  (nominal 0.45 m) only as a visual proportion check. Adults must read as 1.60-1.80 m.
- People must not block the glass elevation, wave terraces, main entrance, or circulation.

## Background and ground

- Replace empty black or transparent backdrop with a pale cool 14:00 sky.
- Background trees may appear only behind the modeled silhouette and must not cover its
  outline.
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
Project preset: white-model-14h-enriched.
Use 14:00 thin-cloud cool daylight and soft-edged shadows; do not switch to golden hour.
The left white curved stepped landform is a continuous source surface formed by the
visible wave terraces. It is landform and ground, not a vertical boundary wall, retaining
wall, raised fascia, or enclosed side volume. Preserve every terrace count, curve, height,
edge, and ground contact. Keep the curved glass volume, vertical mullions, top rails,
canopy, and source furniture exactly. Keep only source round pedestal tables and cylindrical
stools; do not add chairs with backs or extra tables.
Replace empty backdrop only with pale cool sky and background trees behind the silhouette.
Keep people if present; when no people exist, add only 2-4 restrained figures without
blocking the glass elevation, terraces, entrance, or circulation. Place added figures in
the middle ground and use a same-depth table top or stool only as a visual proportion
anchor; do not create oversized foreground figures.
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
- The left landform remains a continuous curved stepped surface with its terrace count,
  curves, heights, and ground contact.
- No tall left boundary wall, fascia, retaining wall, or dark vertical inner face appears.
- Curved glass, mullions, rails, canopy, and source furniture remain fixed.
- No chair with a back or extra table is added.
- Empty backdrop becomes sky only; background trees sit behind the silhouette.
- No road, parking, vehicle, second ground, or infinite ground appears.
- The fixed foreground template is recognizable: one 2-3 m path, one or two low
  0.8-1.5 m planting beds, and no more than a thin 0.10 m flush curb.
- Foreground planting forms a visible layered edge; a single token shrub or completely
  bare foreground is a failure.
- Added people are midground-scale and consistent with a same-depth 0.75 m table or
  0.45 m stool; oversized foreground figures fail.
- If the source has people, their relationships remain fixed; if not, only 2-4 restrained
  figures may be added.
