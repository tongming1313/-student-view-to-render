# Human Scale Check

Use this check when people are present or added and the image contains a measurable architectural or landscape anchor.

## Default anchors

All anchors are peers. A missing anchor is `Not applicable`; it does not invalidate the others or make the whole scale check pass.

| Anchor | Typical height |
|---|---:|
| Adult | 1.60–1.80 m |
| Door | 2.00–2.20 m |
| Railing | 1.00–1.10 m |
| Single stair riser | 0.15–0.18 m |
| Storey height | 3.00–4.00 m |
| Mature tree | about 18–22 m; nominal 20 m |
| Temporary scale rod | 1.80 m |
| Round table top, project default | 0.75 m nominal |
| Cylindrical stool, project default | 0.45 m nominal |

AI-generated trees are scale targets, not measured anchors. Only existing Rhino geometry with a measured/modeled height can establish absolute metric scale.

## Conditions

- Compare a person and anchor at similar ground depth and perspective.
- For different depths, use a perspective-corrected Rhino projection; do not compare raw pixel heights.
- When no tree exists, record `Tree scale: Pass / Not applicable` and continue checking doors, railings, stairs, storeys, or scale rods.
- When no applicable anchor exists, record human absolute scale as `Unverifiable`.
- If the person is above one storey/door or below half a railing, fail the scale check.
- Feet must contact the intended ground plane.

## Assisted measurement

```powershell
$py = 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1203-760-0_26.1203.760.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe'
& $py scripts/scale_check.py `
  --person-top 120 --person-bottom 300 `
  --anchor-name door --anchor-top 90 --anchor-bottom 330 `
  --anchor-height-m 2.1 --anchor-source modeled-measured --same-depth `
  --output '检查结果\scale.json'
```

The script returns `Pass`, `Fail`, or `Unverifiable`. Generated or assumed anchors are never treated as metric proof.

## Generation-prompt injection

`image_edit_plan.py` records `scale_anchor`, `scale_anchor_height_m`, `scale_anchor_source`, and `scale_anchor_metric_proof`, then writes the scale contract into the image prompt:

- white model defaults to a 1.8 m temporary scale rod;
- live Rhino white-model runs use a paired calibration PNG with a temporary rod and a clean generation PNG from the same camera;
- existing-material input never receives an automatic rod and defaults to no anchor unless explicitly supplied;
- adults, doors, railings, stairs, storeys, trees, and rods are peer anchors;
- a temporary rod is used only in the calibration PNG and never appears in the clean source or final image;
- one rod does not calibrate people at different depths without perspective correction;
- generated or assumed anchors cannot establish absolute metric scale.

For the live two-pass capture, measure between the circle centers at the rod base and top in `calibration.png`. The clean PNG must use the same camera and dimensions. A person compared directly with a rod must share a comparable ground depth.

Recommended flags:

```powershell
--scale-anchor scale-rod --scale-anchor-height-m 1.8 --scale-anchor-source modeled-measured
```

## Report

```text
People present:
Applicable anchors:
Missing anchors:
Person pixel height:
Anchor pixel height and real height:
Same-depth or perspective correction:
Estimated person height:
Tree scale: Pass | Not applicable | Fail | Unverifiable
Human scale: Pass | Fail | Unverifiable
```
