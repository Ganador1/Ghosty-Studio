"""
Scene and Shot data models.

Used by Script, Director, and Cinematographer agents.
"""

from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator


def normalize_literal(value: Any, valid_options: list[str], default: str) -> str:
    """Normalize a string to match Literal options (case-insensitive)."""
    if not isinstance(value, str):
        return default

    value_lower = value.lower().strip()

    # Direct match
    for opt in valid_options:
        if value_lower == opt.lower():
            return opt

    # Partial match
    for opt in valid_options:
        if opt.lower() in value_lower or value_lower in opt.lower():
            return opt

    # Special mappings
    mappings = {
        # Duration hints
        "5s": "brief", "3s": "brief", "2s": "brief",
        "8s": "normal", "10s": "normal", "7s": "normal",
        "15s": "extended", "20s": "extended",
        "short": "brief", "long": "extended",

        # Time of day
        "n/a": "night", "any": "afternoon", "daytime": "noon",
        "sunset": "dusk", "sunrise": "dawn",

        # Indoor/outdoor
        "interior": "indoor", "exterior": "outdoor", "mixed": "both",

        # Tension
        "extreme": "climactic", "zero": "low", "calm": "low",
        "intense": "high", "moderate": "medium",
        "extreme to zero": "climactic",  # Edge case from LLM
    }

    if value_lower in mappings:
        return mappings[value_lower]

    return default


class Location(BaseModel):
    """A location where scenes take place."""

    name: str = Field(description="Location name")
    description: str = Field(description="Detailed visual description")
    indoor_outdoor: str = Field(default="outdoor", description="Interior or exterior")
    visual_elements: list[str] = Field(
        default_factory=list, description="Key visual elements in this location"
    )
    atmosphere: str = Field(default="", description="Mood and atmosphere of the location")

    @field_validator("visual_elements", mode="before")
    @classmethod
    def normalize_visual_elements(cls, v):
        if isinstance(v, str):
            import re
            parts = re.split(r'[,;.]', v)
            return [p.strip() for p in parts if p.strip()]
        return v if v else []

    @field_validator("indoor_outdoor", mode="before")
    @classmethod
    def normalize_indoor_outdoor(cls, v):
        return normalize_literal(v, ["indoor", "outdoor", "both"], "outdoor")


class DialogueLine(BaseModel):
    """A line of dialogue in a scene."""

    character: str = Field(description="Character speaking")
    line: str = Field(description="The dialogue text")
    subtext: str = Field(default="", description="What the character really means")
    delivery: str = Field(default="", description="How the line should be delivered")


class ActionBeat(BaseModel):
    """An action or event within a scene."""

    description: str = Field(description="What happens")
    characters_involved: list[str] = Field(
        default_factory=list, description="Characters in this beat"
    )
    duration_hint: str = Field(default="normal", description="Relative duration")
    importance: str = Field(default="medium", description="Story importance of this beat")

    @field_validator("duration_hint", mode="before")
    @classmethod
    def normalize_duration(cls, v):
        return normalize_literal(v, ["brief", "normal", "extended"], "normal")

    @field_validator("importance", mode="before")
    @classmethod
    def normalize_importance(cls, v):
        return normalize_literal(v, ["low", "medium", "high", "critical"], "medium")


