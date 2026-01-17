#!/usr/bin/env python3
"""
Example Script: Children's Story (~5 minutes)

Creates a complete children's story with:
- Simple narrative structure (5-beat toddler format)
- Safe LoRA selections (static camera only for kids)
- ComfyUI-ready output with LoRA metadata
"""

import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))

from ghostystudio.agents.director_agent import DirectorAgent
from ghostystudio.agents.lora_selector_agent import LoRASelectorAgent
from ghostystudio.agents.prompt_engineer_agent import PromptEngineerAgent
from ghostystudio.agents.writer_agent import WriterAgent
from ghostystudio.core.knowledge_base import CharacterEntry, KnowledgeBase
from ghostystudio.models.scene import Location, Scene

# Configuration
MODEL_NAME = "gemini-3-flash-preview:cloud"
OUTPUT_DIR = "productions/kids_story"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Story parameters
STORY_CONCEPT = """
A little rabbit named Luna is afraid of the dark,
but discovers that the stars are friends who keep her company at night.
In the end, Luna learns that nighttime is a magical and special moment.
"""

TARGET_DURATION_SECONDS = 300  # 5 minutes = 300 seconds
SCENE_COUNT = 10  # 10 scenes × 30 seconds each = 5 minutes


def run_production():
    print("=" * 70)
    print("🎬 GHOSTYSTUDIO - CHILDREN'S STORY PRODUCTION")
    print("=" * 70)
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 Target duration: {TARGET_DURATION_SECONDS // 60} minutes")
    print(f"📖 Concept: {STORY_CONCEPT[:80]}...")
    print("=" * 70)

    # Initialize shared knowledge base
    shared_kb = KnowledgeBase()

    # Initialize agents
    writer = WriterAgent(shared_kb, model=MODEL_NAME)
    director = DirectorAgent(shared_kb, model=MODEL_NAME)
    lora_selector = LoRASelectorAgent(shared_kb, model=MODEL_NAME)
    prompt_engineer = PromptEngineerAgent(shared_kb, model=MODEL_NAME)

    # ===== PHASE 1: STORY CREATION =====
    print("\n📝 PHASE 1: STORY CREATION")
    print("-" * 50)

    writer_context = {
        "genre": "children's fantasy",
        "structure": "toddler_5_beat",  # HELLO → PROBLEM → TRY → SOLUTION → GOODBYE
        "target_duration": TARGET_DURATION_SECONDS,
        "scene_count": SCENE_COUNT,
        "story_kind": "kids",  # CRITICAL: Enables kids safety filters
        "kids_theme": "emotions",  # Educational theme: managing emotions
    }

    try:
        print("🤖 Writer Agent creating story...")
        writer_result = writer.run(STORY_CONCEPT, context=writer_context)
        story = writer_result.story
        bible = writer_result.character_bible

        print(f"✅ Story: {story.title}")
        print(f"   Acts: {len(story.acts)}")
        print(f"   Theme: Managing fear, finding comfort")

        # Populate KB with characters
        for char in bible.characters:
            entry = CharacterEntry(
                name=char.name,
                role=char.role,
                physical_description=char.physical_description,
                costume=char.costume,
                personality_traits=char.personality_traits,
                motivation=char.motivation,
                arc=char.arc,
                voice_style=char.voice_style,
            )
            shared_kb._character_bible[char.name] = entry
            print(f"   + Character: {char.name} - {char.physical_description[:50]}...")

        # Save story
        with open(os.path.join(OUTPUT_DIR, "01_story.json"), "w") as f:
            f.write(writer_result.model_dump_json(indent=2))
        print(f"   💾 Saved: 01_story.json")

    except Exception as e:
        print(f"❌ Writer Error: {e}")
        import traceback
        traceback.print_exc()
        return

    # ===== PHASE 2: SCENE BREAKDOWN =====
    print("\n🎬 PHASE 2: SCENE BREAKDOWN")
    print("-" * 50)

    all_shots = []
    all_scenes = []

    # Process each act to create scenes from key_events
    for act_idx, act in enumerate(story.acts, 1):
        print(f"\n   📖 Act {act_idx}: {act.title[:40]}...")

        # Get key events or create from summary
        key_events = act.key_events if hasattr(act, 'key_events') else [act.summary]
        
        # Create scenes from key events (2-3 events per scene)
        events_per_scene = 2
        for i, event_start in enumerate(range(0, len(key_events), events_per_scene)):
            scene_events = key_events[event_start:event_start + events_per_scene]
            scene_summary = " ".join(scene_events)
            
            # Determine time based on act
            time_of_day = "night" if act_idx >= 2 else "evening"
            
            # Determine location
            location_name = "Luna's Bedroom" if act_idx == 1 else "Starlit Sky"
            if act_idx == 3:
                location_name = "Window Sill / Sky"
            
            scene_obj = Scene(
                scene_number=len(all_scenes) + 1,
                act=act_idx,
                scene_heading=f"INT. {location_name.upper()} - {time_of_day.upper()}",
                summary=scene_summary[:200],
                time_of_day=time_of_day,
                location=Location(
                    name=location_name,
                    description=f"Cozy setting with soft lighting",
                    indoor_outdoor="indoor" if act_idx == 1 else "outdoor",
                    visual_elements=["stars", "moonlight", "soft glow"],
                    atmosphere="warm, magical, safe",
                ),
                characters_present=["Luna", "Shimmer"] if act_idx >= 2 else ["Luna"],
                action_beats=[],
                estimated_duration_seconds=30,
            )
            all_scenes.append(scene_obj)
            print(f"      + Scene {scene_obj.scene_number}: {scene_summary[:50]}...")

    print(f"\n   ✅ Total scenes: {len(all_scenes)}")

    # ===== PHASE 3: DIRECTOR - SHOT LISTS =====
    print("\n🎥 PHASE 3: SHOT CREATION")
    print("-" * 50)

    director_context = {
        "visual_style": "Bright, colorful, child-friendly animation style",
        "story_kind": "kids",
    }

    for scene in all_scenes[:5]:  # Process first 5 scenes for demo
        print(f"   📍 Scene {scene.scene_number}: {scene.summary[:40]}...")

        try:
            director_result = director.run(scene, context=director_context)
            shots = director_result.shots
            all_shots.extend(shots)
            print(f"      ✓ {len(shots)} shots generated")

        except Exception as e:
            print(f"      ⚠ Error: {e}")
            continue

    print(f"\n   ✅ Total shots: {len(all_shots)}")

    # Save shots
    with open(os.path.join(OUTPUT_DIR, "02_shots.json"), "w") as f:
        json.dump([s.model_dump() for s in all_shots], f, indent=2)
    print(f"   💾 Saved: 02_shots.json")

    # ===== PHASE 4: LORA SELECTION =====
    print("\n🎯 PHASE 4: LORA SELECTION (Kids Mode)")
    print("-" * 50)
    print("   ⚠️ Kids Mode: Only static_camera and detailer allowed")

    lora_context = {
        "story_kind": "kids",  # Restricts to safe LoRAs only
    }

    try:
        print("   🤖 LoRA Selector processing...")
        lora_result = lora_selector.run(all_shots, context=lora_context)

        print(f"   ✅ LoRAs selected for {len(lora_result.selections)} shots")

        # Show first 3 selections
        for selection in lora_result.selections[:3]:
            print(f"      Shot {selection.shot_id}:")
            for lora in selection.selected_loras:
                print(f"         - {lora.lora_name} ({lora.weight:.2f})")

        # Statistics
        stats = lora_result.get_lora_usage_stats()
        print(f"\n   📊 LoRA Usage:")
        for lora_name, count in sorted(stats.items(), key=lambda x: x[1], reverse=True):
            print(f"      {lora_name}: {count} shots")

        # Save
        with open(os.path.join(OUTPUT_DIR, "03_lora_selections.json"), "w") as f:
            f.write(lora_result.model_dump_json(indent=2))
        print(f"   💾 Saved: 03_lora_selections.json")

    except Exception as e:
        print(f"❌ LoRA Selector Error: {e}")
        import traceback
        traceback.print_exc()
        return

    # ===== PHASE 5: PROMPT ENGINEERING =====
    print("\n✨ PHASE 5: LTX-2 PROMPT GENERATION")
    print("-" * 50)

    pe_context = {
        "story_kind": "kids",
        "lora_selections": lora_result,
        "visual_preset": "3d_cartoon",  # Child-friendly style
    }

    try:
        print("   🤖 Prompt Engineer processing...")
        pe_result = prompt_engineer.run(all_shots, context=pe_context)

        print(f"   ✅ {len(pe_result.prompts)} prompts generated")

        # Show sample
        if pe_result.prompts:
            sample = pe_result.prompts[0]
            print(f"\n   📸 Sample (Shot 1):")
            print(f"      Scene: {sample.scene_anchor[:50]}...")
            print(f"      Subject: {sample.subject_action[:50]}...")
            if sample.lora_configs:
                print(f"      LoRAs: {[l.lora_name for l in sample.lora_configs]}")

        # Calculate total duration
        total_duration = sum(p.duration_seconds for p in pe_result.prompts)
        print(f"\n   ⏱️ Total duration: {total_duration:.0f} seconds ({total_duration/60:.1f} minutes)")

        # Save final prompts
        with open(os.path.join(OUTPUT_DIR, "04_final_prompts.json"), "w") as f:
            json.dump([p.model_dump() for p in pe_result.prompts], f, indent=2)
        print(f"   💾 Saved: 04_final_prompts.json")

        # Save ComfyUI-ready batch
        comfyui_batch = [p.to_comfyui_format() for p in pe_result.prompts]
        with open(os.path.join(OUTPUT_DIR, "05_comfyui_batch.json"), "w") as f:
            json.dump(comfyui_batch, f, indent=2)
        print(f"   💾 Saved: 05_comfyui_batch.json")

    except Exception as e:
        print(f"❌ Prompt Engineer Error: {e}")
        import traceback
        traceback.print_exc()
        return

    # ===== FINAL SUMMARY =====
    print("\n" + "=" * 70)
    print("✅ PRODUCTION COMPLETE")
    print("=" * 70)
    print(f"📁 Output: {OUTPUT_DIR}/")
    print(f"   01_story.json          - Story and characters")
    print(f"   02_shots.json          - Shot list")
    print(f"   03_lora_selections.json - LoRA selections")
    print(f"   04_final_prompts.json  - Complete LTX-2 prompts")
    print(f"   05_comfyui_batch.json  - Ready for ComfyUI")
    print(f"\n🎬 Story: {story.title}")
    print(f"⏱️ Duration: {total_duration:.0f}s ({total_duration/60:.1f} min)")
    print(f"🎯 Shots: {len(pe_result.prompts)}")
    print("=" * 70)


if __name__ == "__main__":
    run_production()
