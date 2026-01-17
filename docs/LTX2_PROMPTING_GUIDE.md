# LTX-2 Comprehensive Prompting Guide

## Base Model Prompting

### The 6-Part Shot Structure

Every LTX-2 prompt should follow this structure:

```
Style: [aesthetic], [scene header]. [subject + action]. [camera + lens]. [visual style]. [motion/time cues]. [audio description].
```

### Example Base Prompt

```
Style: cinematic-realistic, EXT. DESERT HIGHWAY - DUSK. A lone motorcyclist in worn leather jacket accelerates through golden light, dust trailing behind. Camera tracks alongside at wheel level, 35mm anamorphic lens with shallow depth of field. Warm amber palette with dramatic lens flares. Smooth tracking at 50fps, natural motion blur. Engine rumble grows as wind howls past.
```

---

## Camera Control LoRAs

> **KEY INSIGHT**: For Camera Control LoRAs, describe the **DESTINATION** of the movement, not the action itself. The LoRA handles the motion - you describe where the camera ends up.

### Dolly In
**File**: `ltx-2-19b-lora-camera-control-dolly-in.safetensors`
**Use Case**: Increase tension, focus on details, emotional intimacy

#### ❌ WRONG (describes action):
```
The camera slowly pushes forward toward the character's face.
```

#### ✅ CORRECT (describes destination):
```
Style: dramatic, INT. INTERROGATION ROOM. The detective's face fills the frame in extreme close-up, sweat beading on forehead, eyes darting. 24mm lens creates slight distortion. Harsh overhead lighting casts deep shadows under eyes. Shallow breathing audible.
```

### Dolly Out
**File**: `ltx-2-19b-lora-camera-control-dolly-out.safetensors`
**Use Case**: Reveal context, emotional distance, scene conclusion

#### ✅ CORRECT:
```
Style: epic, EXT. BATTLEFIELD - DAWN. Wide shot reveals thousands of soldiers standing in formation, morning mist rolling across the muddy field. 85mm telephoto compresses the depth. Cold blue-grey palette. Distant drums echo.
```

### Dolly Left / Dolly Right
**Files**: `ltx-2-19b-lora-camera-control-dolly-left/right.safetensors`
**Use Case**: Follow lateral movement, spatial exploration

#### ✅ CORRECT:
```
Style: noir, INT. JAZZ CLUB - NIGHT. The singer in sequined red dress stands at mic, band visible in background across the smoke-filled room. Medium shot framing. Warm spotlights cut through haze. Saxophone solo swells.
```

### Jib Up
**File**: `ltx-2-19b-lora-camera-control-jib-up.safetensors`
**Use Case**: Reveal epic scale, triumph, transition to aerial

#### ✅ CORRECT:
```
Style: fantasy-epic, EXT. MOUNTAIN PEAK - SUNRISE. Birds-eye view of the ancient kingdom sprawling across the valley, castle spires catching first light. Extreme wide shot. Golden hour warmth. Orchestral swell rises.
```

### Jib Down
**File**: `ltx-2-19b-lora-camera-control-jib-down.safetensors`
**Use Case**: Descend to details, intimacy, grounding

#### ✅ CORRECT:
```
Style: intimate, EXT. GARDEN - MORNING. Close-up of child's hands cupping a ladybug on a dewy leaf. Soft diffused light through petals. Macro lens detail. Gentle birdsong ambient.
```

### Static Camera
**File**: `ltx-2-19b-lora-camera-control-static.safetensors`
**Use Case**: Contemplation, stability, performance focus

#### ✅ CORRECT:
```
Style: theatrical, INT. STAGE - NIGHT. Medium shot of actor delivering monologue center stage, single spotlight isolating figure against black void. Locked frame, tripod-stable. Voice resonates with controlled emotion.
```

---

## IC-LoRAs (In-Context Control)

IC-LoRAs require **reference frames** at inference time. They enable video-to-video control.

### Canny Control
**File**: `ltx-2-19b-ic-lora-canny-control.safetensors`
**Purpose**: Preserve edge structure and composition from reference

**Prompting Tips**:
- Describe the desired visual style and motion
- The Canny edge map maintains structural integrity
- Best for architectural scenes and hard-edge subjects

```
Style: futuristic, the neon cityscape maintains precise building geometry while rain effects streak across surfaces. Cyan and magenta reflections. Ambient electronic hum.
```

### Depth Control
**File**: `ltx-2-19b-ic-lora-depth-control.safetensors`
**Purpose**: Control spatial depth layers

**Prompting Tips**:
- Focus on foreground/midground/background relationships
- Excellent for multi-plane staging
- Depth map guides spatial composition

```
Style: cinematic, foreground silhouette of detective in trench coat, midground reveals rainy street with passing cars, background shows blurred neon signs. Layered depth staging. Rain patters on umbrella.
```

### Pose Control
**File**: `ltx-2-19b-ic-lora-pose-control.safetensors`
**Purpose**: Precise character posture and motion

**Prompting Tips**:
- Describe the character's emotional state through posture
- Works with pose skeleton reference
- Best for specific body positioning and action sequences

```
Style: action, the martial artist holds perfect crane stance, one leg raised, arms extended in fluid balance. Focused expression, controlled breathing visible. Temple courtyard setting.
```

### Detailer
**File**: `ltx-2-19b-ic-lora-detailer.safetensors`
**Purpose**: Enhance fine textures and micro-details

**Prompting Tips**:
- Use for close-ups requiring facial/texture clarity
- Combines well with static_camera and dolly_in
- Add texture-specific keywords

```
Style: hyperreal, extreme close-up reveals every pore and fine wrinkle around elderly woman's wise eyes, silver hair strands catching afternoon light. Sharp micro-detail. Soft exhale.
```

---

## Combining LoRAs

### Compatible Combinations

| Combination | Use Case |
|-------------|----------|
| dolly_in + detailer | Emotional close-up with texture |
| static_camera + pose_control | Performance with precise motion |
| depth_control + dolly_left | Layered parallax reveal |
| jib_up + canny_control | Architectural reveal with structure |

### Incompatible Combinations

| Avoid | Reason |
|-------|--------|
| dolly_in + dolly_out | Opposite directions |
| dolly_left + dolly_right | Opposite directions |
| jib_up + jib_down | Opposite directions |
| dolly_in + static_camera | Movement vs locked |

---

## Story Mode Restrictions

### Kids Mode (Ages 1-5)
- **Camera**: Only `static_camera` allowed
- **IC-LoRA**: Only `detailer` allowed
- **Max LoRAs**: 1 per shot
- **Reason**: Stable, predictable camera for young viewers

### Real Mode (Documentaries)
- **Prefer**: `static_camera`, `depth_control`
- **Max LoRAs**: 3 per shot
- **Reason**: Documentary aesthetic

### Fiction Mode
- **All LoRAs**: Allowed
- **Max LoRAs**: 4 per shot
- **Reason**: Full creative freedom

---

## Quick Reference

| LoRA | Key Prompt Element | Emotion |
|------|-------------------|---------|
| dolly_in | Describe close-up destination | Tension, intimacy |
| dolly_out | Describe wide reveal | Isolation, context |
| dolly_left/right | Describe lateral position | Exploration |
| jib_up | Describe aerial view | Triumph, epic |
| jib_down | Describe ground-level detail | Vulnerability |
| static_camera | Lock the frame, describe performance | Contemplation |
| canny_control | Maintain edges, describe style changes | Structure |
| depth_control | Describe foreground/background layers | Depth |
| pose_control | Describe body position/emotion | Motion |
| detailer | Add texture keywords | Clarity |
