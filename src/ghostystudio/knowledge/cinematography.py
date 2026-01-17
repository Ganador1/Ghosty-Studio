"""
Cinematography Knowledge Base

Technical and artistic reference for Director and Cinematographer agents.
"""

SHOT_TYPES = {
    "extreme_wide": "Vast landscape shot. Character is tiny or invisible. Establishes scope, isolation, epic scale. Use for openings, establishing geography, showing insignificance.",
    "wide": "Full environment visible with character in full body. Shows relationship between character and surroundings. Establish scenes, show physical action.",
    "full": "Character visible head to toe with minimal environment. Focus is on body language and posture. Good for entrances, full-body action.",
    "medium_wide": "Character from knees up. Balance of character and environment. Common for two-shots, walking and talking.",
    "medium": "Character from waist up. The workhorse shot for dialogue. Intimate but not overwhelming. Standard conversation coverage.",
    "medium_close": "Character from chest up. More intimate than medium. Shows emotion while maintaining some distance. Heightened dialogue moments.",
    "close_up": "Face fills the frame. Maximum emotional impact. Reveals subtle expressions, thoughts, reactions. Key dramatic moments.",
    "extreme_close_up": "Part of face or small object fills frame. Creates tension, reveals crucial details. Eyes, hands, important objects.",
    "over_shoulder": "Camera behind one character looking at another. Creates connection, shows perspective. Essential for dialogue scenes.",
    "two_shot": "Two characters in frame together. Shows relationship and dynamics. Conversations, confrontations.",
    "insert": "Close shot of object or detail. Draws attention to important story element. Clues, documents, hands.",
    "point_of_view": "Camera is character's eyes. Creates immersion and identification. Use sparingly for impact.",
}

CAMERA_MOVEMENTS = {
    "static": "No camera movement. Stable, composed frame. Creates stillness, contemplation, theatrical staging. Let subjects move within frame.",
    "pan": "Camera rotates horizontally on fixed axis, left or right. Follow action, reveal space, connect elements. Smooth, controlled.",
    "tilt": "Camera rotates vertically on fixed axis, up or down. Reveal height, show scale, dramatic reveals. Looking up = power, down = vulnerability.",
    "dolly_in": "Camera moves toward subject on track/wheels. Creates intimacy, intensity, focus. Draws viewer into moment.",
    "dolly_out": "Camera moves away from subject. Creates distance, isolation, reveals context. Often for endings or pulls away from emotion.",
    "dolly_right": "Camera moves right, parallel to subject or across scene. Elegant lateral movement. Follows action or explores space.",
    "dolly_left": "Camera moves left. Same as dolly right. Choose based on scene geography and visual flow.",
    "track": "Camera moves parallel to moving subject. Follows action alongside. Running, walking, chases.",
    "push_in": "Subtle forward movement. Gentle intensification. When you want dolly energy but lighter.",
    "crane_up": "Camera rises vertically through space. Reveals from ground to sky, dramatic liberation, endings. Uplifting, transcendent.",
    "crane_down": "Camera descends. Grounds the scene, creates intimacy from distance, dramatic arrivals.",
    "orbital": "Camera circles around subject. Creates examination, 360 view, time passing, dramatic emphasis.",
    "handheld": "Natural camera shake, documentary feel. Creates urgency, realism, anxiety, intimacy. Use for chaos, tension, verite.",
    "steadicam": "Smooth floating movement following action. Fluid, dreamlike. Following characters through space, long takes.",
    "zoom_in": "Lens zooms rather than camera moves. Different feel than dolly - more artificial. Use for dramatic punch, unease.",
    "zoom_out": "Lens zooms out. Reveals context suddenly. Can feel disorienting or dramatic.",
    "whip_pan": "Very fast pan creating motion blur. Transitions, energy, disorientation. Connects disparate elements.",
}

LIGHTING_STYLES = {
    "high_key": "Bright, even lighting with minimal shadows. Low contrast ratio. Creates cheerful, safe, optimistic mood. Comedy, musicals, commercials, daytime scenes.",
    "low_key": "High contrast with deep shadows. Much of frame in darkness. Creates mystery, tension, danger. Film noir, horror, thriller, drama.",
    "natural": "Lighting motivated by visible sources (windows, lamps, sun). Realistic, grounded. Contemporary drama, realism.",
    "chiaroscuro": "Extreme contrast between light and dark. Renaissance painting style. Dramatic, theatrical, psychological. Art films, period pieces.",
    "golden_hour": "Warm, soft, directional light near sunset/sunrise. Romantic, nostalgic, magical. Beauty shots, romantic scenes, flashbacks.",
    "blue_hour": "Cool, diffused light at twilight. Mysterious, melancholy, liminal. Transitions, contemplative moments.",
    "moonlight": "Cool blue-silver light from above/side. Night exteriors. Mysterious, peaceful or ominous depending on context.",
    "practical": "Primary lighting from on-screen sources (lamps, candles, screens). Intimate, realistic, motivated. Interior dialogue scenes.",
    "silhouette": "Subject completely dark against bright background. Anonymous, mysterious, symbolic. Reveals shape, hides detail.",
    "rembrandt": "Classic portrait lighting. Triangle of light under eye on dark side of face. Single source at 45°. Dramatic, artistic.",
    "split": "Half face lit, half in shadow. Internal conflict, duality, moral ambiguity. Character at crossroads.",
    "underlighting": "Light from below face. Unnatural, unsettling, menacing. Villains, horror, campfire-style.",
    "top_lighting": "Light from directly above. Angelic or harsh depending on softness. Divine moments or interrogation.",
}

