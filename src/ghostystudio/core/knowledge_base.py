"""
Unified Knowledge Base for all agents.

Provides centralized access to:
- Storytelling theory (Hero's Journey, 3-Act, Save the Cat)
- Cinematography reference (shots, lighting, camera)
- LTX-2 prompt specifications
- Dynamic character bible (updated during production)
"""

from typing import Any

from pydantic import BaseModel

from ghostystudio.knowledge.cinematography import (
    CAMERA_MOVEMENTS,
    COLOR_MOOD_MAPPING,
    COMPOSITION_RULES,
    EMOTION_CAMERA_MAPPING,
    LENS_GUIDE,
    LIGHTING_STYLES,
    SHOT_TYPES,
    TRANSITION_TYPES,
)
from ghostystudio.knowledge.emotional_beats import (
    CHARACTER_CONTRADICTION_TEMPLATE,
    EMOTIONAL_SPECIFICITY,
    SCENE_BEAT_PATTERN,
    SENSORY_ANCHORING,
    SUBTEXT_PATTERNS,
)
from ghostystudio.knowledge.ltx2_specs import (
    LTX2_AUDIO_GUIDE,
    LTX2_CAMERA_MOVEMENTS,
    LTX2_CAPABILITIES,
    LTX2_EXAMPLES,
    LTX2_I2V_GUIDE,
    LTX2_KEYFRAME_GUIDE,
    LTX2_MAGIC_KEYWORDS,
    LTX2_NEGATIVE_DEFAULTS,
    LTX2_PROMPT_GUIDE,
)
from ghostystudio.knowledge.nanobanana_specs import (
    NANOBANANA_CHARACTER_GUIDE,
    NANOBANANA_CHECKLIST,
    NANOBANANA_EXAMPLES,
    NANOBANANA_NEGATIVE_PROMPTS,
    NANOBANANA_PROMPT_STRUCTURE,
    NANOBANANA_STYLES,
)
from ghostystudio.knowledge.storytelling import (
    CHARACTER_ARCHETYPES,
    DAN_HARMON_CIRCLE,
    HEROES_JOURNEY,
    SAVE_THE_CAT,
    THREE_ACT_STRUCTURE,
)
from ghostystudio.knowledge.storytelling_advanced import (
    FICHTEAN_CURVE,
    SEVEN_POINT_STRUCTURE,
)
from ghostystudio.knowledge.visual_consistency import (
    EMOTIONAL_LIGHTING_DICT,
    VISUAL_CONSISTENCY_GUIDE,
)


class CharacterEntry(BaseModel):
    """A character in the production's bible."""

    name: str
    role: str
    physical_description: str
    costume: str
    personality_traits: list[str]
    motivation: str
    arc: str
    voice_style: str


class SceneEntry(BaseModel):
    """A scene registered for consistency tracking."""

    scene_number: int
    location: str
    time_of_day: str
    characters_present: list[str]
    lighting_established: str | None = None
    weather: str | None = None


