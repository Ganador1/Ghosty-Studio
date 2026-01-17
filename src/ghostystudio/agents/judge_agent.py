"""
Judge Agent - Literary Quality Evaluator

Evaluates stories against comprehensive literary criteria before
they proceed to visual prompting, ensuring narrative quality.
"""

import json
from typing import Any, Literal

from pydantic import BaseModel, Field

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.knowledge.literary_evaluation import (
    COMPARISON_PROMPT_TEMPLATE,
    EVALUATION_DIMENSIONS,
    EVALUATION_PROMPT_TEMPLATE,
    format_dimensions_for_prompt,
    get_dimension_weights,
    get_verdict,
)
from ghostystudio.models.story import Story


class DimensionScore(BaseModel):
    """Score for a single evaluation dimension."""

    dimension: str = Field(description="Name of the dimension")
    score: int = Field(ge=0, le=100, description="Score from 0-100")
    weight: float = Field(description="Weight of this dimension")
    justification: str = Field(description="Reason for the score")
    suggestions: list[str] = Field(default_factory=list, description="Improvement suggestions")


class StoryEvaluation(BaseModel):
    """Complete evaluation of a story."""

    story_title: str = Field(description="Title of evaluated story")
    overall_score: float = Field(ge=0, le=100, description="Weighted average score")
    dimensions: list[DimensionScore] = Field(description="Individual dimension scores")
    verdict: Literal["excellent", "good", "needs_improvement", "reject"] = Field(
        description="Overall verdict"
    )
    action: str = Field(description="Recommended action")
    summary: str = Field(description="Overall assessment summary")
    top_strengths: list[str] = Field(description="Key strengths of the story")
    critical_issues: list[str] = Field(description="Issues that need addressing")


class VideoQualityScore(BaseModel):
    """Detailed visual quality evaluation metrics."""

    visual_consistency: float = Field(ge=0, le=10, description="Visual style maintenance (0-10)")
    motion_coherence: float = Field(ge=0, le=10, description="Fluidity and temporal stability (0-10)")
    prompt_adherence: float = Field(ge=0, le=10, description="Accuracy to prompt instruction (0-10)")
    character_consistency: float = Field(ge=0, le=10, description="Identity preservation across shots (0-10)")
    physics_realism: float = Field(ge=0, le=10, description="Natural movement and interaction (0-10)")
    overall_quality: float = Field(ge=0, le=10, description="Weighted average quality score")


class StoryComparison(BaseModel):
    """Comparison between two stories."""

    winner: Literal["story_a", "story_b", "tie"] = Field(description="Which story is better")
    story_a_title: str = Field(description="Title of Story A")
    story_b_title: str = Field(description="Title of Story B")
    story_a_score: float = Field(description="Score for Story A")
    story_b_score: float = Field(description="Score for Story B")
    story_a_strengths: list[str] = Field(description="Strengths of Story A")
    story_b_strengths: list[str] = Field(description="Strengths of Story B")
    key_differences: list[str] = Field(description="Key quality differences")
    recommendation: str = Field(description="Which to proceed with and why")


# Simplified raw output that LLM actually produces
class RawEvaluationOutput(BaseModel):
    """Raw output from LLM evaluation."""

    overall_assessment: str = Field(description="Brief overall assessment")
    dimensions: dict[str, dict[str, Any]] = Field(description="Dimension scores")
    top_strengths: list[str] = Field(description="Top strengths")
    critical_issues: list[str] = Field(description="Critical issues")
    video_quality: VideoQualityScore | None = Field(default=None, description="Optional visual quality metrics")

    @property
    def approved(self) -> bool:
        """Compute approval status based on overall score and critical issues."""
        score = self.overall_score
        # Approved if score >= 60 and no more than 2 critical issues
        return score >= 60 and len(self.critical_issues) <= 2

    @property
    def overall_score(self) -> float:
        """Compute overall score from dimension scores."""
        if not self.dimensions:
            return 50.0  # Default neutral score
        
        total_score = 0.0
        total_weight = 0.0
        
        for dim_name, dim_data in self.dimensions.items():
            score = dim_data.get("score", 50)
            weight = dim_data.get("weight", 1.0)
            total_score += score * weight
            total_weight += weight
        
        if total_weight == 0:
            return 50.0
        
        return round(total_score / total_weight, 1)

    @property
    def summary(self) -> str:
        """Return overall assessment as summary."""
        return self.overall_assessment




