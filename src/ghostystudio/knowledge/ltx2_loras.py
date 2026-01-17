"""
LTX-2 LoRA Catalog and Mapping System

Complete catalog of available LoRAs for LTX-2 video generation,
including camera control LoRAs, IC-LoRAs (In-Context), and mapping
rules for intelligent selection based on narrative intent.
"""

from typing import Literal

# === CAMERA CONTROL LORAS ===
# 
# IMPORTANT: Camera Control LoRAs work best when you describe the DESTINATION
# of the movement, not the action itself. The LoRA handles the motion - your
# prompt should describe where the camera ends up.
#
# Example: For dolly_in, don't write "camera pushes forward"
#          Instead write: "extreme close-up fills the frame with her eyes"

CAMERA_LORAS = {
    "dolly_in": {
        "repo": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-In",
        "file": "ltx-2-19b-lora-camera-control-dolly-in.safetensors",
        "category": "camera_movement",
        "use_case": "Increase tension, focus on details, emotional closeness",
        "weight_range": (0.6, 1.0),
        "keywords": ["camera pushes forward", "gradually moving in", "slow dolly forward"],
        "emotional_effects": ["tension", "intimacy", "focus", "intensity"],
        "incompatible_with": ["dolly_out", "static_camera"],
        "best_for_shots": ["medium_close", "close_up", "extreme_close_up"],
        "destination_prompt_hint": "Describe the close-up destination, not the push",
        "example_prompt": "Extreme close-up fills the frame with her eyes, tears glistening",
    },
    "dolly_out": {
        "repo": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Out",
        "file": "ltx-2-19b-lora-camera-control-dolly-out.safetensors",
        "category": "camera_movement",
        "use_case": "Reveal context, emotional distance, scene ending",
        "weight_range": (0.6, 1.0),
        "keywords": ["camera pulls back", "gradually moving out", "slow dolly backward"],
        "emotional_effects": ["revelation", "isolation", "context", "release"],
        "incompatible_with": ["dolly_in"],
        "best_for_shots": ["wide", "extreme_wide", "full"],
        "destination_prompt_hint": "Describe the wide reveal destination",
        "example_prompt": "Wide shot reveals the vast empty battlefield stretching to the horizon",
    },
    "dolly_left": {
        "repo": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Left",
        "file": "ltx-2-19b-lora-camera-control-dolly-left.safetensors",
        "category": "camera_movement",
        "use_case": "Follow lateral movement, spatial exploration",
        "weight_range": (0.5, 0.9),
        "keywords": ["camera moves left", "lateral tracking left", "sideways dolly left"],
        "emotional_effects": ["exploration", "following", "parallax"],
        "incompatible_with": ["dolly_right"],
        "best_for_shots": ["medium", "medium_wide", "full"],
        "destination_prompt_hint": "Describe what appears on the left of frame",
        "example_prompt": "The jazz singer appears on the left of frame, band visible in background",
    },
    "dolly_right": {
        "repo": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Right",
        "file": "ltx-2-19b-lora-camera-control-dolly-right.safetensors",
        "category": "camera_movement",
        "use_case": "Follow lateral movement, spatial exploration",
        "weight_range": (0.5, 0.9),
        "keywords": ["camera moves right", "lateral tracking right", "sideways dolly right"],
        "emotional_effects": ["exploration", "following", "parallax"],
        "incompatible_with": ["dolly_left"],
        "best_for_shots": ["medium", "medium_wide", "full"],
        "destination_prompt_hint": "Describe what appears on the right of frame",
        "example_prompt": "The grandfather appears on right of frame, swinging in garden",
    },
    "jib_up": {
        "repo": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Jib-Up",
        "file": "ltx-2-19b-lora-camera-control-jib-up.safetensors",
        "category": "camera_movement",
        "use_case": "Reveal epic scale, transition to aerial view, triumph",
        "weight_range": (0.6, 1.0),
        "keywords": ["camera rises up", "ascending crane", "upward jib movement"],
        "emotional_effects": ["triumph", "epic", "revelation", "ascension"],
        "incompatible_with": ["jib_down", "static_camera"],
        "best_for_shots": ["wide", "extreme_wide", "full"],
        "destination_prompt_hint": "Describe the aerial/elevated view destination",
        "example_prompt": "Birds-eye view of the ancient city sprawling across the valley",
    },
    "jib_down": {
        "repo": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Jib-Down",
        "file": "ltx-2-19b-lora-camera-control-jib-down.safetensors",
        "category": "camera_movement",
        "use_case": "Descend to details, intimacy, vulnerability",
        "weight_range": (0.6, 1.0),
        "keywords": ["camera descends", "lowering crane", "downward jib movement"],
        "emotional_effects": ["vulnerability", "intimacy", "descent", "grounding"],
        "incompatible_with": ["jib_up"],
        "best_for_shots": ["medium", "close_up", "full"],
        "destination_prompt_hint": "Describe the ground-level detail destination",
        "example_prompt": "Close-up of child's hands cupping a ladybug on dewy leaf",
    },
    "static_camera": {
        "repo": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Static",
        "file": "ltx-2-19b-lora-camera-control-static.safetensors",
        "category": "camera_movement",
        "use_case": "Contemplation, stability, allow performance",
        "weight_range": (0.7, 1.0),
        "keywords": ["locked static shot", "tripod-locked", "absolutely still", "stationary frame"],
        "emotional_effects": ["contemplation", "stability", "presence", "observation"],
        "incompatible_with": ["dolly_in", "dolly_out", "jib_up", "jib_down"],
        "best_for_shots": ["medium", "medium_close", "close_up", "two_shot"],
        "safe_for_kids": True,
        "destination_prompt_hint": "Describe the locked frame and focus on performance",
        "example_prompt": "Medium shot locked on actor center stage, single spotlight isolating figure",
    },
}

