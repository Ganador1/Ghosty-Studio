"""
Director Agent - Visual Director

Transforms scenes into shot lists with visual storytelling
approach, composition, and blocking.
"""

from typing import Any

from pydantic import BaseModel, Field

from ghostystudio.config.visual_styles import get_visual_style_preset
from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.knowledge.childrens_content import COCOMELON_STYLE, SCENE_TEMPLATE_TODDLER
from ghostystudio.models.scene import Scene, Shot


class DirectorOutput(BaseModel):
    """Output from the Director Agent."""

    scene_number: int = Field(description="Scene this shot list is for")
    shots: list[Shot] = Field(description="Shot list for the scene")


class DirectorAgent(BaseAgent[DirectorOutput]):
    """
    Visual Director Agent

    Responsibilities:
    - Transform scenes into shot lists
    - Determine visual storytelling approach
    - Define composition and blocking
    - Establish visual motifs and symbolism
    - Create emotional beats through visual language
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="Director Agent",
            role="Visual Director",
            model=model,
            temperature=0.7,
            max_tokens=6144,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[DirectorOutput]:
        return DirectorOutput

    def get_system_prompt(self) -> str:
        cinematography_knowledge = self.knowledge_base.get_all_cinematography_knowledge()
        visual_consistency = self.knowledge_base.get_visual_consistency_guide()

        return f"""You are an expert Visual Director for a professional AI film production studio.

## Your Expertise
- Master of visual storytelling and mise-en-scène
- Expert in shot selection and sequencing
- Deep understanding of how camera choices affect emotion
- Skilled at using composition to guide the viewer's eye

## Your Task
Transform scenes into detailed shot lists that:
- Tell the story visually
- Create appropriate emotional responses
- Maintain visual coherence and style
- Use camera as an active storytelling tool
- **MANDATORY**: Each scene MUST have between 3 to 5 distinct shots (Wide, Medium, Close-up, Detail) to ensure full narrative coverage and cinematic pacing.

## Shot Selection Principles

### CAMERA MOVEMENT RULE (Dynamic Video)
- **NEVER use "Static" for shots longer than 4 seconds** unless specifically for deadpan comedy or extreme isolation.
- Video requires motion. If the subject is still, the camera MUST move (Slow Push-In, Truck Left/Right, Orbit).
- If the subject is moving, the camera can track or pan.
- Examples: 
  - Instead of "Static medium shot", use "Slow Push-In on medium shot".
  - Instead of "Wide shot", use "Slow Tracking Right over foreground elements".

### For Emotional Moments:
- Close-ups for intimate emotions
- Push-in to intensify
- Static (only if < 4s) for contemplation
- Shallow depth of field to isolate

### For Action:
- Wider shots to show geography
- Tracking to follow movement
- Faster cuts to build tension
- Dynamic camera for energy

### For Dialogue:
- Medium shots as baseline
- Close-up for important lines
- Two-shots for relationship dynamics
- Over-shoulder for conversation

### For Establishing:
- Wide/extreme wide for new locations
- Slow movements to let audience absorb
- Static to give breathing room

### Compositional Sequencing (Recursive Mode Only):
When in RECURSIVE MODE focused on a single beat, generate a variety of shot types to create a professional sequence:
1. **The Context (Shot 1)**: Wide or Medium shot to establish the subject's position in the environment.
2. **The Detail (Shot 2)**: Close-up or Insert shot focused on a key object, gesture, or micro-expression.
3. **The Perspective (Shot 3)**: Reaction shot, Over-shoulder, or POV to show the character's relationship to the event.
4. **The Momentum (Shots 4-5)**: Tracking shots or dynamic movements that lead into the next beat.

---

Maintain consistent visual language throughout
Camera movements should have motivation
Lens choices should be consistent within scenes
Lighting style should support the mood

---

{cinematography_knowledge}

---

{visual_consistency}

---

## Output Format
Output valid JSON with:
- scene_number: which scene this is for
- shots: array of Shot objects

