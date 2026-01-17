"""
Prompt Fusion Engine

Intelligently fuses multiple data sources into cohesive LTX-2 prompts:
- Character consistency (from CharacterBible)
- Shot specifications (from Director)
- LoRA selections (from LoRASelector)
- Emotional beats and narrative intent
- Story-kind guardrails
"""

from typing import Optional

from ghostystudio.knowledge.ltx2_loras import (
    inject_lora_keywords_into_camera_prompt,
    inject_lora_keywords_into_visual_style,
)
from ghostystudio.models.lora import LoRASelection
from ghostystudio.models.ltx_prompt import LTX2Prompt
from ghostystudio.models.scene import Shot
from ghostystudio.models.story import CharacterBible


class PromptFusion:
    """
    Prompt Fusion Engine
    
    Combines all narrative and technical elements into a single
    cohesive LTX-2 prompt without contradictions.
    """

    def __init__(self, character_bible: Optional[CharacterBible] = None):
        """
        Initialize with optional character bible for consistency.
        
        Args:
            character_bible: Character reference for consistent descriptions
        """
        self.character_bible = character_bible

    def fuse_shot_prompt(
        self,
        shot: Shot,
        lora_selection: Optional[LoRASelection] = None,
        story_kind: str = "fiction",
    ) -> LTX2Prompt:
        """
        Fuse all components into a complete LTX2Prompt.
        
        Args:
            shot: Shot specification from Director
            lora_selection: LoRA selection from LoRASelector (optional)
            story_kind: Type of story for guardrails
        
        Returns:
            Complete LTX2Prompt ready for video generation
        """

        # 1. Build Scene Anchor
        scene_anchor = self._build_scene_anchor(shot)

        # 2. Build Subject + Action (with character consistency)
        subject_action = self._build_subject_action(shot)

        # 3. Build Camera + Lens (with LoRA keywords)
        camera_lens = self._build_camera_lens(shot, lora_selection)

        # 4. Build Visual Style (with LoRA boosters)
        visual_style = self._build_visual_style(shot, lora_selection, story_kind)

        # 5. Build Motion + Time
        motion_time = self._build_motion_time(shot)

        # 6. Build Audio Cues (if available)
        audio_cues = self._build_audio_cues(shot)

        # 7. Get LoRA configs
        lora_configs = lora_selection.selected_loras if lora_selection else []

        return LTX2Prompt(
            shot_id=shot.shot_id,
            scene_number=shot.scene_number,
            shot_number=shot.shot_number,
            scene_anchor=scene_anchor,
            subject_action=subject_action,
            camera_lens=camera_lens,
            visual_style=visual_style,
            motion_time=motion_time,
            audio_cues=audio_cues if audio_cues else None,
            resolution=shot.resolution,
            fps=shot.fps,
            duration_seconds=shot.duration_seconds,
            characters_in_shot=shot.characters_present if hasattr(shot, 'characters_present') else [],
            lora_configs=lora_configs,
        )

    def _build_scene_anchor(self, shot: Shot) -> str:
        """Build the scene anchor (location, time, atmosphere)."""
        parts = []

        # Location
        if hasattr(shot, 'scene') and shot.scene and hasattr(shot.scene, 'location'):
            location = shot.scene.location
            if hasattr(location, 'description') and location.description:
                parts.append(location.description)
            elif hasattr(location, 'name'):
                parts.append(location.name)

        # Time of day
        if hasattr(shot, 'scene') and shot.scene and hasattr(shot.scene, 'time_of_day'):
            time_desc = self._enhance_time_description(shot.scene.time_of_day)
            if time_desc:
                parts.append(time_desc)

        # Atmosphere from lighting
        if shot.lighting and hasattr(shot.lighting, 'atmosphere') and shot.lighting.atmosphere:
            parts.append(shot.lighting.atmosphere)

        return ", ".join(parts) if parts else "Interior scene"

    def _build_subject_action(self, shot: Shot) -> str:
        """Build subject + action with character consistency."""
        parts = []

        # Get characters in shot with full descriptions
        if self.character_bible and hasattr(shot, 'characters_present'):
            for char_name in shot.characters_present:
                char = next(
                    (c for c in self.character_bible.characters if c.name == char_name),
                    None
                )
                if char:
                    # Use EXACT physical description for consistency
                    desc = f"{char.name}, {char.physical_description}"
                    parts.append(desc)

        # Add action with present-tense verb
        action = shot.action
        if action:
            # Ensure present tense (basic conversion)
            action = self._convert_to_present_tense(action)
            parts.append(action)

        # Add emotional detail if available
        if hasattr(shot, 'emotional_beat') and shot.emotional_beat:
            emotional_visual = self._map_emotion_to_visual(shot.emotional_beat)
            if emotional_visual:
                parts.append(emotional_visual)

        return ". ".join(parts) if parts else shot.subject

    def _build_camera_lens(
        self,
        shot: Shot,
        lora_selection: Optional[LoRASelection]
    ) -> str:
        """Build camera + lens description with LoRA keywords."""
        parts = []

        # Camera movement
        if shot.camera_movement:
            movement = shot.camera_movement.movement_type
            speed = shot.camera_movement.speed if hasattr(shot.camera_movement, 'speed') else "medium"
            parts.append(f"{speed} {movement}")

            # Add motivation if present
            if hasattr(shot.camera_movement, 'motivation') and shot.camera_movement.motivation:
                parts.append(shot.camera_movement.motivation)
        else:
            parts.append("static shot")

        # Lens specs
        if shot.lens:
            focal = f"{shot.lens.focal_length_mm}mm"
            aperture = f"f/{shot.lens.aperture}"
            dof = shot.lens.depth_of_field if hasattr(shot.lens, 'depth_of_field') else "medium"
            parts.append(f"{focal} lens at {aperture}, {dof} DOF")

        # Framing from shot_type
        parts.append(f"{shot.shot_type} framing")

        # Join base camera description
        base_camera = ", ".join(parts)

        # Inject LoRA keywords
        if lora_selection and lora_selection.selected_loras:
            lora_names = [lora.lora_name for lora in lora_selection.get_camera_loras()]
            base_camera = inject_lora_keywords_into_camera_prompt(base_camera, lora_names)

        return base_camera

    def _build_visual_style(
        self,
        shot: Shot,
        lora_selection: Optional[LoRASelection],
        story_kind: str
    ) -> str:
        """Build visual style with LoRA boosters."""
        parts = []

        # Base visual style from shot
        if hasattr(shot, 'visual_style') and shot.visual_style:
            parts.append(shot.visual_style)

        # Lighting style
        if shot.lighting:
            if hasattr(shot.lighting, 'style') and shot.lighting.style:
                parts.append(shot.lighting.style)
            if hasattr(shot.lighting, 'color_temperature') and shot.lighting.color_temperature:
                parts.append(shot.lighting.color_temperature)

        # Color palette
        if hasattr(shot, 'color_palette') and shot.color_palette:
            parts.append(shot.color_palette)

        # Join base style
        base_style = ", ".join(parts) if parts else "natural lighting, realistic colors"

        # Inject LoRA enhancement keywords
        if lora_selection and lora_selection.selected_loras:
            lora_names = [
                lora.lora_name
                for lora in lora_selection.selected_loras
                if lora.category in ["enhancement", "control"]
            ]
            base_style = inject_lora_keywords_into_visual_style(base_style, lora_names)

        # Apply story_kind guardrails
        if story_kind == "kids":
            base_style = self._sanitize_for_kids(base_style)

        return base_style

    def _build_motion_time(self, shot: Shot) -> str:
        """Build motion + time description."""
        parts = []

        # Motion pacing based on action
        if hasattr(shot, 'action'):
            action_lower = shot.action.lower()
            if any(word in action_lower for word in ["run", "fast", "quick", "frantic"]):
                parts.append("fast-paced motion")
            elif any(word in action_lower for word in ["slow", "walk", "gentle", "drift"]):
                parts.append("slow deliberate motion")
            else:
                parts.append("natural motion")
        else:
            parts.append("natural motion")

        # FPS feel
        fps = shot.fps if hasattr(shot, 'fps') else 50
        parts.append(f"{fps}fps feel")

        # Shutter angle
        parts.append("180° shutter equivalent")

        # Motion blur
        parts.append("organic motion blur")

        return ", ".join(parts)

    def _build_audio_cues(self, shot: Shot) -> Optional[str]:
        """Build audio description based on action and location."""
        cues = []

        # Location-based ambient sounds
        if hasattr(shot, 'scene') and shot.scene and hasattr(shot.scene, 'location'):
            location = shot.scene.location
            if hasattr(location, 'indoor_outdoor'):
                if location.indoor_outdoor == "outdoor":
                    cues.append("ambient outdoor sounds, distant birds")
                else:
                    cues.append("subtle room ambience")

        # Action-based sounds
        if hasattr(shot, 'action') and shot.action:
            action_lower = shot.action.lower()
            if "walk" in action_lower or "run" in action_lower:
                cues.append("footsteps")
            if "speak" in action_lower or "talk" in action_lower:
                cues.append("soft dialogue")
            if "breathe" in action_lower or "breathing" in action_lower:
                cues.append("breathing sounds")

        return ", ".join(cues) if cues else None

    # === UTILITY METHODS ===

    def _enhance_time_description(self, time_of_day: str) -> str:
        """Enhance time of day with lighting descriptions."""
        enhancements = {
            "dawn": "soft dawn light, gentle morning glow",
            "morning": "bright morning sunlight",
            "noon": "harsh midday sun overhead",
            "afternoon": "warm afternoon light",
            "dusk": "golden hour dusk, orange and purple sky",
            "twilight": "fading twilight, deep blue hour",
            "night": "nighttime darkness, artificial lighting",
            "midnight": "deep midnight, minimal ambient light",
        }
        return enhancements.get(time_of_day.lower(), time_of_day)

    def _convert_to_present_tense(self, text: str) -> str:
        """
        Basic conversion to present tense.
        
        Note: This is a simple heuristic. For production, consider using
        a proper NLP library like spaCy for tense conversion.
        """
        # Common past tense → present tense conversions
        conversions = {
            "walked": "walks",
            "ran": "runs",
            "entered": "enters",
            "looked": "looks",
            "turned": "turns",
            "spoke": "speaks",
            "moved": "moves",
            "opened": "opens",
            "closed": "closes",
        }

        text_lower = text.lower()
        for past, present in conversions.items():
            if past in text_lower:
                text = text.replace(past, present)

        return text

    def _map_emotion_to_visual(self, emotional_beat: str) -> str:
        """Map emotional beat to visual description."""
        emotion_lower = emotional_beat.lower()

        mappings = {
            "fear": "eyes wide, body tense, trembling",
            "joy": "bright smile, relaxed posture, eyes sparkling",
            "sadness": "tears glistening, shoulders slumped, downcast eyes",
            "anger": "jaw clenched, fists tight, narrowed eyes",
            "tension": "muscles taut, breathing shallow, focused gaze",
            "relief": "exhale visible, shoulders dropping, soft smile",
            "determination": "firm set to jaw, steady gaze, upright posture",
            "vulnerability": "exposed stance, uncertain eyes, slight tremor",
        }

        for emotion, visual in mappings.items():
            if emotion in emotion_lower:
                return visual

        return ""

    def _sanitize_for_kids(self, visual_style: str) -> str:
        """
        Sanitize visual style for kids mode.
        
        Replace dark/intense terms with gentle/bright equivalents.
        """
        replacements = {
            "dark": "soft shadow",
            "moody": "gentle mood",
            "harsh": "bright",
            "dramatic": "pleasant",
            "intense": "vibrant",
            "shadowy": "softly lit",
        }

        result = visual_style
        for dark_term, light_term in replacements.items():
            result = result.replace(dark_term, light_term)

        # Add kids-safe modifiers if not present
        if "bright" not in result.lower() and "colorful" not in result.lower():
            result += ", bright cheerful colors"

        return result
