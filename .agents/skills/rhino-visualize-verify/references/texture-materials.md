# Texture and Material References

Use this reference when a project supplies material photographs or asks to use the local TextureLabs selection.

## What the local assets are

`assets/textures/texturelabs-manifest.json` stores source pages, dimensions, hashes, intended material categories, and tint guidance. Raw TextureLabs photographs remain in the project-local material library outside the distributable Skill.

This Skill does not assign textures to a 3D model, unwrap UVs, or create verified PBR maps. It uses the images as appearance references for prompt-based material studies.

## TextureLabs terms

- Source: <https://texturelabs.org/>
- Terms: <https://texturelabs.org/terms/>

Finished personal or commercial artwork is permitted, but the terms prohibit redistributing or bundling the original source textures as a texture/material pack or design-software tool. Do not package the raw images with this Skill.

Lost and Taken was not adopted as a primary library because the live service and reusable-asset terms were not reliable enough at the time of review.

## Current references

| Material key | Intended use | Source page |
|---|---|---|
| `building_stone` | Warm stone cladding reference | <https://texturelabs.org/textures/stone_133/> |
| `building_concrete_alt` | Light weathered concrete reference | <https://texturelabs.org/textures/stone_170/> |
| `road_asphalt` | Asphalt or dark paving reference | <https://texturelabs.org/textures/concrete_137/> |
| `vegetation_moss` | Moss/groundcover color and detail reference | <https://texturelabs.org/textures/soil_144/> |

Only use a reference after its source page, dimensions, and hash match the manifest.

Layer names are not a material mapping source. Target appearance only through existing material assignments, explicit Rhino object IDs, user-confirmed Blender selections, or labeled region masks.

## Use as a visual reference

If the image tool accepts multiple images:

1. Put the design source first.
2. Put the material image second.
3. Declare the material image as reference-only.
4. Restrict transfer to color family, roughness, reflection, texture scale, and visible detail.
5. Forbid copying its camera, geometry, lighting layout, or objects.

Prompt clause:

```text
Image 2 is a material reference only. Transfer its color family, surface roughness,
texture scale, and visible detail to the named source surface. Do not copy its geometry,
framing, lighting, scene, or objects.
```

If the image tool accepts only one image, describe the material in words from its verified observation; do not pretend the reference was uploaded.

## Scale guidance

Use visible scale anchors:

- paving modules against benches and doors;
- facade panels against storey height;
- timber board width against a handrail;
- stone joints against window frames;
- groundcover against tree trunks and curbs.

Do not claim a real-world repeat value unless it is supplied or measured. The manifest records pixels, not calibrated physical dimensions.

## Verification

- Material appears only in approved zones.
- Texture direction follows construction.
- Joints and grain do not stretch unnaturally around corners.
- The surface has plausible roughness and reflection.
- Weathering follows exposure and water flow.
- No source texture scene, object, or lighting has leaked into the design image.
- No raw restricted texture is included in a shared Skill archive.
