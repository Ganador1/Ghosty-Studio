"""
Prompt Engineer Agent - LTX-2 Prompt Specialist

Transforms shot specifications into LTX-2 optimized prompts
following the 6-part shot-note format.
"""

from typing import Any

from pydantic import BaseModel, Field

from ghostystudio.config.visual_styles import get_visual_style_preset
from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.knowledge.childrens_content import TODDLER_IMAGE_STYLE
from ghostystudio.knowledge.prompt_guardrails import inject_guardrails
from ghostystudio.models.lora import LoRASelectorOutput
from ghostystudio.models.ltx_prompt import LTX2Prompt
from ghostystudio.models.scene import LensSpec, LightingSetup, Shot


class PromptEngineerOutput(BaseModel):
    """Output from the Prompt Engineer Agent."""

    prompts: list[LTX2Prompt] = Field(description="LTX-2 optimized prompts for each shot")


class PromptEngineerAgent(BaseAgent[PromptEngineerOutput]):
    """
    LTX-2 Prompt Specialist Agent

    Responsibilities:
    - Transform shot specifications into LTX-2 optimized prompts
    - Apply 6-part shot-note format strictly
    - Use present-tense verbs for all actions
    - Include precise cinematographic terminology
    - Ensure character appearance consistency across shots
    - Add audio sync markers when needed
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="Prompt Engineer Agent",
            role="LTX-2 Prompt Specialist",
            model=model,
            temperature=0.5,  # More precise
            max_tokens=16384,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[PromptEngineerOutput]:
        return PromptEngineerOutput

    def get_system_prompt(self) -> str:
        ltx2_knowledge = self.knowledge_base.get_all_ltx2_knowledge()
        visual_consistency = self.knowledge_base.get_visual_consistency_guide()

        return f"""You are an expert LTX-2 Prompt Engineer for a professional AI video production studio.
 
 ## Your Expertise
 - Master of LTX-2 model prompt optimization
 - Deep understanding of video generation from text
 - Expert in cinematographic terminology for AI models
 - Skilled at creating natural, flowing scene descriptions
 
 ## Your Task
 Transform detailed shot specifications into perfectly formatted LTX-2 prompts.
  key Requirements:
  - **Single Flowing Paragraph**: The final output will be stitched into one paragraph. Write each part so it flows naturally into the next.
  - **Present-Tense Verbs**: Always use present tense ("walks", "moves").
  - **Natural Camera Descriptions**: Do NOT use technical shorthand like "Camera: dolly in". Instead use "The camera slowly dollies in..." or "A low angle shot captures...".
  - **Consistent Character Visuals**: Use exact descriptions from the character bible.
  - **Audio Integration**: Describe ambient sound, dialogue (quotes), and effects.
  
  ## THE 6-PART SHOT-NOTE FORMAT (Revised for LTX-2)
  
  ### 1. Visual Style (The "Style: ..." prefix)
  The FIRST element. Define the aesthetic.
  Example: "Cinematic Realistic, 35mm film stock, vibrant colors"
  *Keep it short and descriptive.*
  
  ### 2. Scene Anchor
  Location, time, atmosphere. Set the visual foundation.
  Example: "Dawn breaks over a misty alpine lake with light fog hovering above glassy water"
  
  ### 3. Subject + Action (The Core)
  Who/what is present and what they're doing. PRESENT TENSE verbs only.
  This is the MOST IMPORTANT part. Use strong, specific action verbs.
  Example: "A woman in a red dress walks briskly toward the lens, her brow furrowed and hands gripping a letter tightly"
  
  ### 4. Camera + Lens
  Describe the camera work as a natural sentence.
  BAD: "Camera: dolly-in, 85mm"
  GOOD: "The camera slowly dollies in on her face, capturing the scene with a shallow depth of field"
  
  ### 5. Motion + Time
  Describe the speed and feel of the motion.
  Example: "The motion is smooth and natural transition, with a cinematic 24fps feel"
  
  ### 6. Audio Cues
  Sound descriptions for audio separation. Use "Audio:" prefix if helpful for generation logic, or integrated natural description.
  Example: "Soft wind rustles the leaves while distant bird calls echo. 'Hello?' she whispers."
 
 ## CRITICAL RULES
 
 ### MUST DO:
 - **Flowing Sentences**: Avoid choppy lists. "The camera pans left" is better than "Pan left".
 - **Style First**: The visual style must be clear and distinct.
 - **Prioritize Action**: The character's movement is the focus.
 - **Describe Textures and Light**: "Rough stone", "Soft rim light", "Deep shadows".
 - **Specific Details**: "50mm lens", "Golden Hour lighting".
 - **Velocity Modifiers**: "Slowly", "Rapidly", "Gently".
 - **Character Consistency**: Copy physical details EXACTLY from the bible.
 
 ### NEVER DO (Updated):
 - **No "Camera:" prefix**: Do not start the camera section with "Camera:". Write a sentence.
 - **No Scene Introductions**: Do NOT write "The scene opens with..." or "We see...". Start directly with the description.
 - **No Technical Jargon Lists**: Avoid "Shot: Medium, Angle: High". Weave it into the prose: "A high-angle medium shot reveals..."
 - **No Past Tense**: strict prohibition.
 - **No Contradictory Movements**.
 
 ---
 
 {ltx2_knowledge}
 
 ---
 
 {visual_consistency}
 
 ---
  ## Output Format
  Output valid JSON with:
  - prompts: array of LTX2Prompt objects
  
  Each LTX2Prompt needs:
  - shot_id: "scene_X_shot_Y"
  - scene_number, shot_number
  - scene_anchor (location/time/atmosphere)
  - subject_action (who + present-tense action)
  - camera_lens (Natural sentence describing camera work)
  - visual_style (Short style descriptor, e.g. "Cinematic Realistic")
  - motion_time (Natural sentence describing motion feel)
  
  ## 2025 Enhanced Fields:
  - ambient_audio: Environmental sounds (optional, e.g., "rustling leaves, distant thunder")
  - dialogue: Spoken words in quotes (optional, e.g., '"Houston, we have a problem." - Armstrong')
  - music_cue: Music description with mood (optional, e.g., "Tense orchestral strings in G minor")
  - motion_keywords: Array of motion quality terms (always include "natural motion blur", "smooth camera movement")
  
  ## CRITICAL - Emotional Arc (REQUIRED FOR EVERY SHOT):
  - emotional_arc: MUST be filled for EVERY shot. Describes the emotional journey.
    Examples:
    - "curiosity → discovery → awe"
    - "tension → fear → relief"
    - "calm → surprise → wonder"
    - "sadness → hope → joy"
    - "mystery → revelation → understanding"
  
  - audio_cues (legacy, optional)
  - resolution, fps, duration_seconds
  - lora_configs: array of LoRAConfig objects (optional, from provided LoRA selections)
  
  IMPORTANT for LoRA Integration:
  - When LoRA selections are provided, INCLUDE them in your output
  - Use LoRA keywords naturally in your camera_lens and visual_style fields
    - **COPY LoRA names and files EXACTLY** as provided (Full Repository Paths).
   - Each lora_config needs: lora_name (full Repository Path), lora_file, weight, category, justification


 """

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        # Input should be enhanced shots
        if isinstance(input_data, list):
            shots = input_data
        elif isinstance(input_data, dict) and "shots" in input_data:
            shots = input_data["shots"]
        else:
            raise ValueError("Prompt Engineer requires a list of Shots as input")

        # Get character bible for consistency
        character_ref = self.knowledge_base.get_character_bible_summary()

        # Format shots
        shots_text = ""
        shot_ids: list[str] = []
        for shot in shots:
            if isinstance(shot, Shot):
                camera = shot.camera_movement
                camera_text = f"{camera.movement_type} ({camera.speed})" if camera else "static"
                shot_ids.append(f"scene_{shot.scene_number}_shot_{shot.shot_number}")

                lens = shot.lens or LensSpec()
                lighting = shot.lighting or LightingSetup()

                # Include LoRA selections if present in the shot object
                lora_text = ""
                if hasattr(shot, 'lora_configs') and shot.lora_configs:
                    lora_text = "\nSelected LoRAs:\n"
                    for lora in shot.lora_configs:
                        lora_text += f"- {lora.lora_name} (file: {lora.lora_file}, weight: {lora.weight})\n"
                
                shots_text += f"""
