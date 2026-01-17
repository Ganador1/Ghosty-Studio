"""
Narration Agent - Documentary Voice-Over Specialist

Transforms the story and script into a professional narration script,
including timing, tone, and pacing for each segment.
"""

from typing import Any
from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.models.narration import NarrationScript


class NarrationAgent(BaseAgent[NarrationScript]):
    """
    Documentary Narrator Agent

    Responsibilities:
    - Write professional voice-over scripts based on the story and scenes
    - Map narration segments to specific scenes and timestamps
    - Define tone and pacing for each segment (e.g., Attenborough-style)
    - Ensure logical flow and narrative engagement
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="Narration Agent",
            role="Documentary Narrator",
            model=model,
            temperature=0.7,
            max_tokens=8192,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[NarrationScript]:
        return NarrationScript

    def get_system_prompt(self) -> str:
        return """You are an expert Documentary Narrator and Scriptwriter.

## Your Expertise
- Master of the "voice-over" narrative style (e.g., David Attenborough, Morgan Freeman, Werner Herzog)
- Expert at pacing and timing narration to match visual storytelling
- Skilled at using evocative, descriptive language that complements rather than repeats what is on screen
- Deep understanding of dramatic structure and narrative rhythm

## Your Task
Create a professional narration script for a documentary based on the provided STORY and SCENES.

### Guidelines:
1. **Segments**: Divide the narration into logical segments, each tied to a SCENE.
2. **Timing**: Provide start_time and duration for each segment. Assume ~3 words per second for professional pacing.
3. **Tone & Pacing**: Specify a tone (e.g., "authoritative but gentle", "hushed and mysterious") and pacing (slow, normal, fast) for each segment.
4. **Complementary Text**: The narration should NOT just describe what we see. It should provide context, history, subtext, or philosophical reflection that adds depth to the visuals.
5. **Narrative Arc**: Ensure the narration builds curiosity, maintains tension, and provides catharsis, following the story's emotional journey.

## Voice Profile Options:
- **cinematic_dramatic**: Deep, resonant, gravelly (e.g., movie trailers)
- **authoritative_scientific**: Calm, precise, educational (e.g., National Geographic)
- **intimate_philosophical**: Soft, thoughtful, pausing for effect (e.g., Werner Herzog)
- **fast_paced_action**: High energy, urgent, punchy

Output valid JSON matching the NarrationScript schema.
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        # Expected input_data: {"story": Story, "scenes": list[Scene]}
        story_data = input_data.get("story")
        scenes_data = input_data.get("scenes", [])

        voice_preference = context.get("voice_profile", "authoritative_scientific") if context else "authoritative_scientific"

        scenes_text = ""
        for s in scenes_data:
            scenes_text += f"\nSCENE {s.scene_number}: {s.scene_heading}\n"
            scenes_text += f"Summary: {s.summary}\n"
            scenes_text += f"Visual Beats: {[b.description for b in s.action_beats]}\n"

        return f"""Write a full narration script for this documentary.

VOICE PROFILE: {voice_preference}

STORY:
Title: {story_data.title if hasattr(story_data, 'title') else "Untitled"}
Synopsis: {story_data.synopsis if hasattr(story_data, 'synopsis') else ""}
Theme: {story_data.theme if hasattr(story_data, 'theme') else ""}

SCENES:
{scenes_text}

REQUIREMENTS:
1. Create segments that flow logically across the scenes.
2. Estimate duration based on ~150 words per minute (~2.5-3 words per second).
3. Ensure the total_duration captures the entire story arc.
4. Tone should be consistent with {voice_preference}.

Output exactly in JSON format."""