LENS_GUIDE = """
## Lens Focal Length Guide

### Wide Lenses (16-35mm)
- **16-24mm**: Ultra-wide. Dramatic distortion, vast spaces, disorientation. 
  Landscapes, architecture, unsettling close-ups.
- **24-35mm**: Wide. Natural wide feel, good for interiors, groups.
  Contextual shots, establishing character in environment.

### Normal Lenses (40-60mm)
- **40-50mm**: Most natural perspective, similar to human eye.
  Dialogue, natural conversations, documentary feel.
  Minimal distortion, balanced depth.
- **50mm is the "nifty fifty"** - versatile, intimate, honest.

### Portrait/Telephoto (85-135mm)
- **85mm**: Classic portrait lens. Flattering compression of features.
  Close-ups, emotional moments, beautiful bokeh.
- **100-135mm**: More compression, separates subject from background.
  Intimate interviews, beauty shots, isolated subjects.

### Long Telephoto (200mm+)
- **200mm+**: Extreme compression, flattens depth.
  Surveillance feel, voyeuristic, isolated subjects in crowds.
  Car chases, sports, wildlife documentary style.

## Aperture Effects

- **f/1.4-f/2.8**: Shallow depth of field. Subject isolated, dreamy bokeh.
  Romantic scenes, focus pulls, intimate moments.
- **f/4-f/5.6**: Moderate depth. Subject clear with some background detail.
  Standard dialogue, balanced context.
- **f/8-f/11**: Deep focus. Most elements sharp.
  Environmental storytelling, group scenes, landscapes.
- **f/16+**: Maximum sharpness throughout.
  Landscapes, architectural, everything matters.
"""

COMPOSITION_RULES = """
## Composition Principles

### Rule of Thirds
Divide frame into 3x3 grid. Place subjects and horizon on lines/intersections.
Creates dynamic, balanced compositions with visual interest.

### Golden Ratio (1.618)
Spiral or ratio based on phi. More sophisticated than thirds.
Leads eye through frame naturally. Classical, artistic feel.

### Leading Lines
Use environmental lines to guide viewer's eye to subject.
Roads, hallways, fences, shadows, architecture.

### Framing
Use elements in scene to frame your subject.
Doorways, windows, branches, arches. Creates depth and focus.

### Depth Layers
Compose with foreground, midground, background.
Creates three-dimensionality. Use focus to guide attention.

### Headroom and Noseroom
- **Headroom**: Space above head. Too much = lost, too little = cramped.
- **Noseroom/Leadroom**: Space in direction character faces/moves.
  Looking left = place on right of frame. Moving right = space on right.

### Symmetry and Asymmetry
- **Symmetry**: Power, order, artificiality, perfection.
  Kubrick-style, formal, controlled.
- **Asymmetry**: Natural, dynamic tension, visual interest.
  Most standard compositions.

### Negative Space
Empty areas of frame. Creates breathing room, isolation, emphasis.
Can convey loneliness, peace, or insignificance.

### Dutch Angle (Tilted)
Camera tilted on axis. Creates unease, disorientation, instability.
Use sparingly: villains, chaos, psychological distress.

### High and Low Angles
- **High angle (looking down)**: Subject appears small, vulnerable, weak.
- **Low angle (looking up)**: Subject appears powerful, heroic, threatening.
- **Eye level**: Neutral, equal relationship with subject.
"""

# === EMOTION-CAMERA MAPPING ===

