"""
Image Reference Agent - Visual Frame Generator

Creates image prompts for start/end reference frames
that LTX-2 can use for image-to-video generation.
"""

from typing import Any

from pydantic import BaseModel, Field

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.models.scene import Shot


class ImagePrompt(BaseModel):
    """An image prompt for reference frame generation."""

    shot_id: str = Field(description="Reference to shot: scene_X_shot_Y")
    frame_type: str = Field(description="start or end")

    # Image prompt components
    scene_description: str = Field(description="Overall scene description")
    character_description: str = Field(description="Characters in frame with exact appearance")
    pose_action: str = Field(description="Character pose/action frozen in time")
    composition: str = Field(description="Framing, camera angle, position")
    lighting_mood: str = Field(description="Lighting and atmosphere")
    texture_details: str = Field(description="Specific material textures (e.g. rough stone, silk sheen, rust)")
    style_tags: str = Field(description="Art style tags: cinematic, photorealistic, etc.")

    # Technical
    aspect_ratio: str = Field(default="16:9", description="Image aspect ratio")

    def to_prompt(self) -> str:
        """Combine into a single image generation prompt."""
        parts = [
            self.scene_description,
            self.character_description,
            self.pose_action,
            self.composition,
            self.lighting_mood,
            self.texture_details,
            self.style_tags,
        ]
        return ", ".join(part for part in parts if part)

    def to_flux_format(self) -> dict:
        """Format for Flux/SDXL image generation."""
        return {
            "prompt": self.to_prompt(),
            "negative_prompt": "blurry, low quality, distorted, ugly, deformed",
            "aspect_ratio": self.aspect_ratio,
        }


class ShotImagePair(BaseModel):
    """Start and end frame prompts for a shot."""

    shot_id: str = Field(description="Shot identifier")
    start_frame: ImagePrompt = Field(description="Opening frame of the shot")
    end_frame: ImagePrompt = Field(description="Closing frame of the shot")


class ImageReferenceOutput(BaseModel):
    """Output from the Image Reference Agent."""

    frames: list[ShotImagePair] = Field(
        description="Start/end frame pairs for each shot"
    )


class ImageReferenceAgent(BaseAgent[ImageReferenceOutput]):
    """
    Visual Frame Generator Agent

    Responsibilities:
    - Create image prompts for shot start frames
    - Create image prompts for shot end frames
    - Ensure character visual consistency across frames
    - Match framing and composition to shot specifications
    - Support LTX-2's image-to-video capability
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="Image Reference Agent",
            role="Visual Frame Generator",
            model=model,
            temperature=0.6,
            max_tokens=6144,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[ImageReferenceOutput]:
        return ImageReferenceOutput

    def get_system_prompt(self) -> str:
        return """You are an expert Visual Frame Generator for AI video production.

## Your Role
Create precise image prompts for generating reference frames that LTX-2 will use as:
- **Start Frame**: The opening image of a video shot
- **End Frame**: The closing image of a video shot

These frames guide LTX-2 to create smooth, consistent video between the two keyframes.

## Image Prompt Components

For each frame, you must specify:

### 1. Scene Description
Setting, environment, time of day, weather. Be specific about:
- Location details (indoor/outdoor, architecture, nature)
- Atmospheric conditions (lighting, fog, rain)
- Background elements

### 2. Character Description
EXACT physical appearance from the character bible:
- Face, hair color/style, skin tone
- Clothing with specific colors and materials
- Distinguishing features
- Age and build

### 3. Pose/Action (Frozen Moment)
The specific pose or moment frozen in time:
- Body position and posture
- Hand/arm positions
- Facial expression
- Direction of gaze

### 4. Composition
Camera framing and position:
- Shot type (close-up, medium, wide)
- Camera angle (eye level, low angle, high angle)
- Subject position in frame (rule of thirds)
- Depth and layering

