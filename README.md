# 👻 GhostyStudio

**Your invisible AI writing room for cinematic video production.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![LTX-2 Compatible](https://img.shields.io/badge/LTX--2-Compatible-purple.svg)](https://huggingface.co/Lightricks/LTX-Video)
[![Ollama Cloud](https://img.shields.io/badge/Ollama-Cloud-green.svg)](https://ollama.com/)
[![DSPy](https://img.shields.io/badge/DSPy-AI-orange.svg)](https://github.com/stanfordnlp/dspy)



---

## What is GhostyStudio?

Just like **ghost writers** craft bestselling novels while staying invisible, GhostyStudio's AI agents work behind the scenes to create professional video production packages.

Give it a concept. Get back:
- 📜 A complete story with character bible
- 🎬 Scene-by-scene shot lists
- 🎙️ Documentary narration scripts
- ⚡ Optimized prompts for LTX-2 video generation
- 🎨 Automatic LoRA selection for cinematic styles

---

## Quick Start

```bash
# Clone and install
git clone https://github.com/YOUR_USERNAME/ghostystudio.git
cd ghostystudio
pip install -e .

# Generate a documentary
python scripts/ghostwrite.py --topic "The Mariana Trench" --mode real
```

---

## 👻 The Ghost Writers

Eight specialized AI agents collaborate invisibly using **DSPy** and **LangGraph**:

| Agent | Role | What They Create |
|-------|------|------------------|
| 🎬 **Showrunner** | Story Architect | Complete narrative structure + character bible |
| 📜 **Script** | Screenwriter | 8-scene documentary breakdown |
| 🎙️ **Narration** | Documentary Voice | Timed narration segments with tone guidance |
| 🎥 **Director** | Visual Composer | 3-5 cinematic shots per scene |
| 🎯 **LoRA Selector** | Style Matcher | Camera control & style LoRAs from HuggingFace |
| ⚡ **Prompt Engineer** | LTX-2 Specialist | Optimized prompts with audio + emotional arcs |
| ✂️ **Editor** | Timeline Assembler | Master edit with transitions & pacing |
| 🧑‍⚖️ **Judge** | Quality Control | Scores & revision requests |

---

## Example Output

Here's what a GhostyStudio prompt looks like:

```json
{
  "shot_id": "scene_1_shot_1",
  "scene_anchor": "A vast underwater canyon lit by bioluminescent organisms",
  "subject_action": "A giant squid gracefully propels through the darkness",
  "camera_lens": "Smooth tracking shot at 35mm f/2.8",
  "visual_style": "Cinematic Documentary, deep ocean blue tones",
  "motion_time": "Real-time motion, natural motion blur",
  
  "ambient_audio": "Deep rumbling pressure, eerie whale calls",
  "dialogue": "\"The abyss stares back\" - Narrator",
  "music_cue": "Haunting ambient drone in D minor",
  "emotional_arc": "mystery → wonder → awe",
  
  "lora_configs": [
    {
      "lora_name": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-In",
      "weight": 0.7
    }
  ]
}
```

**Final paragraph prompt:**
> Style: Cinematic Documentary, deep ocean blue tones. A vast underwater canyon lit by bioluminescent organisms. A giant squid gracefully propels through the darkness. Smooth tracking shot at 35mm f/2.8. Real-time motion, natural motion blur, smooth camera movement. "The abyss stares back" | Ambient: Deep rumbling pressure, eerie whale calls | Music: Haunting ambient drone in D minor.

> **Note**: Dialogue must be in quotes for LTX-2 audio generation to work properly.

---

## 🔧 Technology Stack

### Core Technologies
- **DSPy** - Declarative AI programming with automatic optimization
- **LangGraph** - Stateful agent orchestration
- **Pydantic** - Data validation and serialization


### Why LTX-2?
[LTX-2](https://huggingface.co/Lightricks/LTX-Video) is a state-of-the-art video generation model that:
- Generates up to 20 seconds of video per prompt
- Supports audio generation alongside video
- Has official LoRAs for camera control (dolly, pan, tilt, zoom)

### Why Ollama Cloud?
GhostyStudio is optimized for [Ollama Cloud](https://ollama.com/) ($20/month):
- ✅ **Generous limits** - High hourly and weekly quotas for the price
- ✅ **Privacy first** - Your data is NOT used to train models
- ✅ **Multiple models** - Gemini, Qwen, DeepSeek, and more
- ✅ **Self-hosted option** - Run locally with `ollama serve`

---

## 🤖 Model Configuration

All agents use **Gemini 3 Flash** by default via Ollama Cloud:

| Agent | Model | Purpose |
|-------|-------|---------|
| Showrunner | `gemini-3-flash-preview:cloud` | Story architecture |
| Script | `gemini-3-flash-preview:cloud` | Scene breakdown |
| Narration | `gemini-3-flash-preview:cloud` | Documentary voice |
| Director | `gemini-3-flash-preview:cloud` | Shot composition |
| LoRA Selector | `gemini-3-flash-preview:cloud` | Style matching |
| Prompt Engineer | `gemini-3-flash-preview:cloud` | LTX-2 optimization |
| Editor | `gemini-3-flash-preview:cloud` | Timeline assembly |
| Judge | `gemini-3-flash-preview:cloud` | Quality control |

Override with environment variable:
```bash
export GHOSTYSTUDIO_MODEL=qwen3:32b
```

---

## 📁 Project Structure

```
ghostystudio/
├── scripts/
│   ├── ghostwrite.py         # Main production script
│   └── ghostwrite_epic.py    # Long-form (15+ min) content
├── src/ghostystudio/
│   ├── agents/               # The 8 ghost writers
│   ├── models/               # Pydantic data models
│   ├── pipeline/             # LangGraph orchestration
│   └── knowledge/            # Storytelling & cinematography expertise
├── examples/
│   ├── scripts/              # Example production scripts
│   └── sample_output/        # Sample production JSON
└── docs/
    ├── ARCHITECTURE.md       # System design
    └── LTX2_PROMPTING_GUIDE.md
```

---

## Installation

### Requirements
- Python 3.11+
- Ollama (local or cloud)

### Setup
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install with dependencies
pip install -e .

# Verify Ollama connection
ollama list
```

---

## Story Modes

| Mode | Flag | Best For |
|------|------|----------|
| 📽️ Documentary | `--mode real` | Nature, history, science |
| 🧒 Kids | `--mode kids` | Ages 1-5, educational |
| 🎭 Fiction | `--mode fiction` | Creative stories |

```bash
# Documentary about space
python scripts/ghostwrite.py --topic "Apollo 11" --mode real

# Kids story about sharing
python scripts/ghostwrite.py --topic "Learning to share toys" --mode kids
```

---

## 2025 Enhancements

GhostyStudio includes cutting-edge features:

- **🎭 Emotional Arcs**: Each shot has an emotional journey (e.g., "curiosity → discovery → awe")
- **🔊 Audio Integration**: Ambient sounds, dialogue (in quotes), and music cues
- **🎥 Motion Keywords**: Automatic quality terms ("natural motion blur", "smooth camera movement")
- **🎨 Official LoRAs**: Full HuggingFace paths for camera control LoRAs

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## License

Apache 2.0 © 2025

---

<p align="center">
  <em>Crafted with 👻 by invisible writers</em>
</p>
