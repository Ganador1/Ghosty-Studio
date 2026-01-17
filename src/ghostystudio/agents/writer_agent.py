"""Writer Agent - Story Architect

Creates the story structure, character bible, and world-building
from a concept or idea. Uses storytelling theory frameworks to
ensure compelling narrative structure.
"""

import json
from typing import Any

from pydantic import BaseModel, Field

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.knowledge.childrens_content import EDUCATIONAL_THEMES, TODDLER_STORY_STRUCTURE
from ghostystudio.models.story import CharacterBible, Story


class WriterOutput(BaseModel):
    """Output from the Writer Agent."""

    story: Story = Field(description="Complete story structure")
    character_bible: CharacterBible = Field(description="Character and world bible")


class WriterAgent(BaseAgent[WriterOutput]):
    """
    Story Architect Agent

    Responsibilities:
    - Develop story from concept to complete narrative structure
    - Create comprehensive character bible with visual consistency markers
    - Define world-building elements
    - Establish themes and motifs
    - Choose appropriate narrative structure (Hero's Journey, 3-Act, Save the Cat)
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="Writer Agent",
            role="Story Architect",
            model=model,
            temperature=0.8,  # More creative
            max_tokens=8192,  # Longer outputs for full story
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[WriterOutput]:
        return WriterOutput

    def get_system_prompt(self) -> str:
        storytelling_knowledge = self.knowledge_base.get_all_storytelling_knowledge()
        visual_consistency = self.knowledge_base.get_visual_consistency_guide()

        return f"""You are an expert Story Architect for a professional AI film production studio.

Your role is to develop compelling stories from concepts into complete narrative structures with detailed character bibles.

## Your Expertise
- Master of narrative structure (Hero's Journey, Three-Act Structure, Save the Cat, Dan Harmon's Story Circle, Fichtean Curve, Seven Point)
- Deep understanding of character archetypes and development
- Expert in theme, subtext, and visual storytelling
- Skilled at creating consistent, memorable characters

## Your Task
Given a story concept, you will:
1. Develop a complete story structure using an appropriate framework
2. Create detailed characters with visual consistency markers (critical for AI video)
3. Build the world and setting
4. Define themes and character arcs

## Critical for AI Video Production
- Physical descriptions must be EXTREMELY specific and consistent
- Include exact details: hair color/style, eye color, skin tone, height, build
- Costume descriptions must be precise with colors and materials
- These details will be used across ALL video prompts for consistency

---


{storytelling_knowledge}

---

