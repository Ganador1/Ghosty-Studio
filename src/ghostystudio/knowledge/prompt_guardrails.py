"""
LTX-2 Prompt Guardrails and Quality Checks.

Based on 2025 best practices research for optimal video generation.
"""

from typing import List, Tuple

# ============================================
# GUARDRAIL CONSTANTS
# ============================================

# These keywords are appended to every LTX-2 prompt to prevent common issues
LTX2_POSITIVE_GUARDRAILS = [
    "high quality",
    "temporal coherence",
    "smooth motion",
    "consistent lighting",
]

LTX2_NEGATIVE_GUARDRAILS = [
    "no text overlays",
    "no fake UI",
    "no watermarks",
    "avoid high-frequency patterns",
    "no moiré",
    "no jittery motion",
    "no morphing artifacts",
]

# Motion intent keywords that improve 50fps smoothness
LTX2_MOTION_STABILIZERS = [
    "fluid movement",
    "controlled camera",
    "smooth transition",
]

# NEW 2025: 50 FPS Smooth Motion Keywords (from LTX-2 research)
# These tokens help achieve steady, film-grade motion at high frame rates
MOTION_50FPS_KEYWORDS = [
    "steady dolly",
    "tripod-locked",
    "180° shutter equivalent",
    "natural motion blur",
    "minimal micro-jitter",
    "gimbal stabilized",
]

# NEW 2025: Long-Shot Mini-Scene Format (for clips > 10 seconds)
# Use this structure to guide coherent extended sequences
LONG_SHOT_FORMAT = """
For shots > 10 seconds, structure as mini-scene:
1. Scene Header: Establish [PLACE] at [TIME]
2. Tone/Atmosphere: [Mood description]
3. Blocking: [Subject movement] while [camera movement]
4. Audio Cues: [Ambient sound], [dialogue if any]
5. Transition: [How it ends/connects to next]
"""

# Audio description guidance (LTX-2 native audio sync)
AUDIO_DESCRIPTION_GUIDE = """
LTX-2 supports synchronized audio. Include:
- Ambient: "soft wind rustling leaves"
- Foley: "footsteps on gravel"
- Music hint: "melancholic piano underscore"
- Silence: "quiet except for distant birdsong"
"""


# ============================================
# ANTI-PATTERNS TO DETECT AND WARN
# ============================================

# Abstract emotional states that LTX-2 handles poorly
ABSTRACT_EMOTION_PATTERNS = [
    "feels sad",
    "is confused",
    "becomes anxious",
    "gets nervous",
    "turns angry",
    "experiences fear",
    "feels happy",
    "is excited",
]

# Elements that cause artifacts
PROBLEMATIC_ELEMENTS = [
    "readable text",
    "logo",
    "watermark",
    "high-frequency texture",
    "brick wall closeup",
    "mesh pattern",
    "chainlink fence",
]

# Camera movements that cause jitter
UNSTABLE_CAMERA_PATTERNS = [
    "handheld chaotic",
    "shake violently",
    "rapid zoom",
    "jerky pan",
    "erratic movement",
]

# Physics that current models struggle with
COMPLEX_PHYSICS_PATTERNS = [
    "water splashing",
    "fire explosion",
    "smoke billowing",
    "cloth physics",
    "hair flowing rapidly",
    "particles scattering",
]


# ============================================
# GUARDRAIL APPLICATION FUNCTIONS
# ============================================

def inject_guardrails(prompt: str, include_negative: bool = False) -> str:
    """
    Inject guardrail keywords into an LTX-2 prompt.
    
    Args:
        prompt: The original prompt text
        include_negative: Whether to append negative guardrails
        
    Returns:
        Enhanced prompt with guardrails
    """
    # Add positive stabilizers
    enhanced = prompt.strip()

    # Only add if not already present
    for keyword in LTX2_MOTION_STABILIZERS:
        if keyword.lower() not in enhanced.lower():
            # Add at natural break point
            break

    # Add quality markers if not present
    if "high quality" not in enhanced.lower():
        enhanced = f"{enhanced}. High quality, temporal coherence."

    if include_negative:
        negative_clause = ", ".join(LTX2_NEGATIVE_GUARDRAILS)
        enhanced = f"{enhanced} [{negative_clause}]"

    return enhanced


