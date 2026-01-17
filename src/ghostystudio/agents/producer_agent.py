"""
Producer Agent - Pipeline Orchestrator

Coordinates all agents in the production pipeline and
manages the overall workflow.
"""

import re
import time
from typing import Literal

from rich.console import Console

from ghostystudio.agents.cinematographer_agent import CinematographerAgent
from ghostystudio.agents.consistency_agent import ConsistencyAgent
from ghostystudio.agents.director_agent import DirectorAgent
from ghostystudio.agents.factchecker_agent import FactCheckerAgent
from ghostystudio.agents.judge_agent import JudgeAgent, StoryEvaluation
from ghostystudio.agents.prompt_engineer_agent import PromptEngineerAgent
from ghostystudio.agents.realworld_research_agent import RealWorldResearchAgent
from ghostystudio.agents.script_agent import ScriptAgent
from ghostystudio.agents.story_critic_agent import StoryCriticAgent
from ghostystudio.agents.story_doctor_agent import StoryDoctorAgent
from ghostystudio.agents.writer_agent import WriterAgent
from ghostystudio.config.models import get_model_for_agent
from ghostystudio.config.visual_styles import get_visual_style_preset
from ghostystudio.core.knowledge_base import CharacterEntry, KnowledgeBase, SceneEntry
from ghostystudio.evaluation.story_quality import build_story_intent, evaluate_structure, score_story_quality
from ghostystudio.models.ltx_prompt import (
    ProductionPackage,
    SceneProduction,
    ShotPromptPair,
    ValidationIssue,
    ValidationReport,
)
from ghostystudio.models.realworld import RealWorldDossier
from ghostystudio.models.scene import ActionBeat, Location, Scene
from ghostystudio.models.story import CharacterBible, Story
from ghostystudio.realworld.sources import load_source_text

console = Console()


