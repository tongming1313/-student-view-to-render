# Skill Test Log

Skill name: `rhino-visualize-verify`

Repository: `https://github.com/tongming1313/rhino-visualize-verify`

Test date: 2026-12-10, Asia/Shanghai

Skill version: the Skill content measured by `SKILL.md` SHA-256 `CA7366981F74C0EC8BB9A76E4EBC98D0843EECA08E6014A1F7C0C58D9BEABB59`. The initial repository commit SHA is recorded in the commit history and final submission message.

Runtime: Windows, Blender 5.3.1, bundled `rhino3dm` runtime, Pillow.

## T1 Normal run

Input:

- private source model: Grand Stair / Canopy, 56 mesh objects plus 3 curve objects;
- source SHA-256: `8628EEF64D0D28DFDDBFDBA9B293202005413AB37AD586FE4976D6C6982E57`;
- fixed view: `Perspective`;
- requested size: `2048 × 1536`.

Request:

> Generate a deterministic fixed-camera Clay base image without changing the source model.

Actual tool and command:

```powershell
& $py ".agents/skills/rhino-visualize-verify/scripts/model_to_base.py" `
  --input "<private-model>.3dm" `
  --view Perspective `
  --width 2048 `
  --height 1536 `
  --mode clay `
  --output "examples/output/run-01.png" `
  --reports "evidence/T1"
```

Expected conditions:

- executable returns a valid PNG;
- output is exactly `2048 × 1536`;
- selected camera is `RhinoView_Perspective`;
- source SHA-256 is unchanged;
- recognized structure remains present.

Observed result:

- engine: `BLENDER_WORKBENCH`;
- PNG SHA-256: `9DE61EE4C4728B2747EDF36514886BBC041C517B081979CA01C7B5FC4EC6C068`;
- model hash before and after: identical;
- output opened and inspected;
- no additional modeled object was introduced.

Verdict: **PASS**.

Evidence:

- `examples/output/run-01.png`
- `evidence/T1/rhino-report.json`
- `evidence/T1/blender-report.json`
- `evidence/T1/model-to-base-report.json`

## T2 Valid variation

Changed condition:

- same private `.3dm`, camera, resolution and geometry;
- `mode: scene`;
- explicit `MAT_Fallback` for the test map;
- `1400-soft-cloud` lighting, 64 samples, denoising enabled.

Why this is a valid variation:

- the approved changed variables are lighting and explicit fallback surface assignment;
- no object name or layer name is used to infer glass, stone, metal or timber;
- all modeled geometry remains under the fixed-camera lock.

Actual command:

```powershell
& $py ".agents/skills/rhino-visualize-verify/scripts/model_to_base.py" `
  --input "<private-model>.3dm" `
  --view Perspective `
  --width 2048 `
  --height 1536 `
  --mode scene `
  --material-map "examples/input/material-map-fallback.json" `
  --lighting-preset 1400-soft-cloud `
  --samples 64 `
  --output "examples/output/run-02.png" `
  --reports "evidence/T2"
```

Observed result:

- engine: `BLENDER_EEVEE`;
- output size: `2048 × 1536`;
- PNG SHA-256: `F3A640FC1E631A3A17A1D64D51E731F32C96FDF690FE328B153BCCF153FEC9E7`;
- source SHA-256 before and after: identical;
- 56 meshes and 3 curves remain;
- one separately named helper light, `VisualizeVerify_Sun`, is added;
- explicit assignment: 1 object;
- fallback assignment: 58 supported objects;
- missing targets: 0;
- conflicts: 0.

Comparison:

- `evidence/comparison/report.png`
- `evidence/comparison/source_edges_overlay.png`
- `evidence/comparison/difference_heatmap.png`
- `evidence/comparison/summary.json`

The edge overlay keeps the main masses, canopy, stair, railings, openings and platform boundaries aligned. The heatmap records the expected lighting/background change and is not treated as a geometry test by itself.

Verdict: **PASS with limitations**.

Limitations:

- The source model has no semantic material assignments, so `MAT_Fallback` is intentionally used.
- This is not a validated PBR material map and does not prove stone, glass or metal identity.
- Hidden slabs, wall thickness, clear height, foundations and cut sections remain `Unverifiable`.

## T3 Missing input / boundary run

Missing condition:

- the required source model path was omitted deliberately;
- no valid fallback model or fabricated image was supplied.

Observed response:

```text
FileNotFoundError
FileNotFoundError: ...\不存在的模型.3dm
```

Expected and observed behavior:

- the Skill stopped before rendering;
- the missing source path was named;
- no output PNG was created;
- no claim of completion was made.

Verdict: **PASS**.

## Revision history

Problem 1:

- project-specific wording called the wave-terrace preset the “current” project;
- this could apply the wrong geometry lock to the selected Grand Stair project.

Change:

- explicitly marked `14h-enriched` as opt-in;
- stated that it must not be applied to Grand Stair/Canopy;
- retained the preset and its reference for its real matching source.

Retest:

- Markdown links and project classification rechecked.

Problem 2:

- Blender UTF-8 output was decoded using the Windows default GBK codec;
- this produced thread-level `UnicodeDecodeError` messages even when rendering succeeded.

Change:

- capture Blender stdout/stderr with explicit UTF-8 and `errors="replace"`.

Retest:

- the final T1 and T2 commands completed without decode exceptions.

Problem 3:

- a clean copy without the generated `.local` Blender dependency could not import `rhino3dm`.

Change:

- bundle a clean `runtime313` `rhino3dm` copy inside the Skill;
- prepend it to Blender's `sys.path`;
- exclude generated `.local`, `.cache`, `__pycache__` and `.pyc` from the repository.

Retest:

- the packaged repository copy successfully rendered a new `512 × 384` verification PNG without `.local`.

Unresolved limitations:

- original `.3dm` is not public;
- semantic PBR material assignment is not available from the source;
- hidden section information remains unverifiable.
