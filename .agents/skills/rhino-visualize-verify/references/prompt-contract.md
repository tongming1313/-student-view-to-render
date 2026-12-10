# Prompt Contract

Build the final prompt in this order. Use English prompt clauses when the selected image model follows English more reliably.

Generate the prompt through `scripts/image_edit_plan.py` whenever possible. Do not bypass a `needs-user-input` plan.

## 1. Source authority

Declare which image controls geometry and which images are references only.

```text
Image 1 is the immutable source view and the only authority for geometry, camera, crop,
projection, scale, object count, component positions, openings, and site relationships.
Image 2 onward supplies material appearance only and must not contribute objects, camera,
framing, composition, or lighting layout.
```

If only one image is supplied:

```text
Image 1 is the immutable source view. Transform its material and atmosphere only.
```

For an explicit multi-view set, generate each view separately. Never place two design
views in one image-edit call and never use one design view as a style reference for
another. Style references may be shared, but each prompt's Image 1 must be that view's
own approved base.

For `architectural-linewatercolor`, use crisp gray-green linework, restrained pale fills,
mint line vegetation, existing cut-edge stipple, and soft ambient modeling. Select
`atmosphere: none`, `subtle`, or `strong`; the template never removes a view type or
replaces another style template.

When Image 1 is a deterministic base PNG rendered from `.3dm` or `.blend`, also include the verified model view and camera in the task record. The base PNG remains the image-space source of truth for the generation step.

When the source is an untextured white model with no user keywords, use [white-model-defaults.md](white-model-defaults.md) instead of asking the user to invent a material or lighting prompt.

When the source already has recognizable materials, textures, proxy colors, or a previous render, use [material-upgrade-existing.md](material-upgrade-existing.md). Do not apply the white-model whole-scene fallback.

White-model inputs enable [environment-enrichment.md](environment-enrichment.md) by default. Existing-material images use environment enrichment only when explicitly requested. `lighting-only` forbids scene additions.

## Fixed-camera modeling lock

Include this clause whenever the camera is fixed:

```text
Fixed-camera modeling lock. Treat every recognized modeled object as immutable source data.
Do not add, delete, move, scale, rotate, reshape, extrude, replace, duplicate, open, close,
or redesign any modeled building, structure, opening, road, platform, step, terrain, water edge,
tree, furniture, fixed object, or site slab. Change only the explicitly approved material,
texture, lighting, weather, sky, seasonal vegetation appearance, and non-modeled people.
Preserve object count, transforms, proportions, silhouette, and occlusion exactly.
If any modeled content is uncertain, keep it visually unchanged and mark it unverifiable.
```

## 2. Locked design

Name every lock that matters to the requested image. Include generic and task-specific facts.

```text
Keep these exactly aligned with Image 1:
- camera position, eye height, focal character, perspective, crop, horizon, and building scale;
- building massing, silhouette, floor count, roof shape, walls, columns, structural lines,
  supports, stairs, railings, doors, windows, balconies, and every visible opening;
- road, path, shoreline, water edge, platform, steps, terrain, and all site connections;
- every visible tree-trunk position, planting-block boundary, bench, support leg, and fixed object;
- each color-coded or annotated zone according to the supplied legend.
```

For the platform study, explicitly lock the platform-to-shore connection, walkway outer edge, all visible bench legs, and the three tree trunks.

## 3. Allowed change

State only what may change.

```text
Change only [material/lighting/weather/planting/people request]. Apply it only to
[explicit object IDs, user-confirmed selections, or labeled regions]. Preserve all other visible materials unless explicitly listed.
```

Example:

```text
Change the pink-coded building exterior to light warm-grey stone cladding.
Change the white-coded exterior to clear architectural glass with restrained warm interior light.
Keep every non-building zone and every fixed object unchanged.
```

## 4. Material response

Use [pbr-material-response.md](pbr-material-response.md). Name, where relevant:

- base color;
- roughness;
- metallic/reflection behavior;
- transmission and opacity for glass;
- texture scale, direction, and joint size;
- subtle bump or relief;
- edge wear, staining, and weathering;
- local wetness or accumulated water.

Avoid vague phrases such as “nice stone”, “better glass”, or “more realistic materials”.

For existing-material images requesting photorealism, include concrete upgrades:

```text
replace flat billboard foliage with naturally clustered leaves, varied leaf orientation,
subtle translucency, believable branches and bark, while preserving the exact canopy silhouette,
trunk positions, height, spread, count, and occlusion;
replace wallpaper-like wood with continuous outdoor timber boards, grain along the board length,
narrow joints, medium roughness, edge wear, and restrained weathering while preserving bench,
step, and platform geometry exactly.
```

Preserve unrequested material families. Material upgrade must not become a wholesale redesign.

The planner's category names are `vegetation`, `timber`, `paving`, `stone`, `glass`, `metal`, and `people`. A weather-only request defaults to `lighting+material-upgrade`; an explicit light-only request must use `lighting-only`.