def check_prompt_quality(prompt: str) -> Tuple[bool, List[str]]:
    """
    Check a prompt for anti-patterns that may cause poor generation.
    
    Args:
        prompt: The prompt to check
        
    Returns:
        Tuple of (is_clean, list_of_warnings)
    """
    warnings = []
    prompt_lower = prompt.lower()

    # Check for abstract emotions
    for pattern in ABSTRACT_EMOTION_PATTERNS:
        if pattern in prompt_lower:
            warnings.append(
                f"Abstract emotion detected: '{pattern}'. "
                "Consider using visual cues instead (e.g., 'tears streaming' instead of 'feels sad')."
            )

    # Check for problematic elements
    for pattern in PROBLEMATIC_ELEMENTS:
        if pattern in prompt_lower:
            warnings.append(
                f"Problematic element: '{pattern}'. "
                "This may cause artifacts or inconsistent generation."
            )

    # Check for unstable camera
    for pattern in UNSTABLE_CAMERA_PATTERNS:
        if pattern in prompt_lower:
            warnings.append(
                f"Unstable camera: '{pattern}'. "
                "Consider 'subtle handheld, micro jitter controlled' for grit."
            )

    # Check for complex physics
    for pattern in COMPLEX_PHYSICS_PATTERNS:
        if pattern in prompt_lower:
            warnings.append(
                f"Complex physics: '{pattern}'. "
                "Current models may struggle with this. Keep it subtle."
            )

    is_clean = len(warnings) == 0
    return is_clean, warnings


def suggest_camera_improvement(camera_desc: str) -> str:
    """
    Suggest improvements for camera descriptions.
    
    Static cameras should have motion added for LTX-2.
    """
    static_indicators = [
        "static shot",
        "locked off",
        "tripod shot",
        "stationary camera",
    ]

    camera_lower = camera_desc.lower()

    for indicator in static_indicators:
        if indicator in camera_lower:
            return camera_desc.replace(
                indicator,
                "slow subtle push-in"
            ).strip() + ", maintaining frame stability"

    # If "wide shot" without movement
    if "wide shot" in camera_lower and not any(
        move in camera_lower
        for move in ["pan", "track", "dolly", "push", "pull", "orbit"]
    ):
        return f"Slow tracking right across {camera_desc}"

    return camera_desc


def emotion_to_visual(emotion: str) -> str:
    """
    Convert abstract emotions to visual descriptions.
    
    LTX-2 handles visual cues better than emotional labels.
    """
    emotion_map = {
        "sad": "tears glistening in eyes, downcast gaze, shoulders slumped",
        "happy": "wide smile, eyes crinkling, animated gestures",
        "angry": "clenched jaw, narrowed eyes, tense posture",
        "confused": "furrowed brow, head tilted, hesitant movements",
        "anxious": "fidgeting hands, darting eyes, shallow breathing",
        "scared": "wide eyes, frozen posture, trembling slightly",
        "surprised": "raised eyebrows, open mouth, sudden stillness",
        "determined": "set jaw, focused gaze, purposeful stance",
        "peaceful": "relaxed shoulders, soft eyes, gentle breathing",
        "excited": "bouncing slightly, bright eyes, quick movements",
    }

    emotion_lower = emotion.lower()
    for key, visual in emotion_map.items():
        if key in emotion_lower:
            return visual

    return emotion  # Return original if no mapping


def format_camera_with_distance(movement: str, distance: str = "2m") -> str:
    """
    Add specific distance to camera movements to prevent wobbling.
    
    Research shows LTX-2 handles specific distances better than vague movements.
    """
    vague_movements = {
        "push in": f"push-in {distance}",
        "dolly in": f"dolly in {distance}",
        "move closer": f"push-in {distance}",
        "pull back": f"pull back {distance}",
        "dolly out": f"dolly out {distance}",
        "track left": f"track left {distance}",
        "track right": f"track right {distance}",
    }

    movement_lower = movement.lower()
    for vague, specific in vague_movements.items():
        if vague in movement_lower:
            return movement_lower.replace(vague, specific)

    return movement
