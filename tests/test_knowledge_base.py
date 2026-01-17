"""
Unit tests for KnowledgeBase class.

Tests knowledge retrieval, registration, and state management.
"""

import pytest

from ghostystudio.core.knowledge_base import (
    CharacterEntry,
    KnowledgeBase,
    SceneEntry,
)


class TestKnowledgeBaseInit:
    """Tests for KnowledgeBase initialization."""

    def test_initialization(self):
        kb = KnowledgeBase()
        # Should initialize without errors
        assert kb is not None

    def test_dynamic_state_empty_on_init(self):
        kb = KnowledgeBase()
        # Dynamic state should be empty initially
        assert kb._character_bible == {}
        assert kb._scene_registry == {}
        assert kb._world_building == {}


class TestStoryStructures:
    """Tests for storytelling knowledge retrieval."""

    def test_get_three_act_structure(self, knowledge_base):
        result = knowledge_base.get_story_structure("three_act")
        assert result is not None
        assert len(result) > 0

    def test_get_heroes_journey(self, knowledge_base):
        result = knowledge_base.get_story_structure("heroes_journey")
        assert result is not None
        assert len(result) > 0

    def test_get_save_the_cat(self, knowledge_base):
        result = knowledge_base.get_story_structure("save_the_cat")
        assert result is not None
        assert len(result) > 0

    def test_get_unknown_structure_returns_default(self, knowledge_base):
        result = knowledge_base.get_story_structure("unknown_structure")
        # Should return three_act as default
        assert result is not None

    def test_get_character_archetypes(self, knowledge_base):
        result = knowledge_base.get_character_archetypes()
        assert result is not None
        assert "PROTAGONIST" in result or "protagonist" in result.lower()

    def test_get_all_storytelling_knowledge(self, knowledge_base):
        result = knowledge_base.get_all_storytelling_knowledge()
        assert result is not None
        assert len(result) > 100  # Should be substantial content


class TestCinematographyKnowledge:
    """Tests for cinematography knowledge retrieval."""

    def test_get_shot_types(self, knowledge_base):
        result = knowledge_base.get_shot_types()
        assert result is not None

    def test_get_camera_movements(self, knowledge_base):
        result = knowledge_base.get_camera_movements()
        assert result is not None

    def test_get_lighting_styles(self, knowledge_base):
        result = knowledge_base.get_lighting_styles()
        assert result is not None

    def test_get_lens_guide(self, knowledge_base):
        result = knowledge_base.get_lens_guide()
        assert result is not None

    def test_get_composition_rules(self, knowledge_base):
        result = knowledge_base.get_composition_rules()
        assert result is not None

    def test_get_all_cinematography_knowledge(self, knowledge_base):
        result = knowledge_base.get_all_cinematography_knowledge()
        assert result is not None
        assert len(result) > 100


class TestLTX2Knowledge:
    """Tests for LTX-2 specification knowledge."""

    def test_get_ltx2_prompt_guide(self, knowledge_base):
        result = knowledge_base.get_ltx2_prompt_guide()
        assert result is not None

    def test_get_ltx2_capabilities(self, knowledge_base):
        result = knowledge_base.get_ltx2_capabilities()
        assert result is not None

    def test_get_prompt_examples(self, knowledge_base):
        result = knowledge_base.get_prompt_examples()
        assert result is not None

    def test_get_ltx2_camera_guide(self, knowledge_base):
        result = knowledge_base.get_ltx2_camera_guide()
        assert result is not None

    def test_get_ltx2_negative_default(self, knowledge_base):
        result = knowledge_base.get_ltx2_negative_default()
        assert result is not None

    def test_get_all_ltx2_knowledge(self, knowledge_base):
        result = knowledge_base.get_all_ltx2_knowledge()
        assert result is not None
        assert len(result) > 100


