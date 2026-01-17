from ghostystudio.agents.director_agent import DirectorAgent
from ghostystudio.agents.prompt_engineer_agent import PromptEngineerAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.models.scene import Shot


def test_prompt_engineer_real_story_mannequin_guardrails_present():
    kb = KnowledgeBase()
    agent = PromptEngineerAgent(kb, model="dummy")

    shot = Shot(
        shot_number=1,
        scene_number=1,
        shot_type="medium",
        subject="Test subject",
        action="Does something",
        duration_seconds=5,
        visual_style="",
    )

    prompt = agent._build_user_prompt(
        [shot],
        context={
            "scene": {"location": {"name": "X", "description": "Y"}},
            "story_kind": "real",
            "visual_preset": "3d_mannequin",
        },
    )

    assert "REAL STORY MODE GUARDRAILS" in prompt
    assert "faceless mannequins" in prompt


def test_director_preset_constraints_in_prompt():
    kb = KnowledgeBase()
    agent = DirectorAgent(kb, model="dummy")

    scene_dict = {
        "scene_number": 1,
        "act": 1,
        "scene_heading": "INT. ROOM - DAY",
        "summary": "A simple test scene.",
        "location": {"name": "Room", "description": "Plain", "visual_elements": [], "atmosphere": ""},
        "time_of_day": "Day",
        "weather": None,
        "characters_present": ["A"],
        "purpose": "Test",
        "emotional_arc": "Neutral",
        "tension_level": "medium",
        "begins_with": "Start",
        "ends_with": "End",
        "action_beats": [],
        "dialogue": [],
        "estimated_duration_seconds": 10,
    }

    prompt = agent._build_user_prompt(
        scene_dict,
        context={"visual_style": "Some style", "visual_preset": "3d_mannequin"},
    )

    assert "OVERALL VISUAL STYLE" in prompt
    assert "PRESET CONSTRAINTS (3d_mannequin)" in prompt
    assert "faceless mannequins" in prompt
