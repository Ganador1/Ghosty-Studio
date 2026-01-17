"""Knowledge modules for GhostyStudio agents."""

from ghostystudio.knowledge.cinematography import (
    CAMERA_MOVEMENTS,
    COMPOSITION_RULES,
    LENS_GUIDE,
    LIGHTING_STYLES,
    SHOT_TYPES,
)
from ghostystudio.knowledge.emotional_beats import (
    CHARACTER_CONTRADICTION_TEMPLATE,
    EMOTIONAL_SPECIFICITY,
    SCENE_BEAT_PATTERN,
    SENSORY_ANCHORING,
    SUBTEXT_PATTERNS,
    TENSION_CURVES,
    get_emotional_transition,
    get_tension_curve,
)
from ghostystudio.knowledge.ltx2_specs import (
    LTX2_AUDIO_GUIDE,
    LTX2_CAMERA_MOVEMENTS,
    LTX2_CAPABILITIES,
    LTX2_EXAMPLES,
    LTX2_PROMPT_GUIDE,
)
from ghostystudio.knowledge.nanobanana_specs import (
    NANOBANANA_CHARACTER_GUIDE,
    NANOBANANA_EXAMPLES,
    NANOBANANA_PROMPT_STRUCTURE,
)
from ghostystudio.knowledge.storytelling import (
    CHARACTER_ARCHETYPES,
    HEROES_JOURNEY,
    SAVE_THE_CAT,
    THREE_ACT_STRUCTURE,
)

__all__ = [
    "HEROES_JOURNEY",
    "THREE_ACT_STRUCTURE",
    "SAVE_THE_CAT",
    "CHARACTER_ARCHETYPES",
    "SHOT_TYPES",
    "CAMERA_MOVEMENTS",
    "LIGHTING_STYLES",
    "LENS_GUIDE",
    "COMPOSITION_RULES",
    "LTX2_PROMPT_GUIDE",
    "LTX2_CAPABILITIES",
    "LTX2_EXAMPLES",
    "LTX2_CAMERA_MOVEMENTS",
    "LTX2_AUDIO_GUIDE",
    "NANOBANANA_PROMPT_STRUCTURE",
    "NANOBANANA_CHARACTER_GUIDE",
    "NANOBANANA_EXAMPLES",
    "CHARACTER_CONTRADICTION_TEMPLATE",
    "EMOTIONAL_SPECIFICITY",
    "SCENE_BEAT_PATTERN",
    "SENSORY_ANCHORING",
    "SUBTEXT_PATTERNS",
    "TENSION_CURVES",
    "get_emotional_transition",
    "get_tension_curve",
]