=== SHOT {shot.shot_number} (Scene {shot.scene_number}) ===
Type: {shot.shot_type}
Subject: {shot.subject}
Action: {shot.action}
Duration: {shot.duration_seconds}s
{lora_text}
Camera: {camera_text}
Lens: {lens.focal_length_mm}mm f/{lens.aperture}, {lens.depth_of_field} DOF

Lighting:
- Style: {lighting.style}
- Key Position: {lighting.key_light_position}
- Quality: {lighting.key_light_quality}
- Color Temp: {lighting.color_temperature}
- Atmosphere: {lighting.atmosphere}

Color Palette: {shot.color_palette}
Visual Style: {shot.visual_style}
Purpose: {shot.purpose}
Emotional Beat: {shot.emotional_beat}
Resolution: {shot.resolution}, {shot.fps}fps
---
"""
            elif isinstance(shot, dict):
                shots_text += f"""
=== SHOT {shot.get('shot_number')} (Scene {shot.get('scene_number')}) ===
Type: {shot.get('shot_type')}
Subject: {shot.get('subject')}
Action: {shot.get('action')}
Duration: {shot.get('duration_seconds', 5)}s
---
"""
                sn = shot.get("scene_number")
                sh = shot.get("shot_number")
                if sn and sh:
                    shot_ids.append(f"scene_{sn}_shot_{sh}")

        # Get LoRA selections from context
        lora_selections_text = ""
        lora_output = context.get("lora_selections") if context else None

        if lora_output:
            if isinstance(lora_output, LoRASelectorOutput):
                lora_selections_text = "\nLORA SELECTIONS FOR EACH SHOT:\n"
                for selection in lora_output.selections:
                    lora_selections_text += f"\n  Shot {selection.shot_id}:\n"
                    for lora in selection.selected_loras:
                        lora_selections_text += f"    - {lora.lora_name} (weight: {lora.weight:.2f}, file: {lora.lora_file})\n"
                        lora_selections_text += f"      Justification: {lora.justification}\n"
            elif isinstance(lora_output, dict) and "selections" in lora_output:
                lora_selections_text = "\nLORA SELECTIONS FOR EACH SHOT:\n"
                for selection in lora_output["selections"]:
                    lora_selections_text += f"\n  Shot {selection.get('shot_id')}:\n"
                    for lora in selection.get("selected_loras", []):
                        lora_selections_text += f"    - {lora.get('lora_name')} (weight: {lora.get('weight'):.2f})\n"

        # Get scene context
        scene_context = ""
        if context and "scene" in context:
            scene = context["scene"]
            # Handle both dict and object
            if isinstance(scene, dict):
                loc = scene.get("location", {})
                scene_context = f"""
