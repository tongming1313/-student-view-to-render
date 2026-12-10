# Architectural Visualization Preservation

Use this reference when an existing building or landscape view is converted into a realistic material study.

## Source authority

The source image is the only authority for what it visibly contains. Improve material response, light, weather, planting, and entourage without redesigning the project.

Preserve:

- massing, silhouette, floor count, storey proportions, roof form;
- walls, columns, beams, cantilevers, supports, and structural lines;
- doors, windows, balconies, stairs, railings, canopies, and other visible components;
- opening count, position, proportions, and facade rhythm;
- road, path, platform, water, shoreline, terrain, steps, and site connections;
- camera, lens character, perspective, crop, horizon, and building position;
- existing vegetation layout, major trunk positions, and planting-block boundaries.

Do not infer unseen facades, interiors, plans, or alternate views. Do not add a new camera unless the user explicitly requests a new composition and accepts that it is no longer the same fixed view.

## Building materials

Use the existing visible material family unless the user authorizes a change. When the source is a white model:

- assign credible stone, concrete, glass, metal, timber, or render according to the request;
- keep material scale plausible against openings, people, benches, and paving;
- show realistic glass transmission and reflection;
- vary roughness across surfaces rather than making one uniform coating;
- allow restrained weathering but keep it subordinate to design intent.

Read `pbr-material-response.md` for surface descriptors.

## Light

Use one coherent illumination model:

- one sun direction and shadow direction;
- soft skylight and ambient bounce;
- darker recesses and soffits;
- separate highlight and shadow response for stone, glass, metal, and timber;
- interior light visible only through transparent glass;
- plausible white balance and dynamic range.

Avoid clipped whites, crushed shadows, intense HDR, fake volumetric beams, and mirror-like glass.

## Environment and planting

Preserve the source layout. Use climate-appropriate species and layered planting. Trees may become more realistic in form, but their trunk positions, canopy openings, and overall massing stay fixed.

Water keeps its footprint and edge relationship. Add reflection, depth, and ripples without turning the site into a flood.

People and furniture are optional scale cues. Keep them out of important openings, path junctions, and structural lines.

## Common failure signals

Reject an image when it shows:

- a changed building outline or floor count;
- missing, added, widened, or moved openings;
- changed column, stair, railing, or support count;
- a shifted path, shoreline, platform edge, or site connection;
- moved, duplicated, or missing tree trunks;
- changed camera height, focal character, crop, or perspective;
- material texture at the wrong scale;
- opaque glass, plastic stone, repeated tiling, or floating shadows;
- invented signs, pseudo-text, watermark, or logo.

No amount of visual polish compensates for a failed preservation relationship.
