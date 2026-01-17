"""
Pytest configuration and fixtures for GhostyStudio tests.

Provides mock fixtures for Ollama to enable offline testing.
"""

from typing import Any
from unittest.mock import MagicMock, patch

import pytest


class MockOllamaResponse:
    """Mock Ollama chat response."""

    def __init__(self, content: str):
        self.message = MagicMock()
        self.message.content = content


@pytest.fixture
def mock_ollama():
    """
    Fixture that mocks the Ollama client to return predefined responses.

    Usage:
        def test_something(mock_ollama):
            mock_ollama.set_response('{"key": "value"}')
            # ... test code that uses Ollama
    """
    mock = MagicMock()
    responses: list[str] = []

    def set_response(content: str) -> None:
        """Set the response that Ollama will return."""
        responses.clear()
        responses.append(content)

    def set_responses(*contents: str) -> None:
        """Set multiple responses for sequential calls."""
        responses.clear()
        responses.extend(contents)

    def chat_side_effect(**kwargs: Any) -> MockOllamaResponse:
        """Return the next response from the queue."""
        if responses:
            return MockOllamaResponse(responses.pop(0) if len(responses) > 1 else responses[0])
        return MockOllamaResponse('{"error": "no mock response set"}')

    mock.chat = MagicMock(side_effect=chat_side_effect)
    mock.set_response = set_response
    mock.set_responses = set_responses

    with patch("ollama.chat", mock.chat):
        yield mock


@pytest.fixture
def sample_story_json() -> str:
    """Sample Story JSON for testing."""
    return '''{
        "title": "Test Story",
        "logline": "A hero saves the day.",
        "genre": "action",
        "subgenre": "",
        "tone": "epic",
        "theme": "courage",
        "theme_statement": "Courage conquers fear.",
        "structure_type": "three_act",
        "premise": "A hero must face their fears.",
        "synopsis": "The hero embarks on a journey and overcomes obstacles.",
        "acts": [
            {
                "act_number": 1,
                "title": "The Beginning",
                "summary": "Hero is introduced.",
                "key_events": ["Call to adventure"],
                "emotional_journey": "Normal -> Uncertain",
                "opening_state": "Normal life",
                "closing_state": "Committed to journey",
                "turning_point": "Accepts the call"
            },
            {
                "act_number": 2,
                "title": "The Middle",
                "summary": "Hero faces challenges.",
                "key_events": ["First trial", "Meets mentor"],
                "emotional_journey": "Uncertain -> Growing",
                "opening_state": "On the journey",
                "closing_state": "Ready for final test",
                "turning_point": "Learns key skill"
            },
            {
                "act_number": 3,
                "title": "The End",
                "summary": "Hero triumphs.",
                "key_events": ["Final battle", "Victory"],
                "emotional_journey": "Growing -> Triumphant",
                "opening_state": "Going to battle",
                "closing_state": "Victorious return",
                "turning_point": "Defeats villain"
            }
        ],
        "visual_style": "Cinematic",
        "target_duration_seconds": 120,
        "estimated_scene_count": 8
    }'''


@pytest.fixture
def sample_character_bible_json() -> str:
    """Sample CharacterBible JSON for testing."""
    return '''{
        "characters": [
            {
                "name": "Hero",
                "role": "protagonist",
                "physical_description": "Tall, 30s, athletic build, brown hair, determined eyes.",
                "costume": "Simple tunic, worn boots, leather belt with sword.",
                "personality_traits": ["brave", "kind", "stubborn"],
                "voice_style": "Confident but humble.",
                "want": "Save the kingdom",
                "need": "Learn to trust others",
                "ghost": "Lost family as child",
                "flaw": "Works alone",
                "lie": "I can only rely on myself",
                "truth": "Strength comes from unity",
                "arc": "Learns to accept help",
                "motivation": "Protect the innocent",
                "backstory": ""
            }
        ],
        "relationships": [],
        "world": {
            "setting_name": "Mythical Kingdom",
            "time_period": "Medieval fantasy",
            "description": "A realm of magic and swords.",
            "rules": [],
            "locations": {},
            "culture": "",
            "technology_level": "",
            "visual_style": "Fantasy epic"
        }
    }'''


@pytest.fixture
def knowledge_base():
    """Provide a fresh KnowledgeBase instance."""
    from ghostystudio.core.knowledge_base import KnowledgeBase

    return KnowledgeBase()
