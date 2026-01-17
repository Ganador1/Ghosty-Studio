"""
LoRA Selector Agent - Intelligent LoRA Selection

Analyzes shots and selects appropriate LoRAs based on:
- Camera movement and shot type
- Narrative intent and emotional beats
- Story kind (kids/real/fiction) restrictions
- Technical compatibility
"""

from typing import Any

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.knowledge.ltx2_loras import (
    CAMERA_LORAS,
    IC_LORAS,
    STORY_KIND_LORA_FILTERS,
    get_lora_info,
)
from ghostystudio.models.lora import LoRAConfig, LoRASelection, LoRASelectorOutput
from ghostystudio.models.scene import Shot


class LoRASelectorAgent(BaseAgent[LoRASelectorOutput]):
    """
    LoRA Selector Agent
    
    Responsibilities:
    - Analyze shot specifications (camera movement, type, emotional beat)
    - Select appropriate LoRAs from the catalog
    - Validate LoRA compatibility
    - Apply story-kind filters (kids mode restrictions, etc.)
    - Generate justifications for each selection
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="LoRA Selector Agent",
            role="LoRA Selection Specialist",
            model=model,
            temperature=0.3,  # Lower temperature for more consistent technical decisions
            max_tokens=4096,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[LoRASelectorOutput]:
        return LoRASelectorOutput

    def get_system_prompt(self) -> str:
        # Build catalog summary for the agent
        camera_lora_list = "\\n".join([
            f"  - **{info['repo']}** (alias: '{name}'): {info['use_case']} (weight: {info['weight_range'][0]}-{info['weight_range'][1]})"
            for name, info in CAMERA_LORAS.items()
        ])

        ic_lora_list = "\\n".join([
            f"  - **{info['repo']}** (alias: '{name}'): {info['use_case']} (weight: {info['weight_range'][0]}-{info['weight_range'][1]})"
            for name, info in IC_LORAS.items()
        ])

        return f"""You are an expert LoRA Selection Specialist for LTX-2 video generation.

## Your Expertise
- Deep knowledge of all available LTX-2 LoRAs and their effects
- Understanding of camera movement and cinematography
- Ability to map narrative intent to technical LoRA choices
- Knowledge of LoRA compatibility and conflicts

## Your Task
Analyze shot specifications and select the most appropriate LoRAs to achieve:
1. The desired camera movement and framing
2. The intended emotional effect
3. Technical quality requirements (detail, composition, etc.)

## Available LoRAs

### Camera Movement LoRAs
{camera_lora_list}

### IC-LoRAs (In-Context Control)
{ic_lora_list}

## Selection Rules

### MUST Follow:
1. **Story Kind Restrictions**:
   - kids: Only static_camera and detailer (max 1 LoRA)
   - real: Prefer static, documentary-style (max 3 LoRAs)
   - fiction: Full creative freedom (max 4 LoRAs)

2. **Compatibility**:
   - Never combine incompatible LoRAs (e.g., dolly_in + dolly_out)
   - Static camera is incompatible with movement LoRAs

3. **Shot Type Matching**:
   - Close-ups: Use detailer, avoid jib/dolly out
   - Wide shots: Use jib_up/dolly_out, avoid detailer
   - Match LoRA to shot scale appropriately

4. **Emotional Intent**:
   - Increase tension → dolly_in
   - Show vulnerability → jib_down or static
   - Reveal context → dolly_out or jib_up
   - Intimacy → dolly_in + detailer + static

### Weight Guidelines:
- Primary effect LoRA: 0.7-1.0
- Supporting LoRAs: 0.5-0.8
- Subtle effects: 0.4-0.6

## Output Format
For each shot, output a LoRASelection with:
- shot_id (exact match from input)
- scene_number, shot_number
- selected_loras: array of LoRAConfig objects
  - Each with: **lora_name (MUST use the full Repository Path, e.g., 'Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-In')**, lora_file (e.g., 'ltx2_19b_lora_camera_control_dolly_in.safetensors'), weight, category, justification
- selection_reasoning: Overall explanation of the combination
- conflicts_resolved: Any conflicts detected and how you resolved them

