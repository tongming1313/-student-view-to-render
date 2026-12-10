#!/usr/bin/env python3
"""Build a deterministic change-mode and material-upgrade plan for image editing."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


CATEGORIES = ("vegetation", "timber", "paving", "stone", "glass", "metal", "people")
SCENE_ADDITIONS = ("vegetation", "people", "context")
VIEW_TYPES = ("plan", "elevation", "section", "axo", "perspective")
ORTHOGRAPHIC_VIEWS = ("plan", "elevation", "section", "axo")
VIEW_PEOPLE_RANGES = {
    "plan": (3, 6),
    "elevation": (1, 3),
    "section": (0, 0),
    "perspective": (3, 8),
    "axo": (1, 2),
}
VIEW_BACKGROUND_TREE_RANGES = {
    "plan": (0, 0),
    "section": (3, 5),
    "elevation": (5, 7),
    "perspective": (5, 7),
    "axo": (3, 5),
}
STYLE_TEMPLATES = (
    "photoreal",
    "atmospheric-watercolor-ortho",
    "architectural-linewatercolor",
)
ATMOSPHERE_LEVELS = ("none", "subtle", "strong")
WHITE_MODEL_PRESETS = ("14h-enriched", "default")
SCALE_ANCHORS = (
    "none",
    "scale-rod",
    "door",
    "railing",
    "stair",
    "storey",
    "tree",
    "table",
    "stool",
)
SCALE_HEIGHT_DEFAULTS = {
    "scale-rod": 1.8,
    "door": 2.1,
    "railing": 1.05,
    "stair": 0.17,
    "storey": 3.5,
    "tree": 20.0,
    "table": 0.75,
    "stool": 0.45,
}
WEATHER_TERMS = (
    "golden hour",
    "weather",
    "sunny",
    "overcast",
    "rain",
    "snow",
    "fog",
    "night",
    "dusk",
    "morning",
    "midday",
    "黄金时刻",
    "天气",
    "晴",
    "阴天",
    "雨",
    "雪",
    "雾",
    "夜晚",
    "黄昏",
    "清晨",
    "正午",
)
MATERIAL_TERMS = (
    "photoreal",
    "realistic material",
    "material upgrade",
    "upgrade materials",
    "真实材质",
    "材质升级",
    "升级材质",
    "照片级",
    "写实材质",
)
LIGHT_ONLY_TERMS = (
    "lighting only",
    "only lighting",
    "only relight",
    "只改光",
    "只调光",
    "仅改光",
    "仅调光",
    "只调整光线",
)
AMBIGUOUS_TERMS = (
    "make it better",
    "improve it",
    "效果做好",
    "做好一点",
    "优化一下",
    "改善效果",
)
ENVIRONMENT_TERMS = (
    "environment",
    "background",
    "surroundings",
    "tree",
    "trees",
    "foreground plant",
    "context",
    "环境",
    "背景",
    "树",
    "树木",
    "丰富场景",
    "补环境",
    "改成这样的背景",
    "环境参考",
)

CATEGORY_TERMS = {
    "vegetation": ("vegetation", "plant", "tree", "foliage", "植物", "绿化", "树"),
    "timber": ("timber", "wood", "bench", "deck", "木", "椅", "木板"),
    "paving": ("paving", "paver", "铺装", "地坪", "铺地"),
    "stone": ("stone", "masonry", "石材", "毛石", "砌石"),
    "glass": ("glass", "玻璃", "幕墙"),
    "metal": ("metal", "steel", "aluminium", "aluminum", "金属", "钢", "铝"),
    "people": ("people", "person", "人物", "人"),
}

UPGRADE_CLAUSES = {
    "vegetation": (
        "replace flat billboard or proxy foliage with naturally clustered leaves, varied leaf "
        "scale and orientation, subtle translucency and color variation, believable branch and "
        "bark structure; preserve exact canopy outline, trunk position, height, spread, count, "
        "and occlusion"
    ),
    "timber": (
        "replace wallpaper-like wood with continuous outdoor timber boards, grain following each "
        "board, narrow joints, medium roughness, edge wear, and restrained weathering; preserve "
        "bench, step, deck, and furniture geometry exactly"
    ),
    "paving": (
        "preserve the existing paving family and layout; add realistic aggregate, pores, joints, "
        "edge wear, roughness, and reflected-light response without changing outlines or levels"
    ),
    "stone": (
        "preserve the existing stone family and block layout; add natural mineral variation, "
        "joint depth, surface relief, edge wear, and plausible roughness without changing geometry"
    ),
    "glass": (
        "make glass physically transparent and reflective with restrained sky reflection and "
        "interior visibility; keep every frame, mullion, opening, and reflection angle unchanged"
    ),
    "metal": (
        "upgrade metal to a plausible architectural finish with directional brushing or coating, "
        "controlled roughness, edge highlights, and restrained weathering; preserve component shape"
    ),
    "people": (
        "improve only the requested people realism with natural anatomy, clothing, skin, hair, "
        "scale, and ground contact; preserve person count, position, approximate pose, grouping, "
        "scene activity, and occlusion exactly"
    ),
}

QUESTIONS = [
    "只修改光线或天气，还是同时升级材质？",
    "如果升级材质，是升级所有可见风格化材质，还是仅升级指定类别？",
    "需要升级哪些类别：植被、木材、铺装、石材、玻璃、金属、人物？",
]
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def contains_any(text: str, terms: tuple[str, ...]) -> bool:
    lowered = text.casefold()
    return any(term.casefold() in lowered for term in terms)


def detected_categories(text: str) -> list[str]:
    lowered = text.casefold()
    return [
        category
        for category, terms in CATEGORY_TERMS.items()
        if any(term.casefold() in lowered for term in terms)
    ]


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_style_references(paths: list[str]) -> list[dict]:
    records = []
    for raw_path in paths:
        path = Path(raw_path).resolve()
        if not path.is_file():
            raise ValueError(f"style reference not found: {path}")
        if path.suffix.lower() not in IMAGE_EXTENSIONS:
            raise ValueError(f"style reference must be PNG/JPG/JPEG/WebP: {path}")
        records.append({"path": str(path), "sha256": file_sha256(path)})
    return records


def build_style_prompt(
    view_type: str,
    style_references: list[dict],
    section_basis: str,
    scale_anchor: str,
    scale_anchor_height_m: float | None,
) -> str:
    view_clauses = {
        "plan": (
            "strict top orthographic plan, vertical downward camera, no perspective, "
            "preserve North arrow, scale bar, site boundary, path topology, water edge, "
            "building footprint, planting zones, and every tree-trunk position"
        ),
        "elevation": (
            "strict parallel elevation, horizontal sightline, flat shared ground datum, "
            "no street perspective, no convergence, preserve facade outline, openings, "
            "frames, supports, terrain line, and every fixed object"
        ),
        "section": (
            "strict orthographic section using the confirmed cut plane and viewing direction, "
            "preserve the cut line, visible cut faces, ground levels, openings, structure, "
            "and all annotation; never invent hidden cut geometry"
        ),
        "axo": (
            "parallel axonometric projection only, no perspective lens, preserve the supplied "
            "axis orientation, visible faces, footprint, ground platform, and occlusion; "
            "this is an experimental AXO route and requires an approved AXO base"
        ),
    }
    people = {
        "plan": "if adding people, 3-6 low-presence top-view figures",
        "elevation": "if adding people, 1-3 low-presence figures that do not block the facade",
        "section": "do not add people",
        "axo": "if adding people, 1-2 low-presence figures",
    }
    references = ", ".join(record["path"] for record in style_references)
    anchor_clause = (
        f"Use only this existing scale anchor for any person check: {scale_anchor}"
        + (
            f" ({scale_anchor_height_m} m)"
            if scale_anchor_height_m is not None
            else ""
        )
        if scale_anchor != "none"
        else "Do not invent a new scale rod or scale annotation; preserve any existing scale bar"
    )
    return f"""Image 1 is the immutable {view_type} orthographic base and the only authority for
