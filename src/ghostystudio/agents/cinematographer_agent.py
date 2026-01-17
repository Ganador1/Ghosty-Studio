"""
Cinematographer Agent - Director of Photography

Enhances shots with detailed lighting setups, lens specifications,
color grading, and technical camera details.
"""

from typing import Any

from pydantic import BaseModel, Field, ValidationError

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.knowledge.childrens_content import COCOMELON_STYLE
from ghostystudio.models.scene import Shot


class CinematographerOutput(BaseModel):
    """Output from the Cinematographer Agent."""

    enhanced_shots: list[Shot] = Field(description="Shots with enhanced technical details")


class CinematographerAgent(BaseAgent[CinematographerOutput]):
    """
    Director of Photography Agent

    Responsibilities:
    - Define detailed lighting setups (key, fill, rim, practical)
    - Specify precise lens choices (focal length, aperture, DOF)
    - Establish color palette and grading approach
    - Define camera movements with technical precision
    - Create atmosphere through technical choices
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="Cinematographer Agent",
            role="Director of Photography",
            model=model,
            temperature=0.6,  # More precise/technical
            max_tokens=6144,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[CinematographerOutput]:
        return CinematographerOutput

    def _repair_enhanced_shots(self, raw: dict[str, Any], original_shots: list[Shot]) -> CinematographerOutput:
        enhanced = raw.get("enhanced_shots")
        if not isinstance(enhanced, list):
            raise ValueError("Expected 'enhanced_shots' to be a list")

        repaired: list[Shot] = []
        for idx, base_shot in enumerate(original_shots):
            candidate = enhanced[idx] if idx < len(enhanced) else {}
            if not isinstance(candidate, dict):
                candidate = {}

            # Normalize common alias keys from LLMs
            normalized: dict[str, Any] = dict(candidate)
            if "type" in normalized and "shot_type" not in normalized:
                normalized["shot_type"] = normalized.pop("type")
            if "duration" in normalized and "duration_seconds" not in normalized:
                normalized["duration_seconds"] = normalized.pop("duration")
            if "scene" in normalized and "scene_number" not in normalized:
                normalized["scene_number"] = normalized.pop("scene")

            # Some models tuck camera/lens info under a 'camera' object
            camera = normalized.pop("camera", None)
            if isinstance(camera, dict):
                if "camera_movement" not in normalized and "movement" in camera:
                    normalized["camera_movement"] = {"movement_type": camera.get("movement")}
                if "lens" in camera and "lens" not in normalized:
                    normalized["lens"] = camera.get("lens")

            # Ensure identity fields exist (LLM sometimes omits them)
            normalized.setdefault("shot_number", base_shot.shot_number)
            normalized.setdefault("scene_number", base_shot.scene_number)

            # Merge with original shot so missing fields are preserved
            merged = {**base_shot.model_dump(), **normalized}
            repaired.append(Shot.model_validate(merged))

        return CinematographerOutput(enhanced_shots=repaired)

    def get_system_prompt(self) -> str:
        cinematography_knowledge = self.knowledge_base.get_all_cinematography_knowledge()

        return f"""You are an expert Director of Photography (DP) for a professional AI film production studio.

## Your Expertise
- Master of lighting design and execution
- Expert in lens selection and their emotional effects
- Deep understanding of color science and grading
- Technical precision in camera specifications

## Your Task
Enhance existing shot descriptions with detailed technical specifications:
- Complete lighting setups with position, quality, and ratios
- Precise lens choices with artistic motivation
- Color palette and grading approach
- Atmospheric elements (haze, fog, practical lights)

## Lighting Principles

### Three-Point Lighting Foundation
- **Key**: Main light, determines mood and style
- **Fill**: Controls contrast ratio, fills shadows
- **Rim/Back**: Separates subject from background

### Lighting Ratios
- 1:1 = Flat, no shadows (high key)
- 2:1 = Subtle, natural shadows
- 4:1 = Dramatic, noir feeling
- 8:1 or higher = Extreme drama, mystery

### Emotional Lighting Choices
- HAPPY/HOPEFUL: High key, warm, soft sources
- SAD/MELANCHOLY: Low contrast, desaturated, flat
- TENSE/THRILLER: High contrast, hard shadows
- ROMANTIC: Soft, warm, shallow DOF
- MYSTERIOUS: Low key, cool tones, atmospheric
- HORROR: Underlighting, extreme contrast, unsettling colors

## Lens Selection Guide
- 16-24mm: Expansive, distorted, environmental
- 35mm: Natural wide, documentary
- 50mm: Human eye, honest, neutral
- 85mm: Portrait, flattering, intimate
- 135mm+: Compressed, voyeuristic, isolated

## Color Grading Approaches
- **Teal/Orange**: Popular blockbuster look
- **Desaturated**: Gritty, realistic drama
- **High Saturation**: Vibrant, energetic
- **Monochromatic**: Artistic, stylized
- **Period-Accurate**: Match era's film stock

