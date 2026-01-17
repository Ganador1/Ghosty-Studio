from __future__ import annotations

from dataclasses import dataclass

from ghostystudio.agents.producer_agent import ProducerAgent
from ghostystudio.agents.writer_agent import WriterOutput
from ghostystudio.models.story import Act, Character, CharacterBible, Story, WorldBuilding


def _make_story(title: str) -> Story:
    return Story(
        title=title,
        logline="A protagonist wants something and risks losing it.",
        genre="drama",
        subgenre="",
        tone="grounded",
        theme="truth",
        theme_statement="Honesty costs, but frees.",
        structure_type="three_act",
        premise="A small lie spirals.",
        synopsis="Beat-driven synopsis.",
        acts=[
            Act(
                act_number=1,
                title="Act 1",
                summary="Setup.",
                key_events=["Inciting incident", "Commitment", "Lock-in", "First reversal", "Cost", "New plan"],
                emotional_journey="Hope → doubt",
                opening_state="Stable",
                closing_state="Unstable",
                turning_point="A choice.",
            ),
            Act(
                act_number=2,
                title="Act 2",
                summary="Escalation.",
                key_events=["Pressure", "Complication", "Midpoint", "Fallout", "Bigger cost", "Crisis"],
                emotional_journey="Confidence → fear",
                opening_state="Trying",
                closing_state="Cornered",
                turning_point="A revelation.",
            ),
            Act(
                act_number=3,
                title="Act 3",
                summary="Resolution.",
                key_events=["Climax", "Sacrifice", "Truth", "Aftermath", "Repair", "New normal"],
                emotional_journey="Fear → clarity",
                opening_state="Broken",
                closing_state="Renewed",
                turning_point="A final act.",
            ),
        ],
        visual_style="Cinematic realistic.",
        target_duration_seconds=120,
        estimated_scene_count=8,
    )


def _make_bible() -> CharacterBible:
    return CharacterBible(
        characters=[
            Character(
                name="Ava",
                role="protagonist",
                physical_description="29, 165cm, slim build, black bob haircut, brown eyes, olive skin, small scar on left eyebrow.",
                costume="Blue denim jacket, white t-shirt, black jeans, worn leather boots.",
                personality_traits=["driven", "guarded", "witty"],
                voice_style="Short sentences, avoids vulnerability.",
                want="Keep her job",
                need="Tell the truth",
                ghost="A past betrayal",
                flaw="Deflects accountability",
                lie="Lies keep you safe",
                truth="Truth builds trust",
                arc="Learns to own consequences",
                motivation="Prove she belongs",
                backstory="",
            )
        ],
        relationships=[],
        world=WorldBuilding(
            setting_name="Small city",
            time_period="Present day",
            description="A tight-knit creative industry community.",
            rules=[],
            locations={},
            culture="",
            technology_level="",
            visual_style="Cinematic realistic.",
        ),
    )


@dataclass
class _FakeCritique:
    overall_story_score: float
    revision_required: bool
    revision_brief: str


@dataclass
class _FakeCriticOutput:
    critique: _FakeCritique


@dataclass
class _FakeJudgeDim:
    dimension: str
    score: int
    weight: float
    justification: str
    suggestions: list[str]


@dataclass
class _FakeJudgeEval:
    story_title: str
    overall_score: float
    dimensions: list[_FakeJudgeDim]
    verdict: str
    action: str
    summary: str
    top_strengths: list[str]
    critical_issues: list[str]


class _FakeWriter:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def run(self, concept: str, context: dict) -> WriterOutput:
        self.calls.append({"concept": concept, "context": context})
        return WriterOutput(story=_make_story("Draft"), character_bible=_make_bible())


class _FakeCritic:
    def run(self, _input, context: dict) -> _FakeCriticOutput:
        return _FakeCriticOutput(
            critique=_FakeCritique(
                overall_story_score=5.0,
                revision_required=True,
                revision_brief="Fix reversals, raise stakes, deepen want/need conflict.",
            )
        )


class _FakeJudge:
    def evaluate_story(self, story: Story, character_bible: CharacterBible, genre: str | None = None):
        # overall_score is 0-100 in real JudgeAgent
        return _FakeJudgeEval(
            story_title=story.title,
            overall_score=55.0,
            dimensions=[
                _FakeJudgeDim(
                    dimension="Causality",
                    score=40,
                    weight=0.1,
                    justification="",
                    suggestions=["Make each act end with an irreversible consequence."],
                )
            ],
            verdict="needs_improvement",
            action="revise",
            summary="Needs stronger causality and escalation.",
            top_strengths=["Clear premise"],
            critical_issues=["Weak reversals"],
        )


def test_writer_receives_judge_brief_on_revision_pass() -> None:
    producer = ProducerAgent(mode="balanced")

    fake_writer = _FakeWriter()
    producer.writer = fake_writer
    producer.story_critic = _FakeCritic()
    producer.judge = _FakeJudge()

    producer._refine_story_if_needed(
        concept="Test concept",
        structure="three_act",
        target_duration=120,
        scene_count=8,
        visual_preset=None,
        story_kind="fiction",
        kids_theme=None,
    )

    # First call: initial draft
    # Second call: revision pass containing judge_brief
    assert len(fake_writer.calls) >= 2
    revision_context = fake_writer.calls[1]["context"]
    assert "revision" in revision_context
    assert "judge_brief" in revision_context["revision"]
    assert "JUDGE VERDICT" in revision_context["revision"]["judge_brief"]
