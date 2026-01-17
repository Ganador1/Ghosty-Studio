"""Real-world Research Agent.

Given a topic and a set of source documents (already fetched/loaded), extract:
- a neutral summary
- disputed points
- a best-effort timeline with citations

This agent does NOT browse. Fetching is handled outside via realworld.sources.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, model_validator

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.models.realworld import RealWorldDossier


class ResearchInput(BaseModel):
    topic: str
    sources: list[dict[str, Any]] = Field(
        description="List of sources: {source_id, url?, title?, text}"
    )


class ResearchOutput(BaseModel):
    dossier: RealWorldDossier

    @model_validator(mode="before")
    @classmethod
    def _wrap_missing_dossier(cls, v: Any):
        if isinstance(v, dict) and "dossier" not in v:
            return {"dossier": v}
        return v


class RealWorldResearchAgent(BaseAgent[ResearchOutput]):
    def __init__(self, knowledge_base: KnowledgeBase, model: str = "deepseek-v3.2:cloud") -> None:
        config = AgentConfig(
            name="RealWorld Research Agent",
            role="Research Analyst",
            model=model,
            temperature=0.2,
            max_tokens=8192,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[ResearchOutput]:
        return ResearchOutput

    def get_system_prompt(self) -> str:
        return """You are a careful research analyst.

Goal: build a factual dossier from provided sources.

Rules:
- Do NOT invent facts.
- If sources disagree or a detail is missing, put it in disputed_points or omit the timestamp.
- Prefer direct quotes/snippets for key claims.
- Maintain neutral language.

Output ONLY valid JSON matching ResearchOutput.
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        research = ResearchInput.model_validate(input_data)

        # Keep payload bounded
        max_chars_per_source = 20_000
        sources_compact = []
        for s in research.sources[:8]:
            text = (s.get("text") or "")
            sources_compact.append(
                {
                    "source_id": s.get("source_id"),
                    "url": s.get("url"),
                    "title": s.get("title"),
                    "text": text[:max_chars_per_source],
                }
            )

        return (
            "Build a RealWorldDossier for this topic using ONLY the provided sources.\n\n"
            f"TOPIC:\n{research.topic}\n\n"
            "SOURCES (id, url/title, text):\n"
            f"{sources_compact}\n\n"
            "Requirements:\n"
            "- dossier.topic = topic\n"
            "- dossier.source_count = number of sources used\n"
            "- dossier.summary: 8-12 bullet-like sentences merged into a paragraph, neutral\n"
            "- dossier.disputed_points: list the uncertain/disputed claims\n"
            "- dossier.timeline: chronological list of events; include timestamp if supported\n"
            "- Each timeline event MUST include at least one SourceSnippet with excerpt\n"
        )
