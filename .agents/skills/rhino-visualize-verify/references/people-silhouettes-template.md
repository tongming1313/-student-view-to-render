# People Silhouettes Template

## Source asset

- User reference: [people-silhouettes-atlas.png](../assets/people/people-silhouettes-atlas.png)
- SHA256: `4AB2CDAFEC71455C8D143CFBBE442623819A5439CB172BABE32DC83A246DAEA2`
- Treat this as a visual reference library supplied by the user.

## Use

Use the atlas to choose natural activities and silhouette character: walking,
standing, conversation, commuting, carrying bags or luggage, pushing strollers,
family groups, and weather-appropriate umbrellas.

Do not paste the complete sheet into a drawing. Do not copy decorative symbols,
hearts, romantic staging, exercise or lounging poses, the Eiffel Tower icon, or text.
Do not use the same silhouette repeatedly in one view.

The atlas is mostly side-view silhouettes. For Plan, infer an equivalent top-view
marker representing head, shoulders, feet, and travel direction; never place a
side-view standing silhouette directly in a plan.

## View allowances

| View | No existing people |
|---|---:|
| Plan | 3–6 top-view figures |
| Elevation | 1–3 scaled figures |
| Section | 0 by default; use only on explicit request |
| Perspective | 3–8 depth-correct figures |
| AXO | 1–2 scaled figures |

If the user asks for only the building or a clean drawing, use 0 people.

## Proportion locks

- Adults: 1.60–1.80 m, normal head-to-body proportion about 1:7–1:8.
- Children: 0.90–1.40 m, with proportionally larger heads.
- Plan adult shoulder width: 0.45–0.55 m.
- Plan adult body footprint: 0.25–0.35 m.
- Stroller width: 0.55–0.70 m.
- Hand luggage width: 0.35–0.55 m.
- Preserve original silhouette aspect ratio and scale X/Y equally.
- Scale each family member separately.
- In Perspective, calculate each person for their own ground-plane depth.

## Placement

- Keep figures off the principal facade, entrance, stairs, path junctions, water edge,
  structural supports, annotations, and other key geometry.
- Keep people grounded, with correct shadows and occlusion.
- Place added figures mainly in the middle ground.
- Use umbrellas only in a rainy or wet scene.
- Do not use people as a replacement for modeled geometry or as metric evidence.

## Verification

Record:

```text
People present:
People added:
View-specific allowance:
Silhouette reference used:
Uniform aspect ratio:
Adult/child scale:
Plan footprint check:
Depth-correct perspective check:
Ground contact and occlusion:
Verdict:
```
