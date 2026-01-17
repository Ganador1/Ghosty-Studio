# GhostyStudio Advanced Features Guide

This guide covers the new research-based capabilities added in Phase 6.

## 1. 🧬 LangGraph Pipeline

The production pipeline has been upgraded to use [LangGraph](https://langchain-ai.github.io/langgraph/), enabling stateful workflows and smart revision loops.

### Usage

The graph is defined in `src/ghostystudio/pipeline/gemini_graph.py`.

```python
from ghostystudio.pipeline.gemini_graph import create_gemini_graph

# Initialize
pipeline = create_gemini_graph()

# Run
initial_state = {
    "initial_concept": "A cyberpunk detective story",
    "feedback_history": [],
    "iteration_count": 0
}

for output in pipeline.stream(initial_state):
    print(output)
```

### Key Differences
- **Cyclic workflow:** If the Judge rejects a scene, the flow can loop back to the Director to revise it.
- **Persistence:** The `CinemaState` tracks the *entire* production history, not just the last step.

## 2. 🛡️ LTX-2 Guardrails

We now automatically inject safety and quality tokens into every prompt to maximize LTX-2 (and Wan 2.1) performance.

### Automatic Injections
The `PromptEngineerAgent` automatically adds:
- **Positive:** "High quality, temporal coherence, smooth motion"
- **Negative (Fiction):** "[no text overlays, no fake UI, no watermarks, avoid high-frequency patterns]"

### Quality Checks
The system warns if you use anti-patterns:
- **Abstract Emotions:** "feels sad" -> Suggests visual cues (e.g. "tears streaming")
- **Complex Physics:** "explosion", "fluid dynamics" -> Warns about potential artifacts

## 3. ⚖️ Enhanced Quality Metrics

The `JudgeAgent` now scores stories on 5 specific visual dimensions (0-10 scale):

1. **Visual Consistency:** Is the style maintained?
2. **Motion Coherence:** Will the movement look natural?
3. **Prompt Adherence:** Does it match the script?
4. **Character Consistency:** Is the identity preserved?
5. **Physics Realism:** Is the action plausible for AI video?

## 4. 🧠 DSPy Optimization (Experimental)

We have prepared the groundwork for **Automatic Prompt Optimization** using DSPy.

### Concept
Instead of manually tweaking prompts, we define a "signature" of what we want, and DSPy optimizes the instructions by testing them against a metric.

### Modules
Located in `src/ghostystudio/optimization/dspy_modules.py`:
- `StorySignature`: Optimizes narrative structure generation.
- `DirectorSignature`: Optimizes shot listing.
- `LTX2PromptSignature`: Optimizes the final prompt formatting.

### Future Setup
To enable this fully, you will need to:
1. Install dspy: `pip install dspy-ai`
2. Create a training set of "Perfect Prompts".
3. Run the optimizer to "compile" the agents.
