# GhostyStudio Architecture

## System Overview

GhostyStudio is an AI-powered multi-agent film production pipeline designed for generating LTX-2 video prompts. The system uses **LangGraph** to orchestrate 8 specialized agents in a state-aware, feedback-enabled workflow.

## LangGraph Pipeline Flow

```mermaid
graph TD
    subgraph "Story Creation"
        A[🎬 Showrunner] --> B[📜 Script]
        B --> C[🎙️ Narration]
    end
    
    subgraph "Visual Production"
        C --> D[🎬 Director]
        D --> E[🎯 LoRA Selector]
        E --> F[⚡ Prompt Engineer]
    end
    
    subgraph "Assembly & QA"
        F --> G[✂️ Editor]
        G --> H[🧑‍⚖️ Judge]
    end
    
    H -->|Revision Needed| D
    H -->|Approved| I((✅ Complete))
```

## Agent Responsibilities

### 1. Showrunner (WriterAgent)
- **Input**: Initial concept string
- **Output**: Complete Story structure + Character Bible
- **Knowledge**: Dan Harmon's Story Circle, Save the Cat, Hero's Journey

### 2. Script (ScriptAgent)
- **Input**: Story structure
- **Output**: Scene breakdowns with beats
- **Features**: 8-scene documentary structure, narrative pacing

### 3. Narration (NarrationAgent)
- **Input**: Story structure
- **Output**: NarrationScript with timed segments
- **Features**: Voice profile selection, documentary tone

### 4. Director (DirectorAgent)
- **Input**: Scenes list
- **Output**: Shot lists (3-5 shots per beat)
- **Knowledge**: Cinematography, framing, camera movement

### 5. LoRA Selector (LoRASelectorAgent)
- **Input**: Shots with visual descriptions
- **Output**: LoRA configurations with weights
- **Features**: Official HuggingFace LoRA paths, story-kind restrictions

### 6. Prompt Engineer (PromptEngineerAgent)
- **Input**: Shots with LoRA selections
- **Output**: LTX2Prompt objects optimized for generation
- **2025 Features**: Audio layers, emotional arc, motion keywords

### 7. Editor (EditorAgent)
- **Input**: LTX2Prompts
- **Output**: MasterTimeline with transitions
- **Features**: Shot sequencing, pacing, total duration

### 8. Judge (JudgeAgent)
- **Input**: Complete production package
- **Output**: Quality scores, approval/revision decision
- **Features**: Story coherence, visual consistency, emotional impact scoring

## State Management

The pipeline uses `CinemaState` (TypedDict) to pass data between nodes:

```python
class CinemaState(TypedDict):
    # Inputs
    initial_concept: str
    story_kind: str  # 'kids', 'real', 'fiction'
    
    # Narrative Assets
    story_structure: Dict[str, Any]
    character_bible: Dict[str, Any]
    
    # Production Assets
    script: List[Dict[str, Any]]
    narration: Any  # NarrationScript
    shots: List[Any]  # Shot objects with lora_configs
    ltx_prompts: List[Any]  # LTX2Prompt objects
    timeline: Any  # MasterTimeline
    
    # Feedback Loop
    feedback_history: Annotated[List[str], operator.add]
    iteration_count: int
    current_stage: str
```

## 2025 Enhancements

### Enhanced LTX2Prompt Model

```python
class LTX2Prompt(BaseModel):
    # Core 6-part structure
    scene_anchor: str
    subject_action: str
    camera_lens: str
    visual_style: str
    motion_time: str
    
    # 2025 Audio Layer
    ambient_audio: Optional[str]  # "rustling leaves, distant thunder"
    dialogue: Optional[str]       # '"Hello?" she whispered'
    music_cue: Optional[str]      # "Tense strings in G minor"
    
    # 2025 Emotional Journey (REQUIRED)
    emotional_arc: str            # "curiosity → discovery → awe"
    
    # 2025 Motion Quality
    motion_keywords: List[str]    # ["natural motion blur", "smooth camera movement"]
    
    # LoRA Integration
    lora_configs: List[LoRAConfig]  # Official HuggingFace paths
```

### Official LTX-2 LoRAs

Camera control LoRAs use full repository paths:
- `Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-In`
- `Lightricks/LTX-2-19b-LoRA-Camera-Control-Pan-Left`
- `Lightricks/LTX-2-19b-LoRA-Camera-Control-Tilt-Up`

## Output Formats

| Format | Location | Description |
|--------|----------|-------------|
| Production State | `langgraph_output/` | Complete pipeline state JSON |
| ComfyUI Batch | `prompts.json` | Ready for LTX-2 ComfyUI workflow |
| Master Timeline | `timeline.json` | Shot sequence with transitions |
| Narration Script | `narration.json` | Timed narration segments |

## Running the Pipeline

```bash
# Activate environment
source .venv/bin/activate
export PYTHONPATH=$PYTHONPATH:$(pwd)/src

# Run full pipeline
python3 -m ghostystudio.pipeline.gemini_graph
```

## Model Configuration

All agents use Gemini Flash by default:
```python
model = "gemini-3-flash-preview:cloud"
```

For local Ollama models:
```python
model = "qwen3:32b"
```
