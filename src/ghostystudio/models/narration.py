import re
from typing import Any, Optional
from pydantic import AliasChoices, BaseModel, Field, field_validator, model_validator


class NarrationSegment(BaseModel):
    """A single segment of narration text."""

    text: str = Field(
        description="The narration text to be spoken",
        validation_alias=AliasChoices("text", "narration_text", "narration", "scene_description", "description")
    )
    start_time: float = Field(
        default=0.0,
        description="Start time in seconds from video start",
        validation_alias=AliasChoices("start_time", "start")
    )
    duration: float = Field(
        default=0.0,
        description="Estimated duration in seconds",
        validation_alias=AliasChoices("duration", "duration_seconds", "time")
    )
    scene_number: int = Field(
        default=0,
        description="Associated scene number",
        validation_alias=AliasChoices("scene_number", "scene_id", "segment_id")
    )
    scene_description: Optional[str] = Field(
        default=None,
        description="Brief description of the scene",
        validation_alias=AliasChoices("scene_description", "scene_desc", "description")
    )
    scene_reference: Optional[str] = Field(
        default=None,
        description="String reference to scene (e.g. SCENE 1)",
        validation_alias=AliasChoices("scene_reference", "scene")
    )
    tone: str = Field(default="informative", description="Emotional tone for this segment")
    pacing: str = Field(default="normal", description="Speaking pace (slow, normal, fast)")

    @field_validator("start_time", "duration", mode="before")
    @classmethod
    def parse_time_string(cls, v):
        if isinstance(v, str) and ":" in v:
            parts = v.split(":")
            if len(parts) == 2:
                return float(parts[0]) * 60 + float(parts[1])
        try:
            return float(v)
        except (ValueError, TypeError):
            return 0.0

    @field_validator("scene_number", mode="before")
    @classmethod
    def parse_scene_id(cls, v, info):
        if isinstance(v, int):
            return v
        if isinstance(v, str):
            # Extract number from "SCENE 1" or similar
            matches = re.findall(r"(\d+)", v)
            if matches:
                 return int(matches[0])
        return 0


class NarrationScript(BaseModel):
    """Full narration script for a documentary."""

    title: str = Field(
        description="Title of the documentary",
        validation_alias=AliasChoices("title", "documentary_title", "project_title")
    )
    segments: list[NarrationSegment] = Field(
        description="Ordered segments of narration",
        validation_alias=AliasChoices("segments", "narration_script", "script", "script_segments", "narration_segments")
    )
    total_duration: float = Field(
        default=0.0,
        description="Total estimated narration time",
        validation_alias=AliasChoices("total_duration", "total_duration_seconds", "total_estimated_duration_seconds", "length")
    )
    voice_profile: str = Field(default="professional_male", description="Recommended voice profile")
    
    @field_validator("total_duration", mode="before")
    @classmethod
    def parse_total_duration(cls, v):
        """Parse time strings like '02:15' into float seconds."""
        if isinstance(v, str) and ":" in v:
            parts = v.split(":")
            if len(parts) == 2:
                try:
                    return float(parts[0]) * 60 + float(parts[1])
                except (ValueError, TypeError):
                    pass
        try:
            return float(v)
        except (ValueError, TypeError):
            return 0.0

    @model_validator(mode="before")
    @classmethod
    def compute_total_duration(cls, data: Any) -> Any:
        """Auto-compute total_duration from segments if missing, and flatten metadata wrappers."""
        if isinstance(data, dict):
            # Handle various nested metadata structure names from different LLMs
            metadata_keys = ["documentary_info", "documentary_metadata", "info", "metadata", "doc_info"]
            doc_info = {}
            for k in metadata_keys:
                if k in data and isinstance(data[k], dict):
                    doc_info = data[k]
                    break
            
            if doc_info:
                # Flatten metadata into main dict
                if "title" not in data or not data["title"]:
                    data["title"] = doc_info.get("title", doc_info.get("documentary_title", ""))
                if "voice_profile" not in data or not data["voice_profile"]:
                    data["voice_profile"] = doc_info.get("voice_profile", "professional_male")
                if "total_duration" not in data or not data["total_duration"]:
                    data["total_duration"] = doc_info.get("total_duration", doc_info.get("total_duration_seconds", 0))
            
            # Check if total_duration is missing or zero
            total = data.get("total_duration") or data.get("total_duration_seconds") or data.get("total_estimated_duration_seconds")
            if not total or total == 0:
                # Try to compute from segments
                segments = data.get("segments") or data.get("narration_script") or []
                if segments:
                    computed = sum(seg.get("duration", 0) or seg.get("duration_seconds", 0) for seg in segments if isinstance(seg, dict))
                    data["total_duration"] = computed
        return data