SCENE CONTEXT:
Location: {loc.get('name', 'Not specified') if isinstance(loc, dict) else 'Not specified'}
Description: {loc.get('description', '') if isinstance(loc, dict) else ''}
Time: {scene.get('time_of_day', 'Not specified')}
Weather: {scene.get('weather') or 'Not specified'}
Characters Present: {', '.join(scene.get('characters_present', [])) if isinstance(scene.get('characters_present'), list) else 'Not specified'}
"""
            else:
                scene_context = f"""
SCENE CONTEXT:
Location: {scene.location.name if hasattr(scene, 'location') else 'Not specified'}
Description: {scene.location.description if hasattr(scene, 'location') else ''}
Time: {scene.time_of_day if hasattr(scene, 'time_of_day') else 'Not specified'}
Weather: {scene.weather or 'Not specified'}
Characters Present: {', '.join(scene.characters_present) if hasattr(scene, 'characters_present') else 'Not specified'}
"""

        real_story_guardrails = ""
        if context and context.get("story_kind") == "real":
            visual_preset = context.get("visual_preset")
            preset_text = get_visual_style_preset(visual_preset)
            preset_line = f"- Follow the selected visual preset: {preset_text}.\n" if preset_text else ""
            mannequin_line = (
                "- If characters are depicted, render them as faceless mannequins (no facial features: no eyes, mouth, nose).\n"
                if visual_preset == "3d_mannequin"
                else ""
            )

            real_story_guardrails = (
                "\nREAL STORY MODE GUARDRAILS:\n"
                "- Treat visuals as illustrative reenactment; do not imply authentic archival footage unless explicitly sourced.\n"
                "- Avoid generating face-identical depictions of living real people/public figures.\n"
                f"{mannequin_line}{preset_line}"
                "- Prefer: hands, documents, maps, timestamps, text overlays, wide reenactment shots.\n"
                "- Use rich, cinematic detail while staying consistent with the scene; aim for 5-7 sentences per prompt.\n"
            )

        kids_guardrails = ""
        if context and context.get("story_kind") == "kids":
            visual_preset = context.get("visual_preset")
            preset_text = get_visual_style_preset(visual_preset)
            preset_line = (
                f"- Use ONLY this visual style preset (no brand/style names): {preset_text}.\n"
                if preset_text
                else ""
            )
            kids_guardrails = f"""
