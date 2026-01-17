# Changelog

All notable changes to GhostyStudio will be documented in this file.

## [0.3.1] - 2025-01-17 - Publication Ready

### Changed
- **License**: Clarified Apache 2.0 license in README and badges
- **Scripts**: Renamed `run_full_pipeline.py` → `ghostwrite.py`, `run_superlong_pipeline.py` → `ghostwrite_epic.py`
- **Project Structure**: Cleaned 211 obsolete files, organized examples

### Added
- DSPy badge and documentation in README
- Dialogue formatting note (quotes required for LTX-2 audio)
- Ollama Cloud pricing and privacy information ($20/month)

## [0.3.0] - 2025-01-17 - LangGraph & 2025 Best Practices


### Added
- **Full LangGraph Integration**: All 8 agents now connected in a unified state-aware pipeline
  - Flow: Showrunner → Script → Narration → Director → LoRASelector → PromptEngineer → Editor → Judge
  - Automatic state propagation between nodes
  - Quality feedback loop (Judge can request Director revisions)

- **2025 Prompt Enhancements**:
  - `ambient_audio`: Environmental sounds for LTX-2 audio generation
  - `dialogue`: Spoken words with character attribution
  - `music_cue`: Music description with mood and instrumentation
  - `emotional_arc`: Required emotional journey per shot (e.g., "curiosity → discovery → awe")
  - `motion_keywords`: Quality enforcement terms (default: "natural motion blur", "smooth camera movement")

- **NarrationAgent Integration**: Documentary-style narration generation
- **EditorAgent Integration**: Master timeline assembly with transitions
- **Automatic Result Persistence**: Pipeline saves final state to `langgraph_output/`

### Changed
- **LoRA Names**: Now use official HuggingFace repository paths (e.g., `Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-In`)
- **LoRAConfig.category**: Made optional with `enhancement` default for LLM flexibility
- **NarrationScript**: Robust model validation handles varied LLM output structures
- **LTX2Prompt.to_paragraph()**: Enhanced to include audio layers and motion keywords

### Fixed
- State propagation: `CinemaState` now includes `shots`, `narration`, `ltx_prompts`, `timeline` fields
- FPS clamping: Values automatically clamped to [24, 50] range
- Scene/shot extraction: Auto-extracted from `shot_id` if missing
- LoRA propagation: `lora_configs` now correctly flow from Shot to LTX2Prompt

## [0.2.0] - 2025-01-15 - Recursive Director & Superlong Videos

### Added
- Recursive beat expansion (3-5 shots per beat)
- State-saving for superlong videos (15+ minutes)
- Story evaluation with JudgeAgent scoring

### Changed
- DirectorAgent now processes beats individually
- Production pipeline supports batched prompt generation

## [0.1.0] - 2025-01-13 - Initial Release

### Added
- Core multi-agent pipeline
- WriterAgent with advanced storytelling structures
- DirectorAgent with cinematography knowledge
- PromptEngineerAgent optimized for LTX-2
- LoRASelectorAgent for style matching
- KnowledgeBase with storytelling and cinematography expertise
