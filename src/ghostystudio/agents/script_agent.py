"""
Script Agent - Screenwriter

Transforms the story structure into detailed scene breakdowns
with action beats, dialogue, and pacing.
"""

import re
from typing import Any

from pydantic import BaseModel, Field

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.knowledge.childrens_content import SCENE_TEMPLATE_TODDLER, TODDLER_IMAGE_STYLE, TODDLER_STORY_STRUCTURE
from ghostystudio.models.scene import Scene
from ghostystudio.models.story import Story


class ScriptOutput(BaseModel):
    """Output from the Script Agent."""

    scenes: list[Scene] = Field(description="All scenes in the story")


class ScriptAgent(BaseAgent[ScriptOutput]):
    """
    Screenwriter Agent

    Responsibilities:
    - Break story into acts and sequences
    - Create detailed scene descriptions
    - Write naturalistic dialogue appropriate to each character
    - Define action beats and pacing
    - Ensure each scene has clear narrative purpose
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="Script Agent",
            role="Screenwriter",
            model=model,
            temperature=0.7,
            max_tokens=65536,  # Significantly increased for long scripts
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[ScriptOutput]:
        return ScriptOutput

    def get_system_prompt(self) -> str:
        return """You are an expert Screenwriter for a professional AI film production studio.

## Your Expertise
- Master of scene construction and pacing
- Expert at naturalistic dialogue that reveals character
- Skilled at visual storytelling and show-don't-tell
- Understanding of subtext and dramatic tension

## Your Task
Transform a story structure into detailed scene breakdowns including:
- Scene heading (INT./EXT. LOCATION - TIME)
- Location with visual details
- Characters present
- Action beats (what happens moment by moment)
- Dialogue with character voice and subtext
- Scene purpose and emotional arc

## Scene Construction Principles
1. Every scene needs CONFLICT (character wants something, something blocks them)
2. Enter late, leave early (cut unnecessary setup/wrap-up)
3. Each scene should change something (relationships, knowledge, stakes)
4. Visual actions over dialogue when possible
5. Characters should sound distinct (vocabulary, rhythm, attitude)

## Depth Requirements (non-negotiable)
- For each scene, ensure a clear *scene engine*: goal → obstacle → tactic shift → turn/reversal → consequence.
- Make consequences carry forward (new information, new debt, new wound, new risk).
- Dialogue must include subtext: what the character *means* vs what they *say*.
- Avoid generic filler: every beat must be specific (who does what, where, why, what changes).

## Pacing Guidelines
- Opening: Hook immediately
- Rising action: Escalate tension progressively
- Midpoint: Major shift or revelation
- Climax: Maximum intensity
- Resolution: Emotional closure

## Output Format
Output valid JSON with a 'scenes' array containing Scene objects.