EMOTION_CAMERA_MAPPING = {
    # Primary emotions -> Camera recommendations
    "fear": {
        "shot_types": ["close_up", "extreme_close_up", "point_of_view"],
        "movements": ["handheld", "push_in", "whip_pan"],
        "lens": "35-50mm for distortion, shallow DOF",
        "lighting": "low_key, underlighting, harsh shadows",
        "frame": "Tight framing, limited headroom, claustrophobic",
        "pacing": "Quick cuts, irregular rhythm"
    },
    "joy": {
        "shot_types": ["wide", "medium_wide", "two_shot"],
        "movements": ["crane_up", "orbital", "steadicam"],
        "lens": "50-85mm, medium DOF",
        "lighting": "high_key, golden_hour, soft diffused",
        "frame": "Open framing, generous headroom, balanced",
        "pacing": "Longer takes, smooth transitions"
    },
    "sadness": {
        "shot_types": ["medium", "close_up", "extreme_wide"],
        "movements": ["static", "slow_dolly_out", "crane_down"],
        "lens": "85-135mm for compression, isolation",
        "lighting": "low_key, blue_hour, practical lights",
        "frame": "Negative space above/around subject, isolation",
        "pacing": "Slow, contemplative, lingering shots"
    },
    "anger": {
        "shot_types": ["close_up", "medium", "low_angle"],
        "movements": ["push_in", "handheld", "quick_pan"],
        "lens": "24-35mm for aggressive distortion",
        "lighting": "split, chiaroscuro, hard shadows",
        "frame": "Confrontational, breaking rule of thirds",
        "pacing": "Building intensity, accelerating cuts"
    },
    "tension": {
        "shot_types": ["extreme_close_up", "insert", "over_shoulder"],
        "movements": ["slow_push_in", "static_with_subject_tension"],
        "lens": "100-135mm for compressed space",
        "lighting": "low_key, motivated shadows, rim lighting",
        "frame": "Uncomfortable composition, off-center",
        "pacing": "Extended takes building to quick release"
    },
    "hope": {
        "shot_types": ["medium", "wide", "low_angle"],
        "movements": ["crane_up", "dolly_forward", "tilt_up"],
        "lens": "50mm natural perspective",
        "lighting": "golden_hour, rim lighting, volumetric",
        "frame": "Ascending composition, open sky",
        "pacing": "Building momentum, smooth acceleration"
    },
    "intimacy": {
        "shot_types": ["close_up", "two_shot", "over_shoulder"],
        "movements": ["subtle_push_in", "static"],
        "lens": "85mm portrait lens, f/1.4-2.0 shallow DOF",
        "lighting": "practical, rembrandt, warm color temperature",
        "frame": "Close framing, shared space",
        "pacing": "Longer takes, minimal cuts"
    },
    "confusion": {
        "shot_types": ["medium", "point_of_view", "wide"],
        "movements": ["handheld", "orbital", "unmotivated_pan"],
        "lens": "Wide angles with slight distortion",
        "lighting": "mixed color temperatures, unstable sources",
        "frame": "Dutch angle, off-balance composition",
        "pacing": "Disorienting rhythm, unexpected cuts"
    }
}

# === COLOR PSYCHOLOGY ===

COLOR_MOOD_MAPPING = """
## Color Psychology for Video

### WARM COLORS
- **Red**: Passion, danger, anger, urgency, power
- **Orange**: Energy, warmth, enthusiasm, warning
- **Yellow**: Joy, optimism, caution, anxiety (when sickly)
- **Amber/Gold**: Nostalgia, comfort, sunset, memory

### COOL COLORS
- **Blue**: Sadness, calm, trust, isolation, cold
- **Teal/Cyan**: Technology, alienation, underwater, otherworldly
- **Green**: Nature, envy, sickness (when yellow-green), growth
- **Purple**: Royalty, mystery, spirituality, corruption

### NEUTRAL TONES
- **Desaturated**: Depression, past, faded memory, documentary
- **High contrast B&W**: Drama, timelessness, noir
- **Low contrast grey**: Bleakness, industrial, institutional

### COLOR PROGRESSIONS
- **Joy → Sorrow**: Warm saturated → Cool desaturated
- **Safety → Danger**: Soft pastels → Harsh reds
- **Past → Present**: Sepia/warm → Natural/cool
- **Reality → Fantasy**: Grounded tones → Saturated/unreal
"""

# === TRANSITION VOCABULARY ===

TRANSITION_TYPES = {
    "cut": "Immediate change. Energy, surprise, or matched action.",
    "dissolve": "Time passing, connection between scenes, dreamlike transition.",
    "fade_to_black": "End of sequence, death, unconsciousness, finality.",
    "fade_from_black": "New beginning, awakening, new chapter.",
    "wipe": "Stylized transition, comic book feel, deliberate artificiality.",
    "match_cut": "Visual or conceptual link between scenes. Elegant storytelling.",
    "j_cut": "Audio precedes video. Builds anticipation, connects emotionally.",
    "l_cut": "Video precedes audio. Lingers on reaction, extends emotion.",
    "smash_cut": "Jarring contrast. Comedy or shock effect.",
    "cross_cut": "Parallel action. Building tension, showing simultaneity."
}


def get_camera_for_emotion(emotion: str) -> dict:
    """Get cinematography recommendations for a specific emotion."""
    return EMOTION_CAMERA_MAPPING.get(
        emotion.lower(), 
        EMOTION_CAMERA_MAPPING.get("tension")  # Default fallback
    )