class TestCharacterRegistry:
    """Tests for character registration and retrieval."""

    def test_add_character(self, knowledge_base):
        char = CharacterEntry(
            name="Hero",
            role="protagonist",
            physical_description="Tall, athletic",
            costume="Blue armor",
            personality_traits=["brave", "kind"],
            motivation="Save the kingdom",
            arc="Learns to trust",
            voice_style="Confident",
        )

        knowledge_base.add_character(char)

        assert "Hero" in knowledge_base._character_bible
        assert knowledge_base._character_bible["Hero"].role == "protagonist"

    def test_get_character(self, knowledge_base):
        char = CharacterEntry(
            name="Villain",
            role="antagonist",
            physical_description="Dark, mysterious",
            costume="Black robes",
            personality_traits=["cunning", "ambitious"],
            motivation="Power",
            arc="Falls to greed",
            voice_style="Cold",
        )

        knowledge_base.add_character(char)
        retrieved = knowledge_base.get_character("Villain")

        assert retrieved is not None
        assert retrieved.role == "antagonist"

    def test_get_nonexistent_character_returns_none(self, knowledge_base):
        result = knowledge_base.get_character("NonExistent")
        assert result is None

    def test_get_all_characters(self, knowledge_base):
        char1 = CharacterEntry(
            name="A",
            role="protagonist",
            physical_description="",
            costume="",
            personality_traits=[],
            motivation="",
            arc="",
            voice_style="",
        )
        char2 = CharacterEntry(
            name="B",
            role="ally",
            physical_description="",
            costume="",
            personality_traits=[],
            motivation="",
            arc="",
            voice_style="",
        )

        knowledge_base.add_character(char1)
        knowledge_base.add_character(char2)

        all_chars = knowledge_base.get_all_characters()
        assert len(all_chars) == 2


class TestSceneRegistry:
    """Tests for scene registration and retrieval."""

    def test_register_scene(self, knowledge_base):
        scene = SceneEntry(
            scene_number=1,
            location="Castle",
            time_of_day="night",
            characters_present=["Hero", "Villain"],
            lighting_established="torch light",
            weather=None,
        )

        knowledge_base.register_scene(scene)

        assert len(knowledge_base._scene_registry) == 1
        assert knowledge_base._scene_registry[1].location == "Castle"

    def test_get_scene_by_number(self, knowledge_base):
        scene = SceneEntry(
            scene_number=5,
            location="Forest",
            time_of_day="day",
            characters_present=["Hero"],
        )

        knowledge_base.register_scene(scene)
        retrieved = knowledge_base.get_scene(5)

        assert retrieved is not None
        assert retrieved.location == "Forest"

    def test_get_nonexistent_scene_returns_none(self, knowledge_base):
        result = knowledge_base.get_scene(999)
        assert result is None


class TestWorldElements:
    """Tests for world-building element storage."""

    def test_set_world_element(self, knowledge_base):
        knowledge_base.set_world_element("setting", "Medieval Fantasy")
        assert knowledge_base._world_building["setting"] == "Medieval Fantasy"

    def test_get_world_element(self, knowledge_base):
        knowledge_base.set_world_element("time_period", "1200 AD")
        result = knowledge_base.get_world_element("time_period")
        assert result == "1200 AD"

    def test_get_missing_world_element_returns_none(self, knowledge_base):
        result = knowledge_base.get_world_element("nonexistent")
        assert result is None


class TestReset:
    """Tests for knowledge base reset functionality."""

    def test_reset_clears_dynamic_state(self, knowledge_base):
        # Add some data
        knowledge_base.add_character(
            CharacterEntry(
                name="Test",
                role="protagonist",
                physical_description="",
                costume="",
                personality_traits=[],
                motivation="",
                arc="",
                voice_style="",
            )
        )
        knowledge_base.register_scene(
            SceneEntry(
                scene_number=1,
                location="Test",
                time_of_day="day",
                characters_present=[],
            )
        )
        knowledge_base.set_world_element("test", "value")

        # Reset
        knowledge_base.reset()

        # All dynamic state should be cleared
        assert len(knowledge_base._character_bible) == 0
        assert len(knowledge_base._scene_registry) == 0
        assert len(knowledge_base._world_building) == 0

    def test_reset_preserves_static_knowledge(self, knowledge_base):
        # Add dynamic data
        knowledge_base.add_character(
            CharacterEntry(
                name="Test",
                role="protagonist",
                physical_description="",
                costume="",
                personality_traits=[],
                motivation="",
                arc="",
                voice_style="",
            )
        )

        # Reset
        knowledge_base.reset()

        # Static knowledge should still work
        result = knowledge_base.get_story_structure("three_act")
        assert result is not None
