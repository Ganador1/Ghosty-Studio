"""
Gemini Integration: LangGraph Pipeline for Autonomous Film Production.

Implements the full production architecture using LangGraph with all agents.
Flow: Showrunner → Script → Narration → Director → LoRASelector → PromptEngineer → Editor → Judge
"""

from langgraph.graph import END, StateGraph

from ghostystudio.pipeline.langgraph_nodes import (
    director_node,
    editor_node,
    judge_node,
    lora_selector_node,
    narration_node,
    prompt_engineer_node,
    script_node,
    showrunner_node,
)
from ghostystudio.pipeline.state import CinemaState


# --- Router ---

def quality_router(state: CinemaState) -> str:
    """Decides where to go next based on Judge's feedback."""
    if not state.get('feedback_history'):
         return END
         
    last_feedback = state['feedback_history'][-1]

    if "APPROVED" in last_feedback:
        return END
    else:
        return "Director"  # Loop back for revisions


# --- Graph Construction ---

def create_gemini_graph():
    """
    Creates the complete production LangGraph with all 8 nodes.
    
    Pipeline Flow:
    1. Showrunner (Writer) - Creates story structure and character bible
    2. Script - Breaks story into scenes
    3. Narration - Generates documentary narration
    4. Director - Expands scenes into detailed shots
    5. LoRASelector - Selects optimal LoRAs for each shot
    6. PromptEngineer - Generates LTX-2 optimized prompts
    7. Editor - Assembles master timeline
    8. Judge - Quality evaluation with loop-back capability
    """
    workflow = StateGraph(CinemaState)

    # Add All 8 Nodes
    workflow.add_node("Showrunner", showrunner_node)
    workflow.add_node("Script", script_node)
    workflow.add_node("Narration", narration_node)
    workflow.add_node("Director", director_node)
    workflow.add_node("LoRASelector", lora_selector_node)
    workflow.add_node("PromptEngineer", prompt_engineer_node)
    workflow.add_node("Editor", editor_node)
    workflow.add_node("Judge", judge_node)

    # Add Linear Edges (Production Flow)
    workflow.set_entry_point("Showrunner")
    workflow.add_edge("Showrunner", "Script")
    workflow.add_edge("Script", "Narration")
    workflow.add_edge("Narration", "Director")
    workflow.add_edge("Director", "LoRASelector")
    workflow.add_edge("LoRASelector", "PromptEngineer")
    workflow.add_edge("PromptEngineer", "Editor")
    workflow.add_edge("Editor", "Judge")

    # Conditional Edges (Quality Loop)
    workflow.add_conditional_edges(
        "Judge",
        quality_router,
        {
            "Director": "Director",  # Loop back for revisions
            END: END
        }
    )

    return workflow.compile()


# --- Execution Entry Point ---

if __name__ == "__main__":
    # Test the full graph
    app = create_gemini_graph()

    initial_state = {
        "initial_concept": "Apollo 11 Moon Landing - the hidden frequencies.",
        "story_kind": "real",  # For documentary style
        "feedback_history": [],
        "iteration_count": 0,
        "story_structure": {},
        "character_bible": {},
        "beat_sheet": [],
        "shots": [],
        "ltx_prompts": [],
    }

    print("🚀 Starting Full LangGraph Production Pipeline...")
    print("=" * 60)
    
    final_state = initial_state
    for output in app.stream(initial_state):
        for key, value in output.items():
            print(f"✓ Finished Node: {key}")
            # Update final_state with the latest node output
            final_state.update(value)
    
    print("=" * 60)
    print("✅ Pipeline finished.")

    # Save final results for analysis
    import json
    import os
    from datetime import datetime

    output_dir = "langgraph_output"
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(output_dir, f"production_result_{timestamp}.json")
    
    # Helper to make objects JSON serializable (simplified)
    def serialize(obj):
        if hasattr(obj, "model_dump"):
            return obj.model_dump()
        if isinstance(obj, list):
            return [serialize(i) for i in obj]
        if isinstance(obj, dict):
            return {k: serialize(v) for k, v in obj.items()}
        return str(obj)

    try:
        with open(output_file, "w") as f:
            json.dump(serialize(final_state), f, indent=2)
        print(f"📂 Final state saved to: {output_file}")
    except Exception as e:
        print(f"⚠️ Failed to save final state: {e}")