camera, projection, crop, geometry, linework, annotations, and occlusion.
Images after Image 1 are clean style references only: {references}.

Style template: atmospheric-watercolor-ortho.
View rule: {view_clauses[view_type]}.
Section basis: {section_basis}.
Scale rule: {anchor_clause}.
People rule: {people[view_type]}.

Apply only atmospheric watercolor/mist presentation:
- restrained transparent color washes, soft layered pigment, dilute cool-gray mist,
  subtle paper grain, softened hand-painted line edges, and rounded watercolor canopy blobs;
- apply watercolor wash inside every existing building footprint and roof polygon,
  ending at but never crossing its boundary; use restrained warm-gray, pale stone,
  muted blue-gray and limited pale-violet pigment with transparent layered washes,
  paper grain and soft edge bleed;
- watercolor coverage is mandatory on buildings, paving, water and vegetation;
  vegetation-only styling is not completion;
- do not leave major building surfaces as clean white clay, blank flat white,
  grayscale-only shading, or untouched source fills;
- use the references only for palette, wash layering, line weight, mist density,
  canopy abstraction, paper texture, and hand-painted atmosphere;
- do not copy any reference-plan layout, building, tree, label, number, North arrow,
  scale bar, path, furniture, logo, watermark, or annotation into the design.

Locked:
- exact view type, projection, camera, crop, horizon/ground datum, and source pixel dimensions;
- every line, boundary, road/path connection, building footprint, platform edge, opening,
  structure, furniture support, tree-trunk position, planting footprint, cut line, and level;
- locked geometry means position, outline, opening, level and occlusion are fixed;
  it does not mean building fill, pigment, paper texture or surface tone must remain white;
- existing North arrow, scale bar, bilingual labels, dimensions, grid, and other annotations;
- existing people count, position, approximate pose, occlusion, and grouping.

Forbidden:
- photoreal PBR surfaces, golden-hour architectural rendering, perspective street scenes,
  new geometry, inferred hidden sections, altered annotations, fabricated dimensions,
  fake text, invented labels, logos, and watermarks.