# === IC-LORAS (IN-CONTEXT CONTROL) ===

IC_LORAS = {
    "pose_control": {
        "repo": "Lightricks/LTX-2-19b-IC-LoRA-Pose-Control",
        "file": "ltx-2-19b-ic-lora-pose-control.safetensors",
        "category": "control",
        "use_case": "Precise control of body posture and character motion",
        "weight_range": (0.8, 1.0),
        "keywords": ["precise character posture", "controlled motion", "specific body positioning"],
        "requires_input": "pose_reference_frame",
        "best_for": ["action sequences", "specific poses", "character consistency"],
        "processing_overhead": "medium",
    },
    "depth_control": {
        "repo": "Lightricks/LTX-2-19b-IC-LoRA-Depth-Control",
        "file": "ltx-2-19b-ic-lora-depth-control.safetensors",
        "category": "control",
        "use_case": "Control spatial depth composition, layered scenes",
        "weight_range": (0.7, 1.0),
        "keywords": ["layered depth composition", "spatial depth staging", "foreground-background separation"],
        "requires_input": "depth_map",
        "best_for": ["complex compositions", "multi-plane staging", "architectural scenes"],
        "processing_overhead": "low",
    },
    "canny_control": {
        "repo": "Lightricks/LTX-2-19b-IC-LoRA-Canny-Control",
        "file": "ltx-2-19b-ic-lora-canny-control.safetensors",
        "category": "control",
        "use_case": "Preserve edge structure, maintain composition",
        "weight_range": (0.6, 0.9),
        "keywords": ["edge-preserved composition", "structural consistency", "composition locked"],
        "requires_input": "canny_edge_map",
        "best_for": ["maintaining composition from I2V", "architectural detail", "hard-edge subjects"],
        "processing_overhead": "low",
    },
    "detailer": {
        "repo": "Lightricks/LTX-2-19b-IC-LoRA-Detailer",
        "file": "ltx-2-19b-ic-lora-detailer.safetensors",
        "category": "enhancement",
        "use_case": "Enhance fine textures and micro-details",
        "weight_range": (0.5, 0.8),
        "keywords": ["high-fidelity texture detail", "sharp micro-features", "enhanced surface detail"],
        "requires_input": None,
        "best_for": ["close-ups", "emotional beats requiring facial detail", "texture showcase"],
        "processing_overhead": "none",
        "combines_well_with": ["dolly_in", "static_camera", "pose_control"],
    },
}

# === INTENT TO LORA MAPPING RULES ===