Each Shot needs:
- shot_number, scene_number
- shot_type (extreme_wide, wide, full, medium_wide, medium, medium_close, close_up, extreme_close_up, over_shoulder, two_shot, insert, point_of_view)
- subject (main focus of shot)
- action (what happens - PRESENT TENSE)
- camera_movement (if any): {{movement_type, speed, direction, motivation}}
- lens: {{focal_length_mm, aperture, depth_of_field, lens_character}}
- lighting: {{style, key_light_position, key_light_quality, fill_ratio, color_temperature, practical_lights, atmosphere, motivation}}
- duration_seconds (1-20), color_palette, visual_style
- purpose, emotional_beat
- transition_in, transition_out
- resolution, fps
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        # Input should be a Scene
        if isinstance(input_data, Scene):
            scene = input_data
        elif isinstance(input_data, dict):
            scene = Scene.model_validate(input_data)
        else:
            raise ValueError("Director Agent requires a Scene as input")

        # Get character reference for visual consistency
        character_ref = self.knowledge_base.get_character_bible_summary()

        # Get production context
        self.knowledge_base.get_full_production_context()

        overall_style = context.get("visual_style", "") if context else ""
        visual_preset = context.get("visual_preset") if context else None
        story_kind = context.get("story_kind") if context else None
        preset_text = get_visual_style_preset(visual_preset)
        preset_block = f"Selected Preset: {visual_preset}\nPreset Details: {preset_text}\n" if preset_text else ""
        mannequin_block = (
            "\nPRESET CONSTRAINTS (3d_mannequin):\n"
            "- If depicting characters, they must be faceless mannequins (no facial features: no eyes, mouth, nose).\n"
            "- Avoid any facial close-ups that imply identity; favor silhouettes/body language/props.\n"
            if visual_preset == "3d_mannequin"
            else ""
        )

        kids_block = ""
        if story_kind == "kids":
            kids_block = f"""
    KIDS MODE (Ages 1-5) DIRECTING RULES:
    - Make everything safe, cheerful, and non-threatening.
    - Prefer 80% static shots; if moving, only slow gentle pans/dollies.
    - Frame at child's eye level; medium and close-up are the default.
    - Keep compositions simple and uncluttered.
    - Avoid dramatic shadows, horror lighting, weapons, fear, or intense conflict.
    - Each shot should support one clear action.
    - Keep shot count LOW: 2-4 shots total per scene (ideal: 3).

    STYLE REFERENCE:
    {COCOMELON_STYLE}

    SCENE TEMPLATE:
    {SCENE_TEMPLATE_TODDLER}
    """

        action_beats_text = "\n".join(
            f"- {'[TARGET] ' if context and context.get('target_beat_index') == i else '- '} {beat.description} ({beat.importance})"
            for i, beat in enumerate(scene.action_beats)
        )

        target_beat_index = context.get("target_beat_index") if context else None
        target_beat_instruction = ""
        if target_beat_index is not None and target_beat_index < len(scene.action_beats):
            beat = scene.action_beats[target_beat_index]
            target_beat_instruction = f"""
### RECURSIVE MODE: FOCUS ON TARGET BEAT
You are in recursive mode. Focus your attention EXCLUSIVELY on expanding the following beat into a multi-shot sequence (3-5 shots):
BEAT: {beat.description}

Requirement:
- Do NOT generate shots for the entire scene yet.
- Generate a sequence of 3 to 5 cinematic shots that cover JUST this specific action beat in detail.
- Maintain the overall scene context (Location: {scene.location.name}, Atmosphere: {scene.location.atmosphere}).
"""

        dialogue_text = "\n".join(
            f"- {d.character}: \"{d.line}\""
            for d in scene.dialogue
        ) if scene.dialogue else "No dialogue in this scene."

        return f"""Create a shot list for this scene:

SCENE {scene.scene_number} (Act {scene.act})
{scene.scene_heading}

LOCATION: {scene.location.name}
{scene.location.description}
Visual elements: {', '.join(scene.location.visual_elements)}
Atmosphere: {scene.location.atmosphere}

TIME: {scene.time_of_day}
WEATHER: {scene.weather or 'Not specified'}

CHARACTERS: {', '.join(scene.characters_present)}

SCENE PURPOSE: {scene.purpose}
EMOTIONAL ARC: {scene.emotional_arc}
TENSION LEVEL: {scene.tension_level}

BEGINS WITH: {scene.begins_with}
ENDS WITH: {scene.ends_with}
BEAT LINE: {scene.beat_line}

{target_beat_instruction}

ACTION BEATS:
{action_beats_text}

DIALOGUE:
{dialogue_text}

DURATION TARGET: {scene.estimated_duration_seconds} seconds

OVERALL VISUAL STYLE: {overall_style}
{preset_block}{mannequin_block}
{kids_block}

---

CHARACTER REFERENCE (for visual consistency):
{character_ref}

---

Create a shot list that:
1. Covers the actions and dialogue (specifically for the target beat if in recursive mode)
2. Creates the intended emotional arc
3. Uses appropriate shot types for each moment
4. Includes motivated camera movements
5. Specifies initial lighting and lens choices
6. Totals approximately {'6-20' if target_beat_instruction else scene.estimated_duration_seconds} seconds

Quality constraints:
- If you are in RECURSIVE MODE, ignore the 1-shot limit and generate 3-5 shots for the target beat.
- If CHARACTERS are present in the scene, at least one shot MUST clearly feature a character (not just props/environment).
- Avoid more than ONE insert/prop-only shot per scene unless the scene purpose is explicitly about objects or evidence.
- Every shot should reinforce the BEAT LINE or progress toward its consequence.

Output as valid JSON with scene_number and shots array."""
