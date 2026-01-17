"""
Nano Banana Image Generation - Complete Prompting Guide

Best practices for creating high-quality image prompts for Nano Banana
and compatible models (SDXL, Flux, etc.)
"""

# === CORE PRINCIPLES ===

NANOBANANA_OVERVIEW = """
## Nano Banana Image Generation Guide

### Philosophy
Nano Banana and similar image models respond to **narrative-style prompts**
written as descriptive paragraphs, not keyword lists. Think of it as describing
a photograph to someone who needs to recreate it exactly.

### Resolution & Aspect Ratios
- Standard: 1024x1024 (1:1)
- Landscape: 1365x1024 (4:3) or 1536x1024 (3:2)
- Portrait: 1024x1365 (3:4) or 1024x1536 (2:3)
- Cinematic: 1920x1024 (16:9) or 2048x1024 (2:1)

### Quality Keywords
- "8K", "highly detailed", "masterpiece"
- "photorealistic", "hyperrealistic"
- "studio lighting", "professional photography"
"""

# === PROMPT STRUCTURE ===

NANOBANANA_PROMPT_STRUCTURE = """
## The 7-Part Image Prompt Structure

### 1. SUBJECT (Core Focus)
**Who or what is the main focus?**
- Character details: age, gender, ethnicity, features
- Object details: material, condition, size
- Character pose and expression

Example: "A woman in her late 30s with shoulder-length auburn hair, green eyes, and freckles across her nose"

### 2. ACTION (Dynamic Element)
**What is the subject doing?**
- Pose and gesture
- Facial expression
- Movement suggestion

Example: "looking pensively out a rain-streaked window, her chin resting on her palm"

### 3. ENVIRONMENT (Setting)
**Where is this happening?**
- Location type
- Time of day
- Weather/atmosphere

Example: "in a cozy café corner with exposed brick walls and warm pendant lighting"

### 4. STYLE (Artistic Treatment)
**How should it look?**
- Art style or medium
- Artistic reference or influence
- Overall aesthetic

Options:
- Photorealistic, hyperrealistic
- Oil painting, watercolor, digital art
- Cyberpunk, art nouveau, impressionist
- Anime, 3D render, concept art

Example: "in the style of Dutch Golden Age portraiture with Vermeer-like lighting"

### 5. LIGHTING (Mood Driver)
**How is the scene lit?**
- Light source and direction
- Quality (soft/hard)
- Color temperature

Options:
- "golden hour sunlight streaming through windows"
- "dramatic chiaroscuro lighting"
- "soft diffused studio lighting"
- "neon-lit, cyberpunk ambiance"
- "moody low-key lighting with deep shadows"

### 6. COMPOSITION (Framing)
**How is the image framed?**
- Camera angle
- Focal length equivalent
- Depth of field

Options:
- "close-up portrait", "medium shot", "wide establishing shot"
- "low angle looking up", "bird's eye view", "eye level"
- "shallow depth of field (f/1.4)", "deep focus"
- "centered composition", "rule of thirds"

### 7. DETAILS (Finishing Touches)
**What extra elements enhance the image?**
- Textures and materials
- Background elements
- Atmosphere effects

Example: "subtle dust particles floating in the light, steam rising from a coffee cup, vintage lace curtains"
"""

# === CHARACTER CONSISTENCY ===

NANOBANANA_CHARACTER_GUIDE = """
## Character Consistency (Visual DNA)

For consistent character appearance across multiple images, use this template:

### Character Visual DNA Template
[SUBJECT_ANCHOR]: A [gender], [age range], [ethnicity/skin tone]
[CORE_TRAITS]: [hair color/style], [eye color], [distinctive features]
[BUILD]: [body type], [height impression], [posture]
[EXPRESSION_BASE]: [resting expression], [personality hints]
[COSTUME_ANCHOR]: [primary outfit color], [style], [key accessories]

### Example Character Bible Entry
"SUBJECT_ANCHOR: A woman, early 40s, olive Mediterranean complexion
CORE_TRAITS: Shoulder-length black hair with silver streaks, tired green eyes with dark circles, scar above left eyebrow
BUILD: Athletic but lean from stress, medium height, squared shoulders
EXPRESSION_BASE: Determined with underlying exhaustion, focus lines between brows
COSTUME_ANCHOR: Worn navy blue NASA flight suit with mission patches, utility belt, dog tags"

### Consistency Rules
1. ALWAYS repeat the exact Visual DNA in every prompt featuring this character
2. Use the same descriptive phrases word-for-word
3. Only vary pose, expression, and context
4. Keep lighting consistent for related images
"""

# === NEGATIVE PROMPTS ===

