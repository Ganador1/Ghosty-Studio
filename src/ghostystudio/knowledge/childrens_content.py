"""
Children's Content Knowledge Base (Ages 1-5)

Best practices for creating educational, engaging content for toddlers.
Based on research into Cocomelon, nursery rhymes, and child development.
"""

# === COCOMELON STYLE GUIDE ===

COCOMELON_STYLE = """
## Cocomelon Animation Style

### Visual Characteristics
- **Bright, saturated colors** - Primary colors, cheerful palette
- **3D animation** - Smooth, rounded characters with no sharp edges
- **Low camera perspective** - Child's eye-level view of the world
- **Safe, friendly world** - No threatening elements, soft environments
- **Simple backgrounds** - Focus on characters, avoid visual clutter

### Character Design
- **Round, baby-like proportions** - Big heads, small bodies
- **Expressive faces** - Large eyes, clear emotions
- **Simple clothing** - Easy to identify characters
- **Animal helpers** - Include animal companions for appeal

### Pacing (Research-Backed)
- **Slower scene changes** - Avoid rapid cuts that overstimulate
- **10-15 second scenes** - Enough time to process information
- **Repetition** - Same concepts repeated 3x for retention
- **Clear transitions** - Fade between scenes, no jump cuts
"""

# === TODDLER STORYTELLING ===

TODDLER_STORY_STRUCTURE = """
## Story Structure for Ages 1-5

### The 5-Beat Toddler Story
1. **HELLO** - Introduce characters, greet the audience
2. **PROBLEM** - Simple challenge (can't find toy, feeling sad, etc.)
3. **TRY** - Character attempts to solve it (with help from friends)
4. **SOLUTION** - Problem resolved through kindness/sharing/trying
5. **GOODBYE** - Celebrate success, wave goodbye, lesson summary

### Key Principles
- **One lesson per video** - Don't overload with multiple concepts
- **Show, don't tell** - Physical actions > dialogue
- **Repetitive phrases** - "Can you help me?" repeated 3x
- **Call-and-response** - "What color is this?" (pause) "Blue!"
- **Positive resolution** - Always end happily
- **No villains** - Problems, not antagonists

### Age-Appropriate Lessons
- **1-2 years**: Colors, shapes, simple words, hello/goodbye
- **2-3 years**: Sharing, emotions, counting 1-5, body parts
- **3-4 years**: Kindness, patience, following rules, ABCs
- **4-5 years**: Friendship, honesty, problem-solving, cooperation
"""

# === EDUCATIONAL CONTENT ===

EDUCATIONAL_THEMES = {
    "kindness": {
        "title": "Sharing is Caring",
        "lesson": "When we share, everyone is happy!",
        "visual_hook": "A bright toy that two characters both want",
        "resolution": "Taking turns makes both friends smile",
        "song_phrase": "Share, share, share with me / Sharing makes us hap-py!"
    },
    "colors": {
        "title": "Color Rainbow",
        "lesson": "The world is full of beautiful colors!",
        "visual_hook": "Finding objects of each color",
        "resolution": "Making a rainbow together",
        "song_phrase": "Red and yellow, blue and green / Prettiest colors you've ever seen!"
    },
    "emotions": {
        "title": "How Do You Feel?",
        "lesson": "It's okay to feel all kinds of feelings",
        "visual_hook": "Character's face showing different emotions",
        "resolution": "Naming feelings helps us feel better",
        "song_phrase": "Happy, sad, or feeling mad / Telling how you feel is never bad!"
    },
    "counting": {
        "title": "Count with Me",
        "lesson": "Numbers help us count our things!",
        "visual_hook": "Collecting 5 colorful objects",
        "resolution": "Counting to 5 together",
        "song_phrase": "One, two, three, four, five / Counting makes learning so alive!"
    },
    "helping": {
        "title": "Let's Help Together",
        "lesson": "Helping makes everyone feel good!",
        "visual_hook": "A mess that needs cleaning up",
        "resolution": "Working together makes it easy and fun",
        "song_phrase": "Help, help, lend a hand / Helpers are the best in all the land!"
    },
    "bedtime": {
        "title": "Time for Bed",
        "lesson": "Good sleep helps us grow big and strong!",
        "visual_hook": "Moon and stars appearing, yawning character",
        "resolution": "Cozy in bed with a lullaby",
        "song_phrase": "Close your eyes, the day is done / Tomorrow brings more fun!"
    }
}

# === FAMOUS CHILDREN'S BOOKS TO ADAPT ===

