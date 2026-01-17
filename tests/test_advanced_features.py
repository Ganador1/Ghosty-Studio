"""
Tests for Advanced Research Features (Phase 6).

Covers:
1. LTX-2 Prompt Guardrails
2. Enhanced Judge Agent Metrics
3. LangGraph Pipeline Structure
"""

import pytest
from unittest.mock import MagicMock, patch

from ghostystudio.knowledge.prompt_guardrails import (
    inject_guardrails, 
    check_prompt_quality,
    LTX2_POSITIVE_GUARDRAILS,
    LTX2_NEGATIVE_GUARDRAILS
)
from ghostystudio.agents.judge_agent import VideoQualityScore, RawEvaluationOutput
from ghostystudio.pipeline.gemini_graph import create_gemini_graph
from ghostystudio.pipeline.state import CinemaState


# ============================================
# 1. Guardrails Tests
# ============================================

def test_inject_guardrails_basic():
    """Test that basic positive guardrails are injected."""
    prompt = "A cat running."
    enhanced = inject_guardrails(prompt, include_negative=False)
    
    assert "High quality" in enhanced
    assert "temporal coherence" in enhanced
    assert prompt in enhanced

def test_inject_guardrails_negative():
    """Test that negative guardrails are injected when requested."""
    prompt = "A cat running."
    enhanced = inject_guardrails(prompt, include_negative=True)
    
    # Check for at least one negative guardrail
    assert "[" in enhanced and "]" in enhanced
    assert "no text overlays" in enhanced

def test_check_prompt_quality_warnings():
    """Test that anti-patterns trigger warnings."""
    bad_prompt = "The girl feels sad near a brick wall closeup."
    is_clean, warnings = check_prompt_quality(bad_prompt)
    
    assert not is_clean
    assert len(warnings) >= 2
    assert any("Abstract emotion" in w for w in warnings)
    assert any("Problematic element" in w for w in warnings)

def test_check_prompt_quality_clean():
    """Test that a clean prompt passes."""
    good_prompt = "Tears stream down her face. Wide shot of a smooth concrete wall."
    is_clean, warnings = check_prompt_quality(good_prompt)
    
    assert is_clean
    assert len(warnings) == 0


# ============================================
# 2. Judge Metrics Tests
# ============================================

def test_video_quality_score_model():
    """Test that the VideoQualityScore model validates correctly."""
    score = VideoQualityScore(
        visual_consistency=8.5,
        motion_coherence=9.0,
        prompt_adherence=10.0,
        character_consistency=7.5,
        physics_realism=8.0,
        overall_quality=8.6
    )
    assert score.visual_consistency == 8.5

def test_raw_evaluation_output_with_quality():
    """Test that RawEvaluationOutput accepts the new video_quality field."""
    output = RawEvaluationOutput(
        overall_assessment="Good",
        dimensions={},
        top_strengths=[],
        critical_issues=[],
        video_quality=VideoQualityScore(
            visual_consistency=8.0,
            motion_coherence=8.0,
            prompt_adherence=8.0,
            character_consistency=8.0,
            physics_realism=8.0,
            overall_quality=8.0
        )
    )
    assert output.video_quality is not None
    assert output.video_quality.overall_quality == 8.0


# ============================================
# 3. LangGraph Tests
# ============================================

def test_graph_compilation():
    """Test that the LangGraph compiles without errors."""
    workflow = create_gemini_graph()
    assert workflow is not None

@patch("ghostystudio.pipeline.langgraph_nodes.WriterAgent")
@patch("ghostystudio.pipeline.langgraph_nodes.ScriptAgent")
@patch("ghostystudio.pipeline.langgraph_nodes.DirectorAgent")
@patch("ghostystudio.pipeline.langgraph_nodes.PromptEngineerAgent")
@patch("ghostystudio.pipeline.langgraph_nodes.JudgeAgent")
def test_graph_execution_flow(
    MockJudge, MockPrompter, MockDirector, MockScript, MockWriter
):
    """
    Test a single pass through the graph using mocks.
    We mock the underlying agents so we don't need real LLMs.
    """
    # Setup Mocks
    mock_writer_instance = MockWriter.return_value
    mock_writer_instance.run.return_value = (MagicMock(), MagicMock()) # story, bible
    
    mock_script_instance = MockScript.return_value
    # Assuming script run returns a list or something iterable
    mock_script_instance.run.return_value = [] 
    
    mock_director_instance = MockDirector.return_value
    # Director logic currently just mocks output in the node wrapper if we look closely,
    # but let's assume it gets called.
    
    workflow = create_gemini_graph()
    
    initial_state = {
        "initial_concept": "Test Concept",
        "feedback_history": [],
        "iteration_count": 0,
        "story_structure": {},
        "character_bible": {},
        "beat_sheet": []
    }
    
    # Run the graph (invoke one step or full stream)
    # Since we have a loop, we should handle it carefully.
    # The Judge node in langgraph_nodes.py returns "APPROVED", so it should end.
    
    result = workflow.invoke(initial_state)
    
    assert result is not None
    assert "beat_sheet" in result
    assert "character_bible" in result
