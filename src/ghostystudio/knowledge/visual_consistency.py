"""
Visual Consistency Guide

Techniques for maintaining character and scene consistency across generative video clips.
"""

VISUAL_CONSISTENCY_GUIDE = """
# VISUAL CONSISTENCY TECHNIQUES

## 1. Character Visual DNA
To ensure characters look the same across multiple generated shots, we must define a rigid "Visual DNA" that is injected into every prompt.

**Structure:**
`[SUBJECT_ANCHOR] + [CORE_TRAITS] + [OUTFIT_LOCK] + [DISTINCTIVE_FEATURE]`

**Example:**
- **Subject Anchor:** "A rugged cybergothic mechanic, male, 30s"
- **Core Traits:** "pale skin, sharp angular face, messy neon-blue undercut hair"
- **Outfit Lock:** "wearing a distressed brown leather flight jacket with hexagonal patches over a black oil-stained tank top"
- **Distinctive Feature:** "digital monocle over left eye playing red data streams"

**Rule:** These phrases must be repeated VERBATIM in every prompt involving the character. Do not use synonyms (e.g., don't swap "distressed jacket" for "worn coat").

## 2. Semantic Anchoring
For environments, establish 3-4 "Anchor Objects" that define the space and use them to orient every shot.

**Example (The Bridge):**
- Anchor 1: "The massive cracked holographic command table in the center"
- Anchor 2: "Floor-to-ceiling windows showing a red nebula outside"
- Anchor 3: "Flickering overhead strip lights"

**Usage:**
"The mechanic stands [RELATION] to [TRANSFORMER_ANCHOR_OBJECT]."
-> "The mechanic stands *next to* the *massive cracked holographic command table*..."

## 3. Lighting & Atmosphere Locking
Define the "Atmosphere Block" for a scene and append it to every shot.

`[LIGHTING_TYPE] + [COLOR_PALETTE] + [AIR_QUALITY/FX]`

**Example:**
"Lit by harsh overhead fluorescent strips casting long shadows, palette of sickly greens and deep blacks, air filled with drifting industrial dust motes."

## 4. Emotional Mapping (Visual-Subtext)
Translate abstract emotions into concrete visual cues.

- **Sadness:** "Camera angles from above (high angle), cold blue lighting, character isolated in frame, slow movements, rain or condensation on windows."
- **Tension:** "Tight close-ups (extreme close-up), high contrast lighting (chiaroscuro), dutch angle, character sweating, background out of focus."
- **Joy/Hope:** "Warm golden lighting, wide open composition, upward camera movement (jib up), bloom effect on highlights."

## 5. Token Economy Strategies
- **Compress descriptions:** Use "cyber-gothic" instead of "a gothic style from the future".
- **Priority:** Visual DNA > Action > Environment > Atmosphere > Camera.
"""

EMOTIONAL_LIGHTING_DICT = {
    "hope": "Warm golden hour sunlight, soft diffusion, low contrast, bloom effect on highlights",
    "despair": "Cold desaturated blue tones, heavy shadows, high contrast, top-down 'god light' isolating the subject",
    "tension": "High contrast chiaroscuro, flickering light source, deep blacks, unnatural color spikes (red/neon green)",
    "romance": "Soft pink/purple rim lighting, shallow depth of field, warm candlelight glow, dreamy diffusion",
    "mystery": "Silhouette lighting, heavy fog/volumetric light beams, cool teal and orange contrast, parts of frame obscured by shadow",
    "chaos": "Strobe lighting, harsh red emergency lights, motion blur, inconsistent light sources",
}