INTENT_TO_LORA_RULES = {
    # Emotional Intentions
    "increase_tension": ["dolly_in", "detailer"],
    "build_intensity": ["dolly_in"],
    "create_intimacy": ["dolly_in", "static_camera", "detailer"],
    "show_vulnerability": ["jib_down", "static_camera"],
    "reveal_triumph": ["jib_up"],
    "reveal_context": ["dolly_out", "jib_up"],
    "isolation": ["dolly_out"],
    "contemplation": ["static_camera"],
    "observation": ["static_camera"],

    # Action/Movement Intentions
    "follow_character": ["dolly_left", "dolly_right"],
    "track_movement": ["dolly_left", "dolly_right"],
    "explore_space": ["dolly_left", "dolly_right", "jib_up"],
    "reveal_scale": ["jib_up", "dolly_out"],

    # Technical/Composition Intentions
    "preserve_composition": ["canny_control", "static_camera"],
    "enhance_details": ["detailer"],
    "control_pose": ["pose_control"],
    "control_depth": ["depth_control"],
    "maintain_stability": ["static_camera"],
}

# === STORY KIND FILTERS ===

STORY_KIND_LORA_FILTERS = {
    "kids": {
        "allowed_camera_loras": ["static_camera"],  # Only gentle/static for toddlers
        "allowed_ic_loras": ["detailer"],  # Detailer is safe
        "max_loras_per_shot": 1,  # Keep it simple
        "reasoning": "Toddler content (1-5 years) requires stable, predictable camera work",
    },
    "real": {
        "allowed_camera_loras": list(CAMERA_LORAS.keys()),
        "allowed_ic_loras": list(IC_LORAS.keys()),
        "max_loras_per_shot": 3,
        "prefer": ["static_camera", "depth_control"],  # Documentary feel
        "reasoning": "Real stories benefit from controlled, documentary-style camera work",
    },
    "fiction": {
        "allowed_camera_loras": list(CAMERA_LORAS.keys()),
        "allowed_ic_loras": list(IC_LORAS.keys()),
        "max_loras_per_shot": 4,
        "reasoning": "Full creative freedom for fictional narratives",
    },
}

# === SHOT TYPE TO LORA RECOMMENDATIONS ===

SHOT_TYPE_LORA_MAP = {
    "extreme_wide": {
        "recommended": ["jib_up", "dolly_out", "static_camera"],
        "avoid": ["dolly_in", "detailer"],  # Too distant for details
    },
    "wide": {
        "recommended": ["jib_up", "jib_down", "dolly_left", "dolly_right", "static_camera"],
        "avoid": [],
    },
    "full": {
        "recommended": ["dolly_left", "dolly_right", "jib_down", "static_camera"],
        "avoid": [],
    },
    "medium_wide": {
        "recommended": ["dolly_left", "dolly_right", "static_camera"],
        "avoid": [],
    },
    "medium": {
        "recommended": ["dolly_in", "static_camera", "dolly_left", "dolly_right"],
        "avoid": [],
    },
    "medium_close": {
        "recommended": ["dolly_in", "static_camera", "detailer"],
        "avoid": ["jib_up", "dolly_out"],
    },
    "close_up": {
        "recommended": ["dolly_in", "static_camera", "detailer", "pose_control"],
        "avoid": ["dolly_out", "jib_up"],  # Moving away defeats the close-up purpose
    },
    "extreme_close_up": {
        "recommended": ["static_camera", "detailer"],
        "avoid": ["dolly_in", "dolly_out", "jib_up", "jib_down"],  # Any movement is jarring
    },
    "over_shoulder": {
        "recommended": ["static_camera", "dolly_in"],
        "avoid": ["jib_up", "jib_down"],
    },
    "two_shot": {
        "recommended": ["static_camera", "dolly_in", "dolly_out"],
        "avoid": ["dolly_left", "dolly_right"],  # Lateral movement can break the two-shot framing
    },
}

# === UTILITY FUNCTIONS ===

def get_lora_info(lora_name: str) -> dict | None:
    """Get complete information about a LoRA."""
    if lora_name in CAMERA_LORAS:
        return {**CAMERA_LORAS[lora_name], "type": "camera"}
    elif lora_name in IC_LORAS:
        return {**IC_LORAS[lora_name], "type": "ic"}
    return None


