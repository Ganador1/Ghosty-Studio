"""
LTX-2 Prompt and Production Package models.

Final output formats for the production pipeline.
"""

import re
from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from ghostystudio.models.lora import LoRAConfig
from ghostystudio.models.scene import Scene, Shot
from ghostystudio.models.story import CharacterBible, Story


class LTX2Prompt(BaseModel):
    """
    Optimized prompt structure for LTX-2 model.
    Follows the 6-part shot-note format for maximum quality.
    """

    # Identification
    shot_id: str = Field(description="Unique ID: scene_X_shot_Y")
    scene_number: int = Field(default=1, description="Parent scene number")
    shot_number: int = Field(default=1, description="Shot number within scene")

    # The 6 parts
    scene_anchor: str = Field(
        description="Location, time of day, atmosphere. Sets the visual foundation."
    )
    subject_action: str = Field(
        description="Who/what + present-tense action verbs. Include physical details."
    )
    camera_lens: str = Field(
        description="Movement type, focal length mm, f-stop, framing, stability."
    )
    visual_style: str = Field(
        description="Color science, contrast, grading, film emulation."
    )
    motion_time: str = Field(
        description="Speed, frame rate feel, shutter angle, motion blur."
    )
    audio_cues: Optional[str] = Field(
        default=None,
        description="Audio sync markers and sound descriptions if needed."
    )
    
    # Enhanced Audio Description (2025 Best Practice)
    ambient_audio: Optional[str] = Field(
        default=None,
        description="Ambient sounds and environmental audio (e.g., 'rustling leaves, distant thunder')"
    )
    dialogue: Optional[str] = Field(
        default=None,
        description="Spoken dialogue in quotes with character attribution (e.g., '\"Houston, we have a problem.\" - Armstrong')"
    )
    music_cue: Optional[str] = Field(
        default=None,
        description="Music description with mood and instrumentation (e.g., 'Tense orchestral strings in G minor')"
    )
    
    # Emotional Micro-Arc (2025 Best Practice)
    emotional_arc: Optional[str] = Field(
        default=None,
        description="The emotional journey of this shot (e.g., 'curiosity → discovery → awe')"
    )
    
    # Motion Quality Keywords (2025 Best Practice)
    motion_keywords: list[str] = Field(
        default_factory=lambda: ["natural motion blur", "smooth camera movement"],
        description="LTX-2 motion quality keywords to enforce (e.g., 'natural motion blur', '180-degree shutter feel')"
    )
    
    # DSPy Optimization (2025 Advanced)
    optimized_paragraph: Optional[str] = Field(
        default=None,
        description="DSPy-optimized version of the final prompt (the perfect paragraph)"
    )


    # Technical specs
    resolution: Literal["720p", "1080p", "1440p", "4K"] = Field(default="4K")
    fps: int = Field(default=50, ge=24, le=50)
    duration_seconds: float = Field(ge=1.0, le=20.0, default=5.0)
    
    @model_validator(mode="before")
    @classmethod
    def extract_scene_shot_from_id(cls, data: Any) -> Any:
        """Extract scene_number and shot_number from shot_id if not provided."""
        if isinstance(data, dict):
            shot_id = data.get("shot_id", "")
            # If scene_number or shot_number missing, try to extract from shot_id
            if "scene_number" not in data or data.get("scene_number") is None:
                match = re.search(r"scene_(\d+)", shot_id)
                if match:
                    data["scene_number"] = int(match.group(1))
            if "shot_number" not in data or data.get("shot_number") is None:
                match = re.search(r"shot_(\d+)", shot_id)
                if match:
                    data["shot_number"] = int(match.group(1))
        return data

    @field_validator("fps", mode="before")
    @classmethod
    def clamp_fps(cls, v):
        """Clamp fps to valid range."""
        if v is None:
            return 50
        try:
            val = int(v)
            if val < 24:
                return 24
            if val > 50:
                return 50
            return val
        except (ValueError, TypeError):
            return 50

    @field_validator("resolution", mode="before")
    @classmethod
    def normalize_resolution(cls, v):
        if not isinstance(v, str):
            return v
        v_clean = v.strip().lower()
        if "3840" in v_clean or "2160" in v_clean:
            return "4K"
        if "1920" in v_clean or "1080" in v_clean:
            return "1080p"
        if "1280" in v_clean or "720" in v_clean:
            return "720p"
        if "2560" in v_clean or "1440" in v_clean:
            return "1440p"
        return v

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

        if value < 1.0:
            return 1.0
        if value > 20.0:
            return 20.0
        return value

    @field_validator("camera_lens", mode="before")
    @classmethod
    def normalize_camera_lens(cls, v):
        if not isinstance(v, str):
            return v
        cleaned = v.strip()
        # The prompt template already prefixes with "Camera:" in `to_paragraph`.
        # Many LLMs repeat it, producing "Camera: Camera: ...".
        lowered = cleaned.lower()
        if lowered.startswith("camera:"):
            cleaned = cleaned.split(":", 1)[1].strip()
        # Also strip common LLM phrasing like "Camera remains static..." so we don't get
        # "Camera: Camera remains..." after `to_paragraph` adds its prefix.
        cleaned = re.sub(
            r"(?i)^camera\s+(remains|stays|maintains|is)\s+", "", cleaned
        ).strip()
        cleaned = re.sub(r"(?i)^camera\s+", "", cleaned).strip()
        return cleaned

    # Character reference
    characters_in_shot: list[str] = Field(
        default_factory=list,
        description="Characters appearing in this shot (for consistency tracking)"
    )

    # LoRA configuration
    lora_configs: list[LoRAConfig] = Field(
        default_factory=list,
        description="LoRAs to apply for this shot"
    )

    def to_paragraph(self) -> str:
        """
        Combine all parts into a single flowing paragraph as LTX-2 expects.
        This is the final prompt format sent to the model.
        Enhanced with 2025 best practices: audio layers, motion keywords, emotional arc.
        """
        # 1. Style comes first with specific prefix
        style_clean = self.visual_style.strip()
        if style_clean.lower().startswith("style:"):
            style_clean = style_clean[6:].strip()

        parts = [f"Style: {style_clean}"]

        # 2. Scene Anchor
        if self.scene_anchor:
            parts.append(self.scene_anchor)

        # 3. Subject Action
        if self.subject_action:
            parts.append(self.subject_action)

        # 4. Camera (Natural description)
        if self.camera_lens:
            parts.append(self.camera_lens)

        # 5. Motion + Time with keywords
        motion_desc = self.motion_time or ""
        if self.motion_keywords:
            # Append quality keywords if not already present
            keywords_to_add = [kw for kw in self.motion_keywords if kw.lower() not in motion_desc.lower()]
            if keywords_to_add:
                motion_desc = f"{motion_desc}, {', '.join(keywords_to_add)}" if motion_desc else ", ".join(keywords_to_add)
        if motion_desc:
            parts.append(motion_desc)

        # 6. Audio Layer (Enhanced 2025)
        audio_parts = []
        if self.ambient_audio:
            audio_parts.append(f"Ambient: {self.ambient_audio}")
        if self.dialogue:
            audio_parts.append(self.dialogue)
        if self.music_cue:
            audio_parts.append(f"Music: {self.music_cue}")
        if self.audio_cues:  # Legacy field
            audio_parts.append(self.audio_cues)
        
        if audio_parts:
            parts.append(" | ".join(audio_parts))

        # Join logic: Style is followed by a comma, rest are sentences
        full_text = parts[0] + ", "  # "Style: xxx, "
        rest_of_text = ". ".join(part.strip(" .") for part in parts[1:] if part)

        if rest_of_text:
            full_text += rest_of_text + "."

        return full_text

    def to_comfyui_format(self) -> dict:
        """
        Format for ComfyUI LTX-2 workflow integration with LoRA metadata.
        """
        result = {
            "prompt": self.to_paragraph(),
            "width": {"720p": 1280, "1080p": 1920, "1440p": 2560, "4K": 3840}.get(
                self.resolution, 3840
            ),
            "height": {"720p": 720, "1080p": 1080, "1440p": 1440, "4K": 2160}.get(
                self.resolution, 2160
            ),
            "fps": self.fps,
            "duration": self.duration_seconds,
        }

        # Add LoRA metadata if present
        if self.lora_configs:
            result["loras"] = [
                {
                    "name": lora.lora_file,
                    "weight": lora.weight,
                    "category": lora.category,
                }
                for lora in self.lora_configs
            ]

        return result