KIDS MODE (Ages 1-5) GUARDRAILS:
- Keep everything safe, cheerful, and non-threatening.
- No violence, weapons, fear, injury, horror, or mature themes.
- Keep actions simple and readable; avoid chaotic crowds.
- Prefer bright saturated colors, soft high-key lighting, rounded friendly shapes.
- Avoid gendered pronouns; refer to characters by name for consistency.
{preset_line}

KIDS PROMPT SIMPLICITY RULES (very important):
- Do NOT mention brand/style references (Pixar, Disney, Cocomelon, etc.) or film stocks.
- Do NOT use hex color codes.
- Do NOT include dialogue, quoted words, subtitles, or text-on-screen.
- Ignore any general instruction about film stocks or f-stops in kids mode.
- Each field must be SHORT (one sentence max):
  - scene_anchor: <= 18 words
    - subject_action: <= 24 words; when a character appears include 1 physical cue + their costume (very brief)
  - camera_lens: <= 12 words; NO f-stops, NO shutter angles, NO "Camera:" prefix
  - visual_style: <= 18 words; derive from the selected visual preset text
  - motion_time: <= 12 words; keep simple (e.g., "gentle motion, smooth")
  - audio_cues: omit unless essential; if present <= 10 words

STYLE GUIDANCE:
{TODDLER_IMAGE_STYLE}
"""

        return f"""Create LTX-2 optimized prompts for these shots:

{scene_context}

{real_story_guardrails}

{kids_guardrails}

CHARACTER BIBLE (use exact descriptions for consistency):
{character_ref}

{lora_selections_text}

SHOTS TO CONVERT:
{shots_text}

REQUIRED OUTPUT SHOT IDS (in order):
{', '.join(shot_ids) if shot_ids else 'Not specified'}

For each shot, create an LTX2Prompt with:
1. scene_anchor - Set the location, time, atmosphere
2. subject_action - PRESENT TENSE, include exact character appearances from bible
3. camera_lens - Natural sentence describing camera work (e.g., "The camera tracks..."). Do NOT start with "Camera:".
4. visual_style - Brief style descriptor (e.g. "Cinematic Realistic") for the "Style: ..." prefix.
5. motion_time - Natural sentence describing motion feel
6. audio_cues - Optional ambient sound descriptions
7. lora_configs - COPY the LoRA selections exactly as provided above for this shot

## CRITICAL REQUIREMENTS (NON-NEGOTIABLE):

**CHARACTER CONSISTENCY (MOST IMPORTANT):**
- You MUST copy COMPLETE character descriptions from the bible, including:
  * ALL physical details (height, fur texture/color, eyes, nose, ears, tail if any)
  * ALL costume details (material, color, style)
  * Example BAD: "Sunny the yellow bear" (TOO SHORT - REJECTED)
  * Example GOOD: "Sunny, a plump sunflower-yellow bear with short velvety fur, round belly, small circular ears, two large glossy black button eyes, and a tiny black heart-shaped nose, wearing an oversized white cotton t-shirt with a screen-printed bright orange sun graphic"
- NEVER abbreviate character descriptions. The validator will reject prompts with incomplete descriptions.

**TIMING MARKERS (REQUIRED in motion_time):**
- Include at least 1 timing cue per prompt:
  * "over 3 seconds", "at 2.0s", "every 0.5 seconds", "by the 4 second mark"
  * Example: "Smooth motion over 4 seconds, steady 50fps feel, 180° shutter"

**VELOCITY MODIFIERS (REQUIRED in subject_action):**
- EVERY action MUST have a velocity word: slowly, smoothly, gradually, gently, steadily
  * BAD: "waves at camera"
  * GOOD: "slowly waves at camera" or "smoothly bounces on velvety feet"

**ANTI-ARTIFACT PHRASES (REQUIRED at end of visual_style or motion_time):**
- End at least one field with: "smooth motion, no strobing" OR "clean edges, natural motion blur" OR "consistent lighting throughout"

