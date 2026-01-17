"""
Emotional Beats Knowledge Module

Scene-level emotional patterns, tension curves, and subtext templates
for creating deeper, more impactful storytelling.
"""

# === SCENE EMOTIONAL STRUCTURE ===

SCENE_BEAT_PATTERN = """
## Scene Emotional Beat Pattern

Every scene should follow this 4-beat emotional structure:

### 1. SETUP (First 10-15%)
- Establish the emotional baseline
- Show character's current state
- Plant visual/sensory anchors that will pay off

### 2. ESCALATION (15-60%)
- Introduce the scene's central tension
- Characters pursue goals, meet obstacles
- Emotion intensifies through conflict
- Add physical manifestations of inner state

### 3. TURN (60-80%)
- The unexpected happens
- Reversal, revelation, or decision
- Emotion pivots to new state
- Character is changed by this moment

### 4. RELEASE (80-100%)
- New emotional equilibrium
- Show consequences of the turn
- Set up the next scene's baseline
- Leave one hook unresolved
"""

# === EMOTIONAL SPECIFICITY ===

EMOTIONAL_SPECIFICITY = """
## Emotional Specificity Guide

NEVER use generic emotion words. ALWAYS use specific physical manifestations.

### Instead of "SAD":
- "hollow, mechanical movements as if sleepwalking"
- "eyes fixed on middle distance, unseeing"
- "fingers absently picking at sleeve threads"
- "voice flat, words dropping like stones into water"

### Instead of "ANGRY":
- "jaw muscle twitching, hands slowly curling into fists"
- "words clipped, consonants sharp as broken glass"
- "controlled stillness that promises eruption"
- "each gesture slightly too forceful"

### Instead of "HAPPY":
- "shoulders dropping from ears, breath deepening"
- "eyes crinkling before the smile reaches lips"
- "unconscious humming, fingers tapping rhythm"
- "movements expansive, taking up space unapologetically"

### Instead of "AFRAID":
- "pupils dilated, scanning exits unconsciously"
- "voice pitched higher, words tumbling faster"
- "arms wrapped around torso, making smaller"
- "shallow breathing, caught between inhale and exhale"

### Instead of "NERVOUS":
- "fingers finding buttons, zippers, edges to fidget"
- "swallowing repeatedly, throat clicking dry"
- "weight shifting foot to foot, unable to settle"
- "sentences starting and abandoning mid-thought"

### Instead of "HOPEFUL":
- "leaning forward, body leading toward the future"
- "eyes brightening, focus sharpening like lens adjusting"
- "hands opening, palms up, ready to receive"
- "voice lifting at sentence ends, tentatively rising"
"""

# === TENSION CURVES ===

TENSION_CURVES = {
    "standard_escalation": {
        "name": "Standard Escalation",
        "pattern": "Low → Medium → High → Peak → Resolution",
        "description": "Classic tension build for most scenes",
        "beat_percentages": [10, 30, 60, 80, 100],
        "use_for": ["dramatic reveals", "confrontations", "chase sequences"]
    },
    "false_victory": {
        "name": "False Victory",
        "pattern": "Low → High → Apparent Resolution → Twist → True Peak",
        "description": "Tension releases early, then doubles back harder",
        "beat_percentages": [10, 40, 55, 70, 90],
        "use_for": ["thriller twists", "horror fake-outs", "betrayals"]
    },
    "slow_burn": {
        "name": "Slow Burn",
        "pattern": "Subtle → Subtle+ → Creeping → Sustained High → Snap",
        "description": "Barely perceptible escalation until explosion",
        "beat_percentages": [20, 40, 60, 85, 95],
        "use_for": ["psychological tension", "relationship breakdowns", "mystery reveals"]
    },
    "wave": {
        "name": "Wave Pattern",
        "pattern": "Build → Partial Release → Higher Build → Release → Final Build → Catharsis",
        "description": "Multiple tension peaks of increasing intensity",
        "beat_percentages": [15, 30, 50, 65, 85, 100],
        "use_for": ["action sequences", "arguments", "emotional confrontations"]
    },
    "inversion": {
        "name": "Emotional Inversion",
        "pattern": "Peak → Gradual Descent → Lowest Point → Unexpected Rise",
        "description": "Starts high, goes to despair, finds hope",
        "beat_percentages": [5, 40, 75, 100],
        "use_for": ["dark night of the soul", "grief processing", "redemption arcs"]
    }
}

# === SUBTEXT TEMPLATES ===

SUBTEXT_PATTERNS = """
## Subtext Layering Guide

Subtext = What characters DON'T say. The gap between words and meaning.

### Pattern 1: DEFLECTION
Character avoids the real topic by focusing on trivial details.
- Surface: Discussing dinner plans
- Subtext: Avoiding conversation about their relationship
- Visual cue: Rearranging objects, not making eye contact

### Pattern 2: CONTRADICTION
Actions contradict spoken words.
- Says: "I'm fine with your decision"
- Does: Crosses arms, steps back, jaw tightens
- Visual cue: Body language screams the truth

### Pattern 3: PROXY CONFLICT
Fighting about something small that represents the big thing.
- Surface: Arguing about dirty dishes
- Subtext: Resentment about unequal labor and feeling unseen
- Visual cue: Intensity disproportionate to stated issue

### Pattern 4: LOADED SILENCE
What's NOT said carries the meaning.
- Character A asks direct question
- Character B pauses too long before answering
- The pause IS the answer
- Visual cue: Eyes shifting, throat swallowing

### Pattern 5: NOSTALGIC DISTANCE
Talking about the past to comment on the present.
- Surface: "Remember when we used to..."
- Subtext: "Why aren't we like that anymore?"
- Visual cue: Physical distance growing during conversation

### Pattern 6: PERFORMANCE
Character performing emotion they don't feel.
- Says cheerful words
- Effort visible: smile doesn't reach eyes, voice slightly forced
- Another character notices the performance
- Visual cue: Micro-expressions breaking through facade
"""

