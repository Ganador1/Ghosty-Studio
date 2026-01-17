# AI Storytelling and Character Consistency Research Summaries

## 1. Character-Centric Story Visualization
**Source:** "Character-Centric Story Visualization via Visual Planning and Token Alignment" (arXiv:2210.08430)
**Key Concepts:**
- **Two-Stage Framework:**
    1. **Character Token Planning:** Predicts visual tokens specifically for characters.
    2. **Visual Token Completion:** Generates the rest of the scene around the characters.
- **Character-Token Alignment:** Ensures that the generated visual tokens correspond accurately to the specific character identity tokens.
- **Application:** Keeps characters consistent across multiple generated images in a sequence.

## 2. Visual Storytelling with Consistent Characters
**Source:** Various (ContextualStory, CharaConsist, Object Isolated Attention)
**Key Concepts:**
- **Spatially-Enhanced Temporal Attention:** Captures spatial and temporal dependencies to handle character movement and scene changes (ContextualStory).
- **Object Isolated Attention:** Processes each character's features independently using separate attention mechanisms to prevent feature mixing (Object Isolated Attention).
- **Fine-Grained Consistency:** Focuses on maintaining details of both foreground (character) and background across continuous shots (CharaConsist).
- **Coreferent Character Mentions:** Models that track character mentions in text to ensure the correct visual representation appears (Grounded and Coreferent Characters).

## 3. Evaluating AI Models for Storytelling
**Source:** "Are Large Language Models Capable of Generating Human-Level Narratives?" (EMNLP 2024), "The Art of Storytelling" (arXiv:2409.11261)
**Findings:**
- **Human vs. AI:** AI stories tend to be more homogeneously positive and lack tension/suspense compared to human stories. Human stories have more "arousal" and structural diversity.
- **Discourse Understanding:** AI struggles with deep discourse structures.
- **Recommendations:** explicitly integrate discourse features (e.g., "turning points", "affective arcs") into the generation process to improve suspense and diversity.

## 4. DeepMind Dramatron
**Source:** `google-deepmind/dramatron` (GitHub)
**Key Concepts:**
- **Hierarchical Story Generation:**
    1. Log Line
    2. Character Descriptions
    3. Plot Outline (Point Points)
    4. Location Descriptions
    5. Dialogue Generation
- **Co-Writing:** Designed as a tool for human-AI collaboration, not fully autonomous.
- **Consistency:** Uses the top-down hierarchy to maintain consistency (e.g., characters defined at step 2 are used in step 5).

## 5. Video Understanding (Video-ChatGPT)
**Source:** `mbzuai-oryx/Video-ChatGPT`
**Key Concepts:**
- **Video-Instruction Pairs:** Using pairs of video concepts and instructions for training.
- **Quantitative Evaluation:** Benchmarking "Correctness", "Detail Orientation", "Contextual Understanding", "Consistency".