The result must read as an atmospheric watercolor orthographic drawing, not a photoreal render.
"""


def build_linewatercolor_prompt(
    view_type: str,
    style_references: list[dict],
    section_basis: str,
    scale_anchor: str,
    scale_anchor_height_m: float | None,
    atmosphere: str,
) -> str:
    view_clauses = {
        "plan": (
            "strict top orthographic plan with vertical downward camera; preserve the "
            "site boundary, North arrow, roads/paths, water, planting, building footprints, "
            "and all annotations"
        ),
        "elevation": (
            "strict parallel elevation with a horizontal sightline and one ground datum; "
            "preserve facade outline, openings, frames, supports, levels, and annotations"
        ),
        "section": (
            "strict orthographic section using the confirmed cut and viewing direction; "
            "preserve the cut line, visible cut faces, structure, levels, and annotations"
        ),
        "axo": (
            "parallel axonometric projection only; preserve the supplied axes, visible "
            "faces, footprint, platform, levels, and occlusion, with no converging lines"
        ),
        "perspective": (
            "preserve the supplied perspective camera, lens character, crop, horizon, "
            "silhouette, openings, levels, and occlusion exactly"
        ),
    }
    atmosphere_clauses = {
        "none": (
            "clean flat color with crisp linework; no mist, wash bloom, paper grain, "
            "atmospheric fade, long shadows, or reflections"
        ),
        "subtle": (
            "very light paper grain, restrained pigment variation, and soft local depth "
            "in recesses; no visible fog bands, long shadows, or softened structure"
        ),
        "strong": (
            "visible dilute cool-gray watercolor wash and restrained mist in background "
            "depth, with stronger paper texture; keep all structure, openings, levels, "
            "annotations, and fixed edges crisp"
        ),
    }
    references = ", ".join(record["path"] for record in style_references)
    anchor_clause = (
        f"Use only this existing scale anchor for any person check: {scale_anchor}"
        + (
            f" ({scale_anchor_height_m} m)"
            if scale_anchor_height_m is not None
            else ""
        )
        if scale_anchor != "none"
        else "Do not invent a scale rod or annotation; preserve any existing scale bar"
    )
    return f"""Image 1 is the immutable {view_type} design base and the only authority for
camera, projection, crop, geometry, object count, levels, annotations, and occlusion.
Images after Image 1 are style references only: {references}.

Style template: architectural-linewatercolor.
View rule: {view_clauses[view_type]}.
Section basis: {section_basis}.
Scale rule: {anchor_clause}.
Atmosphere: {atmosphere}.

Create a refined architectural line-and-wash illustration:
- off-white paper background and fine dark gray-green ink outlines;
- near-white and pale-gray building fills, with horizontal floor bands only where
  the source already shows floors;
- pale mint vegetation with fine branches and grouped leaf marks;
- pale aqua water with sparse line texture;
- pale gray, beige, cream, and mint paving zones;
- fine stone stipple or section hatch only on ground/cut faces already visible in Image 1;
- soft ambient modeling that makes massing, stairs, canopies, and level changes readable,
  without a dramatic sun direction, long shadows, specular response, or interior lighting;
- existing small-scale people, vehicles, lamps, railings, and furniture remain linear,
  restrained, and fixed.

Atmosphere rule: {atmosphere_clauses[atmosphere]}.

Preserve exactly:
- view type, projection, camera, crop, axis orientation, and source pixel dimensions;
- every building and site boundary, floor count, opening, column, stair, canopy, cable,
  railing, water edge, path, planting footprint, tree trunk, fixed object, and occlusion;
- every label, level, dimension, North arrow, scale bar, and annotation;
- existing people and vehicles unless the user explicitly requested their change.

Do not:
- use photoreal PBR, glass reflections, golden-hour lighting, camera blur, or texture maps;
- invent windows, floors, trees, roads, vehicles, people, labels, context, or cut geometry;
- copy the style reference's project layout, architecture, vegetation arrangement,
  annotations, logo, watermark, or UI;
- let washes, hatching, or ambient shading cross or erase fixed source boundaries.

The result must read as a precise architectural line-and-wash illustration, not a
photoreal rendering and not a loose atmospheric sketch.
"""


def build_prompt(
    source_mode: str,
    change_mode: str,
    categories: list[str],
    environment_mode: str,
    scene_additions: list[str],
    environment_reference: str | None,
    scale_anchor: str,
    scale_anchor_height_m: float | None,
    scale_anchor_source: str,
    scale_anchor_metric_proof: bool,
    white_model_preset: str = "14h-enriched",
) -> str:
    scale_clause = f"""

Scale calibration:
- Treat adult height, doors, railings, stair risers, storey heights, mature trees,
  and a temporary 1.8 m scale rod as peer anchors.
- Adults must read as 1.60-1.80 m tall. Door 2.00-2.20 m; railing 1.00-1.10 m;
  stair riser 0.15-0.18 m; storey 3.00-4.00 m.
- Mature background/foreground trees use an 18-22 m visual target, nominal 20 m.
- Requested scale anchor: {scale_anchor}; anchor height: {scale_anchor_height_m} m;
  anchor source: {scale_anchor_source}; metric-proof eligible: {str(scale_anchor_metric_proof).lower()}.
- Keep people and anchor at a similar ground depth for direct pixel comparison. Do not use
  identical pixel heights for near and distant people; maintain perspective-consistent scale.
