#!/usr/bin/env python3
"""
Full Production Pipeline Test with Optimal Model Configuration.

Uses the best model for each agent based on comparison testing:
- WriterAgent: gemini-3-flash-preview:cloud (fastest, most reliable)
- ScriptAgent: gemini-3-flash-preview:cloud (fast structured output)
- DirectorAgent: qwen3-coder:480b-cloud (technical precision)
- PromptEngineerAgent: deepseek-v3.2:cloud (prompt expertise)  
- JudgeAgent: glm-4.7:cloud (balanced evaluation)
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../src"))

# ============================================
# OPTIMAL MODEL CONFIGURATION
# ============================================

MODELS = {
    "writer": "gemini-3-flash-preview:cloud",
    "script": "gemini-3-flash-preview:cloud",
    "director": "qwen3-coder:480b-cloud",
    "prompt": "deepseek-v3.2:cloud",
    "judge": "glm-4.7:cloud",
}

CONCEPT = """Luna, una niña de 8 años, descubre que su abuela cuida criaturas 
mágicas en un bosque secreto. Cuando una criatura enferma, Luna debe superar 
su miedo a la oscuridad para encontrar la flor lunar curativa."""

OUTPUT_DIR = Path("./full_pipeline_output")

from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.agents.writer_agent import WriterAgent
from ghostystudio.agents.script_agent import ScriptAgent
from ghostystudio.agents.director_agent import DirectorAgent
from ghostystudio.agents.prompt_engineer_agent import PromptEngineerAgent
from ghostystudio.agents.judge_agent import JudgeAgent

# ============================================
# MAIN PIPELINE
# ============================================

def run_full_pipeline():
    print("=" * 70)
    print("🎬 FULL PRODUCTION PIPELINE - Optimal Model Configuration")
    print("=" * 70)
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    for agent, model in MODELS.items():
        print(f"   • {agent.capitalize()}: {model}")
    print()
    
    print(f"📝 CONCEPT: {CONCEPT[:60]}...")
    print("=" * 70)
    
    OUTPUT_DIR.mkdir(exist_ok=True)
    kb = KnowledgeBase()
    
    results = {
        "models": MODELS,
        "concept": CONCEPT,
        "timestamp": datetime.now().isoformat(),
    }
    
    total_start = time.time()
    
    # ==========================================
    # STAGE 1: WRITER AGENT
    # ==========================================
    print("\n[1/5] 📖 WRITER AGENT")
    print(f"     Model: {MODELS['writer']}")
    
    start = time.time()
    try:
        writer = WriterAgent(kb, model=MODELS["writer"])
        writer_output = writer.run(CONCEPT, context={"target_duration": 60, "scene_count": 5})
        
        story = writer_output.story.model_dump()
        character_bible = writer_output.character_bible.model_dump()
        
        duration = time.time() - start
        print(f"     ✅ Success in {duration:.1f}s")
        print(f"     📖 Title: '{story.get('title')}'")
        print(f"     📊 Acts: {len(story.get('acts', []))}, Characters: {len(character_bible.get('characters', []))}")
        
        results["writer"] = {"success": True, "duration": duration, "title": story.get("title")}
        
        with open(OUTPUT_DIR / "01_story.json", "w") as f:
            json.dump({"story": story, "character_bible": character_bible}, f, indent=2, default=str)
            
    except Exception as e:
        print(f"     ❌ Failed: {e}")
        results["writer"] = {"success": False, "error": str(e)}
        return results
    
    # ==========================================
    # STAGE 2: SCRIPT AGENT
    # ==========================================
    print("\n[2/5] 📜 SCRIPT AGENT")
    print(f"     Model: {MODELS['script']}")
    
    start = time.time()
    try:
        script_agent = ScriptAgent(kb, model=MODELS["script"])
        script_output = script_agent.run(story, context={"scene_count": 5})
        
        scenes = [s.model_dump() for s in script_output.scenes]
        
        duration = time.time() - start
        print(f"     ✅ Success in {duration:.1f}s")
        print(f"     📜 Scenes: {len(scenes)}")
        
        results["script"] = {"success": True, "duration": duration, "scene_count": len(scenes)}
        
        with open(OUTPUT_DIR / "02_scenes.json", "w") as f:
            json.dump(scenes, f, indent=2, default=str)
            
    except Exception as e:
        print(f"     ❌ Failed: {e}")
        results["script"] = {"success": False, "error": str(e)}
        return results
    
    # ==========================================
    # STAGE 3: DIRECTOR AGENT
    # ==========================================
    print("\n[3/5] 🎥 DIRECTOR AGENT")
    print(f"     Model: {MODELS['director']}")
    
    start = time.time()
    all_shots = []
    try:
        director = DirectorAgent(kb, model=MODELS["director"])
        
        for scene in scenes[:3]:  # Process first 3 scenes
            scene_num = scene.get("scene_number", 0)
            print(f"     Processing Scene {scene_num}...")
            
            director_output = director.run(scene, context={"scene": scene})
            
            for shot in director_output.shots:
                shot.scene_number = scene_num
                all_shots.append(shot)
        
        duration = time.time() - start
        print(f"     ✅ Success in {duration:.1f}s")
        print(f"     🎥 Shots: {len(all_shots)}")
        
        results["director"] = {"success": True, "duration": duration, "shot_count": len(all_shots)}
        
        with open(OUTPUT_DIR / "03_shots.json", "w") as f:
            json.dump([s.model_dump() for s in all_shots], f, indent=2, default=str)
            
    except Exception as e:
        print(f"     ❌ Failed: {e}")
        import traceback
        traceback.print_exc()
        results["director"] = {"success": False, "error": str(e)}
        return results
    
    # ==========================================
    # STAGE 4: PROMPT ENGINEER AGENT
    # ==========================================
    print("\n[4/5] ✨ PROMPT ENGINEER AGENT")
    print(f"     Model: {MODELS['prompt']}")
    
    start = time.time()
    try:
        prompt_engineer = PromptEngineerAgent(kb, model=MODELS["prompt"])
        
        # Process shots in batches
        prompts = []
        batch_size = 4
        
        for i in range(0, min(len(all_shots), 8), batch_size):
            batch = all_shots[i:i+batch_size]
            print(f"     Batch {i//batch_size + 1}: shots {i+1}-{i+len(batch)}...")
            
            prompt_output = prompt_engineer.run(
                batch, 
                context={
                    "story_kind": "kids",
                    "character_bible": character_bible,
                }
            )
            prompts.extend(prompt_output.prompts)
        
        duration = time.time() - start
        print(f"     ✅ Success in {duration:.1f}s")
        print(f"     ✨ Prompts: {len(prompts)}")
        
        results["prompt_engineer"] = {"success": True, "duration": duration, "prompt_count": len(prompts)}
        
        # Convert to list of dicts for JSON
        prompts_data = [p.model_dump() for p in prompts]
        
        with open(OUTPUT_DIR / "04_prompts.json", "w") as f:
            json.dump(prompts_data, f, indent=2, default=str)
            
    except Exception as e:
        print(f"     ❌ Failed: {e}")
        import traceback
        traceback.print_exc()
        results["prompt_engineer"] = {"success": False, "error": str(e)}
        prompts = []
        prompts_data = []
    
    # ==========================================
    # STAGE 5: JUDGE AGENT
    # ==========================================
    print("\n[5/5] ⚖️ JUDGE AGENT")
    print(f"     Model: {MODELS['judge']}")
    
    start = time.time()
    try:
        judge = JudgeAgent(kb, model=MODELS["judge"])
        
        judge_output = judge.run(
            {"story": story, "scenes": scenes, "shots_count": len(all_shots)},
            context={"story_kind": "kids"}
        )
        
        duration = time.time() - start
        verdict = "APPROVED ✅" if judge_output.approved else "NEEDS REVISION ⚠️"
        
        print(f"     ✅ Success in {duration:.1f}s")
        print(f"     {verdict}")
        print(f"     📊 Score: {judge_output.overall_score}/10")
        
        results["judge"] = {
            "success": True, 
            "duration": duration, 
            "approved": judge_output.approved,
            "score": judge_output.overall_score,
            "summary": judge_output.summary
        }
        
        with open(OUTPUT_DIR / "05_evaluation.json", "w") as f:
            json.dump(judge_output.model_dump(), f, indent=2, default=str)
            
    except Exception as e:
        print(f"     ❌ Failed: {e}")
        import traceback
        traceback.print_exc()
        results["judge"] = {"success": False, "error": str(e)}
    
    # ==========================================
    # PROMPT VALIDATION
    # ==========================================
    if prompts_data:
        print("\n" + "=" * 70)
        print("🔍 LTX-2 PROMPT VALIDATION")
        print("=" * 70)
        
        passed = 0
        for i, p in enumerate(prompts_data[:5]):
            issues = []
            
            # Check destination prompting (no action verbs)
            camera = (p.get("camera_lens") or "").lower()
            action_phrases = ["camera pushes", "camera moves", "camera dollies", "camera pulls"]
            if any(phrase in camera for phrase in action_phrases):
                issues.append("Uses action verbs")
            
            # Check quality markers
            motion = (p.get("motion_time") or "").lower()
            if "high quality" not in motion and "smooth" not in motion:
                issues.append("Missing quality markers")
            
            status = "✅" if len(issues) == 0 else "⚠️"
            passed += 1 if len(issues) == 0 else 0
            print(f"{status} Prompt {i+1}: {p.get('shot_id', 'unknown')}")
            if issues:
                print(f"   Issues: {', '.join(issues)}")
        
        results["prompt_validation"] = {"passed": passed, "total": min(len(prompts_data), 5)}
    
    # ==========================================
    # FINAL SUMMARY
    # ==========================================
    total_duration = time.time() - total_start
    
    print("\n" + "=" * 70)
    print("📊 FINAL SUMMARY")
    print("=" * 70)
    
    print(f"\n📖 Story: '{story.get('title')}'")
    print(f"📜 Scenes: {len(scenes)}")
    print(f"🎥 Shots: {len(all_shots)}")
    print(f"✨ Prompts: {len(prompts_data)}")
    
    if results.get("judge", {}).get("success"):
        verdict = "APPROVED ✅" if results["judge"]["approved"] else "NEEDS REVISION ⚠️"
        print(f"⚖️ Verdict: {verdict} (Score: {results['judge']['score']}/10)")
    
    print(f"\n⏱️ Total Time: {total_duration:.1f}s")
    
    # Stage breakdown
    print("\n📈 Stage Breakdown:")
    for stage in ["writer", "script", "director", "prompt_engineer", "judge"]:
        if stage in results and results[stage].get("success"):
            print(f"   • {stage.capitalize()}: {results[stage]['duration']:.1f}s ✅")
        elif stage in results:
            print(f"   • {stage.capitalize()}: ❌ Failed")
    
    # Save summary
    results["total_duration"] = total_duration
    with open(OUTPUT_DIR / "00_summary.json", "w") as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n📁 All outputs saved to: {OUTPUT_DIR.absolute()}")
    print("\n" + "=" * 70)
    print("🎉 PIPELINE COMPLETE")
    print("=" * 70)
    
    return results

if __name__ == "__main__":
    run_full_pipeline()
