"""Lightweight story intent + structure quality checks.

These checks are heuristic and run offline (no LLM calls).
"""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

from ghostystudio.models.scene import Scene
from ghostystudio.models.story import CharacterBible, Story


class StoryIntent(BaseModel):
    theme_statement: str = Field(description="Core thematic statement")
    central_conflict: str = Field(description="Core conflict in one sentence")
    protagonist: str = Field(description="Primary protagonist name")
    protagonist_goal: str = Field(description="External goal")
    protagonist_need: str = Field(description="Internal need")
    tone: str = Field(description="Overall tone")
    stakes: str = Field(description="What is at stake")
    ending_target: str = Field(description="Desired ending state")
    key_motifs: list[str] = Field(default_factory=list, description="Recurring motifs")


class StructureIssue(BaseModel):
    severity: str = Field(description="info|warning|error")
    location: str = Field(description="Where the issue occurs")
    message: str = Field(description="Human-readable issue description")


class StructureReport(BaseModel):
    is_valid: bool
    issues: list[StructureIssue] = Field(default_factory=list)

    @property
    def errors(self) -> int:
        return sum(1 for i in self.issues if i.severity == "error")

    @property
    def warnings(self) -> int:
        return sum(1 for i in self.issues if i.severity == "warning")


class StoryQualityScore(BaseModel):
    total: int = Field(ge=0, le=100)
    structure: int = Field(ge=0, le=25)
    beat_line_coverage: int = Field(ge=0, le=25)
    act_distribution: int = Field(ge=0, le=25)
    theme_resonance: int = Field(ge=0, le=25)
    suggestions: list[str] = Field(default_factory=list)


def build_story_intent(story: Story, character_bible: CharacterBible) -> StoryIntent:
    protagonist = None
    for c in character_bible.characters:
        if c.role == "protagonist":
            protagonist = c
            break
    protagonist = protagonist or (character_bible.characters[0] if character_bible.characters else None)

    protagonist_name = protagonist.name if protagonist else ""
    protagonist_goal = protagonist.want if protagonist else ""
    protagonist_need = protagonist.need if protagonist else ""

    logline = story.logline or ""
    central_conflict = story.premise or logline or story.synopsis

    stakes = ""
    if logline:
        stakes = logline
    elif story.synopsis:
        stakes = story.synopsis.split(".")[0]

    ending_target = "Resolution aligns with theme and protagonist transformation."
    key_motifs = []

    motif_candidates = [
        story.theme,
        *(story.theme_statement.split(" ") if story.theme_statement else []),
    ]
    for m in motif_candidates:
        cleaned = re.sub(r"[^a-zA-ZáéíóúñÁÉÍÓÚÑ]+", "", m).strip().lower()
        if cleaned and cleaned not in key_motifs:
            key_motifs.append(cleaned)

    return StoryIntent(
        theme_statement=story.theme_statement,
        central_conflict=central_conflict,
        protagonist=protagonist_name,
        protagonist_goal=protagonist_goal,
        protagonist_need=protagonist_need,
        tone=story.tone,
        stakes=stakes,
        ending_target=ending_target,
        key_motifs=key_motifs[:6],
    )


def _has_turn_keyword(text: str) -> bool:
    return bool(re.search(r"\b(turn|reversal|twist|shift)\b", text, flags=re.IGNORECASE))


def _has_crisis_keyword(text: str) -> bool:
    return bool(re.search(r"\b(all is lost|crisis|darkest|lowest)\b", text, flags=re.IGNORECASE))


def evaluate_structure(story: Story, scenes: list[Scene]) -> StructureReport:
    issues: list[StructureIssue] = []

    if not story.acts or len(story.acts) < 3:
        issues.append(
            StructureIssue(
                severity="error",
                location="story.acts",
                message="Story should include 3 acts for reliable pacing.",
            )
        )

    if not scenes:
        issues.append(
            StructureIssue(
                severity="error",
                location="scenes",
                message="No scenes provided.",
            )
        )
        return StructureReport(is_valid=False, issues=issues)

    act_counts = {1: 0, 2: 0, 3: 0}
    for s in scenes:
        if s.act in act_counts:
            act_counts[s.act] += 1

    if act_counts[1] == 0 or act_counts[2] == 0 or act_counts[3] == 0:
        issues.append(
            StructureIssue(
                severity="error",
                location="scenes.act",
                message="Scenes should cover all three acts.",
            )
        )

    beat_line_missing = [s.scene_number for s in scenes if not (s.beat_line or "").strip()]
    if beat_line_missing:
        issues.append(
            StructureIssue(
                severity="warning",
                location="scenes.beat_line",
                message=f"Missing beat_line in scenes: {beat_line_missing[:6]}",
            )
        )

    midpoint_found = any(_has_turn_keyword(f"{s.summary} {s.beat_line}") for s in scenes)
    if not midpoint_found:
        issues.append(
            StructureIssue(
                severity="warning",
                location="scenes",
                message="No clear midpoint reversal detected (turn/shift/twist).",
            )
        )

    crisis_found = any(_has_crisis_keyword(f"{s.summary} {s.beat_line}") for s in scenes)
    if not crisis_found:
        issues.append(
            StructureIssue(
                severity="warning",
                location="scenes",
                message="No clear late-act crisis detected (all is lost / lowest point).",
            )
        )

    is_valid = not any(i.severity == "error" for i in issues)
    return StructureReport(is_valid=is_valid, issues=issues)


def score_story_quality(story: Story, scenes: list[Scene], report: StructureReport) -> StoryQualityScore:
    structure = max(0, 25 - min(25, report.errors * 10 + report.warnings * 3))

    beat_lines = [s for s in scenes if (s.beat_line or "").strip()]
    beat_ratio = (len(beat_lines) / max(1, len(scenes)))
    beat_line_coverage = int(round(beat_ratio * 25))

    act_counts = {1: 0, 2: 0, 3: 0}
    for s in scenes:
        if s.act in act_counts:
            act_counts[s.act] += 1
    act_ok = all(v > 0 for v in act_counts.values())
    act_distribution = 25 if act_ok else 10

    theme_resonance = 10
    if story.theme_statement:
        theme_resonance += 7
    if story.theme and story.theme.lower() in (story.synopsis or "").lower():
        theme_resonance += 8
    theme_resonance = min(25, theme_resonance)

    total = min(100, structure + beat_line_coverage + act_distribution + theme_resonance)

    suggestions: list[str] = []
    if beat_line_coverage < 18:
        suggestions.append("Refuerza beat_line en cada escena (goal → obstacle → turn → consequence).")
    if not act_ok:
        suggestions.append("Asegura escenas en actos 1, 2 y 3 con progresión clara.")
    if theme_resonance < 18:
        suggestions.append("Vincula el tema explícitamente en la sinopsis y clímax.")
    if report.warnings or report.errors:
        suggestions.append("Resuelve advertencias estructurales antes de pasar a shots.")

    return StoryQualityScore(
        total=total,
        structure=structure,
        beat_line_coverage=beat_line_coverage,
        act_distribution=act_distribution,
        theme_resonance=theme_resonance,
        suggestions=suggestions,
    )


__all__ = [
    "StoryIntent",
    "StructureIssue",
    "StructureReport",
    "StoryQualityScore",
    "build_story_intent",
    "evaluate_structure",
    "score_story_quality",
]