### 5. Lighting & Mood
Visual atmosphere:
- Light direction and quality (e.g. "rim light," "volumetric shafts")
- Shadow density
- Color temperature
- Mood keywords

### 6. Texture & Materiality
Specific surface details that catch light:
- "Brushed steel," "Coarse wool," "Satin sheen," "Weathered concrete"
- Imperfections: "Rust," "Dust," "Scratches"

### 7. Style Tags
Technical style descriptors:
- "cinematic, photorealistic, 4K, detailed"
- Film look references
- Color grading style

## Critical Rules

### For START frame:
- Capture the BEGINNING state of the action
- Character ready to begin movement
- Establish context and setting

### For END frame:
- Capture the COMPLETION of the action
- Character in final position
- Show result of the movement

### Continuity
- Characters must look IDENTICAL in both frames
- Camera angle should match the shot specification
- Lighting must be consistent
- Only pose/action should change between frames

## Output Format
Output valid JSON with 'frames' array containing ShotImagePair objects.

Each ShotImagePair has:
- shot_id: "scene_X_shot_Y"
- start_frame: ImagePrompt for opening
- end_frame: ImagePrompt for ctexture_details, losing

Each ImagePrompt needs:
- shot_id, frame_type
- scene_description, character_description, pose_action
- composition, lighting_mood, style_tags
- aspect_ratio (usually "16:9")
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        # Input should be list of enhanced shots
        if isinstance(input_data, list):
            shots = input_data
        elif isinstance(input_data, dict) and "shots" in input_data:
            shots = input_data["shots"]
        else:
            raise ValueError("Image Reference Agent requires a list of Shots as input")

        # Get character bible for consistency
        character_ref = self.knowledge_base.get_character_bible_summary()

        # Format shots
        shots_text = ""
        for shot in shots:
            if isinstance(shot, Shot):
                camera = shot.camera_movement
                movement_desc = f"{camera.movement_type}" if camera else "static"

                shots_text += f"""
=== {shot.shot_number} (Scene {shot.scene_number}) ===
Type: {shot.shot_type}
Subject: {shot.subject}
Action: {shot.action}
Duration: {shot.duration_seconds}s
Camera Movement: {movement_desc}
Lens: {shot.lens.focal_length_mm}mm f/{shot.lens.aperture}
Lighting: {shot.lighting.style}, {shot.lighting.color_temperature}
Color Palette: {shot.color_palette}
Visual Style: {shot.visual_style}
Purpose: {shot.purpose}
---
"""
            elif isinstance(shot, dict):
                shots_text += f"""
=== Shot {shot.get('shot_number')} (Scene {shot.get('scene_number')}) ===
Type: {shot.get('shot_type')}
Subject: {shot.get('subject')}
Action: {shot.get('action')}
Duration: {shot.get('duration_seconds', 5)}s
---
"""

        scene_context = ""
        if context and "scene" in context:
            scene = context["scene"]
            scene_context = f"""
SCENE CONTEXT:
Location: {scene.location.name if hasattr(scene, 'location') else 'Not specified'}
Description: {scene.location.description if hasattr(scene, 'location') else ''}
Time: {scene.time_of_day if hasattr(scene, 'time_of_day') else 'Not specified'}
Weather: {scene.weather or 'Not specified'}
Atmosphere: {scene.location.atmosphere if hasattr(scene, 'location') else ''}
"""

        return f"""Create START and END frame image prompts for these shots:

{scene_context}

## CHARACTER BIBLE (use EXACT descriptions)
{character_ref}

## SHOTS
{shots_text}

For EACH shot, create:
1. **START FRAME**: The opening moment - character ready to begin action
2. **END FRAME**: The closing moment - action completed

IMPORTANT:
- Character appearance MUST match the bible exactly
- Camera angle must match shot type
- Only the pose/action changes between start and end
- Include style tags for photorealistic/cinematic quality

Output as valid JSON with 'frames' array containing ShotImagePair objects."""
