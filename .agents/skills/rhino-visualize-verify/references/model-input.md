# Rhino and Blender Model Input

Use this route for `.3dm` or `.blend`. The source is read-only. Rendering must produce a real PNG and evidence, not just a promise that a renderer is available.

Under a fixed camera, all recognized modeled content is locked. The staged `.blend` may receive materials, lights, and render/camera settings only. Do not modify modeled geometry, transforms, modeled-object count, or layer relationships. Helper lights/cameras added by the renderer must be named separately. Requests to add, remove, move, scale, rotate, or reshape modeled content require a separate modeling step.

## Verified tools

- Rhino 8.20 is installed at `D:\PS\System\Rhino.exe`.
- Blender 5.3 is installed at `D:\steam\steamapps\common\Blender\blender.exe`.
- `rhino3dm 8.35.0` is embedded for read-only Rhino inspection.
- `import_3dm 0.0.18` is embedded as an isolated Blender extension.
- No Rhino/Blender MCP is required for the core route.

Recheck these paths at execution time. A missing or changed executable blocks 3D rendering.

## Primary route

```text
.3dm
-> rhino3dm: hash, units, layers, materials, views, object counts
-> import_3dm in Blender
-> named Rhino camera
-> pixel-size match to approved base image
-> Workbench/Clay or EEVEE/Scene base PNG
-> existing image-generation and verification workflow
```

```text
.blend
-> open with scripts disabled
-> inspect objects, materials, images, lights, cameras, and render settings
-> selected authored camera
-> base PNG
-> existing image-generation and verification workflow
```

## Preflight

Before execution, record:

- source path and SHA256;
- input type and file size;
- matching `底图清单.txt` entry;
- project version and expected model SHA256;
- selected view, camera name, projection, and target pixel dimensions;
- source unchanged after rendering.
- staged modeled-object count and layer relationships unchanged.

For the current project, the manifest camera for `Perspective.png` matches Rhino view `Perspective`:

```text
location: 508.778311, 571.803651, 432.599939
target:    23.219156, 308.174526, 65.510218
up:       -0.486336, -0.264051, 0.832919
lens:      50 mm
distance:  about 663.3 mm
```

Treat the manifest and the model camera as two evidence sources. If they disagree, stop.

## Commands

Inspect a Rhino model:

```powershell
$py = 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1203-760-0_26.1203.760.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe'
& $py scripts/inspect_rhino3dm.py 'input\model.3dm' --output 'work\model-render\rhino-report.json'
```

Render a base view:

```powershell
$env:PYTHONUTF8 = '1'
& $py scripts/model_to_base.py `
  --input 'input\model.3dm' `
  --base-list '底图清单.txt' `
  --view Perspective `
  --output 'work\model-render\base-perspective.png' `
  --reports 'work\model-render\perspective' `
  --mode auto
```

The orchestrator writes:

```text
rhino-report.json
blender-report.json
model-to-base-report.json
<model>-<view>-<mode>.blend
base-perspective.png
```

`blender-report.json` includes `mesh_objects` with each mesh's exact `rhid`, currently assigned materials, vertex count, and polygon count. Use these IDs for object-level materials. Do not use layer names as semantic mapping.

It aborts when:

- the model hash differs from `底图清单.txt`;
- the requested view has no reliable camera;
- Section is requested without a confirmed clipping plane or camera;
- Blender cannot enable/import `import_3dm`;
- the render fails or produces an empty PNG;
- output dimensions differ from the approved base image;
- the source hash changes.

## Render modes

- `clay`: Blender Workbench, pale single-color geometry. Use for white-model screenshots and structural verification.
- `scene`: imported materials and scene lighting with EEVEE where supported. Use when existing materials matter.
- `auto`: Scene only when named materials and material slots exist; otherwise Clay.
- With `--material-map`: Scene mode is selected and explicit object assignments are applied.

Clay mode is not a PBR render. Scene mode preserves imported material appearance plus explicit object-ID assignments. It cannot recover material assignments omitted from the source or infer them from names, layers, proxy colors, or wireframe density.

## Material assignment

Use [material-assignment.md](material-assignment.md) and an explicit map:

```powershell
& $py scripts/model_to_base.py `
  --input 'input\model.3dm' `
  --base-list '底图清单.txt' `
  --view Perspective `
  --material-map 'work\materials\project-map.json' `
  --output 'work\model-render\material-scene.png' `
  --reports 'work\model-render\material-scene' `
  --mode scene
```

The map targets exact Rhino UUIDs or exact objects from a user-confirmed Blender selection. Missing IDs and conflicting assignments are reported.

## Lighting and render settings

Scene mode supports:

```text
--lighting-preset none|1400-soft-cloud
--sun-strength
--sun-elevation-deg
--sun-azimuth-deg
--world-strength
--world-color
--exposure
--white-balance-temperature
--white-balance-tint
--samples
--no-denoise
```

The `1400-soft-cloud` preset configures a named helper sun, cool sky fill, exposure, white balance, EEVEE/Cycles samples, and Cycles denoising. Helper lights/cameras are appearance objects and do not count as modeled content.

## Orthographic and AXO views

- Plan uses `Top` with parallel/orthographic projection.
- Elevation uses `Front` or a named facade direction with a horizontal parallel camera.
- Section uses a confirmed clipping plane/section camera and is not inferred from another view.
- AXO uses a named imported view or an explicit `--camera`, requires `--axo-confirmed`, and must remain parallel. It is experimental until a project-approved AXO base and validation report exist.

For the atmospheric watercolor template, confirm the source is an approved orthographic/parallel image before image generation. Use [atmospheric-watercolor-ortho.md](atmospheric-watercolor-ortho.md).

## Section views

A camera alone does not define a section. For `Section.png`, require one of:

- a confirmed clipping plane stored in the model;
- a previously authored section camera/geometry;
- an approved `Section.png` image.

Otherwise stop. A live section render also requires `--section-confirmed` plus an explicit `--camera`; do not invent a cut line or camera.

A single perspective never establishes hidden section geometry. When the requested formal output depends on floor slabs, wall thickness, room depth, clear height, foundations, or a cut profile that is not visible, record `Section basis: Pending data` and stop final generation until a cut line, clipping plane, modeled section, approved `Section.png`, or confirmed dimensions are supplied. A visible-surface perspective study may continue only when it does not claim or visibly invent the hidden section; retain the hidden condition as `Unverifiable`.

## After base rendering

1. Compare the base PNG with the approved reference using `compare_views.py`.
2. Confirm camera, crop, silhouette, openings, components, and site relationships.
3. Use the accepted base PNG as the immutable source for `render.py`.
4. Verify the final image against that base PNG.
5. Record the fixed-camera modeling-lock result before accepting the output.

If no image-generation tool or key is available, the base PNG and reports are still valid deliverables, but the final photoreal study is blocked and must be reported as blocked.