class KnowledgeBase:
    """
    Centralized knowledge system for all agents.

    Provides:
    - Static knowledge (storytelling theory, cinematography)
    - Dynamic state (character bible, scene registry)
    - Query methods for agents to access relevant information
    """

    def __init__(self) -> None:
        # Dynamic state - updated during production
        self._character_bible: dict[str, CharacterEntry] = {}
        self._scene_registry: dict[int, SceneEntry] = {}
        self._world_building: dict[str, Any] = {}
        self._production_notes: list[str] = []

    # ========================
    # Storytelling Knowledge
    # ========================

    def get_story_structure(self, structure_type: str) -> str:
        """Get storytelling structure theory."""
        structures = {
            "heroes_journey": HEROES_JOURNEY,
            "three_act": THREE_ACT_STRUCTURE,
            "save_the_cat": SAVE_THE_CAT,
            "harmon_circle": DAN_HARMON_CIRCLE,
            "fichtean": FICHTEAN_CURVE,
            "seven_point": SEVEN_POINT_STRUCTURE,
        }
        return structures.get(structure_type, THREE_ACT_STRUCTURE)

    def get_character_archetypes(self) -> str:
        """Get character archetype reference."""
        return CHARACTER_ARCHETYPES

    def get_all_storytelling_knowledge(self) -> str:
        """Get all storytelling theory for writer agent."""
        return f"""
# STORYTELLING THEORY REFERENCE

{HEROES_JOURNEY}

---

{THREE_ACT_STRUCTURE}

---

{SAVE_THE_CAT}

---

{DAN_HARMON_CIRCLE}

---

{FICHTEAN_CURVE}

---

{SEVEN_POINT_STRUCTURE}

---

{CHARACTER_ARCHETYPES}

---

# EMOTIONAL DEPTH REFERENCE

{EMOTIONAL_SPECIFICITY}

---

{SCENE_BEAT_PATTERN}

---

{SENSORY_ANCHORING}

---

{SUBTEXT_PATTERNS}

---

{CHARACTER_CONTRADICTION_TEMPLATE}
"""

    # ========================
    # Cinematography Knowledge
    # ========================

    def get_shot_types(self) -> dict[str, str]:
        """Get shot type reference."""
        return SHOT_TYPES

    def get_camera_movements(self) -> dict[str, str]:
        """Get camera movement reference."""
        return CAMERA_MOVEMENTS

    def get_lighting_styles(self) -> dict[str, str]:
        """Get lighting style reference."""
        return LIGHTING_STYLES

    def get_emotional_lighting(self) -> dict[str, str]:
        """Get emotional lighting dictionary."""
        return EMOTIONAL_LIGHTING_DICT


    def get_lens_guide(self) -> str:
        """Get lens selection guide."""
        return LENS_GUIDE

    def get_composition_rules(self) -> str:
        """Get composition rules."""
        return COMPOSITION_RULES

    def get_all_cinematography_knowledge(self) -> str:
        """Get all cinematography reference for director/DP agents."""
        shot_types_str = "\n".join(f"- **{k}**: {v}" for k, v in SHOT_TYPES.items())
        movements_str = "\n".join(f"- **{k}**: {v}" for k, v in CAMERA_MOVEMENTS.items())
        lighting_str = "\n".join(f"- **{k}**: {v}" for k, v in LIGHTING_STYLES.items())
        emo_lighting_str = "\n".join(f"- **{k}**: {v}" for k, v in EMOTIONAL_LIGHTING_DICT.items())

        # Format emotion-camera mapping
        emo_camera_str = ""
        for emotion, rec in EMOTION_CAMERA_MAPPING.items():
            emo_camera_str += f"\n### {emotion.upper()}\n"
            emo_camera_str += f"- Shot types: {', '.join(rec['shot_types'])}\n"
            emo_camera_str += f"- Movements: {', '.join(rec['movements'])}\n"
            emo_camera_str += f"- Lens: {rec['lens']}\n"
            emo_camera_str += f"- Lighting: {rec['lighting']}\n"
            emo_camera_str += f"- Framing: {rec['frame']}\n"

        transitions_str = "\n".join(f"- **{k}**: {v}" for k, v in TRANSITION_TYPES.items())

        return f"""
# CINEMATOGRAPHY REFERENCE

## Shot Types
{shot_types_str}

## Camera Movements
{movements_str}

## Lighting Styles
{lighting_str}

## Emotional Lighting (Advanced)
{emo_lighting_str}

## Lens Selection
{LENS_GUIDE}

## Composition
{COMPOSITION_RULES}

---

# EMOTION-CAMERA MAPPING (Use for automatic camera selection)
{emo_camera_str}

---

{COLOR_MOOD_MAPPING}

---

## Transition Types
{transitions_str}
"""

    # ========================
    # LTX-2 Knowledge
    # ========================

    def get_ltx2_prompt_guide(self) -> str:
        """Get LTX-2 prompt specifications."""
        return LTX2_PROMPT_GUIDE

    def get_ltx2_capabilities(self) -> str:
        """Get LTX-2 model capabilities."""
        return LTX2_CAPABILITIES

    def get_prompt_examples(self) -> list[dict]:
        """Get example LTX-2 prompts."""
        return LTX2_EXAMPLES

    def get_ltx2_camera_guide(self) -> str:
        """Get LTX-2 camera movement vocabulary."""
        return LTX2_CAMERA_MOVEMENTS

    def get_ltx2_audio_guide(self) -> str:
        """Get LTX-2 audio sync guide."""
        return LTX2_AUDIO_GUIDE

    def get_ltx2_i2v_guide(self) -> str:
        """Get LTX-2 image-to-video guide."""
        return LTX2_I2V_GUIDE

    def get_ltx2_keyframe_guide(self) -> str:
        """Get LTX-2 keyframe control guide."""
        return LTX2_KEYFRAME_GUIDE

    def get_ltx2_negative_default(self) -> str:
        """Get default LTX-2 negative prompt."""
        return LTX2_NEGATIVE_DEFAULTS

    def get_all_ltx2_knowledge(self) -> str:
        """Get all LTX-2 v2 specifications for prompt engineer."""
        examples_str = "\n\n".join(f"**{ex['name']}:**\n{ex['prompt']}" for ex in LTX2_EXAMPLES)

        return f"""
# LTX-2 VIDEO GENERATION SPECIFICATIONS (v2)

{LTX2_CAPABILITIES}

---

{LTX2_PROMPT_GUIDE}

---

{LTX2_CAMERA_MOVEMENTS}

---

{LTX2_AUDIO_GUIDE}

---

{LTX2_MAGIC_KEYWORDS}

---

## Complete Examples

{examples_str}
"""

    # ========================
    # Nano Banana (Image) Knowledge
    # ========================

    def get_nanobanana_structure(self) -> str:
        """Get Nano Banana prompt structure guide."""
        return NANOBANANA_PROMPT_STRUCTURE

    def get_nanobanana_character_guide(self) -> str:
        """Get Nano Banana character consistency guide."""
        return NANOBANANA_CHARACTER_GUIDE

    def get_nanobanana_negative(self) -> str:
        """Get Nano Banana negative prompt defaults."""
        return NANOBANANA_NEGATIVE_PROMPTS

    def get_nanobanana_styles(self) -> str:
        """Get Nano Banana style modifiers."""
        return NANOBANANA_STYLES

    def get_all_image_prompt_knowledge(self) -> str:
        """Get all image generation specifications for prompt engineer."""
        examples_str = "\n\n".join(f"**{ex['name']}:**\n{ex['prompt']}" for ex in NANOBANANA_EXAMPLES)

        return f"""
# IMAGE GENERATION PROMPTING (Nano Banana / SDXL / Flux)

{NANOBANANA_PROMPT_STRUCTURE}

---

{NANOBANANA_CHARACTER_GUIDE}

---

{NANOBANANA_STYLES}

---

{NANOBANANA_CHECKLIST}

---

## Complete Examples

{examples_str}
"""

    # ========================
    # Dynamic State - Character Bible
    # ========================

    def add_character(self, character: CharacterEntry) -> None:
        """Add or update a character in the bible."""
        self._character_bible[character.name] = character

    def get_character(self, name: str) -> CharacterEntry | None:
        """Get a character from the bible."""
        return self._character_bible.get(name)

    def get_all_characters(self) -> list[CharacterEntry]:
        """Get all characters in the bible."""
        return list(self._character_bible.values())

    def get_character_bible_summary(self) -> str:
        """Get formatted character bible for prompt inclusion."""
        if not self._character_bible:
            return "No characters defined yet."

        lines = ["# CHARACTER BIBLE\n"]
        for char in self._character_bible.values():
            lines.append(f"""
## {char.name} ({char.role})

**Physical Description:** {char.physical_description}
**Costume:** {char.costume}
**Personality:** {', '.join(char.personality_traits)}
**Motivation:** {char.motivation}
**Arc:** {char.arc}
**Voice/Speech:** {char.voice_style}
""")
        return "\n".join(lines)

    # ========================
    # Dynamic State - Scene Registry
    # ========================

    def register_scene(self, scene: SceneEntry) -> None:
        """Register a scene for consistency tracking."""
        self._scene_registry[scene.scene_number] = scene

    def get_scene(self, scene_number: int) -> SceneEntry | None:
        """Get a registered scene."""
        return self._scene_registry.get(scene_number)

    def get_scene_registry_summary(self) -> str:
        """Get scene registry for consistency checking."""
        if not self._scene_registry:
            return "No scenes registered yet."

        lines = ["# SCENE REGISTRY\n"]
        for scene in sorted(self._scene_registry.values(), key=lambda s: s.scene_number):
            lines.append(f"""
## Scene {scene.scene_number}
- **Location:** {scene.location}
- **Time:** {scene.time_of_day}
- **Characters:** {', '.join(scene.characters_present)}
- **Lighting:** {scene.lighting_established or 'TBD'}
- **Weather:** {scene.weather or 'N/A'}
""")
        return "\n".join(lines)

    # ========================
    # World Building
    # ========================

    def set_world_element(self, key: str, value: Any) -> None:
        """Set a world-building element."""
        self._world_building[key] = value

    def get_world_element(self, key: str) -> Any:
        """Get a world-building element."""
        return self._world_building.get(key)

    def get_world_summary(self) -> str:
        """Get world-building summary."""
        if not self._world_building:
            return "No world-building elements defined."

        lines = ["# WORLD BUILDING\n"]
        for key, value in self._world_building.items():
            lines.append(f"**{key}:** {value}")
        return "\n".join(lines)

    # ========================
    # Production Notes
    # ========================

    def add_production_note(self, note: str) -> None:
        """Add a production note."""
        self._production_notes.append(note)

    def get_production_notes(self) -> list[str]:
        """Get all production notes."""
        return self._production_notes

    # ========================
    # Visual Consistency
    # ========================

    def get_visual_consistency_guide(self) -> str:
        """Get visual consistency guidelines."""
        return VISUAL_CONSISTENCY_GUIDE


    # ========================
    # Full Context for Agents
    # ========================

    def get_full_production_context(self) -> str:
        """Get complete production context for consistency checking."""
        return f"""
{self.get_character_bible_summary()}

---

{self.get_scene_registry_summary()}

---

{self.get_world_summary()}
"""

    def reset(self) -> None:
        """Reset all dynamic state for new production."""
        self._character_bible = {}
        self._scene_registry = {}
        self._world_building = {}
        self._production_notes = []