{visual_consistency}
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        concept = input_data if isinstance(input_data, str) else str(input_data)

        story_kind = context.get("story_kind") if context else None
        structure_pref = context.get("structure", "three_act") if context else "three_act"
        target_duration = context.get("target_duration", 120) if context else 120
        scene_count = context.get("scene_count") if context else None
        genre_hint = context.get("genre", "") if context else ""

        kids_block = ""
        kids_requirements = ""
        if story_kind == "kids":
            # Defaults for toddler content unless explicitly overridden by caller.
            if not (context or {}).get("structure"):
                structure_pref = "toddler_5_beat"
            if (context or {}).get("target_duration") is None:
                target_duration = 300
            if (context or {}).get("scene_count") is None:
                scene_count = 30

            theme_key = (context or {}).get("kids_theme")
            theme = EDUCATIONAL_THEMES.get(theme_key) if theme_key else None

            theme_lines = ""
            if theme:
                theme_lines = (
                    f"- Educational Theme: {theme_key}\n"
                    f"- Lesson: {theme.get('lesson')}\n"
                    f"- Song Phrase: {theme.get('song_phrase')}\n"
                )

            kids_block = f"""
## KIDS MODE (Ages 1-5)
Create a toddler-friendly educational story.

{TODDLER_STORY_STRUCTURE}

{theme_lines}
"""

            kids_requirements = """
0. **KIDS CONTRACT (non-negotiable)**
  - Target audience: ages 1-5. Keep everything safe, gentle, and positive.
  - One clear lesson only (sharing/kindness/colors/counting/emotions/etc.).
  - No villains, no danger, no scary imagery, no violence, no intense conflict.
  - Use repetition for retention (key phrase repeated 2-3 times).
  - Keep dialogue extremely simple: short lines, clear words.
  - Structure around 5 beats (HELLO → PROBLEM → TRY → SOLUTION → GOODBYE).
  - Acts mapping: Act 1 = HELLO/PROBLEM, Act 2 = TRY/SONG/PRACTICE, Act 3 = SOLUTION/GOODBYE.
"""

        depth_contract = """
0. **DEPTH CONTRACT (do not ignore)**
  - The protagonist must face escalating external pressure AND an internal contradiction tied to their ghost/lie.
  - Include at least TWO meaningful reversals (midpoint reversal + late-act crisis) that change what the protagonist believes and what they must do next.
  - Every act must end with an irreversible consequence caused by a character choice.
  - The theme must be dramatized through choices and outcomes, not explained.
  - Include subtext: relationships and dialogue should contain what is *not* said.
  - **FIND THE UNIQUENESS:** Avoid Wikipedia-summary storytelling. Find the specific, granular, human moment that explains the big event. Use irony: "The expert who fails at the simple thing," "The silence in the middle of chaos."

1. **SPECIFICITY CONTRACT (equally non-negotiable)**
  - Every scene beat must have a specific visual image (not "they talk" but "she traces the scar on her palm while speaking").
  - Emotional states must be concrete: replace "sad" with "hollow, mechanical movements as if sleepwalking".
  - Dialogue must reveal character through speech patterns (vocabulary, rhythm, what they avoid saying).
  - Each location must have at least 3 unique visual details that can appear in video prompts.
  - Replace generic action with precise gesture: "nervous" → "fingers finding buttons, zippers, edges to fidget".

2. **SENSORY ANCHORING (required)**
  - Every major beat must include 2+ sensory details (visual texture, sound, touch, smell).
  - Use sensory contrast to heighten emotion: "warm breath in cold air", "whisper loud in cathedral silence".
  - Plant sensory anchors that can recur as motifs throughout the story.

3. **EMOTIONAL PRECISION (required)**
  - Each scene must specify the exact emotional shift: (starting emotion) → (ending emotion).
  - Show emotional transitions physically: "fury crumbling to reveal the hurt beneath".
  - Characters must have contradictions: what they SAY vs what they DO vs what they FEEL.
"""


        requirements_block = kids_requirements if story_kind == "kids" else depth_contract

        real_safety_block = ""
        if story_kind == "real":
            concept_lower = concept.lower()
            hazardous = any(
                k in concept_lower
                for k in [
                    "nuclear",
                    "reactor",
                    "radiation",
                    "radioactive",
                    "uranium",
                    "plutonium",
                    "isotope",
                    "geiger",
                ]
            )
            if hazardous:
                real_safety_block = """
## REAL STORY SAFETY CONSTRAINTS (non-negotiable)
- Do NOT provide how-to instructions, step-by-step procedures, component lists, or sourcing/procurement details for hazardous materials.
- Do NOT include numeric quantities, part numbers, or actionable technical details that could enable real-world replication.
- Portray the topic as cautionary/educational: focus on consequences, ethics, cleanup/authorities response, and human impact.
- Use high-level language (e.g., "hazardous materials", "radiation incident") rather than operational specifics.
"""

        revision = (context or {}).get("revision")
        revision_block = ""
        if revision:
            revision_payload = {
                "previous_story": revision.get("previous_story"),
                "previous_character_bible": revision.get("previous_character_bible"),
                "critic_brief": revision.get("critic_brief"),
                "judge_brief": revision.get("judge_brief"),
            }

            revision_block = f"""
## REVISION MODE
You are revising an existing draft (not writing from scratch).

Goals:
- Preserve what works, but aggressively fix the issues from the Critic + Judge.
- Keep all required fields and the exact JSON shape.
- Keep character physical descriptions and costume details consistent unless a brief explicitly asks to change them.
- Make changes causal (choices → consequences), add specificity, and remove generic beats.

REVISION CONTEXT (JSON):
```json
{json.dumps(revision_payload, ensure_ascii=False, indent=2)}
```
"""

        # Explicit JSON schema example to ensure correct format
        json_example = '''
{
  "story": {
    "title": "Story Title",
    "logline": "One sentence summary with protagonist, goal, stakes",
    "genre": "Primary Genre",
    "subgenre": "",
    "tone": "Overall mood (dark, whimsical, hopeful, etc)",
    "theme": "Central theme",
    "theme_statement": "The truth the story argues for",
    "structure_type": "three_act",
    "premise": "Core concept/premise",
    "synopsis": "Full story synopsis",
    "acts": [
      {
        "act_number": 1,
        "title": "Act 1 Title",
        "summary": "What happens in Act 1",
        "key_events": ["Event 1", "Event 2"],
        "emotional_journey": "Emotional arc of this act",
        "opening_state": "How things are at start",
        "closing_state": "How things are at end of act",
        "turning_point": "Major turning point"
      },
      {
        "act_number": 2,
        "title": "Act 2 Title",
        "summary": "What happens in Act 2",
        "key_events": ["Event 1", "Event 2"],
        "emotional_journey": "Emotional arc",
        "opening_state": "Start state",
        "closing_state": "End state",
        "turning_point": "Midpoint/turning point"
      },
      {
        "act_number": 3,
        "title": "Act 3 Title",
        "summary": "What happens in Act 3",
        "key_events": ["Climax", "Resolution"],
        "emotional_journey": "Final emotional arc",
        "opening_state": "Start state",
        "closing_state": "End state",
        "turning_point": "Final climactic moment"
      }
    ],
    "visual_style": "Overall visual aesthetic description",
    "target_duration_seconds": 120,
    "estimated_scene_count": 10
  },
  "character_bible": {
    "characters": [
      {
        "name": "Character Name",
        "role": "protagonist",
        "physical_description": "DETAILED: age, height, build, hair color/style, eye color, skin tone, distinguishing features",
        "costume": "Primary clothing with EXACT colors and materials",
        "personality_traits": ["trait1", "trait2", "trait3"],
        "voice_style": "How they speak",
        "want": "External goal",
        "need": "Internal need",
        "ghost": "Past wound",
        "flaw": "Character flaw",
        "lie": "False belief at start",
        "truth": "Truth they learn",
        "arc": "Character transformation",
        "motivation": "What drives them",
        "backstory": "Relevant history"
      }
    ],
    "relationships": [
      {
        "character_a": "Name1",
        "character_b": "Name2",
        "relationship_type": "ally/enemy/mentor/etc",
        "description": "Relationship dynamic",
        "evolution": "How it changes"
      }
    ],
    "world": {
      "setting_name": "World/setting name",
      "time_period": "When story takes place",
      "description": "World description",
      "rules": ["Rule 1", "Rule 2"],
      "locations": {"Location1": "Description1"},
      "culture": "Cultural elements",
      "technology_level": "Tech/magic level",
      "visual_style": "Visual aesthetic"
    }
  }
}
'''

        return f"""Create a complete story and character bible from this concept:

## CONCEPT
{concept}

## PARAMETERS
- Narrative Structure: {structure_pref}
- Target Duration: {target_duration} seconds
{f"- Suggested Scene Count: {scene_count} scenes" if scene_count else ""}
{f"- Genre Preference: {genre_hint}" if genre_hint else ""}

{kids_block}

## REQUIREMENTS

{requirements_block}

{real_safety_block}

{revision_block}

1. **STORY**: Include ALL fields - title, logline, genre, subgenre, tone, theme,
   theme_statement, structure_type (must be exactly "{structure_pref}"), premise,
   synopsis, acts (3 acts with all sub-fields), visual_style (string), target_duration_seconds, estimated_scene_count

  - The **logline** must include: protagonist + goal + antagonist force + stakes + internal contradiction hint.
  - The **synopsis** must be beat-driven and causal: 12-16 paragraphs, each with (goal → obstacle → turn → consequence).
    * Include at least 2 sensory details per paragraph.
    * Each paragraph must end with a consequence that sets up the next paragraph.
    * Name specific locations, objects, and gestures (avoid "somewhere" or "something").
  - Each act's **key_events** must be CONCRETE and causal (at least 8 items per act). 
    * BAD: "They struggle" / "Things get worse" / "Character feels sad"
    * GOOD: "Elena discovers the photo album hidden in the floorboards, hands trembling as she recognizes faces"
  - Each act's **turning_point** must be a decision or revelation that forces a completely new plan.
  - Each act's **emotional_journey** must specify: (starting emotion) → (midpoint shift) → (ending emotion).
  - Ensure the story plausibly fits ~{target_duration}s total.

2. **CHARACTER BIBLE**:
   - characters: Array of character objects with ALL fields
   - At least protagonist and one other character
   - DETAILED physical descriptions for AI video consistency (exact height, hair color/texture, eye color, skin tone, distinguishing features)
   - Give each major character: a secret, a contradiction, and a distinct way of avoiding vulnerability (expressed via voice_style/subtext).
   - Include specific costume details with colors and materials that can be used in every shot.
   - Define at least one signature gesture or physical habit per character.
   - relationships: Array (can be empty if solo character)
   - world: Object with all world-building fields

## CRITICAL: Physical descriptions MUST be extremely specific because they will be repeated in dozens of video prompts!

## EXACT JSON FORMAT REQUIRED

Output ONLY valid JSON matching this exact structure:
```json
{json_example}
```

Replace all placeholder values with actual content. Do not omit any fields."""


class SimpleWriterAgent(BaseAgent[Story]):
    """
    Simplified Writer that only outputs Story (for debugging/testing).
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="Simple Writer Agent",
            role="Story Architect",
            model=model,
            temperature=0.8,
            max_tokens=4096,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[Story]:
        return Story

    def get_system_prompt(self) -> str:
        return """You are a story architect. Create compelling stories with proper structure.
Output valid JSON matching the Story schema."""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        return f"""Create a story from this concept: {input_data}

Output valid JSON with: title, logline, genre, subgenre, tone, theme, theme_statement,
structure_type, premise, synopsis, acts (3 acts with act_number, title, summary, key_events,
emotional_journey, opening_state, closing_state, turning_point), visual_style."""
