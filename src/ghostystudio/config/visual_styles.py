"""Visual style presets.

These are short keys users can select from the CLI. Each preset expands to a
consistent style description that gets threaded through the pipeline.

Note: This is about *rendering/look* (realistic/anime/3D/etc.), independent from
whether the story is fictional or fact-based.
"""

from __future__ import annotations

VISUAL_STYLE_PRESETS: dict[str, str] = {
    "cinematic_realistic": (
        "Cinematic realistic look, natural skin and materials, filmic contrast, "
        "subtle grain, motivated lighting, real-world lenses"
    ),
    "anime": (
        "High-quality anime look, clean linework, expressive silhouettes, "
        "cel-shaded lighting, vibrant but controlled palette"
    ),
    "3d_mannequin": (
        "3D render look with faceless mannequin characters (no facial features), "
        "smooth plastic/resin materials, strong rim light, readable silhouettes, "
        "studio-grade global illumination"
    ),
    "lowpoly": (
        "Stylized low-poly 3D render, simple geometry, sharp silhouettes, "
        "flat materials, bold lighting, game-cinematic framing"
    ),
    "claymation": (
        "Stop-motion claymation look, tactile clay textures, soft practical lighting, "
        "slight motion jitter, handmade miniatures"
    ),
    "paper_cutout": (
        "Paper cutout / collage look, layered paper textures, flat shadows, "
        "limited animation feel, graphic composition"
    ),
    "kids_cocomelon": (
        "Kid-friendly 3D animation look for ages 1-5: bright saturated primary colors, "
        "soft high-key lighting, rounded friendly shapes, simple uncluttered backgrounds, "
        "gentle camera movement, safe cheerful tone"
    ),
}


def get_visual_style_preset(key: str | None) -> str | None:
    if not key:
        return None
    return VISUAL_STYLE_PRESETS.get(key)