def get_loras_by_intent(intent: str) -> list[str]:
    """Get recommended LoRAs for a narrative intent."""
    intent_lower = intent.lower()

    # Try exact match first
    if intent_lower in INTENT_TO_LORA_RULES:
        return INTENT_TO_LORA_RULES[intent_lower]

    # Try fuzzy matching
    matches = []
    for key, loras in INTENT_TO_LORA_RULES.items():
        if key in intent_lower or intent_lower in key:
            matches.extend(loras)

    return list(set(matches))  # Remove duplicates


def filter_loras_for_story_kind(
    loras: list[str],
    story_kind: Literal["kids", "real", "fiction"]
) -> list[str]:
    """Filter LoRAs based on story kind restrictions."""
    filters = STORY_KIND_LORA_FILTERS.get(story_kind, STORY_KIND_LORA_FILTERS["fiction"])

    filtered = []
    for lora in loras:
        lora_info = get_lora_info(lora)
        if not lora_info:
            continue

        if lora_info["type"] == "camera" and lora in filters["allowed_camera_loras"]:
            filtered.append(lora)
        elif lora_info["type"] in ["ic", "enhancement"] and lora in filters.get("allowed_ic_loras", []):
            filtered.append(lora)

    # Respect max_loras_per_shot limit
    max_loras = filters.get("max_loras_per_shot", 4)
    return filtered[:max_loras]


def get_recommended_loras_for_shot_type(shot_type: str) -> list[str]:
    """Get recommended LoRAs for a specific shot type."""
    return SHOT_TYPE_LORA_MAP.get(shot_type, {}).get("recommended", [])


def check_lora_compatibility(lora1: str, lora2: str) -> bool:
    """Check if two LoRAs are compatible (can be used together)."""
    info1 = get_lora_info(lora1)
    info2 = get_lora_info(lora2)

    if not info1 or not info2:
        return False

    # Check incompatibility lists
    if lora2 in info1.get("incompatible_with", []):
        return False
    if lora1 in info2.get("incompatible_with", []):
        return False

    return True


def validate_lora_combination(loras: list[str]) -> tuple[bool, list[str]]:
    """
    Validate a combination of LoRAs.
    
    Returns:
        (is_valid, list_of_conflict_messages)
    """
    conflicts = []

    for i, lora1 in enumerate(loras):
        for lora2 in loras[i+1:]:
            if not check_lora_compatibility(lora1, lora2):
                conflicts.append(f"Incompatible: {lora1} and {lora2}")

    return len(conflicts) == 0, conflicts


# === LORA KEYWORD INJECTION ===

def get_lora_keywords(lora_name: str) -> list[str]:
    """Get natural language keywords to inject into prompts for a LoRA."""
    info = get_lora_info(lora_name)
    if not info:
        return []
    return info.get("keywords", [])


def inject_lora_keywords_into_camera_prompt(
    base_camera_prompt: str,
    lora_names: list[str]
) -> str:
    """
    Inject LoRA-specific keywords into camera description.
    
    Example:
        base_camera_prompt = "tracking shot, 50mm"
        lora_names = ["dolly_in"]
        -> "tracking shot gradually pushing forward, 50mm"
    """
    keywords = []
    for lora in lora_names:
        info = get_lora_info(lora)
        if info and info.get("type") == "camera":
            keywords.extend(info.get("keywords", []))

    if not keywords:
        return base_camera_prompt

    # Intelligently insert keywords
    keyword_str = ", ".join(keywords[:2])  # Use top 2 keywords

    # If prompt already mentions movement, enhance it
    if "shot" in base_camera_prompt.lower():
        return f"{base_camera_prompt}, {keyword_str}"
    else:
        return f"{keyword_str}, {base_camera_prompt}"


def inject_lora_keywords_into_visual_style(
    base_visual_style: str,
    lora_names: list[str]
) -> str:
    """
    Inject detailer/enhancement LoRA keywords into visual style.
    
    Example:
        base_visual_style = "soft lighting, warm tones"
        lora_names = ["detailer"]
        -> "soft lighting, warm tones, high-fidelity texture detail, sharp micro-features"
    """
    keywords = []
    for lora in lora_names:
        info = get_lora_info(lora)
        if info and info.get("category") in ["enhancement", "control"]:
            keywords.extend(info.get("keywords", []))

    if not keywords:
        return base_visual_style

    keyword_str = ", ".join(keywords[:2])
    return f"{base_visual_style}, {keyword_str}"