- A temporary scale rod belongs only in a paired calibration capture. Its clean,
  same-camera capture is the generation source; the rod must not appear in that source
  or the final image. Existing-material sources do not receive an automatic rod.
- Never claim measured absolute scale from a generated or assumed anchor. If no applicable
  anchor is visible, mark human absolute scale unverifiable.

Spatial relationship lock:
- Landscape/mixed order: shoreline, road/path intersections, building/platform
  boundaries, every visible tree trunk, terrain/level relationships.
- Interior/mixed order: exterior walls, openings, column grid, furniture relationships,
  floor/ceiling surfaces.
- Preserve all listed relationships and their occlusion. A single perspective does not
  prove hidden section geometry; never invent a slab, wall thickness, clear height,
  foundation, room depth, or cut profile.
"""
    if source_mode == "white-model":
        preset_clause = ""
        if white_model_preset == "14h-enriched":
            preset_clause = """

Global preset: white-model-14h-enriched.
- Default light remains summer solstice, 14:00, thin high cloud, cool soft daylight,
  gentle sun, and soft-edged shadows; never switch to golden hour unless explicitly requested.
- If the source contains a curved stepped landform made from wave terraces, preserve it
  as one continuous source surface with every terrace count, curve, height, edge, and
  ground contact. It is landform and ground, not a vertical boundary wall, retaining wall,
  raised fascia, enclosed side volume, or wall with a dark inner face.
- Preserve all visible glass, mullions, rails, canopy, stairs, platforms, openings, and
  structural elements exactly.
- Keep only furniture existing in the source. Do not add chairs, tables, glass bays,
  lighting fixtures, or structural masses.
- If the source has people, preserve their count, position, scale, pose, grouping, and
  occlusion. If it has no people, use only the view-specific allowance supplied below
  and keep the principal facade, entrance, stairs, water edge, and circulation readable.
  Place added figures in the middle ground on clear ground, not as oversized foreground
  cutouts.
- For added people, use a same-depth visible table top (nominal 0.75 m) or cylindrical
  stool (nominal 0.45 m) only as a visual proportion anchor. A person must read as
  1.60-1.80 m, never as a giant foreground figure.
- No roads, intersections, parking, vehicles, second ground, or infinite ground.
- A fixed foreground composition may use one pedestrian path, one or two low planting
  beds, and a thin low flush curb. Keep these additions restrained and subordinate to
  the architecture.
- With environment enrichment, foreground planting must form visible layered vegetation
  at the lower and side margins, not a single token shrub. A continuous background tree
  line must sit behind the modeled silhouette without covering it.
"""
        enrichment = ""
        if environment_mode == "enrich":
            reference_clause = (
                f"Environment reference: {environment_reference}. Use it only for sky, lighting, "
                "planting character, ground finish, and atmosphere; do not copy buildings, canopy "
                "structures, furniture, logos, text, or any object into the scene."
                if environment_reference
                else "No environment reference image; use a naturalistic restrained park setting."
            )
            if white_model_preset == "14h-enriched":
                enrichment = f"""

Environment mode: enrich.
Scene additions: {", ".join(scene_additions)}.
Use the fixed foreground template:
- one pedestrian path about 2-3 m wide, entering from a lower corner and following the
  source ground perspective;
- one or two low planting beds about 0.8-1.5 m wide along the path or foreground edge;
- shrubs and grasses should read mainly at 0.3-1.2 m height; any small trees stay at the
  frame edges and must not become a dense forest;
- a thin flush curb up to about 0.10 m may edge the path or bed, but no tall curb, plinth,
  retaining wall, or raised deck;
- the path, beds, and curb may be represented on visible ground surfaces without changing
  the modeled slab outline, elevation, steps, glass, furniture, entrance, or circulation;
- do not cover the building facade, glass elevation, wave terraces, source furniture, or
  primary path connections;
- foreground planting must form a visible layered edge, while the background forms a
  moderate continuous tree layer behind the modeled silhouette.
{reference_clause}
"""
            else:
                enrichment = f"""

Environment mode: enrich.
Scene additions: {", ".join(scene_additions)}.
Add naturalistic mature background trees about 18-22 m tall (nominal 20 m), shrubs, grasses,
lawn, and a layered foreground planting edge. Add one restrained pedestrian path or paving
extension on visible empty ground or along an exterior margin when appropriate. Add restrained
people only when the source has none. The added environment must not cover or alter the modeled
building, platform, steps, glass, structural silhouette, existing planting, circulation, or
site-slab outline and elevation.
Foreground planting must form a visible layered edge rather than one isolated shrub.
Background planting must form a coherent tree layer behind the silhouette.
An added path is a modest surface treatment that follows the visible ground perspective;
it must not become a road, tall curb, raised deck, new slab, or second ground. A thin low
flush edge may be used only when it remains visually subordinate.
If people are added, keep them in the middle ground at credible 1.60-1.80 m scale rather
than oversized foreground cutouts.
{reference_clause}
If the approved empty backdrop remains blank after generation, environment enrichment is a failure.
"""
        else:
            enrichment = "\nEnvironment mode: none. Do not add trees, people, paths, or context.\n"
        return (
            "Treat Image 1 as a white-model or clay source. Preserve its exact camera, crop, "
            "geometry, silhouette, object count, openings, site relationships, and occlusion. "
            "Apply the approved white-model material defaults, lighting preset, and background/"
            "ground rules. Do not infer material families from layer names or object names."
            + preset_clause
            + enrichment
            + scale_clause
        )

    clauses = "\n".join(f"- {UPGRADE_CLAUSES[category]}." for category in categories)
    environment_clause = (
        "Add only the approved vegetation, people, and distant context in originally empty or "
        "backdrop regions. Do not copy buildings, canopy structures, furniture, logos, or text "
        "from the environment reference. Preserve every modeled edge, slab boundary, and occlusion."
        if environment_mode == "enrich"
        else "Do not add trees, people, paths, or new context."
    )
    return f"""Image 1 is the immutable existing-material source and the only authority for camera,
