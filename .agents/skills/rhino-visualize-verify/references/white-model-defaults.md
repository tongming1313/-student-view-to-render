# White-Model Default Rendering

Use this mode only for an untextured white-model image, clay render, pink/white massing image, or a generated clay base view. Do not use it for an image that already contains foliage textures, wood grain, paving joints, glass/metal response, or another established material scheme; use `material-upgrade-existing.md` for those inputs.

White-model inputs enable `environment-enrich` by default unless the user explicitly asks for `lighting-only` or to keep a studio void. Environment additions follow `environment-enrichment.md`.

The default result is a completed scene, not a simple recolor: resolve fallback materials,
render the 14:00 light, add visible layered foreground planting for eligible non-Plan
views, and add one restrained pedestrian path/paving extension on visible empty ground or
an exterior margin. Background trees follow [background-tree-policy.md](background-tree-policy.md):
Plan 0, Section 3–5, Elevation 5–7, Perspective 5–7, AXO 3–5. A thin low flush edge may
frame it; a tall curb, road, raised deck, new slab, or second ground is forbidden.

The user's global white-model default is `14h-enriched`; use
[white-model-14h-enriched.md](white-model-14h-enriched.md) unless the user explicitly
selects the generic `default` preset. It adds the 14:00 cool-light treatment, a fixed
foreground path/planting composition, view-specific added-people ranges only when the
source has no people, and conditional source-geometry locks. Apply the curved stepped-landform rule
only when that geometry is present; preserve all other modeled geometry under the normal
fixed-camera lock.

Use a paired capture when live Rhino MCP is available. Add a temporary 1.800 m vertical scale rod on the intended ground plane in a disposable Rhino slot, capture the calibration PNG, remove the temporary rod and layer, and capture a clean PNG from exactly the same camera. The clean PNG is the generation source; the calibration PNG is measurement evidence only. Use one rod per distinct person depth or apply perspective correction. Never add an automatic rod to an existing-material source.

## Camera and geometry

Preserve the source camera exactly: position, orientation, projection, crop, horizon, subject scale, silhouette, openings, visible components, and occlusion order. Do not create a new viewpoint.

## Material resolution

Use the first available source:

1. explicit user material names;
2. a readable color legend or annotation in the image;
3. a supplied mapping such as `1号体块 = MAT_Concrete`;
4. `MAT_Fallback`.

Without a mapping, treat visible **building** masses as one pale cementitious/plaster fallback. Do not automatically assign glass, stone, timber, metal, or water from wireframe density or pink clay color. Report `未分材质`. A proxy surface does not reveal whether it should become glass, stone, timber, metal, or water.

