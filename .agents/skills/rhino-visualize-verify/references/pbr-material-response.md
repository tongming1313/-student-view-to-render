# PBR Material Response

Use these descriptors to control how generated materials look. They are appearance instructions for an image model, not proof that base-color, roughness, metallic, normal, or displacement maps were applied to a 3D model.

## Material table

| Material | Base appearance | Roughness / reflection | Detail and scale | Prompt cues |
|---|---|---|---|---|
| Stone cladding | Warm-grey or project color, natural mineral variation | Medium roughness; broad restrained highlights | Fine sawn face, 6–12 mm joints, panel scale tied to facade modules | natural stone cladding, fine sawn stone, flush joints, subtle mineral variation, soft diffuse reflection |
| Clear glass | Neutral green-blue tint, transparent | Low reflection in shade; clear sky reflection at grazing angles | Real frame depth, faint interior visibility | clear architectural glass, accurate Fresnel reflection, faint warm interior glow, not mirror-like |
| Concrete | Off-white or neutral grey, slight mottling | Medium-high roughness | Board marks or formwork only where visible in source | fair-faced concrete, consistent cement tone, fine pores, restrained edge wear |
| Wood | Species-consistent color | Medium roughness; satin finish | Grain direction follows board length; realistic board width | light oak decking, continuous grain direction, narrow gaps, satin finish |
| Metal | Dark neutral or specified alloy | Low-to-medium roughness, metallic | Thin edges, believable stain and corrosion | brushed stainless steel, dark anodized aluminum, fine directional grain, restrained reflections |
| Paving | Stone/concrete/asphalt family from source | Medium-high roughness; lower where wet | Units, joints, repairs, and wear at human scale | large-format stone paving, subtle tone variation, realistic joints, wet-darkened edges |
| Water | Scene-dependent depth and clarity | Mirror-like only at grazing angles; roughness increases with wind | Small ripples, bank contact, thickness at edge | calm shallow water, accurate sky reflection, gentle wind ripples, natural wet shoreline |
| Fabric | Project color, woven structure | High roughness; no metallic response | Real fold scale and seams | woven outdoor fabric, soft matte response, natural folds |

## Glass

Describe transmission and context, not only “glass”.

```text
clear architectural glass, low iron-like neutral tint, transparent, accurate sky and landscape
reflection, restrained interior visibility, realistic mullion depth, no mirror or opaque black surface
```

Interior light should appear through the glass when appropriate, not as an emissive sheet on the facade.

## Stone and concrete

Tie texture scale to visible construction. Avoid random repeating photographs.

```text
natural mineral variation at panel scale, consistent joint grid, subtle surface relief,
low-frequency staining near ground and drains, medium roughness, no repeated tile pattern
```

Weathering should follow water flow, contact, and exposure. Keep upper faces cleaner than splash zones unless the source/reference indicates otherwise.

## Wet surfaces

Wetness changes the response while preserving material identity.

```text
rain-darkened stone, lower roughness in wet areas, soft reflections in shallow water,
darker edges around puddles, gradual wet-to-dry boundary, no mirror flooding
```

## Material references

Treat a material image as appearance evidence only. Extract color family, roughness, reflection, texture scale, and joint pattern. Do not copy its scene, camera, objects, or lighting layout.

A source texture from TextureLabs is not a calibrated PBR set unless it contains verified albedo, roughness, metallic, and normal maps. Report it as a color/detail reference.

## Scale and junction checks

After generation, inspect:

- texture scale against people, paving modules, doors, benches, and facade panels;
- grain and joint direction;
- reflections and highlights at edges and recesses;
- contact shadows, water darkening, and soil accumulation;
- boundaries between stone, glass, metal, timber, paving, and planting.

Material spill across a zone boundary is a failure even if the image looks attractive.
