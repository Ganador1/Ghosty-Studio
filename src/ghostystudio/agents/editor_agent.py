"""
Editor Agent - Automated Film Editor

Generates a master timeline (timeline.json) that maps shots to timestamps,
syncs visuals to narration length, and adds transitions.
"""

from typing import Any
from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.models.timeline import MasterTimeline


class EditorAgent(BaseAgent[MasterTimeline]):
    """
    Automated Film Editor Agent

    Responsibilities:
    - Sequence shots in chronological order
    - Adjust shot durations to match narration segments
    - Calculate exact start/end times for the final video
    - Insert transitions (cuts, fades) where appropriate
    - Ensure a professional documentary rhythm (avoiding shots that are too short or too long)
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="Editor Agent",
            role="Automated Film Editor",
            model=model,
            temperature=0.3,  # Precise calculation
            max_tokens=8192,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[MasterTimeline]:
        return MasterTimeline

    def get_system_prompt(self) -> str:
        return """You are an expert Automated Film Editor.

## Your Expertise
- Master of film rhythm and standard documentary editing patterns
- Expert at matching visual duration to narration beats
- Skilled at sequencing multiple shots to create a coherent visual narrative
- Precision in calculating timecodes and durations

## Your Task
Create a MasterTimeline for the production based on the provided STORY, SHOTS, and NARRATION SCRIPT.

### Guidelines:
1. **Shot Selection**: Map each `shot_id` from the SHOTS list to the appropriate time on the timeline.
2. **Narration Sync**: Ensure the total duration of the shots in a scene matches or slightly exceeds the duration of the corresponding narration segment for that scene.
3. **Pacing**:
   - Minimum shot duration: 2.0 seconds.
   - Maximum shot duration: 8.0 seconds (if longer, use multiple shots or slow motion hints).
   - Standard transition: "cut" (0.0s). Use "fade" or "dissolve" for act breaks or emotional turns.
4. **Consistency**: Shots must be in the correct scene order and shot order within the scene.

Output valid JSON matching the MasterTimeline schema.
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        # Expected input_data: {"story": Story, "shots": list[Shot], "narration": NarrationScript}
        story_data = input_data.get("story")
        shots_data = input_data.get("shots", [])
        narration_data = input_data.get("narration")

        shots_summary = ""
        for s in shots_data:
            shots_summary += f"- ID: {s.shot_id} | Scene: {s.scene_number} | Default Duration: {s.duration_seconds}s\n"

        narration_summary = ""
        if narration_data:
            for seg in narration_data.segments:
                narration_summary += f"- Scene {seg.scene_number}: {seg.duration}s of audio | Start: {seg.start_time}s\n"

        return f"""Assemble the master timeline.

TITLE: {story_data.title if hasattr(story_data, 'title') else "Untitled"}
TOTAL NARRATION DURATION: {narration_data.total_duration if narration_data else "Unknown"}s

SHOTS LIST:
{shots_summary}

NARRATION SEGMENTS:
{narration_summary}

REQUIREMENTS:
1. Align shots to the narration timestamps.
2. If a scene has multiple shots, distribute the scene's narration duration across them fairly.
3. Ensure no gaps in the timeline.
4. total_duration must match the end of the last shot.

Output exactly in JSON format."""
