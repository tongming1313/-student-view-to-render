# Object-ID Material Assignment

Use this reference when assigning materials to a staged model. Layer names and object names are never interpreted as material semantics.

## Authority order

1. Existing material slots already assigned in the source scene.
2. Explicit Rhino object IDs (`rhid`) supplied by the user.
3. An explicit Blender selection set exported as exact object identifiers.
4. A user-supplied mask or material-region image with a readable legend.
5. No mapping: retain Clay or mark the model as `未分材质`.

Do not infer glass, stone, wood, paving, water, or vegetation from layer labels, object names, wireframe density, or proxy colors.

## Inspect available IDs

Run a model/base render once, then read the mesh list from `blender-report.json`:

```json
{
  "name": "Object.6378",
  "rhid": "f6e9ae11-0afe-4309-a01a-07191cdf1b4d",
  "materials": [],
  "vertices": 24,
  "polygons": 12
}
```

Rhino object IDs survive `import_3dm` as the custom property `rhid`. Use those IDs, not layer indices. For a `.blend` source, use an explicit selection set; object names inside that selection are identifiers only.

## Material map

Copy [material-map.example.json](../assets/materials/material-map.example.json) and fill exact targets:

```json
{
  "schema_version": 1,
  "preserve_existing": true,
  "fallback_material": null,
  "materials": {
    "MAT_Stone": {
      "base_color": "#C4BEB4",
      "roughness": 0.8,
      "metallic": 0.0
    },
    "MAT_Paving": {
      "base_color": "#D5D0C8",
      "roughness": 0.72,
      "metallic": 0.0
    }
  },
  "assignments": [
    {
      "material": "MAT_Stone",
      "rhino_ids": [
        "f6e9ae11-0afe-4309-a01a-07191cdf1b4d"
      ]
    },
    {
      "material": "MAT_Paving",
      "blender_objects": [
        "Exact object name from a user-confirmed selection set"
      ]
    }
  ]
}
```

Rules:

- `rhino_ids` must be exact UUIDs.
- `blender_objects` must come from an explicit user selection set, not name guessing.
- `preserve_existing: true` keeps existing source materials unless an object is explicitly mapped.
- `fallback_material` is optional. Leave it `null` unless the user explicitly approves a fallback.
- An empty `assignments` list is an error; use Clay or ask for precise object selections.
- One object receiving two different materials is reported as a conflict.

## Mask and region images

A mask can drive image-space material changes when it has a user-confirmed legend. It does not automatically become a 3D material slot. Before assigning a mask to 3D geometry, confirm the projection, selected objects, and mask registration. Otherwise keep the mask as appearance guidance only.

## Run

```powershell
$py = 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1203-760-0_26.1203.760.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe'
& $py scripts/model_to_base.py `
  --input 'input\model.3dm' `
  --base-list '底图清单.txt' `
  --view Perspective `
  --material-map 'work\materials\project-map.json' `
  --output 'work\model-render\material-scene.png' `
  --reports 'work\model-render\material-scene' `
  --mode scene
```

The Blender report records the map hash, assigned objects, missing targets, conflicts, fallback count, material names, and object IDs.

## Verification

- Every user-mapped object exists and has the intended material.
- No object is assigned from layer-name or object-name inference.
- Existing materials are preserved unless explicitly overridden.
- Missing IDs and conflicts are listed.
- Geometry, transforms, modeled-object count, and layer relationships remain unchanged.
- If no material basis exists, output remains Clay and is reported as `未分材质`.
