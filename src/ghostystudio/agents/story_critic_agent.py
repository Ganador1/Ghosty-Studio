"""Story Critic Agent.

Scores a story + character bible for depth and gives a concrete revision brief.
This is used to add an iterative "writers room" loop before the expensive
scene/shot prompting stages.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, model_validator

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.models.story import CharacterBible, Story


class StoryDimensionScore(BaseModel):
    dimension: str = Field(description="Dimension being evaluated")
    score: int = Field(ge=1, le=10, description="Score 1-10")
    reasoning: str = Field(description="Why this score was given")
    fixes: list[str] = Field(default_factory=list, description="Concrete fixes to apply")


class StoryCritique(BaseModel):
    overall_story_score: float = Field(ge=1.0, le=10.0, description="Overall story quality score")

    plot_coherence: StoryDimensionScore
    character_depth: StoryDimensionScore
    thematic_resonance: StoryDimensionScore
    emotional_engagement: StoryDimensionScore
    pacing: StoryDimensionScore

    conflict_escalation: StoryDimensionScore
    reversals_and_surprises: StoryDimensionScore
    subtext_and_indirection: StoryDimensionScore

    strengths: list[str] = Field(description="Top strengths")
    weaknesses: list[str] = Field(description="Top weaknesses")

    revision_required: bool = Field(description="Whether the story should be revised")
    revision_brief: str = Field(description="Step-by-step instructions for a revision pass")

    @model_validator(mode="before")
    @classmethod
    def _coerce_flat_shapes(cls, v: Any):
        """Accept common non-schema LLM outputs by coercing into StoryCritique.

        Some models output a flattened shape like:
        {"overall_story_score": 5, "plot": 5, "character": 5, ...}
        instead of nested StoryDimensionScore objects.
        """
        if not isinstance(v, dict):
            return v

        alt_map = {
            "plot": "plot_coherence",
            "character": "character_depth",
            "character_depth": "character_depth",
            "theme": "thematic_resonance",
            "thematic_resonance": "thematic_resonance",
            "emotion": "emotional_engagement",
            "emotional_impact": "emotional_engagement",
            "emotional_engagement": "emotional_engagement",
            "reversals": "reversals_and_surprises",
            "subtext": "subtext_and_indirection",
        }

        def to_dim(name: str, raw: Any):
            if isinstance(raw, dict):
                return raw
            if isinstance(raw, (int, float)):
                return {"dimension": name, "score": int(raw), "reasoning": "", "fixes": []}
            return {"dimension": name, "score": 5, "reasoning": "", "fixes": []}

        data = dict(v)

        dims = data.get("dimensions")
        if isinstance(dims, dict):
            # Sometimes the model nests numeric scores under a `dimensions` object.
            for alt_key, canonical in alt_map.items():
                if canonical not in data and alt_key in dims:
                    data[canonical] = dims[alt_key]
            for passthrough in ["pacing", "conflict_escalation"]:
                if passthrough not in data and passthrough in dims:
                    data[passthrough] = dims[passthrough]

        # Map alternate keys to expected field names.
        for alt_key, canonical in alt_map.items():
            if canonical not in data and alt_key in data:
                data[canonical] = data[alt_key]

        # Coerce any dimension fields into objects.
        for field_name in [
            "plot_coherence",
            "character_depth",
            "thematic_resonance",
            "emotional_engagement",
            "pacing",
            "conflict_escalation",
            "reversals_and_surprises",
            "subtext_and_indirection",
        ]:
            if field_name in data:
                data[field_name] = to_dim(field_name, data[field_name])

        # Fill missing basics if the model omitted them.
        overall = data.get("overall_story_score")
        if overall is None:
            data["overall_story_score"] = 5.0
        if "revision_required" not in data:
            try:
                score = float(data.get("overall_story_score", 5.0))
            except Exception:
                score = 5.0
            data["revision_required"] = score < 7.0

        # Some models return revision_brief as a list of bullet items or a step dict.
        revision_brief = data.get("revision_brief")
        if isinstance(revision_brief, list):
            data["revision_brief"] = "\n".join(str(x) for x in revision_brief if x)
        elif isinstance(revision_brief, dict):
            ordered = []
            for k in sorted(revision_brief.keys(), key=lambda x: str(x)):
                val = revision_brief.get(k)
                if val:
                    ordered.append(f"{k}: {val}")
            data["revision_brief"] = "\n".join(ordered)
        else:
            data.setdefault("revision_brief", "")

        # Coerce strengths/weaknesses from string to list if needed
        for field in ["strengths", "weaknesses"]:
            val = data.get(field)
            if isinstance(val, str):
                if "\n" in val:
                    # Split by bullets or newlines
                    lines = [x.strip("- *•").strip() for x in val.split("\n") if x.strip()]
                    data[field] = lines
                else:
                    data[field] = [val]

        data.setdefault("strengths", [])
        data.setdefault("weaknesses", [])

        return data


class StoryCriticOutput(BaseModel):
    critique: StoryCritique

    @model_validator(mode="before")
    @classmethod
    def _wrap_missing_critique(cls, v: Any):
        if isinstance(v, dict) and "critique" not in v:
            wrapped = v
            if isinstance(v.get("story_critic_output"), dict):
                wrapped = v["story_critic_output"]
            return {"critique": wrapped}
        return v


class StoryCriticAgent(BaseAgent[StoryCriticOutput]):
    """Critiques story quality with an emphasis on depth and escalation."""

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "kimi-k2-thinking:cloud") -> None:
        config = AgentConfig(
            name="Story Critic Agent",
            role="Story Editor / Script Doctor",
            model=model,
            temperature=0.35,
            max_tokens=4096,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[StoryCriticOutput]:
        return StoryCriticOutput

    def get_system_prompt(self) -> str:
        return """You are a senior story editor and script doctor.

