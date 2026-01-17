"""
Story and Character data models.

Used by Writer Agent to structure the narrative and character bible.
"""

from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


class Relationship(BaseModel):
    """Relationship between two characters."""

    character_a: str = Field(description="First character name")
    character_b: str = Field(description="Second character name")
    relationship_type: str = Field(
        description="Type of relationship (ally, enemy, mentor, family, etc.)"
    )
    description: str = Field(description="Description of the relationship dynamic")
    evolution: str = Field(description="How the relationship changes through the story")


class WorldBuilding(BaseModel):
    """World-building elements for the story."""

    setting_name: str = Field(description="Name of the world/setting")
    time_period: str = Field(description="When the story takes place")
    description: str = Field(description="Overall description of the world")
    rules: list[str] = Field(default_factory=list, description="Rules or laws of this world")
    locations: dict[str, str] = Field(
        default_factory=dict, description="Key locations and descriptions"
    )
    culture: str = Field(default="", description="Cultural elements")
    technology_level: str = Field(default="", description="Technology or magic level")
    visual_style: str = Field(default="", description="Overall visual aesthetic")


class Character(BaseModel):
    """A character in the story with full development."""

    name: str = Field(description="Character's full name")
    role: Literal[
        "protagonist",
        "antagonist",
        "mentor",
        "ally",
        "threshold_guardian",
        "herald",
        "shapeshifter",
        "trickster",
        "secondary",
        "supporting"
    ] = Field(description="Archetype role in the story")

    @field_validator("role", mode="before")
    @classmethod
    def normalize_role(cls, v):
        if not isinstance(v, str):
            return v

        raw = v.strip().lower()
        key = raw.replace("-", "_").replace(" ", "_")

        mappings = {
            "co_protagonist": "protagonist",
            "co_lead": "protagonist",
            "lead": "protagonist",
            "main": "protagonist",
            "hero": "protagonist",
            "villain": "antagonist",
            "friend": "ally",
            "buddy": "ally",
            "sidekick": "ally",
            "supporting_ally": "ally",
            "supporting_friend": "ally",
            "support": "supporting",
        }
        if key in mappings:
            return mappings[key]

        valid = {
            "protagonist",
            "antagonist",
            "mentor",
            "ally",
            "threshold_guardian",
            "herald",
            "shapeshifter",
            "trickster",
            "secondary",
            "supporting",
        }
        return key if key in valid else "secondary"

    # Physical description - critical for LTX-2 visual consistency
    physical_description: str = Field(
        default="",
        description=(
            "Detailed physical appearance: age, height, build, hair, eyes, skin, "
            "distinguishing features"
        )
    )
    costume: str = Field(
        default="",
        description="Primary costume/clothing with colors and materials"
    )

    # Personality - made optional for LLM compatibility
    personality_traits: list[str] = Field(
        default_factory=list,
        description="3-5 core personality traits"
    )
    voice_style: str = Field(
        default="",
        description="How they speak: formal/casual, vocabulary, accent, speech patterns"
    )

    # Character arc - made optional for LLM compatibility
    want: str = Field(default="", description="External goal - what they consciously pursue")
    need: str = Field(default="", description="Internal need - what they must learn")
    ghost: str = Field(default="", description="Past wound or trauma that shaped them")
    flaw: str = Field(default="", description="Character flaw that holds them back")
    lie: str = Field(default="", description="False belief they hold at story start")
    truth: str = Field(default="", description="Truth they must learn by the end")
    arc: str = Field(default="", description="Summary of character transformation")

    # Additional
    motivation: str = Field(default="", description="What drives them in the story")
    backstory: str = Field(default="", description="Relevant history")


class CharacterBible(BaseModel):
    """Complete character bible for the production."""

    characters: list[Character] = Field(description="All characters in the story")
    relationships: list[Relationship] = Field(
        default_factory=list, description="Character relationships"
    )
    world: WorldBuilding = Field(description="World-building information")

    @model_validator(mode="before")
    @classmethod
    def _coerce_missing_world_and_relationships(cls, v):
        if not isinstance(v, dict):
            return v

        data = dict(v)

        # Some models omit the world block (or omit required fields) in revision passes.
        world = data.get("world")
        if not isinstance(world, dict):
            world = {}
        world = dict(world)
        world.setdefault("setting_name", "")
        world.setdefault("time_period", "")
        world.setdefault("description", "")
        world.setdefault("rules", [])
        world.setdefault("locations", {})
        world.setdefault("culture", "")
        world.setdefault("technology_level", "")
        world.setdefault("visual_style", "")
        data["world"] = world

        # Some models output partial relationship objects; drop unusable ones.
        rels = data.get("relationships")
        if isinstance(rels, list):
            cleaned = []
            for r in rels:
                if not isinstance(r, dict):
                    continue
                if not r.get("character_a") or not r.get("character_b"):
                    continue
                rr = dict(r)
                rr.setdefault("relationship_type", "")
                rr.setdefault("description", "")
                rr.setdefault("evolution", "")
                cleaned.append(rr)
            data["relationships"] = cleaned

        return data


class Act(BaseModel):
    """An act in the story structure."""

    act_number: int = Field(ge=1, le=3, description="Act number (1, 2, or 3)")
    title: str = Field(description="Act title")
    summary: str = Field(description="Summary of what happens in this act")
    key_events: list[str] = Field(description="Major events in this act")
    emotional_journey: str = Field(description="Emotional arc of this act")

    # Beat markers
    opening_state: str = Field(description="How characters/world are at act start")
    closing_state: str = Field(description="How characters/world are at act end")
    turning_point: str = Field(description="The major turning point of this act")


class Story(BaseModel):
    """Complete story structure."""

    # Core identity
    title: str = Field(description="Story title")
    logline: str = Field(
        description="One-sentence story summary with protagonist, goal, and stakes"
    )
    genre: str = Field(description="Primary genre")
    subgenre: str = Field(default="", description="Secondary genre if applicable")
    tone: str = Field(description="Overall tone (dark, whimsical, gritty, hopeful, etc.)")

    # Theme
    theme: str = Field(description="Central theme of the story")
    theme_statement: str = Field(description="The truth the story argues for")

    # Structure
    structure_type: Literal[
        "three_act",
        "heroes_journey",
        "save_the_cat",
        "harmon_circle",
        "fichtean",
        "seven_point",
        "custom_five_beat",
        "toddler_5_beat",
        "custom",
    ] = Field(
        description="Narrative structure used"
    )

    # Story content
    premise: str = Field(description="The core concept/premise")
    synopsis: str = Field(description="Full synopsis of the story")
    acts: list[Act] = Field(description="The acts of the story")

    @field_validator("synopsis", mode="before")
    @classmethod
    def normalize_synopsis(cls, v):
        if isinstance(v, list):
            return " ".join(str(item).strip() for item in v if str(item).strip())
        return v

    # Visual approach
    visual_style: str = Field(
        description=(
            "Overall visual aesthetic/style (cinematic references, color palette, mood)"
        )
    )

    # Production
    target_duration_seconds: int = Field(
        default=120,
        description="Target video duration in seconds"
    )
    estimated_scene_count: int = Field(
        default=10,
        description="Estimated number of scenes"
    )
