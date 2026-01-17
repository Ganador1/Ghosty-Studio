"""
Graph State Definitions.

Shared state models for the LangGraph pipeline to avoid circular imports.
"""

import operator
from typing import Annotated, Any, Dict, List, TypedDict


class SceneState(TypedDict):
    """Deep state for a single scene."""
    number: int
    beat_type: str
    narrative_description: str
    characters_present: List[str]
    prompt_image_master: str
    prompt_video_action: str
    shots: List[Any]  # List of Shot objects
    ltx_prompts: List[Any] # List of LTX2Prompt objects
    status: str  # 'pending', 'generated', 'approved', 'rejected'

class CinemaState(TypedDict):
    """Global Production State (The 'Bible')."""

    # Inputs
    initial_concept: str
    story_kind: str  # 'kids', 'real', 'fiction'
    
    # Narrative Assets
    story_structure: Dict[str, Any]  # The full JSON story object
    character_bible: Dict[str, Any]  # The full JSON bible object
    
    # Production Assets
    beat_sheet: List[SceneState]
    script: List[Dict[str, Any]]  # Full Scene objects serialized
    narration: Any  # NarrationScript object
    shots: List[Any]  # List of Shot objects with lora_configs
    ltx_prompts: List[Any]  # List of LTX2Prompt objects
    timeline: Any  # MasterTimeline object
    
    # Feedback & Loop
    feedback_history: Annotated[List[str], operator.add]
    iteration_count: int
    
    # Metadata
    current_stage: str  # 'writing', 'visualizing', 'critiquing', 'prompting', 'editing', 'judging'

