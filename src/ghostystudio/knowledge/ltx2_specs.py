"""
LTX-2 Video Model Specifications (Version 2 - Complete Guide)

Advanced prompting for LTX-2 including:
- Synchronized audio-video generation
- Multi-keyframe camera control
- Image-to-video workflows
- 4K@50fps optimization
- Motion smoothing keywords
"""

# === CORE CAPABILITIES ===

LTX2_CAPABILITIES = """
## LTX-2 Model Capabilities (v2)

### Technical Specifications
- **Resolution**: Up to 4K (3840x2160)
- **Frame Rate**: Up to 50 FPS (use 48-60 for dynamic motion)
- **Duration**: Up to 20 seconds per clip
- **Audio**: Native synchronized audio-video generation
- **Parameters**: 19B diffusion transformer

### Input Modalities
- Text-to-Video (primary)
- Image-to-Video (preserves composition, adds motion)
- Multi-Keyframe Conditioning (camera control points)
- Audio descriptions (music, dialogue, ambience)
- Depth maps and pose guidance (IC-LoRA)

### Key Differentiators
- **Unified A/V Generation**: Audio and video generated together with bi-directional cross-attention
- **Keyframe Interpolation**: Define camera states at multiple points, model creates smooth transitions
- **Physical Motion Understanding**: Respects physics, gravity, weight
- **Cinematographic Vocabulary**: Understands professional camera terminology
"""

# === PROMPT STRUCTURE ===

LTX2_PROMPT_GUIDE = """
## LTX-2 v2 Master Prompting Guide

### CRITICAL RULE: "Complete Story Picture" Philosophy
Your prompt should read like a mini-screenplay - a single flowing paragraph that choreographs:
1. Visual scene evolution
2. Camera behavior
3. Subject actions
4. Audio elements

### The 6-Part Prompt Structure (4K Optimized)

1. **SCENE ANCHOR** - Where and when
   "Dawn over a misty alpine lake, light fog hovering above still water..."

2. **SUBJECT + ACTION** - Who/what + present-tense verb
   "A red canoe glides across, single rower in yellow raincoat pulling steady strokes..."

3. **CAMERA + LENS** - Movement type + technical specs
   "Camera executes slow dolly-right, 50mm at f/2.8, medium-wide on steady rig..."

4. **VISUAL STYLE** - Color, texture, film stock
   "Soft Kodak Portra shift, gentle film grain, rich primaries with teal shadows..."

5. **MOTION/TIME CUES** - Pacing and timing
   "Natural motion at 50fps feel, 180° shutter for organic blur, paddle strokes at 0.5s intervals..."

6. **AUDIO DESCRIPTION** - What we hear
   "Soft paddle strokes on water, distant bird calls, gentle breeze through reeds..."

### Writing Rules
- **Single flowing paragraph** - No bullet points or formatting
- **Present tense verbs** - "walks", "tilts", "glows" (not "walked", "will tilt")
- **4-8 sentences** - Enough detail without overwhelming
- **One prompt = One continuous shot** - No scene changes within a prompt
"""

# === CAMERA CONTROL ===