crop, geometry, object count, openings, component positions, and occlusion.

Source mode: existing-material.
Change mode: {change_mode}.
Upgraded categories: {", ".join(categories) if categories else "none"}.
Environment mode: {environment_mode}.
Scene additions: {", ".join(scene_additions) if scene_additions else "none"}.

Preserve every unrequested material family and all fixed modeled content. Do not add, remove,
move, scale, rotate, reshape, or redesign buildings, structures, openings, roads, platforms,
steps, terrain, water edges, vegetation footprints, furniture, fixed objects, or the site slab.

Material upgrade requirements:
{clauses if clauses else "- No material upgrade; change only the approved lighting and atmosphere."}

Environment requirement:
{environment_clause}

Existing people remain fixed in count, position, scale, approximate pose, grouping, scene
activity, and occlusion unless explicitly changed. If the source has no people, add restrained,
view-appropriate entourage without obscuring key geometry.

No flat billboard foliage, no wallpaper wood grain, no material-family substitution, no camera
or crop change, no text, no watermark. Lighting or color grading alone is not completion for any
category listed under Upgraded categories.
""" + scale_clause


def view_people_clause(view_type: str, people_range: tuple[int, int]) -> str:
    low, high = people_range
    if view_type == "section" and high == 0:
        return """

People template:
- Section views contain no people by default.
- Use people only when the user explicitly asks for them and a confirmed section basis exists.
"""
    if view_type == "plan":
        return f"""

People template:
- Add {low}-{high} low-presence people only when the source has none.
- Use true top-view human markers derived from the supplied silhouette atlas activities;
  do not paste side-view silhouettes directly into Plan.
- Adults: 1.60-1.80 m; shoulder width 0.45-0.55 m; body footprint 0.25-0.35 m.
- Scale family members individually; preserve aspect ratio and correct ground contact.
- Keep people away from principal openings, stairs, water edges, path junctions, and labels.
"""
    return f"""

People template:
- Add {low}-{high} restrained people only when the source has none.
- Use the supplied silhouette atlas only as a reference for natural activity and grouping;
  do not copy its symbols, text, or decorative motifs.
- Preserve uniform human proportions: adults 1.60-1.80 m and children 0.90-1.40 m.
- Compare people only with same-depth doors, railings, stairs, storeys, modeled trees, or
  the calibrated 1.80 m scale rod. In Perspective, scale each person for their own depth.
- Do not stretch figures or scale a family as one bitmap. Keep people grounded and clear
  of principal geometry and circulation.
"""


def background_tree_clause(view_type: str, tree_range: tuple[int, int]) -> str:
    low, high = tree_range
    if view_type == "plan":
        return """

Background tree policy:
- Plan adds no new trees.
- Preserve and style only planting footprints and tree positions already present in the Plan.
- Do not invent tree circles, canopy symbols, or a background tree layer.
"""
    if view_type == "section":
        return f"""

Background tree policy:
- This is the sole authorized exception to the general no-new-geometry rule.
- Apply only when the original surroundings are blank and contain no site landscape or built context.
- Add {low}-{high} trees total, entirely behind the cut plane.
- Do not create cut trunks, roots, an invented ground profile, or trees over section poche,
  levels, dimensions, or structural lines.
- Use watercolor/linework treatment when the selected style is watercolor.
"""
    return f"""

Background tree policy:
- This is the sole authorized exception to the general no-new-geometry rule.
- Apply only when the original surroundings are blank and contain no site landscape or built context.
- Add {low}-{high} trees total, distributed across background, middle-ground, and outer margins.
- Vary species and canopy size. Keep the principal facade, entrance, stairs, water edge,
  circulation, labels, levels, and dimensions unobstructed.
- Match each tree's apparent scale to its ground depth; mature trees use an approximately
  18-22 m visual target. Do not create floating trunks or a dense invented forest.