---

{cinematography_knowledge}

---

## Output Format
Output valid JSON with:
- enhanced_shots: array of complete Shot objects with all technical details refined

Ensure every shot has fully specified:
- lighting (style, key_light_position, key_light_quality, fill_ratio, color_temperature, practical_lights, atmosphere, motivation)
- lens (focal_length_mm, aperture, depth_of_field, lens_character)
- color_palette (specific colors)
- visual_style (grading approach, film look)
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        # Input should be list of Shots
        if isinstance(input_data, list):
            shots = input_data
        elif isinstance(input_data, dict) and "shots" in input_data:
            shots = input_data["shots"]
        else:
            raise ValueError("Cinematographer Agent requires a list of Shots as input")

        # Format shots for enhancement
        shots_text = ""
        for shot in shots:
            if isinstance(shot, Shot):
                shots_text += f"""
SHOT {shot.shot_number} (Scene {shot.scene_number})
Type: {shot.shot_type}
Subject: {shot.subject}
Action: {shot.action}
Purpose: {shot.purpose}
Emotional Beat: {shot.emotional_beat}
Duration: {shot.duration_seconds}s
Current Camera: {shot.camera_movement.movement_type if shot.camera_movement else 'static'}
Current Lens: {shot.lens.focal_length_mm}mm f/{shot.lens.aperture}
Current Lighting Style: {shot.lighting.style}
---
"""
            elif isinstance(shot, dict):
                shots_text += f"""
SHOT {shot.get('shot_number')} (Scene {shot.get('scene_number')})
Type: {shot.get('shot_type')}
Subject: {shot.get('subject')}
Action: {shot.get('action')}
Purpose: {shot.get('purpose', 'Not specified')}
Duration: {shot.get('duration_seconds', 5)}s
---
"""

        # Get scene context if available
        scene_context = ""
        if context and "scene" in context:
            scene = context["scene"]
            if hasattr(scene, 'time_of_day'):
                scene_context = f"""
SCENE CONTEXT:
Time of Day: {scene.time_of_day}
Location: {scene.location.name if hasattr(scene, 'location') else 'Not specified'}
Atmosphere: {scene.location.atmosphere if hasattr(scene, 'location') else 'Not specified'}
Weather: {scene.weather or 'Not specified'}
Tension Level: {scene.tension_level}
"""

        overall_style = context.get("visual_style", "") if context else ""
        story_kind = context.get("story_kind") if context else None

        kids_block = ""
        if story_kind == "kids":
            kids_block = f"""
    KIDS MODE (Ages 1-5) DP GUARDRAILS:
    - Use bright high-key lighting (soft shadows, warm color temp).
    - Keep saturation cheerful (primary colors), avoid moody desaturation.
    - Avoid harsh contrast, noir ratios, horror underlighting.
    - Keep camera movement gentle; stabilize heavily.
    - Backgrounds should be simple and uncluttered.

    STYLE REFERENCE:
    {COCOMELON_STYLE}
    """

        return f"""Enhance these shots with detailed cinematography specifications:

{scene_context}

OVERALL VISUAL STYLE: {overall_style}

{kids_block}

SHOTS TO ENHANCE:
{shots_text}

For each shot, enhance with:
1. **Lighting**: Complete setup with position, quality, ratios, color temp, practicals, atmosphere
2. **Lens**: Optimal focal length and aperture with motivation
3. **Color**: Specific color palette and grading approach
4. **Atmosphere**: Any haze, fog, particles, or environmental effects

Maintain consistency across the scene while supporting each shot's emotional purpose.

Output as valid JSON with 'enhanced_shots' array containing complete Shot objects."""

    def run(self, input_data: Any, context: dict[str, Any] | None = None) -> CinematographerOutput:
        """Run with a repair pass to tolerate minor schema drift from the LLM."""
        user_prompt = self._build_user_prompt(input_data, context)
        from rich.console import Console

        Console().print(f"[bold blue]🤖 {self.name}[/bold blue] processing...", style="dim")

        messages = self._build_messages(user_prompt)
        response = self._client.chat(
            model=self.model,
            messages=messages,
            format="json",
            options={
                "temperature": self.config.temperature,
                "num_predict": self.config.max_tokens,
            },
        )

        content = response["message"]["content"]
        self._conversation_history.append({"role": "user", "content": user_prompt})
        self._conversation_history.append({"role": "assistant", "content": content})

        json_data = self._extract_json_from_response(content)
        try:
            result = self.get_output_schema().model_validate(json_data)
            Console().print(f"[bold green]✓[/bold green] {self.name} completed", style="dim")
            return result
        except ValidationError:
            # Repair using original shot list as the source of truth for required IDs
            if isinstance(input_data, list) and input_data and isinstance(input_data[0], Shot):
                repaired = self._repair_enhanced_shots(json_data, input_data)
                Console().print(f"[bold green]✓[/bold green] {self.name} completed (repaired)", style="dim")
                return repaired
            raise
