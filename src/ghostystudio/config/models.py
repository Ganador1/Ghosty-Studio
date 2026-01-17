"""
Agent Model Configuration

Defines optimal Ollama model assignments for each agent
based on their specific requirements and available cloud models.
"""

from typing import Literal

from pydantic import BaseModel, Field


class AgentModelConfig(BaseModel):
    """Configuration for a specific agent's model."""

    agent_name: str
    model: str
    temperature: float = 0.7
    max_tokens: int = 4096
    reasoning: str = Field(description="Why this model was chosen")


# Available Ollama Cloud Models (from ollama list)
AVAILABLE_MODELS = [
    "kimi-k2-thinking:cloud",      # Best for complex reasoning and planning
    "qwen3-next:80b-cloud",        # Large, versatile, good for creative tasks
    "deepseek-v3.2:cloud",         # Excellent for technical precision
    "deepseek-v3.1:671b-cloud",    # Largest DeepSeek, maximum quality
    "glm-4.7:cloud",               # Good for Chinese/multilingual content
    "minimax-m2.1:cloud",          # Efficient for structured outputs
    "nemotron-3-nano:30b-cloud",   # Fast, good for quick iterations
    "gpt-oss:120b-cloud",          # OpenAI-style reasoning
    "qwen3-coder:480b-cloud",      # Best for code and structured data
    "gemini-3-flash-preview:cloud", # Fast with good quality
    "rnj-1:8b-cloud",              # Lightweight, fast
]

# Optimal model assignments per agent
AGENT_MODELS: dict[str, AgentModelConfig] = {
    "writer": AgentModelConfig(
        agent_name="Writer Agent",
        model="kimi-k2-thinking:cloud",
        temperature=0.85,
        max_tokens=8192,
        reasoning="Kimi K2 excels at complex reasoning and creative thinking, "
                  "perfect for developing story arcs, character psychology, and thematic depth."
    ),

    "script": AgentModelConfig(
        agent_name="Script Agent",
        model="qwen3-next:80b-cloud",
        temperature=0.75,
        max_tokens=8192,
        reasoning="Qwen3 80B offers excellent dialogue generation and narrative flow, "
                  "ideal for natural character voices and scene pacing."
    ),

    "director": AgentModelConfig(
        agent_name="Director Agent",
        model="deepseek-v3.2:cloud",
        temperature=0.7,
        max_tokens=6144,
        reasoning="DeepSeek V3.2 provides strong visual reasoning and structured thinking, "
                  "essential for translating story beats into shot compositions."
    ),

    "cinematographer": AgentModelConfig(
        agent_name="Cinematographer Agent",
        model="deepseek-v3.2:cloud",
        temperature=0.6,
        max_tokens=6144,
        reasoning="DeepSeek V3.2's technical precision is perfect for lighting setups, "
                  "lens specifications, and cinematography calculations."
    ),

    "prompt_engineer": AgentModelConfig(
        agent_name="Prompt Engineer Agent",
        model="qwen3-coder:480b-cloud",
        temperature=0.5,
        max_tokens=4096,
        reasoning="Qwen3 Coder with 480B parameters excels at structured output generation "
                  "and precise prompt formatting - critical for LTX-2 optimization."
    ),

    "consistency": AgentModelConfig(
        agent_name="Consistency Agent",
        model="gemini-3-flash-preview:cloud",
        temperature=0.3,
        max_tokens=8192,
        reasoning="Gemini Flash is fast and accurate for validation tasks, "
                  "enabling quick consistency checks across many prompts."
    ),

    "producer": AgentModelConfig(
        agent_name="Producer Agent",
        model="deepseek-v3.1:671b-cloud",
        temperature=0.6,
        max_tokens=4096,
        reasoning="DeepSeek V3.1 671B offers maximum reasoning capability for "
                  "orchestrating complex multi-agent workflows and decision-making."
    ),
}

# Alternative configurations for different use cases
FAST_MODE_MODELS: dict[str, str] = {
    "writer": "gemini-3-flash-preview:cloud",
    "script": "gemini-3-flash-preview:cloud",
    "director": "nemotron-3-nano:30b-cloud",
    "cinematographer": "nemotron-3-nano:30b-cloud",
    "prompt_engineer": "minimax-m2.1:cloud",
    "consistency": "rnj-1:8b-cloud",
    "producer": "gemini-3-flash-preview:cloud",
}

QUALITY_MODE_MODELS: dict[str, str] = {
    "writer": "kimi-k2-thinking:cloud",
    "script": "qwen3-next:80b-cloud",
    "director": "deepseek-v3.1:671b-cloud",
    "cinematographer": "deepseek-v3.1:671b-cloud",
    "prompt_engineer": "qwen3-coder:480b-cloud",
    "consistency": "deepseek-v3.2:cloud",
    "producer": "kimi-k2-thinking:cloud",
}

BALANCED_MODE_MODELS: dict[str, str] = {
    "writer": "minimax-m2.1:cloud",
    "script": "qwen3-next:80b-cloud",
    "director": "deepseek-v3.2:cloud",
    "cinematographer": "deepseek-v3.2:cloud",
    "prompt_engineer": "qwen3-coder:480b-cloud",
    "consistency": "gemini-3-flash-preview:cloud",
    "producer": "deepseek-v3.2:cloud",
}


def get_model_for_agent(
    agent_type: Literal["writer", "script", "director", "cinematographer",
                        "prompt_engineer", "consistency", "producer"],
    mode: Literal["fast", "balanced", "quality"] = "balanced"
) -> str:
    """Get the optimal model for a specific agent and mode."""
    if mode == "fast":
        return FAST_MODE_MODELS[agent_type]
    elif mode == "quality":
        return QUALITY_MODE_MODELS[agent_type]
    else:
        return BALANCED_MODE_MODELS[agent_type]


def get_agent_config(agent_type: str) -> AgentModelConfig:
    """Get full configuration for an agent."""
    return AGENT_MODELS.get(agent_type)


def print_model_assignments():
    """Print the current model assignments."""
    print("\n🎬 GhostyStudio Agent Model Assignments\n")
    print("=" * 70)

    for agent_type, config in AGENT_MODELS.items():
        print(f"\n{config.agent_name}")
        print(f"  Model: {config.model}")
        print(f"  Temperature: {config.temperature}")
        print(f"  Max Tokens: {config.max_tokens}")
        print(f"  Reasoning: {config.reasoning}")

    print("\n" + "=" * 70)
    print("\nModes available: fast, balanced, quality")
    print("Use get_model_for_agent(agent_type, mode) to get model for a specific mode.")


if __name__ == "__main__":
    print_model_assignments()
