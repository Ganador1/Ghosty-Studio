"""
Timeline and Editing data models.
"""

from typing import Any, Optional
from pydantic import AliasChoices, BaseModel, Field, model_validator


class TimelineShot(BaseModel):
    """A shot positioned on the timeline."""

    shot_id: str = Field(
        description="Reference to the Shot ID",
        validation_alias=AliasChoices("shot_id", "id", "shot")
    )
    start_time: float = Field(
        default=0.0,
        description="Start time on the timeline",
        validation_alias=AliasChoices("start_time", "start", "time")
    )
    duration: float = Field(
        default=3.0,
        description="Duration in seconds",
        validation_alias=AliasChoices("duration", "length", "time_length")
    )
    scene_number: int = Field(
        default=0,
        description="Associated scene number",
        validation_alias=AliasChoices("scene_number", "scene")
    )


class TimelineTransition(BaseModel):
    """A transition between timeline elements."""

    type: str = Field(description="Type of transition (fade, cut, dissolve, wipe)")
    start_time: float = Field(description="When the transition begins")
    duration: float = Field(default=0.5, description="Duration of the transition")


class MasterTimeline(BaseModel):
    """Master production timeline for the video."""

    video_id: str = Field(
        default="prod_001",
        description="Unique ID for this production",
        validation_alias=AliasChoices("video_id", "id", "production_id")
    )
    title: str = Field(
        default="Untitled Video",
        description="Title of the video",
        validation_alias=AliasChoices("title", "video_title")
    )
    shots: list[TimelineShot] = Field(
        description="Ordered shots with timing",
        validation_alias=AliasChoices("shots", "timeline", "sequences")
    )
    transitions: list[TimelineTransition] = Field(
        default_factory=list,
        description="Transitions between shots"
    )
    total_duration: float = Field(
        description="Total video duration in seconds",
        validation_alias=AliasChoices("total_duration", "duration", "length")
    )
    fps: int = Field(default=24, description="Video frame rate")
    resolution: str = Field(default="4K", description="Target resolution")

    @model_validator(mode="before")
    @classmethod
    def flatten_master_timeline(cls, data: Any) -> Any:
        """Flatten nested 'master_timeline' or 'timeline' keys from LLM output."""
        if isinstance(data, dict):
            for key in ["master_timeline", "timeline", "output", "data"]:
                if key in data and isinstance(data[key], dict):
                    # Found nested data, flatten it
                    nested = data[key]
                    for k, v in nested.items():
                        if k not in data or not data[k]:
                            data[k] = v
                    break
        return data