- Use the corresponding watercolor linework/canopy treatment when a watercolor template is selected.
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create a change-mode and material-upgrade plan before image generation."
    )
    parser.add_argument(
        "--source-mode",
        required=True,
        choices=["white-model", "existing-material"],
    )
    parser.add_argument("--request", required=True)
    parser.add_argument(
        "--categories",
        nargs="*",
        choices=CATEGORIES,
        help="Explicit categories. Omit to infer from the request.",
    )
    parser.add_argument(
        "--change-mode",
        choices=[
            "auto",
            "lighting-only",
            "material-upgrade",
            "lighting+material-upgrade",
            "style-render",
        ],
        default="auto",
    )
    parser.add_argument("--view-type", choices=VIEW_TYPES)
    parser.add_argument("--style-template", choices=STYLE_TEMPLATES, default="photoreal")
    parser.add_argument(
        "--atmosphere",
        choices=ATMOSPHERE_LEVELS,
        help=(
            "Atmosphere level for architectural-linewatercolor; defaults to subtle. "
            "Do not use with other style templates."
        ),
    )
    parser.add_argument(
        "--style-reference",
        nargs="*",
        default=[],
        help="Clean, UI-free style reference images; the first design image remains separate.",
    )
    parser.add_argument(
        "--style-reference-approved",
        action="store_true",
        help="Confirm every style reference is clean and contains no chat UI, logo, cursor, or watermark.",
    )
    parser.add_argument(
        "--projection-confirmed",
        action="store_true",
        help="Confirm that the source camera/projection is the approved base view.",
    )
    parser.add_argument(
        "--section-basis",
        choices=["confirmed", "not-required", "pending"],
        default="not-required",
    )
    parser.add_argument(
        "--environment-mode",
        choices=["auto", "none", "enrich"],
        default="auto",
    )
    parser.add_argument(
        "--blank-background",
        action="store_true",
        help="Confirm that the source shows the subject surrounded only by blank or neutral space.",
    )
    parser.add_argument(
        "--white-model-preset",
        choices=WHITE_MODEL_PRESETS,
        help="White-model preset. Omit to use the global 14h-enriched default; choose default to opt out.",
    )
    parser.add_argument(
        "--scene-additions",
        nargs="*",
        choices=SCENE_ADDITIONS,
        help="Allowed visual additions in empty/backdrop regions.",
    )
    parser.add_argument("--environment-reference")
    parser.add_argument(
        "--scale-anchor",
        choices=SCALE_ANCHORS,
        default=None,
        help="Scale reference present or expected in the source.",
    )
    parser.add_argument("--scale-anchor-height-m", type=float)
    parser.add_argument(
        "--scale-anchor-source",
        choices=["modeled-measured", "generated", "assumed"],
        default="modeled-measured",
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    if args.white_model_preset is not None and args.source_mode != "white-model":
        print(
            "ERROR: --white-model-preset is supported only with --source-mode white-model",
            file=sys.stderr,
        )
        return 2

    if (
        args.atmosphere is not None
        and args.style_template != "architectural-linewatercolor"
    ):
        print(
            "ERROR: --atmosphere is supported only by architectural-linewatercolor",
            file=sys.stderr,
        )
        return 2

    try:
        style_references = validate_style_references(args.style_reference)
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    scale_anchor = args.scale_anchor
    scale_anchor_source = args.scale_anchor_source
    if scale_anchor is None:
        if (
            args.source_mode == "white-model"
            and (args.white_model_preset or "14h-enriched") == "14h-enriched"
        ):
            scale_anchor = "table"
            scale_anchor_source = "assumed"
        else:
            scale_anchor = "none"
    scale_anchor_height_m = args.scale_anchor_height_m
    if scale_anchor != "none" and scale_anchor_height_m is None:
        scale_anchor_height_m = SCALE_HEIGHT_DEFAULTS.get(scale_anchor)
    if scale_anchor == "none":
        scale_anchor_height_m = None
    if scale_anchor_height_m is not None and scale_anchor_height_m <= 0:
        print("ERROR: --scale-anchor-height-m must be positive", file=sys.stderr)
        return 2
    scale_anchor_metric_proof = bool(
        scale_anchor != "none" and scale_anchor_source == "modeled-measured"
    )

    if args.environment_reference:
        reference = Path(args.environment_reference).resolve()
        if not reference.is_file():
            print(f"ERROR: environment reference not found: {reference}", file=sys.stderr)
            return 2
        if reference.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            print("ERROR: environment reference must be PNG/JPG/JPEG/WebP", file=sys.stderr)
            return 2
        args.environment_reference = str(reference)

    if args.style_template in {
        "atmospheric-watercolor-ortho",
        "architectural-linewatercolor",
    }:
        if args.view_type is None:
            print(
                f"ERROR: {args.style_template} requires --view-type",
                file=sys.stderr,
            )
            return 2
        if (
            args.style_template == "atmospheric-watercolor-ortho"
            and args.view_type not in ORTHOGRAPHIC_VIEWS
        ):
            print(
                "ERROR: atmospheric-watercolor-ortho supports only plan, elevation, section, or axo",
                file=sys.stderr,
            )
            return 2
        if not args.projection_confirmed:
            print(
                "ERROR: --projection-confirmed is required for the selected style template",
                file=sys.stderr,
            )
            return 2
        if args.view_type == "section" and args.section_basis != "confirmed":
            print(
                "ERROR: Section with a style template requires --section-basis confirmed",
                file=sys.stderr,
            )
            return 2
        if not style_references:
            print(
                f"ERROR: {args.style_template} requires at least one clean --style-reference",
                file=sys.stderr,
            )
            return 2
        if not args.style_reference_approved:
            print(
                "ERROR: --style-reference-approved is required after visually checking every reference",
                file=sys.stderr,
            )
            return 2
        style_anchor = args.scale_anchor or "none"
        style_anchor_height = None
        if style_anchor != "none":
            style_anchor_height = (
                args.scale_anchor_height_m
                if args.scale_anchor_height_m is not None
                else SCALE_HEIGHT_DEFAULTS.get(style_anchor)
            )
        atmosphere = (
            args.atmosphere or "subtle"
            if args.style_template == "architectural-linewatercolor"
            else None
        )
        lighting_mode = (
            "soft-ambient"
            if args.style_template == "architectural-linewatercolor"
            else None
        )
        prompt = (
            build_linewatercolor_prompt(
                args.view_type,
                style_references,
                args.section_basis,
                style_anchor,
                style_anchor_height,
                atmosphere,
            )
            if args.style_template == "architectural-linewatercolor"
            else build_style_prompt(
                args.view_type,
                style_references,
                args.section_basis,
                style_anchor,
                style_anchor_height,
            )
        )
        background_tree_range = (
            VIEW_BACKGROUND_TREE_RANGES[args.view_type]
            if args.blank_background and args.view_type != "plan"
            else (0, 0)
        )
        prompt += background_tree_clause(args.view_type, background_tree_range)
        result = {
            "schema_version": 1,
            "request": args.request,
            "source_mode": args.source_mode,
            "change_mode": "style-render",
            "upgraded_categories": [],
            "environment_mode": (
                "enrich" if background_tree_range != (0, 0) else "none"
            ),
            "scene_additions": (
                ["vegetation"] if background_tree_range != (0, 0) else []
            ),
            "environment_reference": None,
            "view_type": args.view_type,
            "style_template": args.style_template,
            "atmosphere": atmosphere,
            "lighting_mode": lighting_mode,
            "style_references": style_references,
            "style_reference_approved": True,
            "projection_confirmed": True,
            "orthographic_lock": True,
            "annotation_mode": "preserve-existing",
            "view_stability": "experimental" if args.view_type == "axo" else "stable",
            "section_basis": args.section_basis,
            "input_policy": "single-view-design-plus-style-references",
            "required_design_images": 1,
            "view_bundle_required": False,
            "scale_anchor": style_anchor,
            "scale_anchor_height_m": style_anchor_height,
            "scale_anchor_source": args.scale_anchor_source,
            "scale_anchor_metric_proof": bool(
                style_anchor != "none"
                and args.scale_anchor_source == "modeled-measured"
            ),
            "blank_background": args.blank_background,
            "background_tree_policy": "conditional-blank-background",
            "added_background_tree_count_range": [
                background_tree_range[0],
                background_tree_range[1],
            ],
            "status": "ready",
            "questions": [],
            "material_delta_required": False,
            "environment_delta_required": background_tree_range != (0, 0),
            "prompt": prompt,
        }
        text = json.dumps(result, ensure_ascii=False, indent=2)
        if args.output:
            output = args.output.resolve()
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(text + "\n", encoding="utf-8")
        print(text)
        return 0

    if args.source_mode == "white-model":
        white_model_preset = args.white_model_preset or "14h-enriched"
        view_type = args.view_type or "perspective"
        environment_mode = "enrich" if args.environment_mode == "auto" else args.environment_mode
        scene_additions = (
            list(args.scene_additions or SCENE_ADDITIONS)
            if environment_mode == "enrich"
            else []
        )
        people_range = VIEW_PEOPLE_RANGES[view_type]
        background_tree_range = VIEW_BACKGROUND_TREE_RANGES[view_type]
        if people_range == (0, 0):
            scene_additions = [item for item in scene_additions if item != "people"]
        if background_tree_range == (0, 0):
            scene_additions = [item for item in scene_additions if item != "vegetation"]
        prompt = build_prompt(
            "white-model",
            "white-model-defaults",
            [],
            environment_mode,
            scene_additions,
            args.environment_reference,
            scale_anchor,
            scale_anchor_height_m,
            scale_anchor_source,
            scale_anchor_metric_proof,
            white_model_preset,
        ) + view_people_clause(view_type, people_range) + background_tree_clause(
            view_type, background_tree_range
        )
        result = {
            "schema_version": 1,
            "request": args.request,
            "source_mode": "white-model",
            "white_model_preset": white_model_preset,
            "change_mode": "white-model-defaults",
            "upgraded_categories": [],
            "environment_mode": environment_mode,
            "scene_additions": scene_additions,
            "environment_reference": args.environment_reference,
            "foreground_template": (
                "fixed-low-planting-path-v1"
                if white_model_preset == "14h-enriched" and environment_mode == "enrich"
                else "generic-moderate-v1"
                if environment_mode == "enrich"
                else None
            ),
            "view_type": view_type,
            "style_template": args.style_template,
            "style_references": style_references,
            "style_reference_approved": args.style_reference_approved,
            "projection_confirmed": args.projection_confirmed,
            "orthographic_lock": args.view_type in ORTHOGRAPHIC_VIEWS,
            "annotation_mode": "preserve-existing",
            "view_stability": None,
            "section_basis": args.section_basis,
            "input_policy": "auto",
            "required_design_images": 1,
            "view_bundle_required": False,
            "scale_anchor": scale_anchor,
            "scale_anchor_height_m": scale_anchor_height_m,
            "scale_anchor_source": scale_anchor_source,
            "scale_anchor_metric_proof": scale_anchor_metric_proof,
            "status": "ready",
            "questions": [],
            "material_delta_required": False,
            "environment_delta_required": environment_mode == "enrich",
            "people_policy": (
                f"preserve-existing-or-add-{people_range[0]}-{people_range[1]}-when-none"
            ),
            "added_people_count_range": [people_range[0], people_range[1]],
            "people_proportion_policy": "uniform-scale-adult-1.60-1.80-child-0.90-1.40",
            "people_silhouette_reference": "assets/people/people-silhouettes-atlas.png",
            "background_tree_policy": "conditional-blank-background",
            "added_background_tree_count_range": [
                background_tree_range[0],
                background_tree_range[1],
            ],
            "prompt": prompt,
        }
    else:
        categories = list(dict.fromkeys(args.categories or detected_categories(args.request)))
        mode = args.change_mode
        weather = contains_any(args.request, WEATHER_TERMS)
        material_request = contains_any(args.request, MATERIAL_TERMS)
        light_only = contains_any(args.request, LIGHT_ONLY_TERMS)
        ambiguous = contains_any(args.request, AMBIGUOUS_TERMS)
        environment_requested = contains_any(args.request, ENVIRONMENT_TERMS)
        environment_mode = args.environment_mode
        if environment_mode == "auto":
            environment_mode = (
                "enrich" if environment_requested or args.blank_background else "none"
            )
        scene_additions = (
            list(args.scene_additions or SCENE_ADDITIONS)
            if environment_mode == "enrich"
            else []
        )
        view_type = args.view_type or "perspective"
        background_tree_range = (
            VIEW_BACKGROUND_TREE_RANGES[view_type]
            if environment_mode == "enrich"
            else (0, 0)
        )
        if background_tree_range == (0, 0):
            scene_additions = [item for item in scene_additions if item != "vegetation"]

        if mode == "auto":
            if light_only:
                mode = "lighting-only"
            elif material_request:
                mode = "material-upgrade"
            elif weather:
                mode = "lighting+material-upgrade"
            elif categories:
                mode = "material-upgrade"
            else:
                mode = "needs-user-input"

        if mode == "lighting-only":
            categories = []
        elif mode in {"material-upgrade", "lighting+material-upgrade"} and not categories:
            categories = list(CATEGORIES)

        needs_input = mode in {"needs-user-input"} or (
            ambiguous and not light_only and not material_request and not weather and not categories
        )
        if mode == "lighting-only" and environment_mode == "enrich":
            print(
                "ERROR: lighting-only cannot be combined with environment enrichment",
                file=sys.stderr,
            )
            return 2
        status = "needs-user-input" if needs_input else "ready"
        prompt = None
        if not needs_input:
            prompt = build_prompt(
                "existing-material",
                mode,
                categories,
                environment_mode,
                scene_additions,
                args.environment_reference,
                scale_anchor,
                scale_anchor_height_m,
                scale_anchor_source,
                scale_anchor_metric_proof,
                "default",
            ) + background_tree_clause(view_type, background_tree_range)
        result = {
            "schema_version": 1,
            "request": args.request,
            "source_mode": "existing-material",
            "white_model_preset": None,
            "change_mode": "needs-user-input" if needs_input else mode,
            "upgraded_categories": [] if needs_input else categories,
            "environment_mode": "none" if needs_input else environment_mode,
            "scene_additions": [] if needs_input else scene_additions,
            "environment_reference": args.environment_reference,
            "view_type": view_type,
            "style_template": args.style_template,
            "style_references": style_references,
            "style_reference_approved": args.style_reference_approved,
            "projection_confirmed": args.projection_confirmed,
            "orthographic_lock": args.view_type in ORTHOGRAPHIC_VIEWS,
            "annotation_mode": "preserve-existing",
            "view_stability": None,
            "section_basis": args.section_basis,
            "input_policy": "auto",
            "required_design_images": 1,
            "view_bundle_required": False,
            "scale_anchor": scale_anchor,
            "scale_anchor_height_m": scale_anchor_height_m,
            "scale_anchor_source": scale_anchor_source,
            "scale_anchor_metric_proof": scale_anchor_metric_proof,
            "status": status,
            "questions": QUESTIONS if needs_input else [],
            "material_delta_required": bool(
                not needs_input and mode in {"material-upgrade", "lighting+material-upgrade"}
            ),
            "environment_delta_required": bool(
                not needs_input and environment_mode == "enrich"
            ),
            "blank_background": args.blank_background,
            "background_tree_policy": (
                "conditional-blank-background"
                if environment_mode == "enrich"
                else "none"
            ),
            "added_background_tree_count_range": [
                background_tree_range[0],
                background_tree_range[1],
            ],
            "prompt": prompt,
        }

    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        output = args.output.resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 2 if result["status"] == "needs-user-input" else 0


if __name__ == "__main__":
    raise SystemExit(main())
