# Execution Record

Date: 2026-12-10

Skill: `rhino-visualize-verify`

Source model SHA-256:

```text
8628EEF64D0D28DFDDBFDBA9B293202005413AB37AD586FE4976D6C6982E57
```

## 1. Static preflight

Completed:

- inspected the Rhino model with the bundled `rhino3dm 8.35.0`;
- found 64 source objects: 56 Brep, 3 LineCurve and 5 TextDot;
- found four authored cameras and no source materials;
- confirmed `Perspective` is a perspective camera with a 50 mm lens;
- checked all Markdown relative links: 0 missing;
- compiled the 7 main and 3 Rhino helper Python scripts;
- searched the Skill for secret/token patterns; no credential values were found.

## 2. Packaged-copy runtime test

The repository copy was tested after excluding generated dependency caches. Blender initially reported:

```text
ModuleNotFoundError: No module named 'rhino3dm'
```

The package was corrected by adding a clean `runtime313` dependency directory and adding it to Blender's `sys.path`. A new test from the packaged repository then returned:

```text
Saved: .../staging-T1-runtime313-v2.png
MODEL_RENDER={"mode": "clay", "engine": "BLENDER_WORKBENCH", ...}
```

## 3. T1

Command:

```powershell
model_to_base.py --input <private-model>.3dm --view Perspective `
  --width 2048 --height 1536 --mode clay `
  --output examples/output/run-01.png --reports evidence/T1
```

Actual tool response:

```text
00:04.171 render | Saved: .../examples/output/run-01.png
MODEL_RENDER={"mode": "clay", "engine": "BLENDER_WORKBENCH",
"camera": "RhinoView_Perspective", "resolution": [2048, 1536, 100], ...}
```

Result:

- `run-01.png` opened successfully;
- exact size `2048 × 1536`;
- source model SHA-256 before and after: identical;
- 56 meshes and 3 curves present.

## 4. T2

Command:

```powershell
model_to_base.py --input <private-model>.3dm --view Perspective `
  --width 2048 --height 1536 --mode scene `
  --material-map examples/input/material-map-fallback.json `
  --lighting-preset 1400-soft-cloud --samples 64 `
  --output examples/output/run-02.png --reports evidence/T2
```

Actual tool response:

```text
00:06.390 render | Saved: .../examples/output/run-02.png
MODEL_RENDER={"mode": "scene", "engine": "BLENDER_EEVEE",
"camera": "RhinoView_Perspective", "resolution": [2048, 1536, 100], ...}
```

Result:

- `run-02.png` opened successfully;
- exact size `2048 × 1536`;
- source model SHA-256 before and after: identical;
- explicit fallback assignment: 1 object plus 58 fallback objects;
- missing targets: 0;
- conflicts: 0;
- one helper sun named `VisualizeVerify_Sun`;
- 56 meshes and 3 curves remain.

## 5. Comparison

Command:

```powershell
compare_views.py examples/output/run-01.png examples/output/run-02.png `
  --out-dir evidence/comparison
```

Observed:

```json
{
  "source_size": [2048, 1536],
  "result_size": [2048, 1536],
  "aspect_ratio_delta": 0.0,
  "same_aspect_ratio": true,
  "mean_absolute_difference": 112.516
}
```

The three comparison images were opened and inspected. The fixed structure remains aligned; the mean difference is advisory and mainly records the expected background and lighting change.

## 6. T3

A render command was deliberately run with a nonexistent source path. The Skill raised `FileNotFoundError`, named the missing model, and produced no output file.

## Evidence gate

```text
Input supplied: private Grand Stair .3dm plus public white-model PNGs
Protected relationships: fixed camera; 56 meshes; 3 curves; stair, canopy,
railings, openings, platform, levels and occlusion
Tool actually called: Skill model_to_base.py -> Blender 5.3.1
Tool result: two readable PNGs plus JSON reports
Output paths: examples/output/run-01.png and run-02.png
Opened successfully: yes
Detected drift: none observed in the same-camera structural overlay
Corrective action: UTF-8 log handling, opt-in preset wording, packaged runtime fix
Before/after evidence: evidence/comparison/
Verdict: Pass with limitations
```