class ProducerAgent:
    """
    Pipeline Orchestrator

    Coordinates the complete production pipeline:
    1. Writer Agent → Story + CharacterBible
    2. Script Agent → Scenes
    3. Director Agent → Shots per scene
    4. Cinematographer Agent → Enhanced shots
    5. Prompt Engineer Agent → LTX-2 prompts
    6. Consistency Agent → Validation

    Manages shared knowledge base and outputs final production package.

    Supports three modes:
    - fast: Optimized for speed with lighter models
    - balanced: Good balance of quality and speed (default)
    - quality: Maximum quality with largest models
    """

    def __init__(
        self,
        model: str | None = None,
        mode: Literal["fast", "balanced", "quality"] = "balanced"
    ) -> None:
        self.mode = mode
        self.model_override = model
        self.knowledge_base = KnowledgeBase()

        # Get models for each agent based on mode
        # If a specific model is provided, use it for all agents (override)
        if model:
            writer_model = script_model = director_model = model
            cinema_model = prompt_model = consistency_model = model
            console.print(f"[dim]Using model override: {model} for all agents[/dim]")
        else:
            writer_model = get_model_for_agent("writer", mode)
            script_model = get_model_for_agent("script", mode)
            director_model = get_model_for_agent("director", mode)
            cinema_model = get_model_for_agent("cinematographer", mode)
            prompt_model = get_model_for_agent("prompt_engineer", mode)
            consistency_model = get_model_for_agent("consistency", mode)

            console.print(f"[bold cyan]🎬 Agent Model Configuration ({mode.upper()} mode)[/bold cyan]")
            console.print(f"  🖋️  Writer: {writer_model}")
            console.print(f"  📜 Script: {script_model}")
            console.print(f"  🎬 Director: {director_model}")
            console.print(f"  📷 Cinematographer: {cinema_model}")
            console.print(f"  ⚡ Prompt Engineer: {prompt_model}")
            console.print(f"  ✅ Consistency: {consistency_model}")

        self.model_assignments = {
            "writer": writer_model,
            "script": script_model,
            "director": director_model,
            "cinematographer": cinema_model,
            "prompt_engineer": prompt_model,
            "consistency": consistency_model,
            "producer": model or get_model_for_agent("producer", mode),
        }

        # Initialize all agents with their specific models
        self.writer = WriterAgent(self.knowledge_base, writer_model)
        self.researcher = RealWorldResearchAgent(self.knowledge_base, director_model)
        self.factchecker = FactCheckerAgent(self.knowledge_base, director_model)
        self.story_critic = StoryCriticAgent(self.knowledge_base, writer_model)
        self.story_doctor = StoryDoctorAgent(self.knowledge_base, writer_model)
        self.judge = JudgeAgent(self.knowledge_base, writer_model)
        self.script = ScriptAgent(self.knowledge_base, script_model)
        self.director = DirectorAgent(self.knowledge_base, director_model)
        self.cinematographer = CinematographerAgent(self.knowledge_base, cinema_model)
        self.prompt_engineer = PromptEngineerAgent(self.knowledge_base, prompt_model)
        self.consistency = ConsistencyAgent(self.knowledge_base, consistency_model)

    def _format_judge_brief(self, evaluation: StoryEvaluation) -> str:
        """Convert a judge evaluation into a compact, actionable revision brief."""
        weakest = sorted(evaluation.dimensions, key=lambda d: d.score)[:3]
        suggestion_lines: list[str] = []
        for dim in weakest:
            if dim.suggestions:
                suggestion_lines.append(f"- {dim.dimension} ({dim.score}/100): {dim.suggestions[0]}")

        critical = evaluation.critical_issues[:6]
        strengths = evaluation.top_strengths[:4]

        lines: list[str] = [
            f"JUDGE VERDICT: {evaluation.verdict} | SCORE: {evaluation.overall_score:.1f}/100",
            "",
            "TOP STRENGTHS:",
        ]
        lines.extend([f"- {s}" for s in strengths] if strengths else ["- (none provided)"])
        lines.extend(["", "CRITICAL ISSUES (must fix):"])
        lines.extend([f"- {c}" for c in critical] if critical else ["- (none provided)"])
        lines.extend(["", "HIGH-LEVERAGE SUGGESTIONS:"])
        lines.extend(suggestion_lines if suggestion_lines else ["- (none provided)"])
        lines.extend(["", "SUMMARY:", evaluation.summary or "(no summary provided)"])

        return "\n".join(lines).strip()

    def _refine_story_if_needed(
        self,
        *,
        concept: str,
        structure: str,
        target_duration: int,
        scene_count: int,
        visual_preset: str | None,
        story_kind: Literal["fiction", "real", "kids"],
        kids_theme: str | None,
    ) -> tuple[Story, CharacterBible]:
        """Run a short writers-room loop to push story depth before scripting."""

        writer_output = self.writer.run(
            concept,
            context={
                "structure": structure,
                "target_duration": target_duration,
                "scene_count": scene_count,
                "visual_preset": visual_preset,
                "story_kind": story_kind,
                "kids_theme": kids_theme,
            },
        )

        story = writer_output.story.model_copy(
            update={
                "target_duration_seconds": target_duration,
                "estimated_scene_count": scene_count,
            }
        )
        character_bible = writer_output.character_bible

        preset_text = get_visual_style_preset(visual_preset)
        if preset_text:
            story = story.model_copy(update={"visual_style": f"{preset_text}. {story.visual_style}".strip()})
            character_bible = character_bible.model_copy(
                update={
                    "world": character_bible.world.model_copy(
                        update={"visual_style": f"{preset_text}. {character_bible.world.visual_style}".strip()}
                    )
                }
            )

        # Fast mode skips refinement.
        if self.mode == "fast":
            return story, character_bible

        # Quality gets more revision rounds and a higher bar.
        max_rounds = 1 if self.mode == "balanced" else 2
        min_score = 7.5 if self.mode == "balanced" else 8.2

        for attempt in range(1, max_rounds + 1):
            console.print(f"  🧠 Story review pass {attempt}/{max_rounds}")
            critique_output = self.story_critic.run(
                {
                    "concept": concept,
                    "story": story,
                    "character_bible": character_bible,
                },
                context={
                    "structure": structure,
                    "target_duration": target_duration,
                    "scene_count": scene_count,
                },
            )

            critique = critique_output.critique
            console.print(
                f"    • Story score: {critique.overall_story_score:.1f}/10 | revision_required={critique.revision_required}"
            )

            judge_genre = "children" if story_kind == "kids" else (story.genre or None)
            judge_eval = self.judge.evaluate_story(
                story,
                character_bible=character_bible,
                genre=judge_genre,
            )
            judge_score_10 = judge_eval.overall_score / 10.0
            console.print(
                f"    • Judge verdict: {judge_eval.verdict} | score: {judge_score_10:.1f}/10"
            )

            revision_required = critique.revision_required or judge_eval.verdict in {"needs_improvement", "reject"}
            meets_bar = (critique.overall_story_score >= min_score) and (judge_score_10 >= min_score)

            if not revision_required or meets_bar:
                break

            console.print("    ↻ Revising via Writer (with Critic + Judge briefs)...")

            judge_brief = self._format_judge_brief(judge_eval)
            revised_writer = self.writer.run(
                concept,
                context={
                    "structure": structure,
                    "target_duration": target_duration,
                    "scene_count": scene_count,
                    "visual_preset": visual_preset,
                    "story_kind": story_kind,
                    "kids_theme": kids_theme,
                    "revision": {
                        "previous_story": {
                            "title": story.title,
                            "logline": story.logline,
                            "genre": story.genre,
                            "tone": story.tone,
                            "theme": story.theme,
                            "theme_statement": story.theme_statement,
                            "premise": story.premise,
                            "synopsis": story.synopsis,
                            "acts": [
                                {
                                    "act_number": a.act_number,
                                    "title": a.title,
                                    "summary": a.summary,
                                    "key_events": a.key_events,
                                    "turning_point": a.turning_point,
                                }
                                for a in story.acts
                            ],
                        },
                        "previous_character_bible": {
                            "characters": [
                                {
                                    "name": c.name,
                                    "role": c.role,
                                    "physical_description": c.physical_description,
                                    "costume": c.costume,
                                    "personality_traits": c.personality_traits,
                                    "voice_style": c.voice_style,
                                    "want": c.want,
                                    "need": c.need,
                                    "ghost": c.ghost,
                                    "flaw": c.flaw,
                                    "lie": c.lie,
                                    "truth": c.truth,
                                    "arc": c.arc,
                                    "motivation": c.motivation,
                                }
                                for c in character_bible.characters
                            ],
                            "world": {
                                "setting_name": character_bible.world.setting_name,
                                "time_period": character_bible.world.time_period,
                                "description": character_bible.world.description,
                                "visual_style": character_bible.world.visual_style,
                            },
                        },
                        "critic_brief": critique.revision_brief,
                        "judge_brief": judge_brief,
                    },
                },
            )

            story = revised_writer.story.model_copy(
                update={
                    "target_duration_seconds": target_duration,
                    "estimated_scene_count": scene_count,
                }
            )
            character_bible = revised_writer.character_bible

        return story, character_bible

    def _build_realworld_dossier(self, concept: str, sources: list[str]) -> RealWorldDossier | None:
        if not sources:
            console.print("  ⚠ Real story mode enabled but no sources provided; skipping research.")
            return None

        loaded_sources: list[dict] = []
        for idx, src in enumerate(sources[:8], start=1):
            try:
                text, url, title = load_source_text(src)
                loaded_sources.append(
                    {
                        "source_id": f"source_{idx}",
                        "url": url,
                        "title": title,
                        "text": text,
                    }
                )
            except Exception as e:
                console.print(f"  ⚠ Could not load source '{src}': {e}")

        if not loaded_sources:
            console.print("  ⚠ No sources could be loaded; skipping research.")
            return None

        console.print(f"  🔎 Researching from {len(loaded_sources)} sources...")
        research_out = self.researcher.run({"topic": concept, "sources": loaded_sources})
        return research_out.dossier

    def _update_knowledge_base_from_story(
        self, story: Story, character_bible: CharacterBible
    ) -> None:
        """Update knowledge base with story and character information."""
        # Add characters
        for char in character_bible.characters:
            self.knowledge_base.add_character(
                CharacterEntry(
                    name=char.name,
                    role=char.role,
                    physical_description=char.physical_description,
                    costume=char.costume,
                    personality_traits=char.personality_traits,
                    motivation=char.motivation,
                    arc=char.arc,
                    voice_style=char.voice_style,
                )
            )

        # Add world-building
        world = character_bible.world
        self.knowledge_base.set_world_element("setting", world.setting_name)
        self.knowledge_base.set_world_element("time_period", world.time_period)
        self.knowledge_base.set_world_element("description", world.description)
        self.knowledge_base.set_world_element("visual_style", world.visual_style)

    def _update_knowledge_base_from_scenes(self, scenes: list[Scene]) -> None:
        """Register scenes in knowledge base for consistency tracking."""
        for scene in scenes:
            self.knowledge_base.register_scene(
                SceneEntry(
                    scene_number=scene.scene_number,
                    location=scene.location.name,
                    time_of_day=scene.time_of_day,
                    characters_present=scene.characters_present,
                    weather=scene.weather,
                )
            )

    def produce(
        self,
        concept: str,
        structure: str = "three_act",
        target_duration: int = 120,
        scene_count: int = 8,
        story_kind: Literal["fiction", "real", "kids"] = "fiction",
        visual_preset: str | None = None,
        sources: list[str] | None = None,
        kids_theme: str | None = None,
    ) -> ProductionPackage:
        phase_times: dict[str, float] = {}

        def _start_phase() -> float:
            return time.perf_counter()

        def _end_phase(name: str, start: float) -> None:
            phase_times[name] = round(time.perf_counter() - start, 3)

        overall_start = _start_phase()
        if story_kind == "kids":
            # Default to a toddler-friendly visual look unless user chose one.
            visual_preset = visual_preset or "kids_cocomelon"
            # If caller didn't override (common when using `create` defaults), use a standard
            # 5-minute episode profile. Do NOT override the dedicated `kids` command, which
            # already passes toddler_5_beat + user-provided duration/scenes.
            if structure != "toddler_5_beat" and target_duration == 120 and scene_count == 8:
                target_duration = 300
                scene_count = 30
        """
        Run the complete production pipeline.

        Args:
            concept: Story concept/idea
            structure: Narrative structure (heroes_journey, three_act, save_the_cat)
            target_duration: Target video duration in seconds
            scene_count: Suggested number of scenes

        Returns:
            Complete ProductionPackage with script and prompts
        """
        console.print("\n[bold cyan]🎬 GHOSTYSTUDIO PRODUCTION PIPELINE[/bold cyan]\n")
        console.print(f"[dim]Concept: {concept[:100]}...[/dim]\n")

        # ==============================
        # PHASE 1: Story Development
        # ==============================
        console.print("[bold magenta]📝 Phase 1: Story Development[/bold magenta]")
        phase1_start = _start_phase()

        story, character_bible = self._refine_story_if_needed(
            concept=concept,
            structure=structure,
            target_duration=target_duration,
            scene_count=scene_count,
            visual_preset=visual_preset,
            story_kind=story_kind,
            kids_theme=kids_theme,
        )

        dossier: RealWorldDossier | None = None
        if story_kind == "real":
            dossier = self._build_realworld_dossier(concept, sources or [])
            if dossier is not None:
                console.print("  🧾 Fact-checking story against dossier...")
                fc_out = self.factchecker.run(
                    {
                        "topic": concept,
                        "story": story,
                        "character_bible": character_bible,
                        "dossier": dossier,
                    }
                )
                report = fc_out.report
                if report.revision_required:
                    console.print("  ↻ Applying factual rewrite (Story Doctor)...")
                    try:
                        revised = self.story_doctor.run(
                            {
                                "concept": concept,
                                "story": story,
                                "character_bible": character_bible,
                                "critique_brief": report.revision_brief,
                            },
                            context={
                                "structure": structure,
                                "target_duration": target_duration,
                                "scene_count": scene_count,
                            },
                        )
                        story = revised.story.model_copy(
                            update={
                                "target_duration_seconds": target_duration,
                                "estimated_scene_count": scene_count,
                            }
                        )
                        character_bible = revised.character_bible
                    except Exception as e:
                        console.print(
                            f"  ⚠ Story Doctor failed; continuing with pre-rewrite draft: {e}",
                            style="yellow",
                        )

        console.print(f"  ✓ Created story: [bold]{story.title}[/bold]")
        console.print(f"  ✓ Created {len(character_bible.characters)} characters")

        # Update knowledge base
        self._update_knowledge_base_from_story(story, character_bible)
        _end_phase("story_development", phase1_start)

        # ==============================
        # PHASE 2: Script Breakdown
        # ==============================
        console.print("\n[bold magenta]📜 Phase 2: Script Breakdown[/bold magenta]")
        phase2_start = _start_phase()

        story_intent = build_story_intent(story, character_bible)

        script_output = self.script.run(
            {
                "story": story,
                "character_bible": character_bible,
                "realworld_dossier_summary": dossier.summary if dossier else None,
                "realworld_timeline": [e.model_dump() for e in dossier.timeline] if dossier else None,
            },
            context={
                "target_duration": target_duration,
                "scene_count": scene_count,
                "story_kind": story_kind,
                "kids_theme": kids_theme,
                "story_intent": story_intent.model_dump(),
            }
        )

        scenes = script_output.scenes
        console.print(f"  ✓ Created {len(scenes)} scenes")

        # Normalize per-scene pacing when caller specifies duration + scene_count.
        # This improves long-form targets like 60 scenes × 10s = 10 minutes.
        desired_scenes_any = int(scene_count or 0)
        if desired_scenes_any > 0 and target_duration > 0:
            per_scene_any = int(round(float(target_duration) / float(desired_scenes_any)))
            per_scene_any = max(5, min(30, per_scene_any))
            for s in scenes:
                s.estimated_duration_seconds = per_scene_any

        # Non-kids: enforce exact scene count when explicitly requested.
        # (Models sometimes ignore counts; for long-form runs we prefer deterministic padding/truncation.)
        if story_kind in {"fiction", "real"}:
            desired_scenes = int(scene_count or 0)
            if desired_scenes > 0:
                if len(scenes) < desired_scenes:
                    base_location = scenes[0].location if scenes else Location(
                        name="LOCATION",
                        description="Neutral reenactment location.",
                        indoor_outdoor="indoor",
                        visual_elements=[],
                        atmosphere="quiet and observational",
                    )
                    base_time = scenes[0].time_of_day if scenes else "day"
                    base_heading = scenes[0].scene_heading if scenes else "INT. LOCATION - DAY"
                    base_chars = scenes[0].characters_present if scenes else [c.name for c in character_bible.characters]

                    filler_beats = [
                        ("A newspaper headline and photos imply the situation is escalating.", "The community watches quietly as concern spreads."),
                        ("A close-up of caution tape and sealed containers suggests official response.", "Hands place documents into folders; tension rises."),
                        ("A community meeting unfolds with worried body language and pointing at maps.", "A calm official gestures to safety notices."),
                        ("A quiet exterior wide shot shows the area cordoned off in daylight.", "Vehicles arrive and stop; people keep their distance."),
                        ("A table of labeled evidence bags sits under bright work lights.", "Gloved hands photograph items and step back."),
                        ("A night scene shows flashing lights washing across a street.", "Neighbors watch from porches, silent and uneasy."),
                        ("A slow shot of paperwork being signed implies a formal investigation.", "A clock ticks; the room feels heavy."),
                        ("A response presence is implied through uniforms and equipment silhouettes.", "Stay high-level: focus on caution and containment, not process."),
                        ("A calm morning shot shows the site quieter after intervention.", "The protagonist stands still, absorbing consequences."),
                        ("A reflective moment shows an empty yard and a closed shed.", "The lesson lands: curiosity without care has a cost."),
                    ]

                    per_scene_any = int(round(float(target_duration) / float(desired_scenes))) if target_duration > 0 else 10
                    per_scene_any = max(5, min(30, per_scene_any))

                    filler_idx = 0
                    for _ in range(len(scenes) + 1, desired_scenes + 1):
                        beat_a, beat_b = filler_beats[filler_idx % len(filler_beats)]
                        filler_idx += 1
                        scenes.append(
                            Scene(
                                scene_number=1,
                                act=2,
                                location=base_location,
                                time_of_day=base_time,
                                weather=None,
                                characters_present=base_chars,
                                scene_heading=base_heading,
                                summary="The situation evolves as consequences become visible.",
                                action_beats=[
                                    ActionBeat(
                                        description=beat_a,
                                        characters_involved=base_chars,
                                        duration_hint="normal",
                                        importance="medium",
                                    ),
                                    ActionBeat(
                                        description=beat_b,
                                        characters_involved=base_chars,
                                        duration_hint="brief",
                                        importance="low",
                                    ),
                                ],
                                dialogue=[],
                                purpose="Bridge pacing while staying high-level and cautionary.",
                                emotional_arc="unease to clarity",
                                tension_level="medium",
                                begins_with="A quiet, observational reenactment begins.",
                                ends_with="The world feels changed going into the next beat.",
                                estimated_duration_seconds=per_scene_any,
                            )
                        )

                scenes = scenes[:desired_scenes]

                # Renumber and assign a basic act distribution.
                act1_end = max(1, int(round(desired_scenes * 0.3)))
                act2_end = max(act1_end + 1, int(round(desired_scenes * 0.85)))
                per_scene_any = int(round(float(target_duration) / float(desired_scenes))) if target_duration > 0 else 10
                per_scene_any = max(5, min(30, per_scene_any))
                for idx, scene in enumerate(scenes, start=1):
                    scene.scene_number = idx
                    scene.estimated_duration_seconds = per_scene_any
                    scene.act = 1 if idx <= act1_end else (2 if idx <= act2_end else 3)

        # Kids mode: enforce exact scene count.
        # Some models ignore the requested number of scenes; if we end up with too few
        # scenes, the downstream prompt durations get clamped (<= 20s each) and we can't
        # hit long targets like 5 minutes.
        if story_kind == "kids":
            desired_scenes = int(scene_count or 0)
            if desired_scenes <= 0:
                desired_scenes = 30

            per_scene_seconds = int(round(float(target_duration) / float(desired_scenes)))
            per_scene_seconds = max(5, min(20, per_scene_seconds))

            base_location = scenes[0].location if scenes else Location(
                name="PLAYROOM",
                description="Bright, safe playroom with soft rugs and simple toys.",
                indoor_outdoor="indoor",
                visual_elements=["soft rug", "toy shelf", "colorful blocks"],
                atmosphere="warm and cheerful",
            )
            base_time = scenes[0].time_of_day if scenes else "day"
            base_heading = scenes[0].scene_heading if scenes else "INT. PLAYROOM - DAY"
            base_chars = scenes[0].characters_present if scenes else [c.name for c in character_bible.characters]

            # Varied filler beats to avoid repetition
            _FILLER_BEATS = [
                ("stacking colorful blocks", "They build a tower together and cheer when it stands."),
                ("hugging their plush friend", "They squeeze gently and smile with closed eyes."),
                ("waving hello at the camera", "They turn toward the viewer and wave with big smiles."),
                ("jumping up and down happily", "They bounce gently, giggling with joy."),
                ("spinning slowly in place", "They twirl around, arms outstretched."),
                ("clapping hands rhythmically", "They clap a playful beat and laugh."),
                ("sharing a snack together", "They pretend to share yummy food and say 'Thank you!'"),
                ("dancing side by side", "They wiggle and sway to an imaginary tune."),
                ("playing peek-a-boo", "They cover eyes, reveal faces, and giggle."),
                ("picking up toys neatly", "They put toys in a basket and smile proudly."),
                ("giving each other a high-five", "They slap paws gently and cheer."),
                ("sitting calmly on a soft rug", "They breathe slowly and enjoy a quiet moment."),
                ("counting colorful objects", "They point at items and count together."),
                ("blowing pretend bubbles", "They puff cheeks and follow imaginary bubbles."),
                ("rolling a ball back and forth", "They push the ball gently and giggle."),
            ]

            if len(scenes) < desired_scenes:
                filler_idx = 0
                for _ in range(len(scenes) + 1, desired_scenes + 1):
                    beat_main, beat_secondary = _FILLER_BEATS[filler_idx % len(_FILLER_BEATS)]
                    filler_idx += 1
                    scenes.append(
                        Scene(
                            scene_number=1,
                            act=2,
                            location=base_location,
                            time_of_day=base_time,
                            weather=None,
                            characters_present=base_chars,
                            scene_heading=base_heading,
                            summary=f"{base_chars[0] if base_chars else 'Sunny'} and {base_chars[1] if len(base_chars) > 1 else 'Berry'} are {beat_main}.",
                            action_beats=[
                                ActionBeat(
                                    description=f"{base_chars[0] if base_chars else 'Sunny'} and {base_chars[1] if len(base_chars) > 1 else 'Berry'} start {beat_main}.",
                                    characters_involved=base_chars,
                                    duration_hint="normal",
                                    importance="medium",
                                ),
                                ActionBeat(
                                    description=beat_secondary,
                                    characters_involved=base_chars,
                                    duration_hint="brief",
                                    importance="low",
                                ),
                            ],
                            dialogue=[],
                            purpose="Reinforce friendship and gentle play.",
                            emotional_arc="calm and happy",
                            tension_level="low",
                            begins_with=f"{base_chars[0] if base_chars else 'Sunny'} and {base_chars[1] if len(base_chars) > 1 else 'Berry'} look at each other with a smile.",
                            ends_with="They giggle and continue playing together.",
                            estimated_duration_seconds=per_scene_seconds,
                        )
                    )

            # Truncate if too many.
            scenes = scenes[:desired_scenes]

            # Renumber and set a simple act distribution.
            act1_end = max(1, int(round(desired_scenes * 0.3)))
            act2_end = max(act1_end + 1, int(round(desired_scenes * 0.85)))
            for idx, scene in enumerate(scenes, start=1):
                scene.scene_number = idx
                scene.estimated_duration_seconds = per_scene_seconds
                scene.act = 1 if idx <= act1_end else (2 if idx <= act2_end else 3)

            console.print(f"  ✓ Kids scene count enforced: {len(scenes)} scenes")

        # Update knowledge base
        self._update_knowledge_base_from_scenes(scenes)
        _end_phase("script_breakdown", phase2_start)

        structure_report = evaluate_structure(story, scenes)
        quality_score = score_story_quality(story, scenes, structure_report)

        if structure_report.issues:
            console.print("  ⚠ Structural issues detected:")
            for issue in structure_report.issues[:5]:
                console.print(f"    - [{issue.severity}] {issue.location}: {issue.message}")
        console.print(f"  📈 Story quality score: {quality_score.total}/100")

        # ==============================
        # PHASE 3-5: Visual Production
        # ==============================
        console.print("\n[bold magenta]🎥 Phase 3-5: Visual Production[/bold magenta]")
        phase3_start = _start_phase()

        scene_productions = []
        all_prompts = []

        for scene in scenes:
            console.print(f"\n  [cyan]Scene {scene.scene_number}:[/cyan] {scene.scene_heading}")

            # Director: Create shot list
            director_output = self.director.run(
                scene,
                context={"visual_style": story.visual_style, "visual_preset": visual_preset, "story_kind": story_kind}
            )
            shots = director_output.shots

            # Kids mode: aggressively reduce shot count for simplicity.
            if story_kind == "kids" and shots:
                # Aim ~4s per shot, clamp between 2 and 4 shots per scene.
                estimated = getattr(scene, "estimated_duration_seconds", None) or 10
                desired = int(round(float(estimated) / 4.0))
                desired = max(2, min(4, desired))
                if len(shots) > desired:
                    shots = shots[:desired]

            # Long-form (many scenes): keep 1 shot per scene to reduce model calls.
            # This matches the "60 scenes of ~10s" intent and prevents mid-run failures
            # from transient cloud 5xx/network resets.
            if story_kind in {"real", "fiction"} and scene_count >= 40 and shots:
                desired = 1
                if len(shots) > desired:
                    shots = shots[:desired]

            # Ensure shot identifiers are deterministic and correct even if the LLM omits them.
            for i, shot in enumerate(shots, start=1):
                shot.scene_number = scene.scene_number
                shot.shot_number = i

            console.print(f"    ✓ Director created {len(shots)} shots")

            # Enforce single-shot scenes for 10s targets (LLM may ignore prompt).
            if scene.estimated_duration_seconds <= 10 and shots:
                shots = shots[:1]
                shots[0].duration_seconds = scene.estimated_duration_seconds

            # Cinematographer: Enhance with technical details
            cinema_output = self.cinematographer.run(
                shots,
                context={"scene": scene, "visual_style": story.visual_style, "visual_preset": visual_preset, "story_kind": story_kind}
            )
            enhanced_shots = cinema_output.enhanced_shots
            if scene.estimated_duration_seconds <= 10 and enhanced_shots:
                enhanced_shots = enhanced_shots[:1]
            for i, shot in enumerate(enhanced_shots, start=1):
                shot.scene_number = scene.scene_number
                if not getattr(shot, "shot_number", None):
                    shot.shot_number = i
                if scene.estimated_duration_seconds <= 10:
                    shot.duration_seconds = scene.estimated_duration_seconds
            console.print("    ✓ Cinematographer enhanced shots")

            # Prompt Engineer: Create LTX-2 prompts
            prompt_output = self.prompt_engineer.run(
                enhanced_shots,
                context={"scene": scene, "story_kind": story_kind, "visual_preset": visual_preset}
            )
            prompts = prompt_output.prompts
            console.print(f"    ✓ Prompt Engineer created {len(prompts)} prompts")

            # Enforce prompt IDs to match the corresponding shot list (LLMs often drift here).
            for shot, prompt in zip(enhanced_shots, prompts):
                prompt.scene_number = shot.scene_number
                prompt.shot_number = shot.shot_number
                prompt.shot_id = f"scene_{shot.scene_number}_shot_{shot.shot_number}"
                if scene.estimated_duration_seconds <= 10:
                    prompt.duration_seconds = scene.estimated_duration_seconds

                # Kids mode post-processing: keep prompts consistent and easy.
                if story_kind == "kids":
                    # Fill characters_in_shot deterministically (models often forget this field).
                    candidate_names = [c.name for c in character_bible.characters]
                    haystack = f"{prompt.scene_anchor} {prompt.subject_action}"
                    detected = [
                        name
                        for name in candidate_names
                        if re.search(rf"\b{re.escape(name)}\b", haystack, flags=re.IGNORECASE)
                    ]
                    if not detected and isinstance(scene.characters_present, list):
                        detected = list(scene.characters_present)
                    prompt.characters_in_shot = detected

                    # Neutralize gendered pronouns (prefer names / neutral language).
                    prompt.subject_action = re.sub(r"\b(his|her)\b", "their", prompt.subject_action, flags=re.IGNORECASE)
                    prompt.subject_action = re.sub(r"\b(he|she)\b", "they", prompt.subject_action, flags=re.IGNORECASE)

                    # Remove literal quoted dialogue (LTX video models rarely lip-sync reliably).
                    prompt.subject_action = re.sub(
                        r"\bsays\s+(['\"]).*?\1", "speaks softly", prompt.subject_action, flags=re.IGNORECASE
                    )
                    if prompt.audio_cues:
                        prompt.audio_cues = re.sub(
                            r"\b(says|whispers|shouts)\s+(['\"]).*?\2",
                            "soft voice",
                            prompt.audio_cues,
                            flags=re.IGNORECASE,
                        )

            # Build scene production
            shot_pairs = []
            for shot, prompt in zip(enhanced_shots, prompts):
                shot_pairs.append(ShotPromptPair(shot=shot, prompt=prompt))

            scene_productions.append(
                SceneProduction(scene=scene, shots=shot_pairs)
            )
            all_prompts.extend(prompts)
        _end_phase("visual_production", phase3_start)

        # ==============================
        # PHASE 6: Consistency Validation
        # ==============================
        console.print("\n[bold magenta]✅ Phase 6: Consistency Validation[/bold magenta]")
        phase6_start = _start_phase()

        consistency_output = None
        try:
            consistency_output = self.consistency.run(all_prompts)
            validation = consistency_output.validation
        except Exception as e:
            # Don't fail the whole production on a validator parse glitch.
            console.print(f"  ⚠ Consistency validation skipped due to error: {e}")
            validation = ValidationReport(
                is_valid=False,
                issues=[
                    ValidationIssue(
                        severity="warning",
                        location="validation",
                        issue_type="parser",
                        description="Consistency agent output could not be parsed as valid JSON.",
                        suggestion="Re-run validation or try a different consistency model.",
                    )
                ],
                warnings_count=1,
                errors_count=0,
                notes=["Validation skipped due to parse error."],
            )

        if validation.is_valid:
            console.print("  ✓ [green]All prompts passed validation![/green]")
        else:
            console.print(f"  ⚠ Found {validation.errors_count} errors, {validation.warnings_count} warnings")
            for issue in validation.issues[:5]:  # Show first 5
                icon = "❌" if issue.severity == "error" else "⚠️"
                console.print(f"    {icon} [{issue.location}] {issue.description}")

            # Apply corrections if available
            if consistency_output and consistency_output.corrected_prompts:
                console.print(f"  ✓ Applied {len(consistency_output.corrected_prompts)} corrections")
                # Update prompts with corrections
                corrected_ids = {p.shot_id for p in consistency_output.corrected_prompts}
                for scene_prod in scene_productions:
                    for shot_pair in scene_prod.shots:
                        if shot_pair.prompt.shot_id in corrected_ids:
                            corrected = next(
                                p for p in consistency_output.corrected_prompts
                                if p.shot_id == shot_pair.prompt.shot_id
                            )
                            shot_pair.prompt = corrected
                    _end_phase("consistency_validation", phase6_start)

        # Rescale prompt durations to better match the requested target duration.
        # Keep LTX-2 per-clip constraints (1-20s).
        if target_duration > 0:
            prompts_to_scale = [
                sp.prompt
                for scene_prod in scene_productions
                for sp in scene_prod.shots
            ]
            current_total = sum(p.duration_seconds for p in prompts_to_scale)
            if current_total > 0:
                scale = float(target_duration) / float(current_total)
                for prompt in prompts_to_scale:
                    scaled = prompt.duration_seconds * scale
                    # Clamp to LTX2Prompt constraints (1-20s)
                    prompt.duration_seconds = max(1.0, min(20.0, float(scaled)))

        # ==============================
        # BUILD FINAL PACKAGE
        # ==============================
        console.print("\n[bold magenta]📦 Building Production Package[/bold magenta]")
        packaging_start = _start_phase()

        package = ProductionPackage(
            project_title=story.title,
            metadata={
                "mode": self.mode,
                "model_override": self.model_override,
                "model_assignments": self.model_assignments,
                "story_kind": story_kind,
                "structure": structure,
                "target_duration_seconds": target_duration,
                "scene_count": scene_count,
                "visual_preset": visual_preset,
                "kids_theme": kids_theme,
                "sources_count": len(sources or []),
                "story_intent": story_intent.model_dump(),
                "structure_report": structure_report.model_dump(),
                "story_quality_score": quality_score.model_dump(),
                "phase_times_seconds": phase_times,
            },
            story=story,
            character_bible=character_bible,
            scenes=scene_productions,
            validation=validation,
        )
        package.compute_statistics()
        _end_phase("package_build", packaging_start)
        _end_phase("total", overall_start)
        package.metadata["phase_times_seconds"] = phase_times

        console.print("\n[bold green]✨ Production Complete![/bold green]")
        console.print(f"  📊 Total Scenes: {package.total_scenes}")
        console.print(f"  🎞️  Total Shots: {package.total_shots}")
        console.print(f"  ⏱️  Total Duration: {package.total_duration_seconds:.1f}s")

        return package