LTX2_CAMERA_MOVEMENTS = """
## Camera Movement Vocabulary

### Movement Types (use exact terminology)

| Movement | Description | Prompt Phrase |
|----------|-------------|---------------|
| **Static** | No camera movement | "tripod-locked", "stationary frame", "fixed camera" |
| **Pan** | Horizontal rotation | "slow pan left", "whip pan right", "180° pan following" |
| **Tilt** | Vertical rotation | "tilts up to reveal sky", "tilts down to feet" |
| **Dolly** | Camera moves forward/back | "pushes forward", "pulls back slowly", "dolly in" |
| **Track** | Camera moves laterally | "tracks alongside", "lateral track right", "parallel track" |
| **Crane** | Vertical + horizontal | "rises up and over", "descends from above", "crane up revealing" |
| **Orbit** | Circular around subject | "orbits 90° clockwise", "arcs around from left" |
| **Handheld** | Subtle controlled shake | "subtle handheld, micro jitter controlled" |

### Lens Language
- Focal length: "24mm wide", "50mm standard", "85mm portrait", "135mm telephoto"
- Aperture: "f/1.4 bokeh", "f/2.8 shallow DOF", "f/8 deep focus"
- Special: "anamorphic squeeze", "macro lens", "tilt-shift"

### Motion Smoothing Keywords (Critical for 50fps)
For artifact-free high frame rate video, include:
- "steady dolly"
- "tripod-locked"
- "smooth gimbal"
- "constant speed pan"
- "subtle parallax"
- "slow-motion at 50fps feel"
- "minimal micro-jitter"
- "180° shutter equivalent"
- "natural motion blur"

AVOID: "handheld chaotic", "shake", "jitter", "abrupt", "fast whip"
"""

# === AUDIO SYNC ===

LTX2_AUDIO_GUIDE = """
## Audio-Video Synchronization

LTX-2 v2 generates audio and video TOGETHER using bi-directional cross-attention.
Include audio descriptions in your prompt for synchronized output.

### Audio Elements to Describe
1. **Ambient sounds** - "distant traffic hum", "forest birdsong", "office keyboard clicks"
2. **Action sounds** - "footsteps on gravel", "glass shattering", "door creaking open"
3. **Music/rhythm** - "slow jazz piano in background", "pulsing electronic bass"
4. **Dialogue** - Use quotes: "She whispers 'I'm coming home'"
5. **Silence** - "ambient silence broken only by..." (for dramatic effect)

### Timing Cue Words
- "on the downbeat"
- "hit on second beat"
- "cut point at 4s"
- "gesture at 2.0s"
- "steam burst at 2.5s"
- "action syncs with bass drop"

### Example with Audio
"Rainy Tokyo street at midnight. A woman in red boots walks toward camera, heels clicking rhythmically on wet pavement. Neon signs hum and flicker overhead. Distant car horns blend with the soft patter of rain on umbrellas. Camera holds static, 85mm shallow DOF, neon bokeh blooming."
"""

# === IMAGE-TO-VIDEO ===

LTX2_I2V_GUIDE = """
## Image-to-Video Workflow

When providing a reference image, LTX-2:
- Preserves composition, framing, and lighting
- Interprets your prompt as MOTION/CHANGE instructions
- You describe HOW things move, not WHAT they look like

### Prompt Strategy for I2V
1. DON'T re-describe the image content
2. DO describe:
   - How the camera moves: "Camera slowly dollies in toward her face"
   - How subjects move: "Her eyes slowly blink, a slight smile forms"
   - Environmental changes: "Steam rises from the cup, light shifts warmer"
   - Audio: "Coffee cup clinks softly, distant chatter"

### Example I2V Prompt
(For a static portrait of a woman at a café)

"The woman's eyes shift to look slightly right as her lips part into a gentle smile. Steam curls upward from the coffee cup in soft wisps. Camera performs subtle push-in, holding focus on her eyes. Ambient café sounds: clinking cups, soft conversation, espresso machine hum. Natural motion, 24fps cinematic feel."
"""

# === KEYFRAME CONTROL ===

LTX2_KEYFRAME_GUIDE = """
## Multi-Keyframe Camera Control

LTX-2 supports keyframe-driven generation for complex camera sequences.

### How It Works
1. Define camera position/state at specific points
2. Model interpolates smooth motion between keyframes
3. Uses 3D camera logic and depth understanding

### Keyframe Prompt Pattern
"[0s] Wide establishing shot of the castle | [3s] Camera has tracked forward to medium shot | [6s] Close-up on the knight's face"

### Tips for Keyframe Sequences
- Start simple: Opening wide, closing close-up
- Let the model interpolate - don't over-specify
- Test 6-8 second clips before longer renders
- Use consistent subject descriptions across keyframes

### Advanced: Camera Control LoRAs
- Custom LoRAs provide precise camera movement patterns
- "zoom-burst" LoRA for dolly-zoom Hitchcock effect
- "orbital-sweep" LoRA for product shots
- "steadicam-follow" LoRA for walking sequences
"""