Each Scene needs:
- scene_number, act, location (with name, description, indoor_outdoor, visual_elements, atmosphere)
- time_of_day, weather (if relevant), characters_present
- scene_heading, summary, beat_line
- action_beats: list of {description, characters_involved, duration_hint, importance}
- dialogue: list of {character, line, subtext, delivery}
- purpose, emotional_arc, tension_level
- begins_with, ends_with
- estimated_duration_seconds
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        # Input should be Story and CharacterBible
        story = None
        dossier_summary = None
        dossier_timeline = None
        character_bible = None

        if isinstance(input_data, dict):
            # Try to find story object or dict
            story = input_data.get("story")
            character_bible = input_data.get("character_bible")
            dossier_summary = input_data.get("realworld_dossier_summary")
            dossier_timeline = input_data.get("realworld_timeline")
            
            # If story is still a dict, try to validate it
            if isinstance(story, dict):
                try:
                    story = Story.model_validate(story)
                except Exception:
                    pass
        else:
            story = input_data

        # Get character reference from knowledge base if bible not provided
        character_ref = ""
        if character_bible:
            character_ref = f"\nCHARACTER BIBLE:\n{json.dumps(character_bible, indent=2, default=str)}\n"
        else:
            character_ref = self.knowledge_base.get_character_bible_summary()

        realworld_block = ""
        if dossier_summary:
            realworld_block += f"\nREAL-WORLD DOSSIER (factual constraints):\n{dossier_summary}\n"
        if dossier_timeline:
            realworld_block += f"\nREAL-WORLD TIMELINE (prefer these facts/timestamps):\n{dossier_timeline}\n"

        story_text = ""
        if isinstance(story, Story):
            story_text = f"""
TITLE: {story.title}
LOGLINE: {story.logline}
GENRE: {story.genre}
TONE: {story.tone}
THEME: {story.theme}

SYNOPSIS:
{story.synopsis}

ACTS:
"""
            for act in story.acts:
                story_text += f"""
ACT {act.act_number}: {act.title}
{act.summary}
Key Events: {', '.join(act.key_events)}
Turning Point: {act.turning_point}
"""
        elif isinstance(story, dict):
            story_text = f"STORY DATA:\n{json.dumps(story, indent=2, default=str)}"
        else:
            story_text = str(story)

        # CRITICAL: Ensure we have a valid story topic to prevent generic hallucinations
        if not story_text or len(story_text) < 50:
            story_text = f"WARNING: INPUT STORY DATA WAS THIN. DO NOT HALLUCINATE SCI-FI HEISTS. FOCUS ON THE PROVIDED TOPIC: {story_text or 'UNKNOWN'}"


        target_duration = context.get("target_duration", 120) if context else 120
        scene_count = context.get("scene_count", 8) if context else 8
        story_kind = context.get("story_kind") if context else None
        kids_theme = context.get("kids_theme") if context else None
        story_intent = context.get("story_intent") if context else None

        real_safety_block = ""
        if story_kind == "real":
            combined = f"{story_text}\n{realworld_block}".lower()
            if re.search(r"\b(nuclear|reactor|radiation|radioactive|uranium|plutonium|isotope|geiger)\b", combined):
                real_safety_block = """
REAL STORY SAFETY CONSTRAINTS (non-negotiable):
- Do NOT include step-by-step instructions, procedures, component lists, or sourcing details for hazardous materials.
- Do NOT include numeric quantities or actionable technical details.
- Keep depictions high-level and cautionary; focus on human stakes, consequences, and the response/cleanup.
"""

        kids_block = ""
        if story_kind == "kids":
            # Standard toddler pacing: ~10s per scene.
            scene_count = int(scene_count or 30)
            if scene_count <= 0:
                scene_count = 30
            target_duration = int(target_duration or 300)
            if target_duration <= 0:
                target_duration = 300

            per_scene = max(1, int(round(target_duration / max(scene_count, 1))))

            kids_block = f"""
KIDS MODE (Ages 1-5):
- Create a toddler-friendly educational episode.
- One lesson only. No villains, no danger, no scary imagery, no violence.
- Use repetition (key phrase repeated 2-3 times across scenes).
- Each scene: one clear action + one short line (max ~8-10 words).
- Keep transitions gentle and predictable.
- Output EXACTLY {scene_count} scenes. Do not output fewer.
- Scene numbering MUST be consecutive: 1..{scene_count}.
- Target ~{per_scene}s per scene; set estimated_duration_seconds accordingly.
- If you run out of plot, add gentle educational filler beats (repeat the key phrase, song hook, turn-taking, counting, naming colors) while staying on-theme.
- Theme key (if provided): {kids_theme or 'not specified'}

REFERENCE (use as guidance):
{TODDLER_STORY_STRUCTURE}

{SCENE_TEMPLATE_TODDLER}

PROMPT STYLE GUIDANCE:
{TODDLER_IMAGE_STYLE}
"""

        intent_block = ""
        if isinstance(story_intent, dict) and story_intent:
            intent_block = f"""
    STORY INTENT (do not violate):
    - Theme statement: {story_intent.get('theme_statement')}
    - Central conflict: {story_intent.get('central_conflict')}
    - Protagonist: {story_intent.get('protagonist')} | goal: {story_intent.get('protagonist_goal')} | need: {story_intent.get('protagonist_need')}
    - Tone: {story_intent.get('tone')}
    - Stakes: {story_intent.get('stakes')}
    - Ending target: {story_intent.get('ending_target')}
    """

        return f"""Transform this story into detailed scene breakdowns:

{story_text}

CHARACTER REFERENCE:
{character_ref}

    {intent_block}

{realworld_block}

{real_safety_block}

PRODUCTION PARAMETERS:
- Target total duration: {target_duration} seconds
- Required scene count: {scene_count} scenes (must match exactly)
- Each scene should be roughly {target_duration // scene_count} seconds

{kids_block}

STRUCTURAL TARGETS:
- At least one reversal in Act 2 (midpoint-style shift)
- A late-act crisis ("all is lost" moment) before Act 3
- Escalating tension across scenes (do not reset to zero)

Please create {scene_count} scenes that:
1. Cover the complete story arc across all three acts
2. Include specific locations with visual details
3. Feature action beats showing events step by step
4. Include natural dialogue where appropriate
5. Have clear purpose and emotional progression

For every scene's summary/purpose/emotional_arc, explicitly encode:
- Character goal
- Obstacle / opposing force
- Turn (new info or decision)
- Consequence (what is now different going into the next scene)

Additionally, for each scene create:
- beat_line: ONE sentence that explicitly includes goal → obstacle → turn → consequence (in that order).

Output as valid JSON with a 'scenes' array."""