class JudgeAgent(BaseAgent[RawEvaluationOutput]):
    """
    Literary Quality Evaluator Agent

    Responsibilities:
    - Evaluate stories against 15 literary dimensions
    - Provide weighted scores based on genre
    - Compare two stories to determine quality winner
    - Suggest specific improvements for weak areas
    - Gate stories that don't meet quality threshold
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="Judge Agent",
            role="Literary Quality Evaluator",
            model=model,
            temperature=0.3,  # More consistent scoring
            max_tokens=8192,
        )
        super().__init__(config, knowledge_base)
        self._current_story_title: str = ""
        self._current_genre: str | None = None

    def get_output_schema(self) -> type[RawEvaluationOutput]:
        return RawEvaluationOutput

    def get_system_prompt(self) -> str:
        return """You are an expert literary critic and story analyst with deep knowledge of narrative theory.

## Your Expertise
- Aristotle's Poetics and classical dramatic structure
- Joseph Campbell's Hero's Journey
- Robert McKee's Story principles
- Save the Cat screenplay methodology
- Character arc theory (want/need/flaw/ghost/lie/truth)
- Thematic integration and subtext analysis

## Your Role
Evaluate stories rigorously but fairly against professional literary standards.
Consider the story's intended genre and audience when scoring.
Provide specific, actionable feedback for improvement.

## Scoring Guidelines
- 85-100: Exceptional work that exceeds professional standards
- 70-84: Solid work ready for production with minor notes
- 50-69: Has potential but needs significant revision
- 0-49: Fundamental structural or character issues