# === MAGIC KEYWORDS ===

LTX2_MAGIC_KEYWORDS = """
## Power Keywords (Research-Backed Boosters)

### Motion Quality
- "natural motion"
- "fluid movement"
- "weighty physics"
- "cinematic pacing"
- "organic motion blur"
- "180-degree shutter"

### Optical Effects
- "anamorphic bokeh"
- "chromatic aberration (subtle)"
- "soft diffusion"
- "halation"
- "lens flare (practical)"

### Lighting
- "volumetric lighting"
- "god rays"
- "rim lighting"
- "chiaroscuro"
- "practical light sources"

### Film Look
- "Kodak Portra 400"
- "ARRI Alexa colorspace"
- "high-fidelity texture"
- "subtle film grain"
- "crushed blacks"

### DO NOT USE (Negative Prompt Logic)
- "morphing"
- "glitching"
- "static image"
- "watermark"
- "text overlay"
- "multiple angles"
- "scene change"
- "high-frequency patterns"
- "strobe"
"""

# === COMPLETE EXAMPLES ===

LTX2_EXAMPLES = [
    # Example 1: Full A/V Cinematic
    {
        "name": "Cinematic Alpine Scene (Full A/V)",
        "prompt": """Dawn over a misty alpine lake, light fog hovering above perfectly still water reflecting snow-capped mountains. A weathered red canoe glides silently from frame right, a lone rower in a yellow raincoat pulling steady strokes through the mirror surface. Camera executes a slow dolly-right, 50mm lens at f/2.8, medium-wide framing on stable rig. Soft contrast with rich primaries, subtle Kodak Portra color shift, gentle film grain. Natural motion at 50fps feel, 180° shutter for organic motion blur. Soft paddle strokes on water, distant bird calls, gentle breeze rustling through lakeside reeds."""
    },
    
    # Example 2: Urban with Audio Sync
    {
        "name": "Tokyo Rain (Audio Synchronized)",
        "prompt": """Rain-slicked Tokyo street at midnight, neon signs reflecting in countless puddles beneath an overpass. A young woman in a translucent plastic raincoat and red rubber boots walks directly toward camera, her heels clicking rhythmically on wet pavement every 0.5 seconds. Camera holds static, 85mm at f/1.8, medium shot with shallow depth of field, neon bokeh blooming behind her. High contrast cyberpunk aesthetic, saturated magentas and teals, crushed blacks. Rain patters softly, neon signs hum and flicker, distant car horns blend with electronic billboard music."""
    },
    
    # Example 3: Camera Movement Focus
    {
        "name": "Medieval Interior (Complex Camera)",
        "prompt": """Candlelit medieval stone chamber, warm orange light flickering across ancient tapestries casting dancing shadows on rough-hewn walls. An elderly king in worn velvet robes sits motionless on a carved wooden throne, his weathered face half-illuminated by a single candle held in trembling hands. Camera begins on medium-wide at head height, then executes slow steady dolly-in while craning slightly upward, ending on close-up of his weary eyes after 5 seconds. 35mm transitioning feel to 50mm, f/4 throughout, steadicam creating dreamlike drift. Rembrandt lighting, rich amber tones, period film grain. Distant crackling fire, the king's slow breathing, soft rustle of velvet."""
    },
    
    # Example 4: I2V Prompt
    {
        "name": "Portrait to Life (Image-to-Video)",
        "prompt": """Her eyes slowly shift to look past camera right as a subtle smile spreads across her face. A gentle breeze stirs loose strands of hair across her forehead. Camera performs minimal push-in of 3%, holding sharp focus on her eyes, background softening further. Warm afternoon light intensifies slightly as a cloud passes. Natural skin texture, micro-expressions, realistic eye moisture. Soft ambient room tone, distant wind chime, fabric rustle as she shifts."""
    }
]

