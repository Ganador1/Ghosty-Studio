#!/usr/bin/env python3
"""
Production Pipeline: Hacker Documentary (3D Mannequins)

Generates a YouTube-style documentary about a famous hacker using the
full multi-agent pipeline with specific visual constraints:
- Story Kind: Real (Documentary)
- Visual Preset: 3d_mannequin (Faceless Blender style)
- Agents: Writer -> Judge -> Revision -> Director -> LoRA -> Prompt Engineer
"""

import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../src"))

from ghostystudio.agents.writer_agent import WriterAgent
from ghostystudio.agents.director_agent import DirectorAgent
from ghostystudio.agents.prompt_engineer_agent import PromptEngineerAgent
from ghostystudio.agents.judge_agent import JudgeAgent
from ghostystudio.agents.lora_selector_agent import LoRASelectorAgent
from ghostystudio.core.knowledge_base import CharacterEntry, KnowledgeBase
from ghostystudio.models.scene import Scene, Location, Shot
from ghostystudio.models.ltx_prompt import LTX2Prompt
from ghostystudio.models.story import Story

# Configuration
MODEL_NAME = "qwen3-coder:480b-cloud"
OUTPUT_DIR = "production_hacker_doc"

def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)

def run_production_pipeline():
    ensure_dir(OUTPUT_DIR)
    
    print("="*70)
    print("🚀 GHOSTYSTUDIO PRODUCTION RUN: HACKER DOCUMENTARY")
    print("   (3D Mannequin Visuals | Real Story Mode)")
    print("="*70)
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🤖 Model: {MODEL_NAME}")
    print("="*70)

    # 1. Initialize Agents
    shared_kb = KnowledgeBase()
    
    writer = WriterAgent(shared_kb, model=MODEL_NAME)
    judge = JudgeAgent(shared_kb, model=MODEL_NAME)
    director = DirectorAgent(shared_kb, model=MODEL_NAME)
    lora_selector = LoRASelectorAgent(shared_kb, model=MODEL_NAME)
    prompt_engineer = PromptEngineerAgent(shared_kb, model=MODEL_NAME)
    
    # 2. WRITER AGENT: Generate Script
    print("\n📝 STEP 1: WRITER AGENT (Draft generation)")
    print("-" * 50)
    
    # Kevin Mitnick Story
    title = "The Ghost in the Wires: Kevin Mitnick"
    logline = "The true story of the world's most famous hacker, Kevin Mitnick, who eluded the FBI for years using social engineering, portrayed through abstract digital reenactments."
    
    writer_input = f"""
Title: {title}
Logline: {logline}

STORY REQUIREMENTS:
- Genre: Tech Documentary / True Crime
- Topic: The pursuit of Kevin Mitnick by the FBI (1990s).
- Focus: Social engineering feats, the cat-and-mouse chase, the digital abstraction of his life.
- Tone: Tense, intellectual, fast-paced, investigative.
- Structure: 5-Part Documentary Structure (The Hook, The Background, The Crimes, The Chase, The Capture).

VISUAL NOTE:
- The story will be visualized using FACELESS 3D MANNEQUINS in a Blender/Unreal Engine style.
- Do not describe specific facial features. Focus on body language, hoodies, glowing screens, wires, standard office environments turned surreal.
"""

    writer_context = {
        "genre": "Documentary",
        "target_audience": "Tech Enthusiasts / YouTube",
        "theme": "Privacy vs Security",
        "structure": "custom", # CRITICAL: Triggers 'real' mode guardrails
        "story_kind": "real",
        "scene_count": 5
    }
    
    try:
        draft_result = writer.run(writer_input, context=writer_context)
        story = draft_result.story
        bible = draft_result.character_bible
        
        print(f"✅ Draft Generated: {story.title}")
        
        # Save Draft
        with open(os.path.join(OUTPUT_DIR, "step1_draft.json"), "w") as f:
            f.write(draft_result.model_dump_json(indent=2))

    except Exception as e:
        print(f"❌ Writer Error: {e}")
        return

    # 3. JUDGE AGENT: Evaluate Draft
    print("\n⚖️ STEP 2: JUDGE AGENT (Quality Control)")
    print("-" * 50)
    
    try:
        evaluation = judge.evaluate_story(
            story, 
            character_bible=bible,
            genre="documentary"
        )
        
        print(f"✅ Evaluation Complete")
        print(f"   Score: {evaluation.overall_score}/100")
        print(f"   Verdict: {evaluation.verdict}")
        
        # Save Evaluation
        with open(os.path.join(OUTPUT_DIR, "step2_evaluation.json"), "w") as f:
            f.write(evaluation.model_dump_json(indent=2))
            
    except Exception as e:
        print(f"❌ Judge Error: {e}")
        return

    # 4. WRITER AGENT: Revision (Conditional or Forced)
    print("\n🔄 STEP 3: WRITER AGENT (Revision Pass)")
    print("-" * 50)
    
    # We force revision to ensure high quality for production
    revision_context = writer_context.copy()
    revision_context["revision"] = {
        "previous_story": story.model_dump(),
        "previous_character_bible": bible.model_dump(),
        "judge_brief": evaluation.model_dump()
    }
    
    try:
        final_result = writer.run(writer_input, context=revision_context)
        final_story = final_result.story
        final_bible = final_result.character_bible
        
        print(f"✅ Final Story Revised: {final_story.title}")
        
        # Populate KB
        for char in final_bible.characters:
            entry = CharacterEntry(
                name=char.name,
                role=char.role,
                physical_description=char.physical_description,
                costume=char.costume,
                personality_traits=char.personality_traits,
                motivation=char.motivation,
                arc=char.arc,
                voice_style=char.voice_style
            )
            shared_kb.add_character(entry)
            
        # Save Final Story
        with open(os.path.join(OUTPUT_DIR, "step3_final_story.json"), "w") as f:
            f.write(final_result.model_dump_json(indent=2))
            
    except Exception as e:
        print(f"❌ Revision Error: {e}")
        return

    # 5. DIRECTOR AGENT: Generate Shot List (Act 1 only for demo speed, or full?)
    # Let's do 3 key beats like before to ensure it finishes reasonably
    print("\n🎬 STEP 4: DIRECTOR AGENT (Visual Direction)")
    print("-" * 50)
    
    scenes_to_process = []
    scene_counter = 1
    
    # Extract first 3 key events from the story (across acts if needed)
    all_events = []
    for act in final_story.acts:
        all_events.extend(act.key_events)
    
    # Take top 3 events
    target_events = all_events[:3]
    
    for event in target_events:
        # Create abstract location for mannequin style
        loc_obj = Location(
            name="DIGITAL VOID / SERVER ROOM",
            description="Abstract minimalistic space, matte white surfaces, glowing data streams, cables hanging like vines.",
            indoor_outdoor="indoor",
            visual_elements=["floating screens", "white grids", "led pulses"],
            atmosphere="cold, clinical, cyber-noir"
        )

        s = Scene(
            scene_number=scene_counter,
            act=1, # simplified
            scene_heading=f"INT. DIGITAL VOID",
            summary=event,
            time_of_day="timeless",
            location=loc_obj,
            characters_present=[c.name for c in final_bible.characters if c.name in event or "Kevin" in c.name], 
            action_beats=[],
            time_period="1990s_cyber",
            estimated_duration_seconds=8
        )
        scenes_to_process.append(s)
        scene_counter += 1
    
    director_outputs = []
    
    for i, scene_obj in enumerate(scenes_to_process):
        print(f"   Processing Scene {scene_obj.scene_number}: {scene_obj.summary[:50]}...")
        
        director_context = {
            "visual_style": "Minimalist 3D Blender Render, Matte White aesthetic, Cyberpunk abstract, Rule of Thirds",
            "visual_preset": "3d_mannequin", # CRITICAL: Triggers mannequin visual rules
            "production_type": "Documentary Reenactment",
            "resolution": "4K",
            "story_kind": "real"
        }
        
        try:
            dir_result = director.run(scene_obj, context=director_context)
            director_outputs.append(dir_result)
            print(f"   ✅ Generated {len(dir_result.shots)} shots")
        except Exception as e:
            print(f"   ❌ Director Error: {e}")

    # Save Shots
    with open(os.path.join(OUTPUT_DIR, "step4_shots.json"), "w") as f:
        f.write(json.dumps([d.model_dump() for d in director_outputs], indent=2))

    # 6. LORA SELECTOR AGENT
    print("\n🧬 STEP 5: LoRA SELECTOR AGENT")
    print("-" * 50)
    
    lora_outputs = []
    
    for idx, dir_out in enumerate(director_outputs):
        print(f"   Selecting LoRAs for Scene {idx+1}...")
        
        try:
            # STORY KIND = REAL (affects LoRA choice limit)
            lora_result = lora_selector.run(dir_out.shots, context={"story_kind": "real"})
            lora_outputs.append(lora_result)
            
            for sel in lora_result.selections:
                print(f"     Shot {sel.shot_number}: {[l.lora_name for l in sel.selected_loras]}")
                
        except Exception as e:
            print(f"   ❌ LoRA Selector Error: {e}")
            lora_outputs.append(None)

    # Save LoRA Selections
    with open(os.path.join(OUTPUT_DIR, "step5_loras.json"), "w") as f:
        clean_outputs = [l.model_dump() if l else {} for l in lora_outputs]
        f.write(json.dumps(clean_outputs, indent=2))

    # 7. PROMPT ENGINEER AGENT
    print("\n✨ STEP 6: PROMPT ENGINEER AGENT")
    print("-" * 50)
    
    final_prompts = []
    
    for idx, (dir_out, lora_out) in enumerate(zip(director_outputs, lora_outputs)):
        print(f"   Engineering prompts for Scene {idx+1}...")
        
        pe_context = {
            "visual_preset": "3d_mannequin", # CRITICAL match
            "story_kind": "real",
            "lora_selections": lora_out,
            "scene": scenes_to_process[idx]
        }
        
        try:
            pe_result = prompt_engineer.run(dir_out.shots, context=pe_context)
            
            for p in pe_result.prompts:
                final_prompts.append({
                    "scene": idx + 1,
                    "prompts": p.model_dump()
                })
            print(f"   ✅ Generated {len(pe_result.prompts)} LTX-2 prompts")
                
        except Exception as e:
            print(f"   ❌ Prompt Engineer Error: {e}")

    # Save Final
    final_path = os.path.join(OUTPUT_DIR, "step6_final_prompts.json")
    with open(final_path, "w") as f:
        json.dump(final_prompts, f, indent=2)
        
    print("\n" + "="*70)
    print(f"💾 PRODUCTION COMPLETED")
    print(f"Results saved to: {OUTPUT_DIR}")
    print("="*70)

    # Preview
    if final_prompts:
        p = final_prompts[0]["prompts"]
        print("\n🔍 SAMPLE PROMPT PREVIEW (Scene 1):")
        print("-" * 20)
        try:
            prompt_obj = LTX2Prompt(**p)
            print(f"🎥 **Video Prompt**:\n{prompt_obj.to_paragraph()}")
            print(
                f"\n🧬 **LoRAs Used**:\n{[l.lora_name for l in prompt_obj.lora_configs]}"
            )
        except Exception as e:
            print(f"⚠️ Preview skipped: {e}")
            print(f"Prompt keys: {list(p.keys())}")
        print("-" * 20)

if __name__ == "__main__":
    run_production_pipeline()
