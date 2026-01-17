"""
LoRA Models for LTX-2 Video Generation

Pydantic models for LoRA configuration, selection, and metadata.
"""

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator


class LoRAConfig(BaseModel):
    """Configuration for a single LoRA to be applied."""

    lora_name: str = Field(
        description="Name of the LoRA (e.g., 'dolly_in', 'detailer')"
    )
    lora_file: str = Field(
        default="unknown.safetensors",
        description="Filename of the LoRA (e.g., 'ltx2-19b-lora-dolly-in.safetensors')"
    )
    weight: float = Field(
        default=0.7,
        ge=0.0,
        le=1.0,
        description="Weight/strength of the LoRA (0.0-1.0)"
    )
    category: Literal["camera_movement", "control", "enhancement"] = Field(
        default="enhancement",
        description="Category of LoRA"
    )
    justification: Optional[str] = Field(
        default=None,
        description="Why this LoRA was selected for this shot"
    )

    @field_validator("weight")
    @classmethod
    def validate_weight(cls, v: float) -> float:
        """Ensure weight is in valid range."""
        if v < 0.0:
            return 0.0
        if v > 1.0:
            return 1.0
        return v

    @field_validator("category", mode="before")
    @classmethod
    def normalize_category(cls, v):
        """Normalize category values from LLM output."""
        if not isinstance(v, str):
            return v

        v_lower = v.lower().strip()

        # Map common LLM variations to valid values
        category_map = {
            "camera": "camera_movement",
            "camera_movement": "camera_movement",
            "movement": "camera_movement",
            "cam": "camera_movement",
            "ic-lora": "control",
            "ic_lora": "control",
            "control": "control",
            "pose": "control",
            "depth": "control",
            "canny": "control",
            "enhancement": "enhancement",
            "enhance": "enhancement",
            "detailer": "enhancement",
            "detail": "enhancement",
        }

        return category_map.get(v_lower, "enhancement")


class LoRASelection(BaseModel):
    """LoRA selections for a specific shot."""

    shot_id: str = Field(
        description="ID of the shot these LoRAs apply to (e.g., 'scene_1_shot_3')"
    )
    scene_number: int = Field(
        description="Scene number"
    )
    shot_number: int = Field(
        description="Shot number within scene"
    )
    selected_loras: list[LoRAConfig] = Field(
        default_factory=list,
        description="List of LoRAs selected for this shot"
    )
    selection_reasoning: Optional[str] = Field(
        default=None,
        description="Overall reasoning for the LoRA combination chosen"
    )
    conflicts_resolved: list[str] = Field(
        default_factory=list,
        description="Any conflicts that were resolved during selection"
    )

    @field_validator("conflicts_resolved", mode="before")
    @classmethod
    def normalize_conflicts(cls, v):
        """Convert string conflicts to list."""
        if v is None:
            return []
        if isinstance(v, str):
            # LLM sometimes returns single string instead of list
            return [v] if v.strip() else []
        return v

    def get_lora_names(self) -> list[str]:
        """Get list of LoRA names."""
        return [lora.lora_name for lora in self.selected_loras]

    def get_total_weight(self) -> float:
        """Get sum of all LoRA weights."""
        return sum(lora.weight for lora in self.selected_loras)

    def has_camera_lora(self) -> bool:
        """Check if any camera movement LoRA is selected."""
        return any(
            lora.category == "camera_movement"
            for lora in self.selected_loras
        )

    def get_camera_loras(self) -> list[LoRAConfig]:
        """Get all camera movement LoRAs."""
        return [
            lora for lora in self.selected_loras
            if lora.category == "camera_movement"
        ]

    def get_control_loras(self) -> list[LoRAConfig]:
        """Get all control LoRAs (IC-LoRAs)."""
        return [
            lora for lora in self.selected_loras
            if lora.category == "control"
        ]

    def get_enhancement_loras(self) -> list[LoRAConfig]:
        """Get all enhancement LoRAs (like detailer)."""
        return [
            lora for lora in self.selected_loras
            if lora.category == "enhancement"
        ]


class LoRASelectorOutput(BaseModel):
    """Output from the LoRA Selector Agent."""

    selections: list[LoRASelection] = Field(
        description="LoRA selections for all shots processed"
    )

    def get_selection_for_shot(self, shot_id: str) -> LoRASelection | None:
        """Get LoRA selection for a specific shot ID."""
        for selection in self.selections:
            if selection.shot_id == shot_id:
                return selection
        return None

    def get_total_loras_used(self) -> int:
        """Get total number of unique LoRAs used across all shots."""
        all_lora_names = set()
        for selection in self.selections:
            all_lora_names.update(selection.get_lora_names())
        return len(all_lora_names)

    def get_lora_usage_stats(self) -> dict[str, int]:
        """Get usage count for each LoRA."""
        stats: dict[str, int] = {}
        for selection in self.selections:
            for lora in selection.selected_loras:
                stats[lora.lora_name] = stats.get(lora.lora_name, 0) + 1
        return stats


class ControlImageRequirement(BaseModel):
    """Requirement for control images needed by IC-LoRAs."""

    lora_name: str = Field(
        description="Name of the LoRA requiring the control image"
    )
    control_type: Literal["pose", "depth", "canny", "none"] = Field(
        description="Type of control image needed"
    )
    source_image_path: Optional[str] = Field(
        default=None,
        description="Path to the source image to derive control from"
    )
    processing_required: bool = Field(
        default=True,
        description="Whether preprocessing is needed to generate the control image"
    )
    preprocessing_method: Optional[str] = Field(
        default=None,
        description="Method to use for preprocessing (e.g., 'openpose', 'midas_depth', 'canny_edge')"
    )