CHILDREN_BOOKS_REFERENCE = """
## Famous Picture Books with Simple Moral Lessons

### Most Adaptable for Video
1. **"The Empty Pot" (Demi)**
   - Theme: Honesty is rewarded
   - Structure: A contest where the honest child wins
   - Visual: Child with empty pot while others have flowers

2. **"Have You Filled a Bucket Today?" (Carol McCloud)**
   - Theme: Kindness fills your own "happiness bucket"
   - Structure: Showing acts of kindness throughout the day
   - Visual: Invisible bucket getting filled with hearts

3. **"The Lion and the Mouse" (Aesop)**
   - Theme: Small acts of kindness are never wasted
   - Structure: Lion helps mouse, mouse saves lion later
   - Visual: Size contrast between characters

4. **"Kindness Makes Us Strong" (Sophie Beer)**
   - Theme: Being kind makes everyone stronger
   - Structure: Different ways to show kindness
   - Visual: Community of diverse characters

5. **"The Giving Tree" (Shel Silverstein)**
   - Theme: Love and generosity
   - Structure: Tree gives everything to the boy
   - Visual: Simple tree and child through stages

### Nursery Rhymes for Structure
- "Twinkle Twinkle" - Wonder, bedtime
- "Row Your Boat" - Teamwork, journey
- "Wheels on the Bus" - Daily routine, community
- "If You're Happy and You Know It" - Emotions, body parts
- "Itsy Bitsy Spider" - Perseverance, trying again
"""

# === SCENE PLANNING ===

SCENE_TEMPLATE_TODDLER = """
## Scene Template for Toddler Content

### Scene Structure (10 seconds each)
Each 10-second scene should contain:
- **One clear action** - Character does ONE thing
- **One line of dialogue/song** - Maximum 8-10 words
- **Visual focus** - Eyes drawn to one element
- **Color coding** - Consistent character/object colors

### Camera Guidelines
- **80% static shots** - Tripod-locked, let action happen
- **Slow movements only** - Gentle dolly/pan if needed
- **Eye-level framing** - Child's perspective
- **Medium to close-up** - Focus on faces and emotions

### Audio Guidelines
- **Simple melody** - Easy to sing along (C major, pentatonic)
- **Repetitive lyrics** - Same phrase 2-3 times
- **Sound effects** - Pop, whoosh, giggle for engagement
- **Clear enunciation** - Slow, clear speech
- **Background music** - Soft, not overwhelming (instrumental bed)

### 5-Minute Video Structure (30 scenes)
| Section | Scenes | Duration | Content |
|---------|--------|----------|---------|
| Intro | 1-3 | 30s | Hello, meet characters |
| Setup | 4-8 | 50s | Introduce lesson/problem |
| Explore 1 | 9-13 | 50s | First attempt/discovery |
| Song | 14-18 | 50s | Main lesson song |
| Explore 2 | 19-23 | 50s | Practice/repeat concept |
| Resolution | 24-27 | 40s | Success moment |
| Goodbye | 28-30 | 30s | Wave, summary, credits |
"""

# === PROMPT TEMPLATES ===

TODDLER_IMAGE_STYLE = """
## Prompt Style for Toddler Animation

### Base Style Prompt
"3D Pixar-style children's animation, bright saturated colors, soft lighting,
rounded cartoon characters with large expressive eyes, safe child-friendly
environment with no sharp edges, colorful nursery setting"

### Character Prompt Template
"[Character name], a cute 3D animated [animal/child] with [color] [features],
wearing [simple clothing], [emotion] expression on their face, Cocomelon-style
3D animation, soft shadows, bright colors, child-friendly design"

### Scene Prompt Template
"3D animated scene of [setting], [characters] doing [simple action],
bright daylight/warm lighting, saturated primary colors, soft rounded edges,
child's nursery style, Pixar-quality 3D render, safe friendly atmosphere"

### Negative Prompt (Always Include)
"scary, dark, sharp edges, realistic, detailed textures, complex backgrounds,
violence, crying, angry faces, shadows, horror, complex patterns, text,
photorealistic, complex lighting, mature themes"
"""

# === EPISODE TEMPLATES ===

EPISODE_TEMPLATES = {
    "sharing": {
        "title": "Let's Share Our Toys!",
        "characters": ["Sunny (yellow bear)", "Berry (blue bunny)"],
        "setting": "Colorful playroom with toys",
        "problem": "Both want the same red ball",
        "solution": "They learn to take turns",
        "song_hook": "Share the ball, pass it around!",
        "scene_count": 30,
        "duration_minutes": 5
    },
    "counting": {
        "title": "Count the Apples!",
        "characters": ["Sunny (yellow bear)", "Apple (red apple character)"],
        "setting": "Sunny orchard with apple trees",
        "problem": "How many apples can we find?",
        "solution": "Counting 1-2-3-4-5 together",
        "song_hook": "One, two, three, four, five!",
        "scene_count": 30,
        "duration_minutes": 5
    },
    "emotions": {
        "title": "How Are You Feeling?",
        "characters": ["Sunny (yellow bear)", "Mirror (magical talking mirror)"],
        "setting": "Cozy bedroom with magic mirror",
        "problem": "Sunny feels sad but doesn't know why",
        "solution": "Naming feelings helps us feel better",
        "song_hook": "Happy, sad, tell me how you feel!",
        "scene_count": 30,
        "duration_minutes": 5
    }
}

def get_episode_template(theme: str) -> dict:
    """Get a pre-built episode template for a theme."""
    return EPISODE_TEMPLATES.get(theme, EPISODE_TEMPLATES["sharing"])

def get_educational_theme(theme: str) -> dict:
    """Get educational content for a specific theme."""
    return EDUCATIONAL_THEMES.get(theme, EDUCATIONAL_THEMES["kindness"])
