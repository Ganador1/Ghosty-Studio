"""
Unit tests for BaseAgent class.

Tests JSON parsing, extraction, and error handling without network calls.
"""

import pytest

from ghostystudio.core.base_agent import AgentConfig, AgentMessage, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase


class TestAgentConfig:
    """Tests for AgentConfig dataclass."""

    def test_default_values(self):
        config = AgentConfig(name="test", role="tester")
        assert config.model == "qwen3:32b"
        assert config.temperature == 0.7
        assert config.max_tokens == 4096

    def test_custom_values(self):
        config = AgentConfig(
            name="custom",
            role="custom_role",
            model="llama3",
            temperature=0.5,
            max_tokens=2048,
        )
        assert config.model == "llama3"
        assert config.temperature == 0.5
        assert config.max_tokens == 2048


class TestAgentMessage:
    """Tests for AgentMessage dataclass."""

    def test_message_creation(self):
        msg = AgentMessage(from_agent="A", to_agent="B", content={"key": "value"})
        assert msg.from_agent == "A"
        assert msg.to_agent == "B"
        assert msg.content == {"key": "value"}
        assert msg.metadata == {}

    def test_message_with_metadata(self):
        msg = AgentMessage(
            from_agent="A",
            to_agent="B",
            content="test",
            metadata={"priority": "high"},
        )
        assert msg.metadata["priority"] == "high"


class ConcreteTestAgent(BaseAgent):
    """Concrete implementation of BaseAgent for testing."""

    def get_system_prompt(self) -> str:
        return "You are a test agent."

    def get_output_schema(self):
        return None

    def _build_user_prompt(self, input_data, context=None) -> str:
        return str(input_data)


class TestBaseAgentJSONParsing:
    """Tests for BaseAgent JSON parsing methods."""

    @pytest.fixture
    def agent(self, knowledge_base):
        config = AgentConfig(name="test", role="tester")
        return ConcreteTestAgent(config, knowledge_base)

    def test_fix_json_issues_trailing_commas(self, agent):
        """Test that trailing commas before closing braces are removed."""
        bad_json = '{"key": "value",}'
        fixed = agent._fix_json_issues(bad_json)
        assert fixed == '{"key": "value"}'

    def test_fix_json_issues_trailing_commas_array(self, agent):
        """Test that trailing commas before closing brackets are removed."""
        bad_json = '["a", "b",]'
        fixed = agent._fix_json_issues(bad_json)
        assert fixed == '["a", "b"]'

    def test_fix_json_issues_nested_trailing_commas(self, agent):
        """Test nested structures with trailing commas."""
        bad_json = '{"items": [{"a": 1,}, {"b": 2,}],}'
        fixed = agent._fix_json_issues(bad_json)
        # Should remove all trailing commas
        assert ",}" not in fixed
        assert ",]" not in fixed

    def test_extract_json_from_markdown_block(self, agent):
        """Test extracting JSON from markdown code blocks."""
        content = '''Here is the response:
```json
{"key": "value"}
```
That's my answer.'''
        result = agent._extract_json_from_response(content)
        # Method returns parsed dict, not string
        assert result == {"key": "value"}

    def test_extract_json_from_plain_text(self, agent):
        """Test extracting JSON from plain response."""
        content = '{"key": "value"}'
        result = agent._extract_json_from_response(content)
        assert result == {"key": "value"}

    def test_extract_json_from_text_with_prefix(self, agent):
        """Test extracting JSON when there's text before it."""
        content = 'Here is the result: {"key": "value"}'
        result = agent._extract_json_from_response(content)
        assert result["key"] == "value"

    def test_extract_json_complex_nested(self, agent):
        """Test extraction of complex nested JSON."""
        content = '''```json
{
    "story": {
        "title": "Test",
        "acts": [
            {"act_number": 1, "title": "Act 1"}
        ]
    }
}
```'''
        result = agent._extract_json_from_response(content)
        assert "story" in result
        assert "acts" in result["story"]


class TestBaseAgentProperties:
    """Tests for BaseAgent properties."""

    def test_name_property(self, knowledge_base):
        config = AgentConfig(name="my_agent", role="tester")
        agent = ConcreteTestAgent(config, knowledge_base)
        assert agent.name == "my_agent"

    def test_role_property(self, knowledge_base):
        config = AgentConfig(name="test", role="writer")
        agent = ConcreteTestAgent(config, knowledge_base)
        assert agent.role == "writer"

    def test_model_property(self, knowledge_base):
        config = AgentConfig(name="test", role="tester", model="llama3:8b")
        agent = ConcreteTestAgent(config, knowledge_base)
        assert agent.model == "llama3:8b"


class TestBaseAgentMessages:
    """Tests for BaseAgent message handling."""

    def test_send_message(self, knowledge_base):
        config = AgentConfig(name="sender", role="tester")
        agent = ConcreteTestAgent(config, knowledge_base)

        msg = agent.send_message("receiver", {"data": "test"})

        assert msg.from_agent == "sender"
        assert msg.to_agent == "receiver"
        assert msg.content == {"data": "test"}

    def test_send_message_with_metadata(self, knowledge_base):
        config = AgentConfig(name="sender", role="tester")
        agent = ConcreteTestAgent(config, knowledge_base)

        msg = agent.send_message("receiver", "test", metadata={"urgent": True})

        assert msg.metadata["urgent"] is True
