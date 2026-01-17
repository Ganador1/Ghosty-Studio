from ghostystudio.agents.script_agent import ScriptAgent
from ghostystudio.agents.writer_agent import WriterAgent
from ghostystudio.core.knowledge_base import KnowledgeBase


def test_writer_includes_kids_contract_in_prompt():
    kb = KnowledgeBase()
    agent = WriterAgent(kb, model="dummy")

    prompt = agent._build_user_prompt(
        "A simple kids episode concept",
        context={
            "story_kind": "kids",
            "structure": "toddler_5_beat",
            "target_duration": 300,
            "scene_count": 30,
            "kids_theme": "kindness",
        },
    )

    assert "KIDS MODE" in prompt
    assert "Ages 1-5" in prompt
    assert "KIDS CONTRACT" in prompt


def test_script_includes_kids_block_in_prompt():
    kb = KnowledgeBase()
    agent = ScriptAgent(kb, model="dummy")

    # Provide minimal story string; ScriptAgent handles non-Story input by stringifying.
    prompt = agent._build_user_prompt(
        "Minimal story",
        context={
            "story_kind": "kids",
            "target_duration": 300,
            "scene_count": 30,
            "kids_theme": "kindness",
        },
    )

    assert "KIDS MODE" in prompt
    assert "30 scenes" in prompt
    assert "Ages 1-5" in prompt
