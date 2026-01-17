"""
Unit tests for Pydantic models.

Tests validation, defaults, and field validators.
"""

import pytest
from pydantic import ValidationError

from ghostystudio.models.story import (
    Act,
    Character,
    CharacterBible,
    Relationship,
    Story,
    WorldBuilding,
)


class TestActModel:
    """Tests for Act model."""

    def test_valid_act(self):
        act = Act(
            act_number=1,
            title="The Beginning",
            summary="Setup phase",
            key_events=["Call to adventure"],
            emotional_journey="Hope to fear",
            opening_state="Normal",
            closing_state="Changed",
            turning_point="Accepts the call",
        )
        assert act.act_number == 1
        assert act.title == "The Beginning"

    def test_act_number_validation(self):
        """Act numbers should be 1, 2, or 3."""
        with pytest.raises(ValidationError):
            Act(
                act_number=4,  # Invalid
                title="Invalid",
                summary="",
                key_events=[],
                emotional_journey="",
                opening_state="",
                closing_state="",
                turning_point="",
            )

    def test_act_number_zero_invalid(self):
        with pytest.raises(ValidationError):
            Act(
                act_number=0,
                title="Invalid",
                summary="",
                key_events=[],
                emotional_journey="",
                opening_state="",
                closing_state="",
                turning_point="",
            )


class TestCharacterModel:
    """Tests for Character model."""

    def test_valid_character(self):
        char = Character(
            name="Hero",
            role="protagonist",
            physical_description="Tall and muscular",
            costume="Blue armor",
            personality_traits=["brave"],
            voice_style="Confident",
            want="Save kingdom",
            need="Learn humility",
            ghost="Lost family",
            flaw="Pride",
            lie="I am invincible",
            truth="Strength needs wisdom",
            arc="Learns humility",
            motivation="Protect others",
            backstory="",
        )
        assert char.name == "Hero"
        assert char.role == "protagonist"

    def test_character_role_normalization(self):
        """Role should be normalized to valid values."""
        char = Character(
            name="Test",
            role="hero",  # "hero" maps to protagonist in the validator
            physical_description="",
            costume="",
            personality_traits=[],
            voice_style="",
            want="",
            need="",
            ghost="",
            flaw="",
            lie="",
            truth="",
            arc="",
            motivation="",
            backstory="",
        )
        assert char.role == "protagonist"

    def test_character_with_ally_role(self):
        char = Character(
            name="Sidekick",
            role="ally",
            physical_description="",
            costume="",
            personality_traits=[],
            voice_style="",
            want="",
            need="",
            ghost="",
            flaw="",
            lie="",
            truth="",
            arc="",
            motivation="",
            backstory="",
        )
        assert char.role == "ally"


class TestRelationshipModel:
    """Tests for Relationship model."""

    def test_valid_relationship(self):
        rel = Relationship(
            character_a="Hero",
            character_b="Mentor",
            relationship_type="mentor",
            description="Mentor guides hero",
            evolution="Deepens to friendship",
        )
        assert rel.character_a == "Hero"
        assert rel.relationship_type == "mentor"


class TestWorldBuildingModel:
    """Tests for WorldBuilding model."""

    def test_valid_world(self):
        world = WorldBuilding(
            setting_name="Fantasy Realm",
            time_period="Medieval",
            description="A land of magic",
            rules=[],
            locations={},
        )
        assert world.setting_name == "Fantasy Realm"

    def test_world_with_optional_fields(self):
        world = WorldBuilding(
            setting_name="Sci-Fi World",
            time_period="Future",
            description="Space colonies",
            rules=["FTL travel exists"],
            locations={"Earth": "Homeworld"},
            culture="Diverse",
            technology_level="Advanced",
            visual_style="Sleek and chrome",
        )
        assert world.culture == "Diverse"
        assert world.technology_level == "Advanced"


class TestCharacterBibleModel:
    """Tests for CharacterBible model."""

    def test_valid_bible(self):
        # Pass world as dict to go through model_validator properly
        bible = CharacterBible(
            characters=[
                Character(
                    name="Hero",
                    role="protagonist",
                    physical_description="Tall",
                    costume="Armor",
                    personality_traits=["brave"],
                    voice_style="Bold",
                    want="Glory",
                    need="Peace",
                    ghost="Past war",
                    flaw="Reckless",
                    lie="War is good",
                    truth="Peace is strength",
                    arc="Seeks peace",
                    motivation="Family",
                    backstory="",
                )
            ],
            relationships=[],
            world={
                "setting_name": "Kingdom",
                "time_period": "Medieval",
                "description": "A realm",
                "rules": [],
                "locations": {},
            },
        )
        assert len(bible.characters) == 1
        assert bible.world.setting_name == "Kingdom"


class TestStoryModel:
    """Tests for Story model."""

    def test_valid_story(self):
        story = Story(
            title="My Story",
            logline="A hero saves the day.",
            genre="fantasy",
            subgenre="",
            tone="epic",
            theme="courage",
            theme_statement="Courage wins.",
            structure_type="three_act",
            premise="Hero vs villain",
            synopsis="Extended summary here.",
            acts=[
                Act(
                    act_number=1,
                    title="Begin",
                    summary="Setup",
                    key_events=["Intro"],
                    emotional_journey="Hope",
                    opening_state="Normal",
                    closing_state="Quest begins",
                    turning_point="Call accepted",
                ),
                Act(
                    act_number=2,
                    title="Middle",
                    summary="Conflict",
                    key_events=["Battle"],
                    emotional_journey="Fear",
                    opening_state="Quest",
                    closing_state="Crisis",
                    turning_point="All is lost",
                ),
                Act(
                    act_number=3,
                    title="End",
                    summary="Resolution",
                    key_events=["Victory"],
                    emotional_journey="Triumph",
                    opening_state="Final push",
                    closing_state="Peace",
                    turning_point="Villain defeated",
                ),
            ],
            visual_style="Cinematic",
        )
        assert story.title == "My Story"
        assert len(story.acts) == 3

    def test_story_default_duration(self):
        story = Story(
            title="Test",
            logline="Log",
            genre="drama",
            subgenre="",
            tone="serious",
            theme="truth",
            theme_statement="Truth matters",
            structure_type="three_act",
            premise="Premise",
            synopsis="Synopsis",
            acts=[],
            visual_style="",
        )
        assert story.target_duration_seconds == 120
        assert story.estimated_scene_count == 10

    def test_story_custom_duration(self):
        story = Story(
            title="Long Story",
            logline="Log",
            genre="epic",
            subgenre="",
            tone="grand",
            theme="destiny",
            theme_statement="Destiny awaits",
            structure_type="heroes_journey",
            premise="Epic journey",
            synopsis="Very long synopsis",
            acts=[],
            visual_style="Epic",
            target_duration_seconds=300,
            estimated_scene_count=30,
        )
        assert story.target_duration_seconds == 300
        assert story.estimated_scene_count == 30