class ShotPromptPair(BaseModel):
    """A shot with its generated LTX-2 prompt."""

    shot: Shot = Field(description="The original shot specification")
    prompt: LTX2Prompt = Field(description="The generated LTX-2 prompt")


class SceneProduction(BaseModel):
    """A scene with all its shots and prompts."""

    scene: Scene = Field(description="The original scene")
    shots: list[ShotPromptPair] = Field(description="All shots with their prompts")


class ValidationIssue(BaseModel):
    """An issue found during consistency validation."""

    severity: Literal["warning", "error"] = Field(description="Issue severity")
    location: str = Field(description="Where the issue was found (scene/shot)")
    issue_type: str = Field(description="Type of issue")
    description: str = Field(description="Description of the issue")
    suggestion: str = Field(description="Suggested fix")


class ValidationReport(BaseModel):
    """Report from the Consistency Agent."""

    is_valid: bool = Field(description="Whether production passed validation")
    issues: list[ValidationIssue] = Field(default_factory=list)
    warnings_count: int = Field(default=0)
    errors_count: int = Field(default=0)
    notes: list[str] = Field(default_factory=list)

    @field_validator("notes", mode="before")
    @classmethod
    def normalize_notes(cls, v):
        if v is None:
            return []
        if isinstance(v, str):
            cleaned = v.strip()
            return [cleaned] if cleaned else []
        return v


