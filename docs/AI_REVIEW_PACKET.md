# GhostyStudio: Project Analysis & Review Packet

## 1. Project Overview
**Name:** GhostyStudio
**Goal:** Create a professional-grade, multi-agent AI system for autonomous video production, specifically optimized for the **LTX-Video (LTX-2)** generative model.
**Core Concept:** Simulate a real-world film studio workflow where specialized agents (Writer, Director, DP, etc.) collaborate to transform a raw concept into production-ready prompts and assets.

---

## 2. System Architecture

The system uses a linear pipeline of 7 specialized agents, all sharing a unified **Knowledge Base**.

### The Pipeline Flow
1.  **Input:** User provides a raw concept (e.g., "A robot painter in a junkyard").
2.  **Writer Agent:** Transforms concept into a structured story (Harmon Circle/3-Act) + Character Bible.
3.  **Script Agent:** Breaks story into scenes, dialogue, and action beats.
4.  **Director Agent:** Translates script into a shot list with visual composition blocking.
5.  **Cinematographer Agent:** Adds technical lighting, lens, and color grading specs to shots.
6.  **Prompt Engineer Agent:** Compiles all data into **LTX-2 Optimized Prompts** (single-paragraph flow).
7.  **Consistency Agent:** Validates continuity (character visuals, narrative logic).
8.  **Output:** JSON Production Package + ComfyUI Batch File + Human-Readable Report.

---

## 3. Agent Details & Logic

### 🖋️ Writer Agent (`writer_agent.py`)
*   **Role:** Story Architect.
*   **Logic:** Uses `KnowledgeBase` to select a narrative structure (Hero's Journey, Save the Cat, Dan Harmon's Story Circle).
*   **Output:** `Story` object (Acts, Themes) + `CharacterBible` (Physical descriptors, Arcs).
*   **Key Feature:** Enforces extremely specific physical descriptions for consistent video generation.

### 📜 Script Agent (`script_agent.py`)
*   **Role:** Screenwriter.
*   **Logic:** Converts Acts into Scene sequences. Writes dialogue and explicitly separates "Visual Action" from "Spoken Dialogue".
*   **Output:** List of `Scene` objects.

### 🎬 Director Agent (`director_agent.py`)
*   **Role:** Visual Storyteller.
*   **Logic:** Decides *how* to shoot the scene. Maps internal emotional beats to external blocking and camera angles.
*   **Output:** List of `Shot` objects (Subject, Action, Shot Type).

### 📷 Cinematographer Agent (`cinematographer_agent.py`)
*   **Role:** Director of Photography.
*   **Logic:** Applies lighting styles (e.g., "Chiaroscuro", "Golden Hour") and lens choices (e.g., "50mm f/1.8") based on the emotional tone of the scene.
*   **Output:** Enhanced `Shot` objects with `LightingSetup` and `LensSpec`.

### ⚡ Prompt Engineer Agent (`prompt_engineer_agent.py`)
*   **Role:** LTX-2 Specialist.
*   **Logic:**
    *   Takes the enhanced shot data.
    *   Constructs a **Single Continuous Paragraph** (proven to work best for LTX-2).
    *   Injects "Magic Keywords" (e.g., "180-degree shutter", "volumetric lighting").
    *   Ensures present-tense verbs and "visual DNA" consistency.
*   **Output:** `LTX2Prompt` objects.

---

## 4. The Knowledge Base (`knowledge_base.py`)

A centralized, singleton-style class that provides agents with "readonly" theory and "write-access" production state.

*   **Storytelling Module:** Contains full text of Hero's Journey, Save the Cat, Harmon Circle.
*   **Cinematography Module:** Dictionaries of Lens effects, Lighting styles, Camera movements.
*   **LTX-2 Specs:** Valid resolutions, frame rates (50fps), and prompting best practices.
*   **Dynamic State:** Stores the `CharacterBible` and `SceneRegistry` to track continuity across the pipeline.

---

## 5. Current Results & Capabilities

### Test Run: "Chrome Canvas" (Harmon Circle)
*   **Concept:** A robot realizing it wants to paint.
*   **Structure:** Successfully applied Dan Harmon's Story Circle.
*   **Output:** 3 distinct acts/phases.
*   **Prompt Quality:**
    > *Prompt Example:* "Golden hour in a sprawling junkyard... A robot artist with heavily rusted joints... Camera performs a smooth push-in... 50mm lens at f/1.8... Natural 50fps motion feel with a 180-degree shutter equivalent..."
*   **Success Rate:** 5/5 Agents executed without error in full pipeline test.

### Key Achievements
*   **Robust JSON Parsing:** Custom regex-based parser handles LLM output errors (trailing commas, markdown blocks).
*   **Pydantic Validation:** Strict schema validation ensures no missing fields in the pipeline.
*   **Context Preservation:** Agents receive the cumulative context of previous steps (e.g., Director sees Writer's themes).

---

## 6. Areas for Improvement (Request for Advice)

We are seeking advice from advanced AI models on the following:

1.  **Emotional Depth:** How can we prompt the *Writer* and *Director* agents to create even more subtle, subtext-driven scenes rather than on-the-nose melodrama?
2.  **Visual Consistency:** What techniques (beyond text descriptions) can we use to ensure the "Robot" looks *exactly* the same in Shot 1 and Shot 10 without using image-to-video (text-to-video only)?
3.  **Prompt Token Economy:** The LTX-2 prompts can get long. How can we densify the information without losing descriptive power?
4.  **Agent "Debate":** Should we implement a "Creative Review" step where the Director challenges the Script Agent? How would that architecture look?
5.  **Dynamic Pacing:** How to better control the "rhythm" of the generated video clips (e.g., fast cuts vs. slow takes) purely through prompting?

---

## 7. Technical Stack
*   **Language:** Python 3.11+
*   **LLM Backend:** Ollama (Models: `qwen3:32b`, `deepseek-v3.2`, `llama3.2`)
*   **Validation:** Pydantic 2.x
*   **Orchestration:** Custom `ProductionPipeline` class
