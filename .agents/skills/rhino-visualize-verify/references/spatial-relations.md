# Spatial Relationship Inventory

Complete this inventory before planning a material or lighting image. It records what fixes the composition; it does not authorize new geometry.

## Scene classification

Record one:

- `landscape`
- `architecture`
- `interior`
- `mixed landscape/architecture`

The primary service is landscape. Interior checks are included for visible interior interfaces and mixed scenes; they do not create a separate autonomous interior design workflow.

## Landscape order

For each landscape or mixed scene, identify and record these in order:

1. shoreline or water-edge contour;
2. road/path intersections and site connections;
3. building, platform, and other hard-edge boundaries;
4. every identifiable tree-trunk position and count;
5. terrain, retaining, level-change, and ground-elevation relationships.

Then add any visible platform edges, steps, railings, benches, fixed furniture, planting footprints, or other task-specific anchors. Preserve screen-space order and occlusion even when a later item is visually more prominent.

## Interior order

For each visible interior or mixed interior scene, identify and record these in order:

1. exterior walls and enclosure boundary;
2. door and window openings, including frame and visible depth;
3. column grid and structural supports;
4. furniture positions and relationships to walls, openings, and one another;
5. floor, ceiling, level changes, and visible slab/soffit surfaces.

Then add stairs, railings, built-in furniture, lighting fixtures, and other fixed elements that constrain the view.

## Missing or hidden information

A single perspective view does not prove hidden section geometry. Record any inferred hidden section as:

```text
Section basis: Pending data
Missing: [cut line, clipping plane, modeled section, approved Section image, dimensions, etc.]
```

Do not invent or visibly render hidden floor slabs, wall thicknesses, clear heights, foundations, cut profiles, room depth, or other section-only information. Do not call the result a formal section or dimensionally resolved drawing until the missing basis is supplied.

If the task is only a visible-surface material/lighting study and does not require the hidden condition to be shown, the image may proceed, but the hidden relationship remains `Unverifiable`. If the requested output depends on the missing section, stop before final generation and request the section basis.

## Required preservation contract

Add to the pre-generation plan:

```text
Scene type:
Relationship order and evidence:
Locked relationships:
Section basis: confirmed | not required for visible-surface study | Pending data
Pending or unverifiable relationships:
```

Treat every identified relationship as locked. Recognition strengthens the lock; it never grants permission to move, add, remove, or reinterpret the object.
