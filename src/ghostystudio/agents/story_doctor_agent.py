"""Story Doctor Agent.

Takes a story + character bible and a critique brief, then revises the draft
to increase depth and dramatic complexity while preserving visual consistency.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.models.story import CharacterBible, Story


class StoryDoctorInput(BaseModel):
    concept: str
    story: Story
    character_bible: CharacterBible
    critique_brief: str = Field(description="Revision brief from Story Critic")


class StoryDoctorOutput(BaseModel):
    story: Story
    character_bible: CharacterBible


class StoryDoctorAgent(BaseAgent[StoryDoctorOutput]):
    """Rewrites the story draft based on a revision brief."""

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "kimi-k2-thinking:cloud") -> None:
        config = AgentConfig(
            name="Story Doctor Agent",
            role="Story Revision / Rewrite",
            model=model,
            temperature=0.75,
            max_tokens=8192,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[StoryDoctorOutput]:
        return StoryDoctorOutput

    def get_system_prompt(self) -> str:
        return """You are a story doctor rewriting a draft to increase depth.

## Non-negotiables
- Output ONLY valid JSON matching StoryDoctorOutput (story + character_bible).
- Keep ALL required fields. Do not omit fields.
- Preserve visual consistency: do NOT change each character's physical_description or costume unless absolutely necessary.
  - You may add clarifying detail, but do not contradict existing details.
- Preserve names (character names, setting name) unless the critique explicitly requires a change.

## Depth targets
- Strong dramatic question, clear stakes, escalating pressure.
- At least two meaningful reversals (midpoint + late-act crisis).
- Character choices create irreversible consequences.
- Theme is dramatized through decisions and outcomes.
- Dialogue subtext: characters often speak indirectly.

Rewrite with specificity and cause/effect.
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        if isinstance(input_data, dict):
            draft = StoryDoctorInput.model_validate(input_data)
        elif isinstance(input_data, StoryDoctorInput):
            draft = input_data
        else:
            raise ValueError("StoryDoctorAgent requires StoryDoctorInput")

        target_duration = (context or {}).get("target_duration")
        scene_count = (context or {}).get("scene_count")
        structure = (context or {}).get("structure")

        constraints = ""
        if target_duration or scene_count or structure:
            constraints = f"\nCONSTRAINTS: target_duration={target_duration}, scene_count={scene_count}, structure={structure}\n"

        return f"""Revise the following story draft using the critique brief.

CONCEPT:
{draft.concept}
{constraints}

CRITIQUE BRIEF:
{draft.critique_brief}

CURRENT STORY (do not change schema):
{draft.story.model_dump_json(indent=2)}

CURRENT CHARACTER BIBLE (preserve physical_description/costume invariants):
{draft.character_bible.model_dump_json(indent=2)}

Rewrite instructions:
1) Strengthen the dramatic engine (want → obstacle → escalation → reversal → consequence).
2) Add specificity: concrete locations, set-pieces, tactics, complications, consequences.
3) Ensure each act has distinct escalation and a turning_point that truly changes the situation.
4) Improve key_events lists: make them concrete and causal (not vague).
5) Keep it producible in ~{target_duration or 'N/A'} seconds across ~{scene_count or 'N/A'} scenes.

Output ONLY JSON matching StoryDoctorOutput.
"""