class Scene(BaseModel):
    """A complete scene in the story."""

    scene_number: int = Field(ge=1, description="Scene number")
    act: int = Field(ge=1, le=3, default=1, description="Which act this scene is in")

    # Setting
    location: Location = Field(description="Where the scene takes place")
    time_of_day: str = Field(default="afternoon", description="Time of day")
    weather: Optional[str] = Field(default=None, description="Weather conditions if relevant")

    # Characters
    characters_present: list[str] = Field(
        default_factory=list, description="Characters in this scene"
    )

    # Scene content
    scene_heading: str = Field(default="", description="INT./EXT. LOCATION - TIME format")
    summary: str = Field(default="", description="Brief summary of what happens")
    beat_line: str = Field(default="", description="One-sentence scene beat line (goal, obstacle, turn, consequence)")
    action_beats: list[ActionBeat] = Field(
        default_factory=list, description="Sequence of events/actions"
    )
    dialogue: list[DialogueLine] = Field(
        default_factory=list, description="Dialogue in the scene"
    )

    # Scene purpose
    purpose: str = Field(default="", description="Why this scene exists - what it accomplishes")
    emotional_arc: str = Field(default="", description="Emotional journey within the scene")
    tension_level: str = Field(default="medium", description="Tension/intensity level")

    # Continuity
    begins_with: str = Field(default="", description="Opening moment/image")
    ends_with: str = Field(default="", description="Closing moment/image")

    # Duration
    estimated_duration_seconds: int = Field(
        default=30,
        ge=1,
        description="Estimated scene duration in seconds",
    )

    @field_validator("characters_present", mode="before")
    @classmethod
    def normalize_characters(cls, v):
        if not v:
            return []
        result = []
        for item in v:
            if isinstance(item, str):
                result.append(item)
            elif isinstance(item, dict) and "name" in item:
                result.append(item["name"])
            elif isinstance(item, dict):
                # Try to extract any string value
                for val in item.values():
                    if isinstance(val, str):
                        result.append(val)
                        break
        return result

    @field_validator("time_of_day", mode="before")
    @classmethod
    def normalize_time(cls, v):
        return normalize_literal(
            v,
            ["dawn", "morning", "noon", "afternoon", "dusk", "evening", "night", "late_night"],
            "afternoon"
        )

    @field_validator("tension_level", mode="before")
    @classmethod
    def normalize_tension(cls, v):
        return normalize_literal(v, ["low", "medium", "high", "climactic"], "medium")

    @field_validator("act", mode="before")
    @classmethod
    def normalize_act(cls, v):
        if isinstance(v, str):
            # Handle "Act 1: Title" format
            import re
            match = re.search(r'(\d+)', v)
            if match:
                return int(match.group(1))
            return 1
        return v

    @field_validator("scene_heading", mode="after")
    @classmethod
    def fill_scene_heading(cls, v: str, info):
        if isinstance(v, str) and v.strip():
            return v

        data = info.data or {}
        location = data.get("location")
        time_of_day = data.get("time_of_day") or ""

        indoor_outdoor = getattr(location, "indoor_outdoor", "") if location else ""
        if isinstance(indoor_outdoor, str):
            io = indoor_outdoor.lower().strip()
        else:
            io = ""

        prefix = "INT./EXT."
        if io == "indoor":
            prefix = "INT."
        elif io == "outdoor":
            prefix = "EXT."

        loc_name = getattr(location, "name", "") if location else ""
        loc_name = loc_name.strip() if isinstance(loc_name, str) else ""
        if not loc_name:
            loc_name = "LOCATION"

        tod = str(time_of_day).strip().upper() if time_of_day else ""
        if not tod:
            tod = "TIME"

        return f"{prefix} {loc_name} - {tod}"

    @field_validator("summary", mode="after")
    @classmethod
    def fill_summary(cls, v: str, info):
        if isinstance(v, str) and v.strip():
            return v

        data = info.data or {}
        action_beats = data.get("action_beats") or []
        if action_beats:
            first = action_beats[0]
            desc = getattr(first, "description", "")
            if isinstance(desc, str) and desc.strip():
                return desc.strip()

        purpose = data.get("purpose")
        if isinstance(purpose, str) and purpose.strip():
            return purpose.strip()

        begins_with = data.get("begins_with")
        if isinstance(begins_with, str) and begins_with.strip():
            return begins_with.strip()

        return ""


class CameraMovement(BaseModel):
    """Camera movement specification."""

    movement_type: str = Field(default="static", description="Type of camera movement")
    speed: str = Field(default="medium", description="Speed of movement")
    direction: Optional[str] = Field(default=None, description="Direction of movement")
    motivation: str = Field(default="", description="Why this movement")

    @field_validator("movement_type", mode="before")
    @classmethod
    def normalize_movement(cls, v):
        valid = [
            "static", "pan", "tilt", "dolly_in", "dolly_out", "dolly_right", "dolly_left",
            "track", "push_in", "crane_up", "crane_down", "orbital", "handheld",
            "steadicam", "zoom_in", "zoom_out", "whip_pan"
        ]
        return normalize_literal(v, valid, "static")

    @field_validator("speed", mode="before")
    @classmethod
    def normalize_speed(cls, v):
        return normalize_literal(v, ["very_slow", "slow", "medium", "fast", "very_fast"], "medium")


class LensSpec(BaseModel):
    """Lens specifications for a shot."""

    focal_length_mm: int = Field(default=50, ge=12, le=400, description="Focal length in mm")
    aperture: float = Field(default=2.8, ge=1.0, le=22.0, description="F-stop value")
    depth_of_field: str = Field(default="moderate", description="Depth of field")
    lens_character: str = Field(default="neutral", description="Lens aesthetic")

    @field_validator("focal_length_mm", mode="before")
    @classmethod
    def normalize_focal(cls, v):
        if isinstance(v, str):
            import re
            match = re.search(r'(\d+)', v)
            if match:
                return int(match.group(1))
            return 50
        return v

    @field_validator("aperture", mode="before")
    @classmethod
    def normalize_aperture(cls, v):
        if isinstance(v, str):
            import re
            match = re.search(r'[\d.]+', v)
            if match:
                return float(match.group())
            return 2.8
        return v

    @field_validator("depth_of_field", mode="before")
    @classmethod
    def normalize_dof(cls, v):
        return normalize_literal(v, ["shallow", "moderate", "deep"], "moderate")