Site regions follow [Background and ground](#background-and-ground); they are not automatically painted with the same building fallback if they are clearly a slab, planting patch, or empty backdrop.

| Name | Chinese aliases | Default |
|---|---|---|
| `MAT_Concrete` | 混凝土、现浇、墙体混凝土 | Light grey-white cast concrete |
| `MAT_Plaster` | 墙面、粉刷、抹灰 | Light matte plaster |
| `MAT_Glass` | 玻璃、幕墙玻璃 | Clear architectural glass |
| `MAT_Wood` | 木材、木饰面、浅木 | Light warm wood |
| `MAT_Decking` | 木平台、木栈道、木踏步 | Outdoor timber decking |
| `MAT_Metal` | 铝、不锈钢、金属 | Light brushed metal |
| `MAT_Steel` | 钢结构、深色钢、栏杆 | Dark steel |
| `MAT_Corten` | 耐候钢、锈板 | Weathered steel |
| `MAT_Paving` | 铺装、石材铺地、地坪 | Pale stone/concrete paving |
| `MAT_Stone` | 毛石、砌石 | Light rough stone |
| `MAT_Water` | 水面、水池 | Shallow blue-green water |
| `MAT_Vegetation` | 植物、草地、绿化 | Grey-green planting proxy |
| `MAT_Soil` | 土壤、地形、剖面土壤 | Light brown soil |
| `MAT_Fallback` | 未命名、无法识别 | Pale concrete/plaster; report unspecified |

## Default surface targets

These are prompt targets, not proof that maps were assigned.

| Material | Base color | Roughness | Metallic | Key response |
|---|---:|---:|---:|---|
| `MAT_Concrete` | `#D8D4CE` | 0.70 | 0.00 | Fine matte cement variation, shallow 2–4 m joints where visible |
| `MAT_Plaster` | `#E8E6E1` | 0.75 | 0.00 | Flat matte finish |
| `MAT_Glass` | `#C8D2D6` | 0.04 | 0.00 | Transmission 0.95, IOR 1.52, clear and restrained |
| `MAT_Wood` | `#C4A882` | 0.48 | 0.00 | Grain along length, restrained satin finish |
| `MAT_Decking` | `#B8956A` | 0.55 | 0.00 | 100–150 mm boards, narrow gaps |
| `MAT_Metal` | `#C0C4C8` | 0.30 | 1.00 | Fine directional brushing |
| `MAT_Steel` | `#2A2C2E` | 0.42 | 0.90 | Dark semi-matte steel |
| `MAT_Corten` | `#8B4A2B` | 0.72 | 0.25 | Irregular restrained rust |
| `MAT_Paving` | `#D5D0C8` | 0.72 | 0.00 | 600×600 or 600×1200 mm slabs, fine joints |
| `MAT_Stone` | `#C4BEB4` | 0.80 | 0.00 | 150–400 mm mixed masonry |
| `MAT_Water` | `#7BA8A0` | 0.05 | 0.00 | IOR 1.33, calm shallow water |
| `MAT_Vegetation` | `#7A8F70` | 0.70 | 0.00 | Soft grey-green proxy variation |
| `MAT_Soil` | `#C4A886` | 0.85 | 0.00 | Fine brown soil or gentle section strata |

For glass, keep frame elements separate when the mapping distinguishes them. Do not turn an entire opening system into glass.

## Background and ground

Classify every non-building region before writing the prompt. A supplied legend or mapping always wins. If a region is ambiguous, label it `Unverifiable`, do not invent a new volume, and report it.

### What is geometry, what is empty

| Region | How to recognize | Treatment |
|---|---|---|
| Site slab / platform / base | A thin horizontal plate under the buildings, often a distinct cool purple, blue, or grey in massing views | Locked geometry. Keep outline, thickness, elevation, and edges. Do not thicken, extend downward, or extrude it to fill empty pixels. |
| Existing site surface on the slab | Green, lawn-like, path-like, or water-like patches already drawn on the slab | Locked footprints. Apply the matching default material only inside those pixels. |
| Edge linework | Thin cyan, teal, or dark edge lines along the slab, road, or water | Locked alignment. Do not turn linework into a new solid volume. |
| Empty backdrop | True black, flat studio, or transparent void around the model, including letterbox above and below the slab | Not source geometry. Under enrichment it may receive sky, background vegetation, distant low-context, or a subtle path only. It must not become a new building mass, wall, cliff, or infinite ground. |

Common massing colors when no legend is present:

- pink, salmon, white, or clay masses → buildings (`MAT_Fallback` unless mapped);
- cool purple or blue thin slab → site base / ground platform (`MAT_Paving` on the existing slab only);
- green patches → existing planting or lawn footprints (`MAT_Vegetation`, no new planting);
- cyan or teal thin lines → site or road edge linework, not a material volume.

Do not assume these colors if the image uses a different code or the separation is unclear.

### Default background (no background keywords)

Insert the **Default background** clause from [White-model prompt clauses](#white-model-prompt-clauses). Replace empty-backdrop pixels with a simple sky that matches the 14:00 thin-cloud light: pale cool sky, thin high cloud, no dramatic sunset, no distant city, no new buildings on the horizon. The sky may occupy only pixels that were empty backdrop. The horizon, crop, and camera stay locked.

If the user asks to keep a studio void, use the **Studio void** clause instead. Still do not fill the void with ground or architecture.

### Default ground (no ground keywords)

Insert the **Default ground** clause from [White-model prompt clauses](#white-model-prompt-clauses). Apply ground material only to existing slab or site pixels:

- unmarked site slab → pale matte paving (`MAT_Paving`);
- green footprints already in the source → grey-green planting proxy (`MAT_Vegetation`) inside those footprints only;
- existing water already in the source → calm shallow water (`MAT_Water`) inside that outline only.

Do not create an infinite ground plane, a supporting cliff, or a solid fill in the letterbox below or behind the slab. Environment enrichment may add one restrained path and a low planting edge on visible ground or exterior margins without changing the slab outline or elevation.

Foreground enrichment must produce a readable layered edge of shrubs/grasses/low planting
when valid empty or exterior margin ground exists. One isolated shrub or an entirely bare
foreground is a failure. Background vegetation should form a coherent tree layer behind,
not covering, the modeled silhouette.

### Locked and allowed

- Locked: slab outline and thickness, ground elevation relative to buildings, platform and path edges, existing planting or water footprints, horizon, and empty-backdrop boundaries (those pixels may change color to sky, but not into new mass).
- Allowed: sky and environment-enrichment content in former empty pixels; surface finish on the existing ground; soft shadows on the existing slab; weather response on that same slab only when specified.
- Under `environment-enrich`, add a layered foreground planting edge, background tree layer, one restrained path/paving extension on visible ground or exterior margins, distant context, and optional people. A thin low flush edge is allowed, but never a tall curb, road, raised deck, or second ground. Never change the modeled slab edge, podium thickness, building silhouette, existing tree footprints, circulation, or camera.

## Default light

```text
summer solstice, 14:00, thin high cloud, cool soft daylight, gentle sun,
soft-edged shadows, natural exterior illumination, sky fill in visible recesses,
no dramatic volumetric light, no strong warm sunset
```

Treat the time as a visual condition, not a measured solar simulation.

## People and planting

Preserve existing planting geometry. If the source contains people, preserve their count, position, approximate pose, occlusion, grouping, and activity. Improve realism only when explicitly requested, without moving or re-posing them. If the source has no people, add restrained view-appropriate entourage according to `rhino-capture-people.md`.

## White-model prompt clauses

When generating directly from a white model, always include the default light clause, the **Default background** clause, the **Default ground** clause, and the **Exclusion** clause, unless the user names a replacement from the same category. These clauses are prompt language, not proof of geometric accuracy. After generation, still verify against the source.

### 1. Default background

```text
empty black or studio void is backdrop only, not geometry;
replace only those empty pixels with a pale cool sky and thin high cloud
matching 14:00 soft daylight; keep the same horizon and crop;
no distant city, no new skyline, no mountains, no invented context buildings
```

### 2. Background variants

Use only when the user asks, then swap the default background clause for one of these.

| Request | Clause |
|---|---|
| Studio void | `keep the original empty black or neutral studio backdrop, no sky replacement, no new ground or walls filling the void, buildings and site slab isolated as in the source` |
| Clear sky | `clear pale blue sky in empty-backdrop pixels only, clean horizon, no new distant buildings` |
| Overcast | `pale overcast gray sky in empty-backdrop pixels only, soft even light, no new distant buildings` |
| Dusk | `quiet dusk sky in empty-backdrop pixels only, low warm horizon, cool upper sky, no new skyline` |
| Night | `deep clear night sky in empty-backdrop pixels only, restrained ambient night light, no new skyline, no fake light bloom filling the frame` |
| Urban context | `softly receded distant urban context in empty-backdrop pixels only, far behind the source silhouette, no new building attached to the site slab, horizon unchanged` — use only if the user explicitly asks for context |

### 3. Default ground

```text
the thin site slab or platform is locked geometry;
keep its exact outline, thickness, elevation, and edges;
apply pale matte paving only on that existing slab;
green patches already in the source stay as low grey-green lawn or planting
inside their original footprints only;
do not thicken the slab, do not extrude it downward, do not extend it
to the frame edges, do not invent infinite ground, terrain, or a cliff
under the model; empty letterbox pixels are not ground
```

### 4. Ground variants

Use only when the user asks, and still only on existing ground pixels unless they explicitly request a new ground.

| Request | Clause |
|---|---|
| Pale paving | `pale dry matte stone or concrete paving on the existing slab, large-format boards, fine joints, no gloss, no new paving beyond the source outline` |
| Concrete plaza | `pale in-situ concrete plaza on the existing slab, subtle construction joints, dry matte, outline and thickness unchanged` |
| Lawn | `low even grey-green lawn only where the source already shows green, no new planting beds, slab edges unchanged` |
| Earth / terrain | `light brown soil or gentle terrain only where the source already shows ground or cut earth, no new hills` |
| Water edge | `calm shallow water only inside the existing water outline, retain the original bank or platform-to-water edge, no flooding onto the slab` |
| Wet ground | `existing paving slightly damp, shallow puddles only in low areas of the original slab, no new water body` — only with rain or wet-weather requests |
| Infinite ground | never use by default; only if the user explicitly asks: `extend a simple continuous ground plane beyond the slab, keep the original slab thickness and building relationship, do not bury or lift the model` |

### 5. Site-base and edge

Always include when a distinct base slab or colored edge linework is visible.

```text
preserve the site-base plate as a thin platform, not a wall or solid plinth
filling the lower frame; keep purple, blue, or grey base color only as a cue
to locate the slab, then render it as pale paving unless a legend says otherwise;
keep cyan or teal edge linework aligned to the original slab and road edges,
do not convert linework into a bulky curb or extra volume
```

### 6. Exclusion

Always include for direct white-model generation.

```text
no new buildings, no new floors or openings, no camera change, no crop change,
no filling empty backdrop with architecture, no extruded podium,
no infinite landscape unless requested, no glass inferred from wireframe grids
unless the user or a legend assigned MAT_Glass, no text, no watermark
```

Under environment enrichment, add a visible layered foreground planting edge, a coherent
background tree layer, and one restrained path on visible empty ground or exterior margins.
A thin low flush edge is allowed, but roads, tall curbs, raised decks, second ground, and
architecture or reference-image structures remain forbidden.

## Output and report

- Generate `output/run-01.png` without asking for missing prompt keywords.
- Match the base-image pixel dimensions exactly.
- Report `MAT_Fallback` and `未分材质` when no mapping exists.
- Report the 14:00 default light, the background mode used (default sky or a named variant), and the ground mode used (default slab paving or a named variant).
- Verify camera, silhouette, openings, components, and site relationships, plus the background and ground checks below.

Background and ground checks — record `Pass`, `Fail`, or `Unverifiable`:

- empty backdrop did not become a new mass, wall, cliff, or extruded slab;
- sky, if used, occupies only former empty-backdrop pixels and does not change the horizon;
- site slab outline, thickness, and elevation match the source;
- existing green, path, or water footprints were not deleted or moved; any new path is
  confined to the approved restrained foreground template;
- edge linework was not turned into a new solid;
- no infinite ground unless the user requested it.