## 5. Light and atmosphere

Name one coherent condition: sun angle, sky state, shadow softness, color temperature, bounce light, and interior light balance. Use [visual-weather-lexicon.md](visual-weather-lexicon.md) for weather, particles, fog, wind, puddles, or time sequences.

Use deterministic-looking descriptions:

```text
Late-afternoon golden hour, low warm sun from the left, long soft shadows, cool skylight in
shade, restrained warm interior glow visible through the glass, natural white balance.
```

## 6. Planting and people

Preserve the source planting layout. Describe realistic form, seasonal color, density, and height without redesigning beds, paths, or major tree positions.

If people already appear in the source, preserve their count, position, scale, approximate pose, occlusion, grouping, and activity. Improve realism only when explicitly requested, without changing those relationships or rearranging the scene.

If the source has no people, add restrained everyday users appropriate to the view. Keep them out of critical openings, structural lines, path junctions, and fixed objects. Use natural candid activity rather than posed fashion figures.

When `Environment mode: enrich`, add only the approved background/foreground planting, lawn continuity, subtle path or paving extension, distant context, and optional people in originally empty/backdrop regions. Use an environment/style reference only for sky, light, planting character, ground finish, and atmosphere; do not copy its structures, furniture, logos, or text.

Scale clause when people or trees are visible:

```text
Treat adult height, doors, railings, stair risers, storey heights, mature trees, and scale rods
as peer scale anchors. Adults are 1.60–1.80 m. Mature background/foreground trees are about
18–22 m, nominal 20 m. Generated trees are visual scale targets, not measured dimensions.
Preserve same-depth perspective and credible ground contact. If no applicable anchor exists,
mark human absolute scale unverifiable.
```

## 7. Output and preservation tail

End with:

```text
Photorealistic landscape-architecture visualization, high-end architectural photography,
accurate global illumination, natural materials, believable planting, clean edges, no fake text,
no logos, no watermark. Preserve the exact camera and all fixed geometry from Image 1.
The result should align with Image 1 when its source edges are overlaid.
```

## 8. Negative prompt when supported

```text
Do not redesign, move, add, remove, widen, straighten, duplicate, or reinterpret any fixed object.
No new floors, openings, columns, stairs, furniture, trees, path branches, or camera angle.
No mirror-perfect glass, plastic materials, repeated tiled texture, fake HDR, crushed shadows,
clipped highlights, heavy cinematic fog, oversaturated greenery, pseudo-text, watermark, or logo.
```

## Assembled platform example

```text
Image 1 is the immutable source view and the only authority for geometry, camera, crop, projection,
scale, object count, component positions, openings, and site relationships.

Change the pink-coded building exterior to light warm-grey stone cladding with a fine sawn finish,
subtle natural tonal variation, flush vertical joints, low-to-medium roughness, and restrained
mineral highlights. Change the white-coded building surfaces to clear architectural glass with
neutral-green tint, low reflection in shade, accurate sky reflection, visible but restrained warm
interior light, and realistic frame depth.

Keep exactly aligned with Image 1: the camera, crop, building outline, every visible opening,
platform-to-shore connection, walkway outer edge, road and planting boundaries, all visible bench
legs, and the positions and occlusion of all three tree trunks. Preserve the cyan-coded roads and
green-coded planting zones. Place trees only inside the green zones, with trunks on both sides of
the central planting.

Use late-afternoon warm light, soft long shadows, cool shade, natural white balance, and realistic
stone and glass response. Do not move, add, remove, widen, straighten, or reinterpret any fixed
object. No new scenery, people, furniture, text, signage, or decorative lighting.

Photorealistic landscape-architecture visualization, high-end architectural photography,
accurate global illumination, clean edges, no watermark. The result should align with Image 1
when its source edges are overlaid.
```

## Prompt QA

- The source authority and reference-only roles are separate.
- The camera, crop, silhouette, openings, site relationships, and task-specific objects are named.
- Fixed-camera modeling lock is explicit, and all recognized modeled content is treated as immutable.
- Material changes name only approved zones and physical surface response.
- Material regions come from explicit IDs/selections/masks, never from layer-name or object-name interpretation.
- White-model and existing-material sources use different modes; white-model fallback is never applied to an already-textured render.
- Requested foliage and timber upgrades specify visible leaf structure, grain, joints, roughness, and edge response.
- Existing people remain fixed in count, position, approximate pose, occlusion, grouping, and activity unless explicitly changed.
- When people are added because the source has none, they use restrained view-appropriate entourage without obscuring key geometry.
- Environment enrichment is recorded with its reference, scene additions, allowed empty regions, and hard preservation boundaries.
- Scale anchors are identified, tree absence is handled as `Not applicable`, and human scale is not declared metric-accurate from an unmeasured or different-depth anchor.
- Lighting and weather agree with one another.
- Fixed geometry is not described as “roughly kept”.
- The prompt does not claim guaranteed dimensional fidelity.