class LightingSetup(BaseModel):
    """Lighting setup for a shot."""

    style: str = Field(default="natural", description="Overall lighting style")
    key_light_position: str = Field(
        default="45 degrees camera left", description="Position of main light"
    )
    key_light_quality: str = Field(default="soft", description="Hard or soft shadows")
    fill_ratio: Optional[str] = Field(default=None, description="Fill light ratio")
    color_temperature: str = Field(default="neutral", description="Color temperature")
    practical_lights: list[str] = Field(default_factory=list, description="Visible light sources")
    atmosphere: str = Field(default="", description="Atmospheric elements")
    motivation: str = Field(default="", description="Story motivation for lighting choices")

    @field_validator("practical_lights", mode="before")
    @classmethod
    def normalize_practical_lights(cls, v):
        if isinstance(v, str):
            # Convert single string to list
            return [v] if v else []
        if isinstance(v, dict):
            # Common LLM pattern: a single structured light object
            light_type = v.get("light_type") or v.get("type") or "practical"
            details = v.get("details") or v.get("notes") or v.get("color") or ""
            text = f"{light_type}: {details}".strip(": ")
            return [text] if text else []
        if isinstance(v, list):
            items: list[str] = []
            for item in v:
                if isinstance(item, str) and item.strip():
                    items.append(item.strip())
                elif isinstance(item, dict):
                    light_type = item.get("light_type") or item.get("type") or "practical"
                    details = item.get("details") or item.get("notes") or item.get("color") or ""
                    text = f"{light_type}: {details}".strip(": ")
                    if text:
                        items.append(text)
            return items
        return v if v else []

    @field_validator("fill_ratio", mode="before")
    @classmethod
    def normalize_fill_ratio(cls, v):
        if v is None:
            return None
        if isinstance(v, (int, float)):
            # LLM sometimes outputs numeric ratios (e.g., 0.2) instead of strings like "4:1"
            return str(v)
        return str(v).strip() if v else None

    @field_validator("atmosphere", mode="before")
    @classmethod
    def normalize_atmosphere(cls, v):
        if isinstance(v, str):
            return v
        if isinstance(v, dict):
            # Common LLM pattern: {effect: ..., density: ..., notes: ...}
            parts: list[str] = []
            for key in ["effect", "density", "notes", "description"]:
                if key in v and v[key]:
                    parts.append(str(v[key]))
            return "; ".join(parts) if parts else str(v)
        if isinstance(v, list):
            parts: list[str] = []
            for item in v:
                if isinstance(item, str) and item.strip():
                    parts.append(item.strip())
                elif isinstance(item, dict):
                    effect = item.get("effect") or item.get("type") or ""
                    notes = item.get("notes") or item.get("description") or ""
                    text = f"{effect}: {notes}".strip(": ")
                    if text:
                        parts.append(text)
            return "; ".join(parts)
        return ""

    @field_validator("style", mode="before")
    @classmethod
    def normalize_style(cls, v):
        valid = [
            "high_key", "low_key", "natural", "chiaroscuro", "golden_hour",
            "blue_hour", "moonlight", "practical", "silhouette", "rembrandt",
            "split", "underlighting", "top_lighting"
        ]
        return normalize_literal(v, valid, "natural")

    @field_validator("key_light_quality", mode="before")
    @classmethod
    def normalize_quality(cls, v):
        return normalize_literal(v, ["hard", "soft", "mixed"], "soft")

    @field_validator("color_temperature", mode="before")
    @classmethod
    def normalize_temp(cls, v):
        return normalize_literal(v, ["warm", "neutral", "cool", "mixed"], "neutral")