class ProductionPackage(BaseModel):
    """
    Complete production package output.
    The final deliverable from the pipeline.
    """

    # Metadata
    project_title: str = Field(description="Project title")
    generated_at: datetime = Field(default_factory=datetime.now)
    version: str = Field(default="1.0.0")
    pipeline_version: str = Field(default="ghostystudio-0.1.0")

    # Run metadata (filled by producer/pipeline)
    metadata: dict[str, Any] = Field(default_factory=dict)

    # Story
    story: Story = Field(description="The complete story")
    character_bible: CharacterBible = Field(description="Character and world bible")

    # Production
    scenes: list[SceneProduction] = Field(description="All scenes with prompts")

    # Validation
    validation: ValidationReport = Field(description="Consistency validation report")

    # Statistics
    total_scenes: int = Field(default=0)
    total_shots: int = Field(default=0)
    total_duration_seconds: float = Field(default=0.0)

    # Export metadata (filled by pipeline/exporter)
    export_dir: Optional[str] = Field(default=None, description="Last export directory path")

    def compute_statistics(self) -> None:
        """Compute production statistics."""
        self.total_scenes = len(self.scenes)
        self.total_shots = sum(len(sp.shots) for sp in self.scenes)
        self.total_duration_seconds = sum(
            shot.prompt.duration_seconds
            for sp in self.scenes
            for shot in sp.shots
        )

    def get_all_prompts(self) -> list[LTX2Prompt]:
        """Get all prompts in order."""
        prompts = []
        for scene_prod in self.scenes:
            for shot_pair in scene_prod.shots:
                prompts.append(shot_pair.prompt)
        return prompts

    def to_prompt_list(self) -> list[dict]:
        """Export prompts as list of dicts for JSON export."""
        return [
            {
                "shot_id": p.shot_id,
                "scene": p.scene_number,
                "shot": p.shot_number,
                "prompt": p.to_paragraph(),
                "resolution": p.resolution,
                "fps": p.fps,
                "duration": p.duration_seconds,
                "characters": p.characters_in_shot,
            }
            for p in self.get_all_prompts()
        ]

    def to_comfyui_batch(self) -> list[dict]:
        """Export in ComfyUI batch format."""
        return [p.to_comfyui_format() for p in self.get_all_prompts()]
