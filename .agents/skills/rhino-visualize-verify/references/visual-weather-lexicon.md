# Visual Weather and Atmosphere Lexicon

Use these as composable prompt clauses. Keep the lighting, ground response, plants, clothing, and human activity consistent with one weather condition.

## Shared architectural and material base

```text
photorealistic architectural visualization, high-end archviz, contemporary landscape architecture,
fair-faced concrete, floor-to-ceiling glass, light oak millwork, perforated aluminum panel,
stone cladding, timber decking, lived-in, human scale, everyday users, casual contemporary clothing,
natural candid poses, not fashion models, not over-saturated
```

## Default look

When a non-white-model landscape request is unclear and the user gives no overriding direction:

```text
late-afternoon golden hour, warm autumn planting, everyday people in casual contemporary clothing
```

The building outline, road, camera, and fixed object positions remain unchanged.

Exception: an untextured white-model image with no keywords uses the dedicated summer-solstice 14:00, thin-cloud, cool soft-light preset in `white-model-defaults.md`.

## Daylight conditions

### Golden-hour afternoon

```text
cinematic golden hour, late afternoon warm sunlight, low-angle backlight, long soft shadows,
gentle sun flare through trees, clear autumn sky, warm interior glow against cool shade,
autumn foliage, deciduous trees, ornamental grasses, fallen leaves on paving,
light coats, walking, cycling, sitting outdoors
```

### Clear midday

```text
bright midday sunlight, clear blue sky, high sun, short crisp shadows, clean daylight,
slightly cooler highlights on concrete and metal, vivid but not oversaturated greenery,
people in lighter clothing, active courtyard use
```

### Early morning

```text
early morning light, cool soft sunlight, long low shadows, thin mist near water and lawn,
dewy grass, quiet atmosphere, pale blue sky, warm light just starting to hit facades,
fewer people, walking or stretching, light jackets
```

### Overcast

```text
overcast daylight, soft even illumination, no hard shadows, muted colors, pale gray sky,
calm and slightly cool mood, concrete reads matte and clean, foliage slightly subdued,
people walking at an easy pace
```

### Rain

```text
overcast rainy day, soft diffused daylight, gentle rainfall, wet reflective paving and concrete,
shallow puddles, rain-darkened tree trunks, glistening leaves, cool gray-blue atmosphere,
no harsh shadows, people with umbrellas and light raincoats, walking quickly,
fewer people sitting outdoors
```

### Snow

```text
light snowfall, overcast winter daylight, thin snow on roofs, paving and grasses,
frost on plants, bare or snow-dusted deciduous trees, cool blue-white light, soft shadows,
quiet atmosphere, crisp cold air, footprints on paths, people in heavier coats and scarves,
slower walking, almost no outdoor seating
```

### Fog

```text
dense soft fog, low visibility background, buildings fading into mist, diffused shadowless light,
muted palette, wet or dewy surfaces, grasses and trees half-hidden, quiet and still,
a few figures appearing as silhouettes, no strong sun
```

### Night

```text
night architectural photography, deep blue evening sky, warm interior glow through glass,
soft path and under-canopy lighting, cool exterior shadows, gentle reflections on glass and water,
no harsh neon, cinematic but restrained, fewer people, light coats,
walking or talking in small groups, quiet occupied feeling
```

## Weather effects

### Rain particles

```text
visible raindrop particles in air, individual rain streaks and droplets, physically plausible fall speed,
slight wind-driven angle, splash particles on wet paving and concrete, droplet impacts on glass and metal,
fine spray near puddles, rain colliding with foliage, not fake overlay, not heavy storm blur,
photoreal particle rain, cinematic but restrained
```

### Snow accumulation

```text
layered snow accumulation, thicker snow on horizontal roofs, ledges, steps and paving,
thinner or wind-scoured snow on vertical walls and edges, soft rounded snow caps,
drift against curbs and planting beds, snow caught on grasses and tree branches,
footprints compressing the surface, dirty or melting edges near paths, no uniform plastered snow,
realistic depth variation
```

### Volumetric fog

```text
volumetric fog, visible light scattering in air, density higher near water and lawn,
fading with height, soft depth haze, distant trees and facades dissolving into mist,
god rays only when sun breaks through, moist cool atmosphere, no flat gray filter,
no opaque whiteout, physically based volumetric atmosphere
```

### Wind

```text
visible wind effect, consistent wind direction and strength, grasses and ornamental plants leaning and rippling,
tree canopies swaying, fallen leaves drifting across paving, clothing and hair responding lightly,
rain or snow carried in the same direction, flags or loose fabric if present, subtle not chaotic,
no hurricane-level motion, natural breeze to moderate wind
```

### Puddle geometry

```text
puddles following real paving depressions and low points, irregular puddle outlines,
shallow water with accurate edge wetting, wet-dry boundary on concrete,
clear reflections of building and sky in still areas, soft ripples only where rain hits or people walk,
no random floating water patches, no mirror-perfect flooding, physically grounded puddle geometry
```

### Time-continuous variation

```text
time-continuous sequence, same camera and same architecture, lighting and weather evolving over time,
sun path moving, shadows rotating and lengthening, sky shifting from day to dusk to night,
interior lights fading in, wet surfaces drying or snow slowly accumulating/melting,
people density changing by time of day, no jump cuts in lighting, consistent material response,
cinematic time-lapse, photoreal and restrained
```

## Consistency rules

- Use one wind direction for plants, rain, snow, clothing, and fallen leaves.
- Darken paving before adding reflections; reflections belong to wet areas.
- Put puddles only in plausible low points.
- Keep snow off vertical faces except wind-driven patches.
- Reduce outdoor seating as rain or snow increases.
- Keep people and plant season coherent: autumn clothing and foliage, winter coats and bare branches, and so on.