class Shot(BaseModel):
    """A complete shot within a scene."""

    shot_id: str = Field(default="", description="Unique identifier for the shot")
    shot_number: int = Field(ge=1, description="Shot number within scene")
    scene_number: int = Field(default=1, ge=1, description="Parent scene number")

    @field_validator("shot_id", mode="before")
    @classmethod
    def ensure_shot_id(cls, v, info):
        if v: return v
        data = info.data or {}
        sn = data.get("scene_number", 1)
        shn = data.get("shot_number", 1)
        return f"s{sn}_sh{shn}"

    # Framing
    shot_type: str = Field(default="medium", description="Type of shot")

    # Subject
    subject: str = Field(default="", description="Main subject of the shot")
    action: str = Field(default="", description="What happens in the shot - present tense")

    # Technical
    camera_movement: Optional[CameraMovement] = Field(
        default=None, description="Camera movement if any"
    )
    lens: Optional[LensSpec] = Field(default=None, description="Lens specifications")
    lighting: Optional[LightingSetup] = Field(default=None, description="Lighting setup")
    lora_configs: list[Any] = Field(
        default_factory=list, description="LoRA configurations for this shot"
    )
    
    # 2025 Enhancement: Emotional Micro-Arc
    emotional_arc: Optional[str] = Field(
        default=None,
        description="The emotional journey of this shot (e.g., 'curiosity → discovery → awe')"
    )

    # Timing
    duration_seconds: float = Field(
        default=5.0, ge=1.0, le=20.0, description="Shot duration in seconds"
    )

    @field_validator("duration_seconds", mode="before")
    @classmethod
    def normalize_duration_seconds(cls, v):
        if v is None:
            return v
        if isinstance(v, str):
            cleaned = v.strip().lower().replace("seconds", "").replace("second", "")
            cleaned = cleaned.replace("secs", "").replace("sec", "").replace("s", "").strip()
            v = cleaned or v
        try:
            value = float(v)
        except (TypeError, ValueError):
            return v

        # Clamp to avoid LLM edge cases like 0.8s
        if value < 1.0:
            return 1.0
        if value > 20.0:
            return 20.0
        return value

    @field_validator("camera_movement", mode="before")
    @classmethod
    def normalize_camera_movement(cls, v):
        if v is None:
            return None
        if isinstance(v, str):
            # Convert string to CameraMovement object
            return CameraMovement(movement_type=v)
        return v

    # Visual style
    color_palette: str = Field(default="", description="Color palette for this shot")
    visual_style: str = Field(default="", description="Visual style notes")

    @field_validator("color_palette", mode="before")
    @classmethod
    def normalize_color_palette(cls, v):
        if isinstance(v, list):
            # Convert list to comma-separated string
            return ", ".join(str(c) for c in v)
        if isinstance(v, dict):
            # Common LLM pattern: structured palette
            dominant = v.get("dominant_colors") or v.get("colors") or v.get("palette")
            if isinstance(dominant, list) and dominant:
                return ", ".join(str(c) for c in dominant)
            # Fallback: flatten key fields into a readable string
            parts: list[str] = []
            for key in ["mood", "notes", "grading", "film_stock", "film_emulation"]:
                if key in v and v[key]:
                    parts.append(f"{key}: {v[key]}")
            return "; ".join(parts) if parts else str(v)
        return v if v else ""

    @field_validator("visual_style", mode="before")
    @classmethod
    def normalize_visual_style(cls, v):
        if isinstance(v, dict):
            parts: list[str] = []
            for key in [
                "grading_approach",
                "film_emulation",
                "contrast",
                "saturation",
                "notes",
                "highlights",
                "shadows",
            ]:
                if key in v and v[key]:
                    parts.append(f"{key}: {v[key]}")
            return "; ".join(parts) if parts else str(v)
        if isinstance(v, list):
            return "; ".join(str(x) for x in v if x)
        return v if v else ""

    # Story
    purpose: str = Field(default="", description="What this shot communicates")
    emotional_beat: str = Field(default="", description="Emotional moment this captures")

    # Transitions
    transition_in: str = Field(default="cut", description="Transition from previous shot")
    transition_out: str = Field(default="cut", description="Transition to next shot")

    # Output format
    resolution: str = Field(default="4K", description="Target resolution")
    fps: int = Field(default=50, ge=24, le=60, description="Target frame rate")

    @field_validator("fps", mode="before")
    @classmethod
    def normalize_fps(cls, v):
        if v is None:
            return 50
        try:
            val = int(v)
            if val < 24: return 24
            if val > 60: return 60
            return val
        except (ValueError, TypeError):
            return 50

    @field_validator("shot_type", mode="before")
    @classmethod
    def normalize_shot_type(cls, v):
        valid = [
            "extreme_wide", "wide", "full", "medium_wide", "medium",
            "medium_close", "close_up", "extreme_close_up", "over_shoulder",
            "two_shot", "insert", "point_of_view"
        ]
        return normalize_literal(v, valid, "medium")

    @field_validator("transition_in", "transition_out", mode="before")
    @classmethod
    def normalize_transition(cls, v):
        return normalize_literal(v, ["cut", "dissolve", "fade_in", "fade_out", "wipe"], "cut")

    @field_validator("resolution", mode="before")
    @classmethod
    def normalize_resolution(cls, v):
        return normalize_literal(v, ["720p", "1080p", "1440p", "4K"], "4K")
