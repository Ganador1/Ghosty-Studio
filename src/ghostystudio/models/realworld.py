"""Models for real-world (factual) story workflows.

These models are used to represent extracted facts and timelines sourced from
provided references (URLs or local documents).
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, model_validator


class SourceSnippet(BaseModel):
    source_id: str = Field(description="Short id like source_1")
    url: str | None = Field(default=None, description="URL if fetched from the web")
    title: str | None = Field(default=None, description="Best-effort page/document title")
    excerpt: str = Field(description="Short supporting quote/snippet")


class RealWorldEvent(BaseModel):
    timestamp: str | None = Field(
        default=None,
        description="Best-effort timestamp, ideally ISO-8601; may be unknown",
    )
    location: str = Field(default="", description="Where it happened")
    description: str = Field(description="What happened (factual, neutral)")
    participants: list[str] = Field(default_factory=list, description="Key people/actors (if known)")
    sources: list[SourceSnippet] = Field(default_factory=list, description="Citations/snippets supporting this")

    @model_validator(mode="before")
    @classmethod
    def _coerce_event_key(cls, v):
        if isinstance(v, dict) and "description" not in v and "event" in v:
            data = dict(v)
            data["description"] = data.get("event")
            return data
        return v


class RealWorldDossier(BaseModel):
    topic: str = Field(description="Topic being researched")
    created_at: datetime = Field(default_factory=datetime.now)
    source_count: int = Field(ge=0, description="How many sources were used")

    summary: str = Field(description="Short neutral summary of what sources agree on")
    disputed_points: list[str] = Field(default_factory=list, description="Claims that are disputed/uncertain")
    timeline: list[RealWorldEvent] = Field(default_factory=list, description="Chronological event timeline")


class FactCheckIssue(BaseModel):
    severity: str = Field(description="warning|error")
    location: str = Field(description="Where in the story this occurs (field/act/etc)")
    claim: str = Field(description="The claim being checked")
    verdict: str = Field(description="supported|unsupported|contradicted|uncertain")
    evidence: list[SourceSnippet] = Field(default_factory=list, description="Supporting/refuting snippets")
    fix: str = Field(default="", description="Concrete fix suggestion")


class FactCheckReport(BaseModel):
    is_pass: bool = Field(description="Whether the story is sufficiently grounded")
    issues: list[FactCheckIssue] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)

    revision_required: bool = Field(description="Whether a revision is required")
    revision_brief: str = Field(description="Step-by-step brief for a rewrite aligned to facts")
