"""Configuration module for GhostyStudio."""

from ghostystudio.config.models import (
    AGENT_MODELS,
    AVAILABLE_MODELS,
    BALANCED_MODE_MODELS,
    FAST_MODE_MODELS,
    QUALITY_MODE_MODELS,
    AgentModelConfig,
    get_agent_config,
    get_model_for_agent,
)

__all__ = [
    "AGENT_MODELS",
    "AVAILABLE_MODELS",
    "FAST_MODE_MODELS",
    "BALANCED_MODE_MODELS",
    "QUALITY_MODE_MODELS",
    "get_model_for_agent",
    "get_agent_config",
    "AgentModelConfig",
]
