# Research Summary: Advanced AI Storytelling & LTX-2 Prompting

This document summarizes deep research into optimizing AI video production for professional quality.

## 1. LTX-Video (LTX-2) Optimization Guide

**Core Finding:** LTX-Video performs best with a **single, continuous, flowing paragraph** rather than disjointed lists or metadata blocks. It responds highly to "cinematographic logic" (lens, light, shutter).

### Magic Keywords & Technical Boosters
*   **Motion:** `natural motion`, `fluid movement`, `weighty physics`, `180-degree shutter` (for natural blur), `cinematic pacing`.
*   **Optics:** `anamorphic bokeh`, `chromatic aberration (subtle)`, `soft diffusion`, `haluation`, `macro details`.
*   **Lighting:** `volumetric lighting`, `god rays`, `rim lighting`, `chiaroscuro`, `practical sourcing`.

### The "Continuous Flow" Prompt Structure
1.  **Setting & Atmosphere (The Anchor):** *Start with where and when.*
2.  **Subject & Action (The Core):** *Who is there and EXACTLY what are they doing? Use PRESENT TENSE.*
3.  **Camera & Technical (The Lens):** *How do we see it? Be specific about glass and motion.*
4.  **Visual DNA (The Look):** *Color, texture, motion feel.*

**Example:**
> "Dawn in a cyber-noir Tokyo alley, rain slicking the neon-reflected asphalt. Yuki, a white cat, leaps gracefully from a rusted dumpster. Captured with a 85mm f/1.8 lens for shallow depth of field. Kodak Portra 400 film emulation. Natural motion at 24fps with a 180-degree shutter feel."

---

## 2. Professional Storytelling Structures

To make deeper, more engaging stories, we integrated two key frameworks suitable for short-form AI video:

### Dan Harmon's Story Circle (The Embryo)
Ideal for episodic content or intense short films. A simplified circular journey:
1.  **YOU** (Zone of Comfort)
2.  **NEED** (Desire)
3.  **GO** (Crossing the Threshold)
4.  **SEARCH** (The Road of Trials)
5.  **FIND** (Meeting the Goddess)
6.  **TAKE** (Meeting the Maker - Heavy Price)
7.  **RETURN** (Bringing it Home)
8.  **CHANGE** (Master of Two Worlds)

### Save the Cat (Blake Snyder)
Best for commercially viable, structurally sound feature-length concepts condensed for AI. Focuses on:
*   **Theme Stated:** Early hint at the truth.
*   **Debate:** The hesitation before action.
*   **Fun and Games:** The core promise of the genre.
*   **All Is Lost:** The lowest moment before the climax.
*   **Dark Night of the Soul:** Reflection before the finale.

## 3. Cinematography & Visual Metaphor

Advanced direction techniques now integrated into the `DirectorAgent`:
*   **Blocking:** Describing how characters move *in relation* to the camera (not just "walking").
*   **Visual Metaphors:** Using weather, lighting, or setting to reflect internal emotional states (e.g., "storm clouds gathering as the hero doubts").
*   **Color Psychology:** Using specific palettes to denote safety (warm/home) vs. danger (cool/unknown).

## Implemented Updates
These findings have been integrated into:
1.  **Knowledge Base:** Updated `ltx2_specs.py` and `storytelling.py`.
2.  **Writer Agent:** Now understands and applies Harmon Circle and deeper themes.
3.  **Prompt Engineer:** Generates single-paragraph, flowing prompts with technical specifications.
