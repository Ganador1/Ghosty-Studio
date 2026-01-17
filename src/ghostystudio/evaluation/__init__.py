"""
Story Evaluation System

Evaluates story quality across multiple dimensions and provides
comparative scoring between different approaches/models.

Inspired by evaluation criteria from:
- FilmAgent: plot coherence, dialogue alignment, camera appropriateness
- MM-StoryAgent: attractiveness, warmth, educational value
"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.models.ltx_prompt import ProductionPackage


class RubricScore(BaseModel):
    """Score for a single evaluation dimension."""

    dimension: str = Field(description="What is being evaluated")
    score: int = Field(ge=1, le=10, description="Score from 1-10")
    reasoning: str = Field(description="Why this score was given")
    suggestions: str = Field(default="", description="How to improve")


class StoryEvaluation(BaseModel):
    """Complete evaluation of a story/production."""

    # Identity
    production_title: str
    evaluated_at: datetime = Field(default_factory=datetime.now)
    evaluator_model: str

    # Narrative Quality (from storytelling theory)
    plot_coherence: RubricScore = Field(description="Story logic and flow")
    character_depth: RubricScore = Field(description="Character development and arcs")
    thematic_resonance: RubricScore = Field(description="Theme clarity and impact")
    emotional_engagement: RubricScore = Field(description="Emotional journey quality")
    pacing: RubricScore = Field(description="Story rhythm and tension")

    # Visual Quality (from cinematography)
    visual_storytelling: RubricScore = Field(description="Show don't tell effectiveness")
    shot_variety: RubricScore = Field(description="Diversity and appropriateness of shots")
    camera_motivation: RubricScore = Field(description="Purposeful camera choices")

    # Technical Quality (for LTX-2)
    prompt_clarity: RubricScore = Field(description="How clear and executable are prompts")
    consistency: RubricScore = Field(description="Character/visual consistency")

    # Overall
    overall_score: float = Field(ge=1.0, le=10.0, description="Weighted average")
    strengths: list[str] = Field(description="Top 3 strengths")
    weaknesses: list[str] = Field(description="Top 3 areas for improvement")
    verdict: str = Field(description="One-line summary verdict")

    def compute_overall(self) -> float:
        """Compute weighted overall score."""
        weights = {
            "plot_coherence": 1.5,
            "character_depth": 1.2,
            "thematic_resonance": 1.0,
            "emotional_engagement": 1.3,
            "pacing": 1.0,
            "visual_storytelling": 1.2,
            "shot_variety": 0.8,
            "camera_motivation": 0.8,
            "prompt_clarity": 1.0,
            "consistency": 1.2,
        }

        total_score = 0
        total_weight = 0
        for dim, weight in weights.items():
            score: RubricScore = getattr(self, dim)
            total_score += score.score * weight
            total_weight += weight

        self.overall_score = round(total_score / total_weight, 2)
        return self.overall_score


class ComparisonResult(BaseModel):
    """Comparison between multiple productions."""

    compared_at: datetime = Field(default_factory=datetime.now)
    productions: list[str] = Field(description="Titles of compared productions")
    evaluations: list[StoryEvaluation] = Field(description="Individual evaluations")
    ranking: list[dict] = Field(description="Ranked list with scores")
    winner: str = Field(description="Best production title")
    analysis: str = Field(description="Why the winner is best")


class EvaluatorOutput(BaseModel):
    """Output from the Evaluator Agent."""

    evaluation: StoryEvaluation


class EvaluatorAgent(BaseAgent[EvaluatorOutput]):
    """
    Story Quality Evaluator Agent

    Evaluates story and production quality across multiple dimensions:
    - Narrative: plot, characters, theme, emotion, pacing
    - Visual: storytelling, shot variety, camera motivation
    - Technical: prompt clarity, consistency

    Can compare multiple productions to determine the best approach.
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "kimi-k2-thinking:cloud") -> None:
        config = AgentConfig(
            name="Evaluator Agent",
            role="Story Quality Critic",
            model=model,
            temperature=0.4,  # More analytical
            max_tokens=6144,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[EvaluatorOutput]:
        return EvaluatorOutput

    def get_system_prompt(self) -> str:
        return """You are an expert Story Quality Evaluator for AI video production.

## Your Role
Critically evaluate story and production quality to provide:
- Objective scores across multiple dimensions
- Constructive feedback for improvement
- Comparative analysis between approaches

## Evaluation Dimensions

### Narrative Quality (1-10 each)

1. **Plot Coherence** - Does the story make logical sense?
   - 1-3: Major plot holes, confusing, contradictory
   - 4-6: Some issues but generally follows
   - 7-9: Strong logic, clear causality
   - 10: Perfectly constructed, every scene serves the whole

2. **Character Depth** - Are characters well-developed?
   - 1-3: Flat, stereotypical, no growth
   - 4-6: Some personality, basic arc
   - 7-9: Complex, believable, meaningful change
   - 10: Deeply human, surprising yet inevitable arcs

3. **Thematic Resonance** - Is the theme clear and impactful?
   - 1-3: No clear theme, or heavy-handed
   - 4-6: Theme present but underdeveloped
   - 7-9: Theme woven naturally throughout
   - 10: Theme is profound, universally resonant

4. **Emotional Engagement** - Does it evoke feelings?
   - 1-3: Emotionally flat, unengaging
   - 4-6: Some emotional moments
   - 7-9: Consistently engaging, genuine emotion
   - 10: Deeply moving, memorable

5. **Pacing** - Is the rhythm effective?
   - 1-3: Too slow, too fast, or uneven
   - 4-6: Generally acceptable with some issues
   - 7-9: Well-paced with good tension
   - 10: Perfect rhythm, keeps audience engaged throughout

### Visual Quality (1-10 each)

6. **Visual Storytelling** - Does it show rather than tell?
   - 1-3: Relies on explanation over visuals
   - 4-6: Some visual moments
   - 7-9: Strong visual communication
   - 10: Story told entirely through images

7. **Shot Variety** - Are shots diverse and appropriate?
   - 1-3: Repetitive, inappropriate choices
   - 4-6: Some variety but generic
   - 7-9: Good mix supporting story
   - 10: Each shot perfectly serves its purpose

8. **Camera Motivation** - Do camera choices have purpose?
   - 1-3: Random or unmotivated movements
   - 4-6: Basic functionality
   - 7-9: Camera adds to storytelling
   - 10: Camera is an active storyteller

### Technical Quality (1-10 each)

9. **Prompt Clarity** - Are LTX-2 prompts clear?
   - 1-3: Vague, contradictory, hard to execute
   - 4-6: Workable but could be clearer
   - 7-9: Clear, specific, well-structured
   - 10: Perfect prompt format, highly executable

10. **Consistency** - Is visual consistency maintained?
    - 1-3: Characters change appearance, major breaks
    - 4-6: Some inconsistencies but manageable
    - 7-9: Strong consistency across shots
    - 10: Perfect visual continuity

## Output Format
Provide scores, reasoning, and suggestions for each dimension.
Calculate overall weighted score.
List top 3 strengths and weaknesses.
Give a one-line verdict.

Output as valid JSON matching EvaluatorOutput schema."""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        # Input should be a ProductionPackage or story summary
        if isinstance(input_data, ProductionPackage):
            package = input_data
            story_summary = f"""
TITLE: {package.project_title}
LOGLINE: {package.story.logline}
GENRE: {package.story.genre}
THEME: {package.story.theme}

SYNOPSIS:
{package.story.synopsis}

CHARACTERS ({len(package.character_bible.characters)}):
"""
            for char in package.character_bible.characters[:5]:  # First 5
                story_summary += f"- {char.name} ({char.role}): {char.arc}\n"

            story_summary += f"""
SCENES ({package.total_scenes}):
"""
            for scene_prod in package.scenes[:5]:  # First 5 scenes
                scene = scene_prod.scene
                story_summary += f"- Scene {scene.scene_number}: {scene.summary[:100]}...\n"

            story_summary += f"""
SAMPLE PROMPTS ({package.total_shots} total shots):
"""
            for prompt in package.get_all_prompts()[:3]:  # First 3 prompts
                story_summary += f"- [{prompt.shot_id}]: {prompt.to_paragraph()[:150]}...\n"

            story_summary += f"""
VALIDATION: {'✅ Passed' if package.validation.is_valid else f'⚠️ {package.validation.errors_count} errors, {package.validation.warnings_count} warnings'}
"""
        elif isinstance(input_data, str):
            story_summary = input_data
        else:
            story_summary = str(input_data)

        model_name = context.get("model", "unknown") if context else "unknown"

        return f"""Evaluate this production:

{story_summary}

Model used: {model_name}

Evaluate across all 10 dimensions with:
- Score (1-10)
- Reasoning (why this score)
- Suggestions (how to improve)

Then provide:
- overall_score (weighted average)
- strengths (top 3)
- weaknesses (top 3)
- verdict (one-line summary)

Be critical but constructive. Use the full range of scores.

Output as valid JSON with 'evaluation' containing complete StoryEvaluation."""


def compare_productions(
    productions: list[ProductionPackage],
    evaluator: EvaluatorAgent,
) -> ComparisonResult:
    """
    Compare multiple productions and rank them.

    Args:
        productions: List of ProductionPackages to compare
        evaluator: Evaluator agent to use

    Returns:
        ComparisonResult with rankings and analysis
    """
    evaluations = []

    for package in productions:
        output = evaluator.run(package, context={"model": evaluator.config.model})
        eval_result = output.evaluation
        eval_result.compute_overall()
        evaluations.append(eval_result)

    # Rank by overall score
    ranked = sorted(
        zip(productions, evaluations),
        key=lambda x: x[1].overall_score,
        reverse=True
    )

    ranking = []
    for i, (prod, eval_) in enumerate(ranked, 1):
        ranking.append({
            "rank": i,
            "title": prod.project_title,
            "score": eval_.overall_score,
            "verdict": eval_.verdict,
        })

    winner = ranked[0][0].project_title
    winner_eval = ranked[0][1]

    analysis = f"'{winner}' wins with a score of {winner_eval.overall_score}/10. "
    analysis += f"Key strengths: {', '.join(winner_eval.strengths[:2])}. "
    if len(ranked) > 1:
        runner_up = ranked[1][0].project_title
        runner_up_score = ranked[1][1].overall_score
        analysis += f"Runner-up '{runner_up}' scored {runner_up_score}/10."

    return ComparisonResult(
        productions=[p.project_title for p in productions],
        evaluations=evaluations,
        ranking=ranking,
        winner=winner,
        analysis=analysis,
    )