# === ADVANCED PROMPTING TECHNIQUES ===

LTX2_ADVANCED_PROMPTING = """
## Advanced Prompting Techniques (2025 Best Practices)

### Prompt Density Guidelines
- **Standard scenes**: 6-8 sentences, ~150-200 words
- **Complex motion**: 8-10 sentences, ~200-250 words  
- **Image-to-Video**: "Massive prompts" - 10+ sentences to ensure model adherence
- **Simple static**: 4-6 sentences acceptable

### Timing Markers (Critical for Sync)
Include explicit timing to control pacing:
- "at 2.0s" - precise moment for action
- "over 3 seconds" - duration of movement
- "every 0.5 seconds" - rhythmic/repeated actions
- "by the 5 second mark" - deadline for transformation
- "from 0s to 4s... then from 4s to 8s" - phased sequences

### Motion Velocity Modifiers
Always include one velocity word:
- GRADUAL: "slowly", "gradually", "gently", "languidly"
- STEADY: "smoothly", "steadily", "evenly", "continuously"
- SUDDEN: "abruptly", "suddenly", "sharply" (use sparingly)
- ACCELERATING: "building speed", "accelerating", "quickening"

### Anti-Artifact Phrases (Include 1-2 per prompt)
- "smooth motion, no strobing"
- "consistent lighting throughout"
- "natural motion blur, 180° shutter"
- "stable frame, minimal jitter"
- "clean edges, no morphing"
- "steady exposure, no flickering"

### Quality Anchors (End prompts with)
- "high-fidelity detail, cinematic grade"
- "natural color grading, film texture"
- "professional lighting, clean composition"
- "pristine quality, no artifacts"
"""

# === CONTINUOUS FLOW PATTERN ===

LTX2_CONTINUOUS_FLOW = """
## Continuous Flow Prompt Pattern

Build prompts in this exact layer order for optimal results:

### Layer 1: ENVIRONMENT ANCHOR (1-2 sentences)
Time + Location + Atmosphere + Weather
"Misty coastal dawn, soft grey light filtering through fog banks over weathered dock pilings."

### Layer 2: SUBJECT ESTABLISHMENT (1-2 sentences)
Who/What + Physical state + Position in frame
"A lone fisherman in a salt-stained yellow slicker stands at the pier's edge, shoulders hunched against the cold."

### Layer 3: ACTION CHOREOGRAPHY (2-3 sentences)
Present-tense verbs + Specific gestures + Timing cues
"He casts his line in a smooth arc, the monofilament catching the light as it sails outward. His free hand rises to shield his eyes, scanning the water. Every 3 seconds, he shifts his weight from foot to foot."

### Layer 4: CAMERA BEHAVIOR (1-2 sentences)
Movement + Lens + Framing + Stability
"Camera executes slow push-in from medium-wide to medium over 6 seconds, 50mm at f/2.8, steadicam creating subtle floating feel."

### Layer 5: VISUAL TREATMENT (1 sentence)
Color + Contrast + Film look + Texture
"Desaturated cool tones with warm amber accents on skin, soft contrast, subtle film grain, Alexa colorspace."

### Layer 6: MOTION + AUDIO (1-2 sentences)
Frame rate feel + Motion blur + Ambient sound + Key sounds
"Natural motion at 50fps feel, 180° shutter. Gentle wave lapping against pilings, distant foghorn, creak of wooden boards, soft splash of cast line."
"""

# === NEGATIVE PROMPTS ===

LTX2_NEGATIVE_DEFAULTS = """morphing, glitching, static image, watermark, text overlay, multiple angles, scene change, strobe, high-frequency patterns, distortion, artifacts, blurry, low quality, amateur video, shaky, sudden cuts, flickering, strobing, judder"""
