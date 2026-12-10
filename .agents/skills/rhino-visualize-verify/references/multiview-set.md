# Multi-View Set

Use this route only when the user explicitly requests two or more views of the same
design as a set. The default remains one requested final view.

## Execution model

- Treat every requested view as its own single-view deliverable.
- Give each view a separate design base, generation plan, output file, comparison,
  and verdict.
- Execute one `scripts/image_edit_plan.py` and one `scripts/render.py` call per view.
- Style references may be shared. A design view is never a style reference for another
  design view.
- Do not place multiple design views in one image-edit call and do not composite the
  outputs into one image.
- Do not derive an unrequested view from another. All requested views must already have
  an approved base.
- A set succeeds only when every requested view passes. If any view fails, report the set
  as failed and state which view caused it; another passing view cannot compensate.

The supported view types are `plan`, `elevation`, `section`, and `axo`. Any explicit
combination of two to four distinct views is valid. `plan + section + axo` is a common
project example, not a fixed requirement.

## Per-view classification

Record each source independently:

```text
View:
Source file and hash:
Camera and projection:
Projection evidence:
Section basis, when applicable:
Output dimensions:
Style references:
Verdict:
```

- Plan must use a top orthographic/parallel source.
- Elevation must use a horizontal parallel source with one ground datum.
- Section requires a confirmed clipping plane, section cut, section camera, or approved
  section image. A `Back`, `Front`, or other elevation name is not section evidence.
- AXO requires a parallel axonometric source with a confirmed camera or projection.
  A perspective cutaway is not an AXO base.

If a source cannot be classified with evidence, stop that view and record
`Projection: Unverifiable`. Do not rename it to make the set complete.

## Shared spatial inventory

Build one inventory for the set, while retaining each view's own design authority:

- levels and datum values;
- building, platform, void, planting, and water footprints;
- major stairs, slopes, canopies, skylights, structural supports, and cables;
- visible annotations and measurement basis;
- occlusion rules that differ by view.

Use cross-view evidence to confirm a shared spatial relationship. Do not add a feature
to a view where the source does not show it merely to make the drawings look consistent;
the feature may be hidden by that view's projection or occlusion.

## Background and ground

For atmospheric-watercolor drawings, transparent, white, or empty source background
normally becomes paper or remains blank. Use sky only when the user explicitly requests
an atmospheric sky that is consistent with the selected style template.

Do not turn an empty backdrop into a road, parking area, vehicle zone, second ground
plane, or invented context. Preserve only paths, platforms, paving, water, and planting
that the corresponding source actually contains.

## People and scale

- Preserve existing people exactly unless their change is explicitly requested.
- A Plan shows people from above; do not evaluate standing height from a Plan body.
- In Elevation, Section, or AXO, compare people only with a same-depth door, railing,
  stair, storey, tree, scale bar, or specified scale rod.
- If no applicable same-depth anchor exists, record human scale as `Unverifiable`.

## Current project profile

The following values apply to the current project inputs from 2026-12-09 and are not
global Skill defaults:

- levels: `B1 -5.00`, `L1 +/-0.00`, `L3 +12.00`, `CANOPY +18.00 / SKYLIGHT`;
- grand stair: `17 m` total drop and `68` risers, nominally `0.25 m` per riser;
- lower court zones: water, lawn, and paving only inside the source footprints;
- side masses, central sunken court, canopy, skylight, and cables must agree where visible;
- the source backgrounds are transparent and should use the drawing-template background;
- the second current source is a `Back` parallel view until a cut plane or section basis
  is supplied; do not call it Section solely because levels or stairs are visible;
- the third current source is a 3D cutaway candidate. It becomes AXO only after its
  projection and camera are confirmed as parallel.

## Required prompt clause

```text
This is one independently generated view in a multi-view design set.
Image 1 is the only design authority for this view's geometry, projection, camera, crop,
levels, annotations, and occlusion. Use later images only as explicitly declared style
references. Preserve this view exactly; do not import layout, geometry, or camera from
another view in the set. Do not add roads, vehicles, ground, context, or hidden section
geometry that Image 1 does not establish.
```

## Acceptance

Run these checks for every view, then once for the set:

- the number of valid outputs equals the number of explicitly requested views;
- no output combines two views;
- each output has the exact dimensions of its own design base;
- each projection and camera matches the individually confirmed source;
- annotations, levels, outlines, openings, levels, and occlusion remain fixed;
- the requested watercolor or photoreal style is visible inside existing architecture,
  not only in the background;
- cross-view spatial facts agree without adding features to a view that does not show them;
- no empty backdrop became ground, road, vehicles, or invented context;
- every view has `Pass`, `Pass with limitations`, or `Fail`.

Set verdict:

```text
Multi-view set: Pass | Pass with limitations | Fail
Requested views:
Passing views:
Failed views:
Unverifiable items:
```