NANOBANANA_NEGATIVE_PROMPTS = """
## Negative Prompts (What to Avoid)

### Standard Negative Prompt
"blurry, low quality, distorted, disfigured, bad anatomy, wrong proportions, extra limbs, 
cloned face, gross proportions, malformed limbs, missing arms, missing legs, extra arms, 
extra legs, mutated hands, fused fingers, too many fingers, long neck, watermark, signature, 
text, logo, cropped, out of frame, worst quality, low resolution"

### For Characters/Faces
Add: "ugly, deformed face, asymmetric face, crooked nose, distorted eyes, unnatural skin, 
plastic skin, mannequin, wax figure"

### For Photorealism
Add: "cartoon, anime, illustration, 3D render, CGI, painting, sketch, drawing, unrealistic, 
filtered, oversaturated"

### For Professional Look
Add: "amateur, snapshot, selfie, phone quality, compression artifacts, noise, grain 
(unless intentional)"
"""

# === STYLE MODIFIERS ===

NANOBANANA_STYLES = """
## Style Modifier Library

### Photographic Styles
- "editorial fashion photography"
- "National Geographic documentary style"
- "film noir cinematography"
- "vintage Kodachrome film look"
- "Instagram aesthetic"
- "professional headshot lighting"

### Art Movements
- "impressionist brush strokes"
- "art deco geometric patterns"
- "baroque dramatic lighting"
- "minimalist Scandinavian design"
- "pop art bold colors"
- "surrealist dreamscape"

### Film/Director References
- "Blade Runner 2049 aesthetic"
- "Wes Anderson symmetrical framing"
- "Spielberg backlit silhouettes"
- "Tarkovsky contemplative cinema"
- "Studio Ghibli environmental detail"

### Technical Modifiers
- "tilt-shift miniature effect"
- "long exposure motion blur"
- "HDR high dynamic range"
- "cross-processed film"
- "infrared photography"
- "lomography light leaks"
"""

# === COMPLETE EXAMPLES ===

NANOBANANA_EXAMPLES = [
    {
        "name": "Cinematic Portrait",
        "prompt": "A weathered astronaut in her late 40s with short silver-grey hair, tired blue eyes with crow's feet, subtle scar across her left cheek. She sits alone in a dimly lit spacecraft control room, emergency red lights casting harsh shadows across her face. She stares at an unknown signal on a flickering monitor, her expression mixing hope and dread. Close-up portrait, 85mm lens at f/2.0, shallow depth of field with bokeh from control panel lights in background. Cinematic color grading with teal shadows and orange highlights. Highly detailed skin texture, subtle sweat beads on forehead. Professional film still quality, 8K resolution."
    },
    {
        "name": "Environmental Wide Shot",
        "prompt": "Massive abandoned space station floating in orbit above a dying Earth, its solar panels broken and hull covered in micrometeorite damage. Warm golden hour sunlight streams through gaps in the station structure creating god rays in the dusty interior visible through windows. The Earth below shows visible atmospheric deterioration with brown and grey patches across once-green continents. Wide establishing shot from a position 500 meters away, showing full station scale against the planetary backdrop. Photorealistic rendering, NASA reference imagery quality, volumetric lighting through debris field, hyperdetailed textures on station surface. Moody and melancholic atmosphere."
    },
    {
        "name": "Action Scene",
        "prompt": "Commander Elena Voss, early 40s, olive skin, black hair with silver streaks, wearing a worn NASA flight suit, desperately gripping a sparking control panel as electrical arcs illuminate her determined face. Emergency strobes flash in the background as debris floats in zero gravity around her. Dynamic diagonal composition suggesting urgent motion, slightly blurred hands conveying speed while her face remains sharp. High contrast lighting with blue emergency lights and orange sparks. Cinematic action still, motion blur on floating debris, sharp focus on expression of resolve. 8K hyperdetailed, photorealistic."
    }
]

# === QUICK REFERENCE ===

NANOBANANA_CHECKLIST = """
## Quick Prompt Checklist

Before generating, ensure your prompt includes:

☐ SUBJECT - Clearly defined with specific details
☐ ACTION - What they're doing (even if standing still)
☐ ENVIRONMENT - Where this takes place
☐ STYLE - Artistic treatment / medium
☐ LIGHTING - How the scene is lit
☐ COMPOSITION - Camera angle and framing
☐ QUALITY TAGS - "8K, highly detailed, masterpiece"

### Booster Keywords
Add 2-3 of these for enhanced quality:
- "award-winning photography"
- "trending on ArtStation"
- "octane render" (for 3D)
- "RAW photo"
- "intricate details"
- "dramatic lighting"
"""