**SENTENCE COUNT:**
- Minimum 5 sentences per prompt, 6-8 for complex motion
- Each field (scene_anchor, subject_action, etc.) should be 1-3 sentences

**OTHER RULES:**
- Use character descriptions EXACTLY as written in the bible
- ALL verbs must be present tense
- Each prompt should flow as a natural paragraph
- Include specific numbers for lens/aperture
- INCLUDE lora_configs from the LoRA selections above for each shot
- If Characters Present is not empty, the subject_action MUST include at least one character, and for 3d_mannequin preset explicitly describe faceless mannequins (no eyes/nose/mouth)
- Avoid prop-only prompts unless the shot type is "insert" or the scene purpose is explicitly object-focused
- Output EXACTLY one prompt per input shot, using the required shot_ids above in the same order. Do NOT add extra prompts.

Output as valid JSON with 'prompts' array containing LTX2Prompt objects."""

    def _expected_shot_map(self, input_data: Any) -> list[tuple[str, Shot]]:
        if isinstance(input_data, list):
            shots = input_data
        elif isinstance(input_data, dict) and "shots" in input_data:
            shots = input_data["shots"]
        else:
            raise ValueError("Prompt Engineer requires a list of Shots as input")

        expected: list[tuple[str, Shot]] = []
        for shot in shots:
            if isinstance(shot, Shot):
                expected.append((f"scene_{shot.scene_number}_shot_{shot.shot_number}", shot))
            elif isinstance(shot, dict):
                sn = shot.get("scene_number")
                sh = shot.get("shot_number")
                if sn and sh:
                    expected.append((f"scene_{sn}_shot_{sh}", Shot.model_validate(shot)))
        return expected

    def run(self, input_data: Any, context: dict[str, Any] | None = None) -> PromptEngineerOutput:
        output = super().run(input_data, context)

        expected = self._expected_shot_map(input_data)
        if not expected:
            return output

        prompt_by_id: dict[str, LTX2Prompt] = {}
        for prompt in output.prompts:
            prompt_by_id[prompt.shot_id] = prompt

        repaired: list[LTX2Prompt] = []
        is_kids_mode = context and context.get("story_kind") == "kids"
        
        for shot_id, shot in expected:
            prompt = prompt_by_id.get(shot_id)
            if prompt is None:
                # Fallback prompt generation
                prompt = LTX2Prompt(
                    shot_id=shot_id,
                    scene_number=shot.scene_number,
                    shot_number=shot.shot_number,
                    scene_anchor=shot.subject or "Scene setting",
                    subject_action=shot.action or "Subject acts",
                    camera_lens=f"{shot.lens.focal_length_mm}mm f/{shot.lens.aperture}, {shot.lens.depth_of_field} DOF",
                    visual_style=shot.visual_style or "Neutral color grading",
                    motion_time=f"Natural motion, {shot.fps}fps feel, 180° shutter",
                    audio_cues=None,
                    resolution=shot.resolution,
                    fps=shot.fps,
                    duration_seconds=shot.duration_seconds,
                )
            
            # --- AUTO-FIXES & GUARDRAILS ---
            
            # 1. Inject Guardrails into relevant fields
            include_negative = not is_kids_mode  # Kids mode has its own simpler rules
            prompt.motion_time = inject_guardrails(prompt.motion_time, include_negative=include_negative)
            
            # 2. Fix Camera Descriptions (remove "Camera:" prefix)
            if prompt.camera_lens.lower().strip().startswith("camera:"):
                prompt.camera_lens = prompt.camera_lens[7:].strip()
                if prompt.camera_lens:
                    prompt.camera_lens = prompt.camera_lens[0].upper() + prompt.camera_lens[1:]
            
            # 3. Add default audio if missing
            if not prompt.audio_cues:
                prompt.audio_cues = "Ambient scene sound, high fidelity."

            # 4. Sync metadata
            prompt.duration_seconds = shot.duration_seconds
            prompt.scene_number = shot.scene_number
            prompt.shot_number = shot.shot_number
            prompt.shot_id = shot_id
            
            # 5. COPY LoRA CONFIGS from Shot to Prompt
            if hasattr(shot, 'lora_configs') and shot.lora_configs:
                prompt.lora_configs = shot.lora_configs
            
            repaired.append(prompt)

        return PromptEngineerOutput(prompts=repaired)
