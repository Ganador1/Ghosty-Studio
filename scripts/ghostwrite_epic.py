#!/usr/bin/env python3
"""
Super-Long Pipeline Runner: Apollo 11
Target: 10 minutes (600s), 20 scenes, 60+ prompts.
Fixes coherence and optimizes multi-shot generation.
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

TOPIC = "Apollo 11: El viaje a la Luna (1969)"
OUTPUT_DIR = Path("./superlong_apollo_output")

from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.agents.writer_agent import WriterAgent
from ghostystudio.agents.script_agent import ScriptAgent
from ghostystudio.agents.director_agent import DirectorAgent
from ghostystudio.agents.prompt_engineer_agent import PromptEngineerAgent
from ghostystudio.agents.judge_agent import JudgeAgent
from ghostystudio.models.story import Story

# ============================================
# CONFIGURATION
# ============================================

TARGET_DURATION = 600  # 10 minutes
TARGET_SCENES = 20
SHOTS_PER_SCENE = 3    # Goal: 20 scenes * 3 shots = 60 prompts

# ============================================
# MAIN PIPELINE
# ============================================

def run_pipeline():
    print("=" * 70)
    print("🚀 SUPER-LONG PIPELINE: APOLLO 11 (10 MIN)")
    print("=" * 70)
    
    OUTPUT_DIR.mkdir(exist_ok=True)
    kb = KnowledgeBase()
    
    results = {
        "models": MODELS,
        "topic": TOPIC,
        "timestamp": datetime.now().isoformat(),
        "mode": "superlong_production"
    }
    
    total_start = time.time()
    
    # Apollo 11 Concept
    concept = f"""
Crea un documental cinematográfico de gran escala sobre: {TOPIC}

CONTEXTO HISTÓRICO:
- Lanzamiento: 16 de julio de 1969, Saturn V desde Cabo Kennedy.
- Tripulación: Neil Armstrong, Buzz Aldrin, Michael Collins.
- Módulo Lunar: 'Eagle' (Águila). Módulo de Mando: 'Columbia'.
- Aterrizaje: 20 de julio de 1969 en el Mar de la Tranquilidad.
- Frase icónica: 'Un pequeño paso para el hombre, un gran salto para la humanidad'.
- Retorno: 24 de julio de 1969, amerizaje en el Pacífico.

ESTILO VISUAL: 1960s Technicolor, metraje de archivo de la NASA restaurado, grano de película de 35mm.
TONO: Épico, tecnológico, humano, lleno de asombro y tensión.
DURACIÓN: {TARGET_DURATION} segundos.
ESCENAS: {TARGET_SCENES}
"""

    # 1. WRITER
    print("\n[1/5] 📖 WRITER AGENT")
    start = time.time()
    writer = WriterAgent(kb, model=MODELS["writer"])
    writer_output = writer.run(concept, context={"target_duration": TARGET_DURATION, "scene_count": TARGET_SCENES, "story_kind": "real"})
    
    story_obj = writer_output.story
    character_bible = writer_output.character_bible
    
    print(f"     ✅ Success in {time.time()-start:.1f}s")
    print(f"     📖 Title: '{story_obj.title}'")
    
    # 2. SCRIPT
    print("\n[2/5] 📜 SCRIPT AGENT")
    start = time.time()
    script_agent = ScriptAgent(kb, model=MODELS["script"])
    # PASS OBJECT DIRECTLY FOR COHERENCE
    script_output = script_agent.run(story_obj, context={"scene_count": TARGET_SCENES, "story_kind": "real"})
    scenes = script_output.scenes
    print(f"     ✅ Success in {time.time()-start:.1f}s | Scenes: {len(scenes)}")
    
    # 3. DIRECTOR
    print("\n[3/5] 🎥 DIRECTOR AGENT")
    start = time.time()
    director = DirectorAgent(kb, model=MODELS["director"])
    all_shots = []
    
    # Process up to 15 scenes to ensure enough shots but keep it manageable
    scenes_to_process = scenes[:15]
    for i, scene in enumerate(scenes_to_process):
        print(f"     Processing Scene {i+1}/{len(scenes_to_process)}...", end=" ", flush=True)
        # Verify scene coherence here? We'll rely on the fix for now.
        director_output = director.run(scene, context={"story_kind": "real"})
        for shot in director_output.shots:
            shot.scene_number = i + 1
            all_shots.append(shot)
        print(f"({len(director_output.shots)} shots)")
        
    print(f"     ✅ Success in {time.time()-start:.1f}s | Total Shots: {len(all_shots)}")
    
    # 4. PROMPT ENGINEER
    print("\n[4/5] ✨ PROMPT ENGINEER AGENT")
    start = time.time()
    prompt_engineer = PromptEngineerAgent(kb, model=MODELS["prompt"])
    prompts = []
    
    # Process in batches of 5
    batch_size = 5
    for i in range(0, len(all_shots), batch_size):
        batch = all_shots[i:i+batch_size]
        print(f"     Batch {i//batch_size + 1}: {len(batch)} shots...", end=" ", flush=True)
        prompt_output = prompt_engineer.run(batch, context={"story_kind": "real", "character_bible": character_bible.model_dump()})
        prompts.extend(prompt_output.prompts)
        print("done")
        
    print(f"     ✅ Success in {time.time()-start:.1f}s | Prompts: {len(prompts)}")
    
    # 5. JUDGE
    print("\n[5/5] ⚖️ JUDGE AGENT")
    start = time.time()
    judge = JudgeAgent(kb, model=MODELS["judge"])
    judge_output = judge.run(story_obj, context={"story_kind": "real"})
    print(f"     ✅ Success in {time.time()-start:.1f}s | Score: {judge_output.overall_score}/100")
    
    # SAVE ALL
    with open(OUTPUT_DIR / "01_story.json", "w") as f: json.dump(story_obj.model_dump(), f, indent=2)
    with open(OUTPUT_DIR / "02_scenes.json", "w") as f: json.dump([s.model_dump() for s in scenes], f, indent=2)
    with open(OUTPUT_DIR / "03_shots.json", "w") as f: json.dump([s.model_dump() for s in all_shots], f, indent=2)
    with open(OUTPUT_DIR / "04_prompts.json", "w") as f: json.dump([p.model_dump() for p in prompts], f, indent=2)
    with open(OUTPUT_DIR / "05_evaluation.json", "w") as f: json.dump(judge_output.model_dump(), f, indent=2)
    
    # Final Results
    results.update({
        "writer": {"success": True, "title": story_obj.title},
        "script": {"success": True, "scenes": len(scenes)},
        "director": {"success": True, "shots": len(all_shots)},
        "prompt": {"success": True, "prompts": len(prompts)},
        "judge": {"success": True, "score": judge_output.overall_score},
        "total_duration": time.time() - total_start
    })
    
    with open(OUTPUT_DIR / "00_summary.json", "w") as f: json.dump(results, f, indent=2)
    print("\n🎉 SUPER-LONG PIPELINE COMPLETE")
    print(f"📁 Outputs in: {OUTPUT_DIR}")
    print("=" * 70)

if __name__ == "__main__":
    run_pipeline()
