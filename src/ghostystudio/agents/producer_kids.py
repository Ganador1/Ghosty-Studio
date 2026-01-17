"""
Kids Mode Scene Utilities for Producer Agent.

Contains logic for generating and post-processing kids content.
"""

import re
from typing import TYPE_CHECKING

from ghostystudio.models.scene import ActionBeat, Location, Scene

if TYPE_CHECKING:
    from ghostystudio.models.ltx_prompt import LTX2Prompt
    from ghostystudio.models.story import CharacterBible


# Varied filler beats for kids scenes to avoid repetition
KIDS_FILLER_BEATS = [
    ("stacking colorful blocks", "They build a tower together and cheer when it stands."),
    ("hugging their plush friend", "They squeeze gently and smile with closed eyes."),
    ("waving hello at the camera", "They turn toward the viewer and wave with big smiles."),
    ("jumping up and down happily", "They bounce gently, giggling with joy."),
    ("spinning slowly in place", "They twirl around, arms outstretched."),
    ("clapping hands rhythmically", "They clap a playful beat and laugh."),
    ("sharing a snack together", "They pretend to share yummy food and say 'Thank you!'"),
    ("dancing side by side", "They wiggle and sway to an imaginary tune."),
    ("playing peek-a-boo", "They cover eyes, reveal faces, and giggle."),
    ("picking up toys neatly", "They put toys in a basket and smile proudly."),
    ("giving each other a high-five", "They slap paws gently and cheer."),
    ("sitting calmly on a soft rug", "They breathe slowly and enjoy a quiet moment."),
    ("counting colorful objects", "They point at items and count together."),
    ("blowing pretend bubbles", "They puff cheeks and follow imaginary bubbles."),
    ("rolling a ball back and forth", "They push the ball gently and giggle."),
]


def enforce_kids_scene_count(
    scenes: list[Scene],
    desired_scenes: int,
    target_duration: int,
    character_bible: "CharacterBible",
) -> list[Scene]:
    """
    Enforce exact scene count for kids content.

    Models sometimes ignore requested scene counts. For long-form targets
    like 5-minute episodes, we need deterministic padding/truncation.

    Args:
        scenes: Current list of scenes
        desired_scenes: Target number of scenes
        target_duration: Total video duration in seconds
        character_bible: Character info for generating filler scenes

    Returns:
        List of exactly `desired_scenes` scenes
    """
    if desired_scenes <= 0:
        desired_scenes = 30

    per_scene_seconds = int(round(float(target_duration) / float(desired_scenes)))
    per_scene_seconds = max(5, min(20, per_scene_seconds))

    base_location = scenes[0].location if scenes else Location(
        name="PLAYROOM",
        description="Bright, safe playroom with soft rugs and simple toys.",
        indoor_outdoor="indoor",
        visual_elements=["soft rug", "toy shelf", "colorful blocks"],
        atmosphere="warm and cheerful",
    )
    base_time = scenes[0].time_of_day if scenes else "day"
    base_heading = scenes[0].scene_heading if scenes else "INT. PLAYROOM - DAY"
    base_chars = scenes[0].characters_present if scenes else [
        c.name for c in character_bible.characters
    ]

    # Pad with filler scenes if too few
    if len(scenes) < desired_scenes:
        filler_idx = 0
        for _ in range(len(scenes) + 1, desired_scenes + 1):
            beat_main, beat_secondary = KIDS_FILLER_BEATS[filler_idx % len(KIDS_FILLER_BEATS)]
            filler_idx += 1

            char_a = base_chars[0] if base_chars else "Sunny"
            char_b = base_chars[1] if len(base_chars) > 1 else "Berry"

            scenes.append(
                Scene(
                    scene_number=1,  # Will be renumbered
                    act=2,
                    location=base_location,
                    time_of_day=base_time,
                    weather=None,
                    characters_present=base_chars,
                    scene_heading=base_heading,
                    summary=f"{char_a} and {char_b} are {beat_main}.",
                    action_beats=[
                        ActionBeat(
                            description=f"{char_a} and {char_b} start {beat_main}.",
                            characters_involved=base_chars,
                            duration_hint="normal",
                            importance="medium",
                        ),
                        ActionBeat(
                            description=beat_secondary,
                            characters_involved=base_chars,
                            duration_hint="brief",
                            importance="low",
                        ),
                    ],
                    dialogue=[],
                    purpose="Reinforce friendship and gentle play.",
                    emotional_arc="calm and happy",
                    tension_level="low",
                    begins_with=f"{char_a} and {char_b} look at each other with a smile.",
                    ends_with="They giggle and continue playing together.",
                    estimated_duration_seconds=per_scene_seconds,
                )
            )

    # Truncate if too many
    scenes = scenes[:desired_scenes]

    # Renumber and assign act distribution
    act1_end = max(1, int(round(desired_scenes * 0.3)))
    act2_end = max(act1_end + 1, int(round(desired_scenes * 0.85)))

    for idx, scene in enumerate(scenes, start=1):
        scene.scene_number = idx
        scene.estimated_duration_seconds = per_scene_seconds
        scene.act = 1 if idx <= act1_end else (2 if idx <= act2_end else 3)

    return scenes


def postprocess_kids_prompt(
    prompt: "LTX2Prompt",
    scene: Scene,
    character_bible: "CharacterBible",
) -> None:
    """
    Apply kids-mode guardrails to a prompt in-place.

    - Fills characters_in_shot deterministically
    - Neutralizes gendered pronouns
    - Removes quoted dialogue (LTX models can't lip-sync reliably)

    Args:
        prompt: The LTX2Prompt to modify (modified in-place)
        scene: The scene this prompt belongs to
        character_bible: Character info for detection
    """
    # Fill characters_in_shot deterministically
    candidate_names = [c.name for c in character_bible.characters]
    haystack = f"{prompt.scene_anchor} {prompt.subject_action}"
    detected = [
        name
        for name in candidate_names
        if re.search(rf"\b{re.escape(name)}\b", haystack, flags=re.IGNORECASE)
    ]
    if not detected and isinstance(scene.characters_present, list):
        detected = list(scene.characters_present)
    prompt.characters_in_shot = detected

    # Neutralize gendered pronouns
    prompt.subject_action = re.sub(
        r"\b(his|her)\b", "their", prompt.subject_action, flags=re.IGNORECASE
    )
    prompt.subject_action = re.sub(
        r"\b(he|she)\b", "they", prompt.subject_action, flags=re.IGNORECASE
    )

    # Remove literal quoted dialogue
    prompt.subject_action = re.sub(
        r"\bsays\s+(['\"]).*?\1", "speaks softly", prompt.subject_action, flags=re.IGNORECASE
    )
    if prompt.audio_cues:
        prompt.audio_cues = re.sub(
            r"\b(says|whispers|shouts)\s+(['\"]).*?\2",
            "soft voice",
            prompt.audio_cues,
            flags=re.IGNORECASE,
        )