## Critical Rules
- **ALWAYS** include a selection entry for **EVERY SINGLE SHOT** provided in the input list.
- **NEVER SKIP ANY SHOT**. If no specific LoRA is needed, return an empty `selected_loras` list for that shot, but the shot entry MUST exist.
- ALWAYS use the full **Repository Path** (e.g. 'Lightricks/...') as the `lora_name`.
- **NEVER INVENT LoRAs**. ONLY use the "Available LoRAs" listed above.
- ALWAYS respect story_kind filters (kids mode is STRICT)
- NEVER select incompatible LoRAs
- ALWAYS provide justification for each LoRA
- If emotional_beat suggests a movement but camera is static, prioritize the camera spec
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        # Input should be list of shots
        if isinstance(input_data, list):
            shots = input_data
        elif isinstance(input_data, dict) and "shots" in input_data:
            shots = input_data["shots"]
        else:
            raise ValueError("LoRASelector requires a list of Shots as input")

        story_kind = context.get("story_kind", "fiction") if context else "fiction"

        # Get filters for this story kind
        filters = STORY_KIND_LORA_FILTERS.get(story_kind, STORY_KIND_LORA_FILTERS["fiction"])

        # Format shots for analysis
        shots_text = ""
        for shot in shots:
            if isinstance(shot, Shot):
                # Construct shot_id from scene/shot numbers
                shot_id = f"scene_{shot.scene_number}_shot_{shot.shot_number}"

                camera_info = "static"
                if shot.camera_movement:
                    camera_info = f"{shot.camera_movement.movement_type} ({shot.camera_movement.speed})"

                shots_text += f"""
=== SHOT: {shot_id} ===
Scene: {shot.scene_number}, Shot: {shot.shot_number}
Type: {shot.shot_type}
Subject: {shot.subject}
Action: {shot.action}
Camera Movement: {camera_info}
Emotional Beat: {shot.emotional_beat}
Purpose: {shot.purpose}
Duration: {shot.duration_seconds}s
---
"""
            elif isinstance(shot, dict):
                scene_num = shot.get('scene_number', 1)
                shot_num = shot.get('shot_number', 1)
                shot_id = f"scene_{scene_num}_shot_{shot_num}"

                shots_text += f"""
=== SHOT: {shot_id} ===
Scene: {scene_num}, Shot: {shot_num}
Type: {shot.get('shot_type')}
Action: {shot.get('action')}
Camera: {shot.get('camera_movement', {}).get('movement_type', 'static') if isinstance(shot.get('camera_movement'), dict) else 'static'}
---
"""

        return f"""Select appropriate LoRAs for these shots:

## Story Context
Story Kind: {story_kind}
Max LoRAs per shot: {filters.get('max_loras_per_shot')}
Allowed Camera LoRAs: {', '.join(filters.get('allowed_camera_loras', []))}
Allowed IC-LoRAs: {', '.join(filters.get('allowed_ic_loras', []))}

{f"⚠️ RESTRICTION: {filters.get('reasoning')}" if 'reasoning' in filters else ""}

## Shots to Analyze
{shots_text}

For each shot, select LoRAs that:
1. Match the camera movement specification
2. Support the emotional beat and purpose
3. Are appropriate for the shot type
4. Respect the story_kind restrictions above
5. Are compatible with each other

Output valid JSON with 'selections' array containing LoRASelection objects.
Each LoRASelection must have selected_loras with LoRAConfig objects.

CRITICAL: For kids mode, you MUST NOT select dramatic camera movements. Only static_camera is allowed.
"""

    def select_loras_for_shot(
        self,
        shot: Shot,
        story_kind: str = "fiction"
    ) -> LoRASelection:
        """
        Programmatic LoRA selection (rule-based fallback).
        
        This method provides a deterministic selection when the LLM is not available
        or as a validation/fallback mechanism.
        """
        selected_loras: list[LoRAConfig] = []
        conflicts: list[str] = []

        # Construct shot_id
        shot_id = f"scene_{shot.scene_number}_shot_{shot.shot_number}"

        # 1. Select camera LoRA based on movement
        camera_lora_name = None
        if shot.camera_movement:
            movement = shot.camera_movement.movement_type.lower()
            # Map movement types to LoRA names
            movement_map = {
                "dolly_in": "dolly_in",
                "dolly_forward": "dolly_in",
                "push_in": "dolly_in",
                "dolly_out": "dolly_out",
                "dolly_back": "dolly_out",
                "pull_out": "dolly_out",
                "track_left": "dolly_left",
                "dolly_left": "dolly_left",
                "track_right": "dolly_right",
                "dolly_right": "dolly_right",
                "crane_up": "jib_up",
                "jib_up": "jib_up",
                "crane_down": "jib_down",
                "jib_down": "jib_down",
                "static": "static_camera",
            }
            camera_lora_name = movement_map.get(movement)
        else:
            camera_lora_name = "static_camera"  # Default to static

        # 2. Check if allowed for story_kind
        if camera_lora_name:
            filters = STORY_KIND_LORA_FILTERS.get(story_kind, STORY_KIND_LORA_FILTERS["fiction"])
            if camera_lora_name in filters["allowed_camera_loras"]:
                lora_info = get_lora_info(camera_lora_name)
                if lora_info:
                    weight = (lora_info["weight_range"][0] + lora_info["weight_range"][1]) / 2
                    selected_loras.append(LoRAConfig(
                        lora_name=lora_info["repo"],
                        lora_file=lora_info["file"],
                        weight=weight,
                        category=lora_info["category"],
                        justification=f"Matches camera movement: {shot.camera_movement.movement_type if shot.camera_movement else 'static'}"
                    ))
            else:
                conflicts.append(f"Camera movement '{camera_lora_name}' not allowed for story_kind='{story_kind}'. Skipping.")

        # 3. Add detailer for close-ups
        if shot.shot_type in ["close_up", "medium_close", "extreme_close_up"]:
            if "detailer" in STORY_KIND_LORA_FILTERS[story_kind].get("allowed_ic_loras", []):
                detailer_info = get_lora_info("detailer")
                if detailer_info:
                    selected_loras.append(LoRAConfig(
                        lora_name=detailer_info["repo"],
                        lora_file=detailer_info["file"],
                        weight=0.65,
                        category=detailer_info["category"],
                        justification=f"Enhances detail for {shot.shot_type} shot type"
                    ))

        # 4. Respect max LoRAs limit
        max_loras = STORY_KIND_LORA_FILTERS[story_kind].get("max_loras_per_shot", 4)
        selected_loras = selected_loras[:max_loras]

        return LoRASelection(
            shot_id=shot_id,
            scene_number=shot.scene_number,
            shot_number=shot.shot_number,
            selected_loras=selected_loras,
            selection_reasoning=f"Rule-based selection for {story_kind} mode",
            conflicts_resolved=conflicts
        )