Your job is to evaluate story *depth* and *dramatic engine* (desire → obstacle → escalation → reversal → consequence).
Be strict: most drafts are too generic. Reward specificity, causality, subtext, and moral cost.

## What 'deep' means here
- Characters want something specific, for a reason tied to a wound (ghost/lie), and they make hard choices.
- Each act escalates stakes and pressure (external + internal).
- Scenes/turning points create irreversible consequences.
- Dialogue has subtext; characters rarely say exactly what they feel.
- Theme is dramatized through choices and outcomes, not explained.

## Output
Return ONLY valid JSON matching StoryCriticOutput.
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        if isinstance(input_data, dict):
            concept = input_data.get("concept") or ""
            story = input_data.get("story")
            character_bible = input_data.get("character_bible")
        else:
            concept = ""
            story = input_data
            character_bible = None

        if isinstance(story, dict):
            story = Story.model_validate(story)
        if isinstance(character_bible, dict):
            character_bible = CharacterBible.model_validate(character_bible)

        target_duration = (context or {}).get("target_duration")
        scene_count = (context or {}).get("scene_count")
        structure = (context or {}).get("structure")

        story_text = ""
        if isinstance(story, Story):
            story_text = f"""TITLE: {story.title}
LOGLINE: {story.logline}
GENRE: {story.genre}
TONE: {story.tone}
THEME: {story.theme}
THEME STATEMENT: {story.theme_statement}
STRUCTURE: {story.structure_type}

PREMISE:
{story.premise}

SYNOPSIS:
{story.synopsis}

ACTS:
"""
            for act in story.acts:
                story_text += f"""\nACT {act.act_number}: {act.title}
SUMMARY: {act.summary}
KEY EVENTS: {', '.join(act.key_events)}
TURNING POINT: {act.turning_point}
OPENING STATE: {act.opening_state}
CLOSING STATE: {act.closing_state}
EMOTIONAL JOURNEY: {act.emotional_journey}\n"""

        char_text = ""
        if isinstance(character_bible, CharacterBible):
            char_text = "\nCHARACTERS:\n" + "\n".join(
                f"- {c.name} ({c.role}): want={c.want} | need={c.need} | lie={c.lie} | truth={c.truth} | arc={c.arc}"
                for c in character_bible.characters
            )

        constraints = ""
        if target_duration or scene_count or structure:
            constraints = f"\nCONSTRAINTS: target_duration={target_duration}, scene_count={scene_count}, structure={structure}\n"

        return f"""Critique this draft and decide if revision is required.

CONCEPT:
{concept}
{constraints}
{story_text}
{char_text}

Scoring rules:
- Most drafts score 4-6. Give 8+ only if the story has clear escalating conflict, reversals, and character-driven hard choices.
- Provide FIXES that are specific and actionable, not generic advice.

Output JSON with:
- overall_story_score (1-10)
- 8 dimensions (plot/character/theme/emotion/pacing/conflict escalation/reversals/subtext)
- strengths/weaknesses
- revision_required
- revision_brief: a step-by-step checklist for the next pass.
"""