# === SENSORY ANCHORING ===

SENSORY_ANCHORING = """
## Sensory Anchor Requirements

Every major scene beat MUST include at least 2 sensory details:

### VISUAL (beyond obvious)
- Texture: "rough-hewn stone walls catching morning light"
- Color relationship: "the red of her coat stark against grey cityscape"
- Movement in stillness: "dust motes drifting in the shaft of light"
- Scale reference: "hands dwarfed by the massive door handle"

### AUDITORY
- Ambient: "the hum of fluorescent lights, one flickering slightly"
- Meaningful silence: "sudden quiet when the AC clicks off"
- Layered: "traffic distant, closer footsteps, nearest breathing"
- Contrast: "his whisper loud in the cathedral silence"

### TACTILE
- Temperature: "cold metal of the doorknob shocking after warm skin"
- Texture: "rough wool of his sweater catching on chapped hands"
- Pressure: "weight of the envelope, surprisingly light for its contents"
- Internal: "chest tight, as if ribs shrinking inward"

### OLFACTORY
- Memory trigger: "her perfume—the same one after twenty years"
- Environmental: "dust and old paper, the library smell"
- Warning: "sharp chemical tang that hadn't been there before"
- Comfort: "coffee and burnt toast, the smell of mornings at home"

### GUSTATORY (use sparingly)
- Emotional: "bitter taste of words unsaid"
- Physical: "metallic tang of fear in his mouth"
- Memory: "salt spray, suddenly eleven again"
"""

# === EMOTIONAL TRANSITION VOCABULARY ===

EMOTIONAL_TRANSITIONS = {
    "hope_to_doubt": [
        "brightness fading from eyes like dimmer switch turning",
        "shoulders slowly curling inward",
        "smile becoming fixed, then faltering",
        "words slowing, certainty draining from voice"
    ],
    "anger_to_grief": [
        "fury crumbling to reveal the hurt beneath",
        "clenched fists slowly opening, palms up, empty",
        "shouted words catching, becoming hoarse",
        "face crumpling as the anger exhausts itself"
    ],
    "fear_to_resolve": [
        "terror hardening into cold determination",
        "panicked breathing steadying to controlled rhythm",
        "scattered gaze focusing to laser point",
        "trembling hands stilling with conscious effort"
    ],
    "joy_to_apprehension": [
        "laughter dying in the throat",
        "smile freezing at the edges",
        "celebratory energy draining to watchful stillness",
        "eyes darting to exits, even while hands still raised in cheer"
    ],
    "numbness_to_feeling": [
        "first crack in the facade, quickly covered",
        "shoulders hitching with suppressed sob",
        "eyes suddenly bright, blinking rapidly",
        "voice wavering on an unexpected word"
    ],
    "confusion_to_clarity": [
        "furrowed brow smoothing as pieces connect",
        "eyes widening with sudden understanding",
        "body stilling as mind races ahead",
        "sharp intake of breath—the 'aha' moment made physical"
    ]
}

# === CHARACTER CONTRADICTION MAP ===

CHARACTER_CONTRADICTION_TEMPLATE = """
## Character Internal Contradiction

Every major character needs a core contradiction:

### STRUCTURE:
**WANT**: External goal they pursue consciously
**NEED**: Internal truth they must accept
**CONTRADICTION**: The tension between them

### EXAMPLES:

**The Protector Who Destroys**
- WANT: Keep family safe at any cost
- NEED: Trust others to share the burden
- CONTRADICTION: Their protection suffocates; safety becomes a prison

**The Truth-Seeker Who Lies**
- WANT: Uncover the real story
- NEED: Accept uncomfortable truths about themselves
- CONTRADICTION: Lies to self while demanding honesty from others

**The Healer Who Can't Heal**
- WANT: Save others from their pain
- NEED: Process their own wounds
- CONTRADICTION: Fixes everyone else to avoid facing their own brokenness

**The Controller Seeking Freedom**
- WANT: Break free from constraints
- NEED: Accept responsibility and commitment
- CONTRADICTION: Every escape attempt creates new chains

**The Giver Who Takes**
- WANT: Be selfless, serve others
- NEED: Accept their own worth and needs
- CONTRADICTION: Generosity becomes manipulation; gifts create obligations
"""


def get_emotional_transition(from_emotion: str, to_emotion: str) -> list[str]:
    """Get visual cues for emotional transition."""
    key = f"{from_emotion}_to_{to_emotion}"
    return EMOTIONAL_TRANSITIONS.get(key, [
        f"subtle shift from {from_emotion} to {to_emotion}",
        "emotional landscape rearranging beneath the surface"
    ])


def get_tension_curve(curve_type: str) -> dict:
    """Get tension curve pattern by type."""
    return TENSION_CURVES.get(curve_type, TENSION_CURVES["standard_escalation"])