Be honest but constructive. Great stories are built through rigorous critique.
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        mode = context.get("mode", "evaluate") if context else "evaluate"

        if mode == "compare":
            return self._build_comparison_prompt(input_data, context)
        else:
            return self._build_evaluation_prompt(input_data, context)

    def _build_evaluation_prompt(
        self, input_data: Any, context: dict[str, Any] | None
    ) -> str:
        """Build prompt for single story evaluation."""
        if isinstance(input_data, Story):
            story = input_data
        elif isinstance(input_data, dict):
            story = Story.model_validate(input_data)
        else:
            raise ValueError("Judge Agent requires a Story object for evaluation")

        # Store for later parsing
        self._current_story_title = story.title
        self._current_genre = context.get("genre") if context else None

        # Format character summaries
        char_summaries = ""
        bible = context.get("character_bible") if context else None
        if bible:
            chars = bible.characters if hasattr(bible, "characters") else []
            for c in chars:
                char_summaries += f"- {c.name} ({c.role}): {c.physical_description}\n"
                char_summaries += f"  Want: {c.want}, Need: {c.need}, Flaw: {c.flaw}\n"
                char_summaries += f"  Arc: {c.arc}\n\n"

        # Format acts
        acts_summary = ""
        for act in story.acts:
            acts_summary += f"### Act {act.act_number}: {act.title}\n"
            acts_summary += f"{act.summary}\n"
            acts_summary += f"Key events: {', '.join(act.key_events)}\n"
            acts_summary += f"Turning point: {act.turning_point}\n\n"

        # Get dimensions text
        dimensions_text = format_dimensions_for_prompt()

        return EVALUATION_PROMPT_TEMPLATE.format(
            title=story.title,
            logline=story.logline,
            genre=story.genre,
            structure_type=story.structure_type,
            story_synopsis=story.synopsis,
            character_summaries=char_summaries or "No character bible provided",
            acts_summary=acts_summary,
            dimensions_text=dimensions_text,
        )

    def _build_comparison_prompt(
        self, input_data: Any, context: dict[str, Any] | None
    ) -> str:
        """Build prompt for story comparison."""
        if not isinstance(input_data, dict) or "story_a" not in input_data:
            raise ValueError("Comparison requires {'story_a': Story, 'story_b': Story}")

        story_a = input_data["story_a"]
        story_b = input_data["story_b"]

        if isinstance(story_a, dict):
            story_a = Story.model_validate(story_a)
        if isinstance(story_b, dict):
            story_b = Story.model_validate(story_b)

        return COMPARISON_PROMPT_TEMPLATE.format(
            title_a=story_a.title,
            logline_a=story_a.logline,
            synopsis_a=story_a.synopsis,
            title_b=story_b.title,
            logline_b=story_b.logline,
            synopsis_b=story_b.synopsis,
        )

    def evaluate_story(
        self,
        story: Story,
        character_bible: Any | None = None,
        genre: str | None = None,
    ) -> StoryEvaluation:
        """
        Evaluate a single story against all literary dimensions.

        Args:
            story: The Story object to evaluate
            character_bible: Optional CharacterBible for deeper analysis
            genre: Genre for weight adjustments (children, thriller, drama)

        Returns:
            StoryEvaluation with scores, verdict, and suggestions
        """
        context = {
            "mode": "evaluate",
            "character_bible": character_bible,
            "genre": genre,
        }

        # Run the agent - returns RawEvaluationOutput
        raw_result = self.run(story, context=context)

        # Parse into StoryEvaluation
        return self._parse_evaluation_response(
            raw_result.model_dump(),
            story.title,
            genre
        )

    def compare_stories(
        self,
        story_a: Story,
        story_b: Story,
    ) -> StoryComparison:
        """
        Compare two stories and determine which is superior.

        Args:
            story_a: First story to compare
            story_b: Second story to compare

        Returns:
            StoryComparison with winner and analysis
        """
        context = {"mode": "compare"}
        input_data = {"story_a": story_a, "story_b": story_b}

        # For comparison, we need manual JSON parsing since schema differs
        # Build prompt manually and call Ollama directly
        import ollama

        system_prompt = self.get_system_prompt()
        user_prompt = self._build_comparison_prompt(input_data, context)

        response = ollama.chat(
            model=self.config.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            format="json",
            options={"temperature": 0.3}
        )

        raw = response["message"]["content"]
        data = json.loads(raw)

        return StoryComparison(
            winner=data.get("winner", "tie"),
            story_a_title=story_a.title,
            story_b_title=story_b.title,
            story_a_score=data.get("story_a_score", 50),
            story_b_score=data.get("story_b_score", 50),
            story_a_strengths=data.get("story_a_strengths", []),
            story_b_strengths=data.get("story_b_strengths", []),
            key_differences=data.get("key_differences", []),
            recommendation=data.get("recommendation", ""),
        )

    def _parse_evaluation_response(
        self,
        raw_response: dict,
        story_title: str,
        genre: str | None = None,
    ) -> StoryEvaluation:
        """Parse raw LLM response into StoryEvaluation."""
        weights = get_dimension_weights(genre)

        dimension_scores = []
        total_weighted = 0.0

        raw_dimensions = raw_response.get("dimensions", {})

        for dim_key, weight in weights.items():
            dim_data = raw_dimensions.get(dim_key, {})
            score = dim_data.get("score", 50) if isinstance(dim_data, dict) else 50
            justification = dim_data.get("justification", "") if isinstance(dim_data, dict) else ""
            suggestions = dim_data.get("suggestions", []) if isinstance(dim_data, dict) else []

            dimension_scores.append(
                DimensionScore(
                    dimension=EVALUATION_DIMENSIONS[dim_key]["name"],
                    score=score,
                    weight=weight,
                    justification=justification,
                    suggestions=suggestions if isinstance(suggestions, list) else [],
                )
            )

            total_weighted += score * weight

        overall_score = total_weighted
        verdict, action = get_verdict(overall_score)

        return StoryEvaluation(
            story_title=story_title,
            overall_score=round(overall_score, 1),
            dimensions=dimension_scores,
            verdict=verdict,
            action=action,
            summary=raw_response.get("overall_assessment", ""),
            top_strengths=raw_response.get("top_strengths", []),
            critical_issues=raw_response.get("critical_issues", []),
        )
