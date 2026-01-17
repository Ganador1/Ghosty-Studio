"""FactChecker Agent.

Checks a story draft against a RealWorldDossier.
Produces a report with concrete rewrite instructions.

Important: When topic involves real people, prefer reenactment/illustrative
framing and avoid depicting a real person's likeness in generated visuals.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, model_validator

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.models.realworld import FactCheckReport, RealWorldDossier
from ghostystudio.models.story import CharacterBible, Story


class FactCheckInput(BaseModel):
    topic: str
    story: Story
    character_bible: CharacterBible
    dossier: RealWorldDossier


class FactCheckerOutput(BaseModel):
    report: FactCheckReport

    @model_validator(mode="before")
    @classmethod
    def _coerce_legacy_shapes(cls, v: Any):
        if not isinstance(v, dict):
            return v

        def _normalize_report(report_in: dict[str, Any]) -> dict[str, Any]:
            report = dict(report_in)

            # Some models emit revision_brief as a list of checklist items.
            revision_brief = report.get("revision_brief")
            if isinstance(revision_brief, list):
                lines: list[str] = []
                for item in revision_brief:
                    text = str(item or "").strip()
                    if text:
                        lines.append(text)
                report["revision_brief"] = "\n".join(lines)
            elif isinstance(revision_brief, dict):
                # Handle dict case like {"tone_and_style_updates": "...", "historical_corrections": "..."}
                lines: list[str] = []
                for key in sorted(revision_brief.keys()):
                    val = str(revision_brief[key]).strip()
                    if val:
                        lines.append(f"{key}: {val}")
                report["revision_brief"] = "\n".join(lines)

            # Normalize report.issues entries into FactCheckIssue shape.
            raw_issues = report.get("issues")
            if isinstance(raw_issues, list):
                normalized = []
                for item in raw_issues:
                    if not isinstance(item, dict):
                        continue
                    if {"severity", "location", "verdict"}.issubset(item.keys()):
                        normalized.append(item)
                        continue

                    verdict_raw = str(item.get("verdict") or item.get("issue") or "").strip().lower()
                    verdict = {
                        "supported": "supported",
                        "contradicted": "contradicted",
                        "unsupported": "unsupported",
                        "uncertain": "uncertain",
                    }.get(verdict_raw, verdict_raw or "uncertain")
                    severity = "error" if verdict in {"contradicted"} else "warning"
                    normalized.append(
                        {
                            "severity": severity,
                            "location": item.get("location", "story") or "story",
                            "claim": item.get("claim", "") or "",
                            "verdict": verdict,
                            "evidence": [],
                            "fix": item.get("fix", "") or item.get("notes", "") or "",
                        }
                    )

                report["issues"] = normalized

            # Some models emit a partial report like:
            # {"unsupported_claims": [...]} or {"contradicted_claims": [...]} etc.
            if "is_pass" not in report or "revision_required" not in report:
                issues = []
                hard_fail = 0

                def _consume_claims(items: Any, verdict: str, severity: str):
                    nonlocal hard_fail
                    if not isinstance(items, list):
                        return
                    for item in items:
                        if not isinstance(item, dict):
                            continue
                        claim = item.get("claim", "")
                        location = item.get("location", "story")
                        fix = item.get("fix", "")
                        if severity == "error":
                            hard_fail += 1
                        issues.append(
                            {
                                "severity": severity,
                                "location": location or "story",
                                "claim": claim or "",
                                "verdict": verdict,
                                "evidence": [],
                                "fix": fix or "",
                            }
                        )

                _consume_claims(report.get("contradicted_claims"), verdict="contradicted", severity="error")
                _consume_claims(report.get("unsupported_claims"), verdict="unsupported", severity="warning")
                _consume_claims(report.get("uncertain_claims"), verdict="uncertain", severity="warning")

                is_pass = hard_fail == 0 and not any(i.get("verdict") in {"unsupported", "uncertain"} for i in issues)
                revision_required = len(issues) > 0

                revision_lines = [
                    "Ground the story in the provided dossier; remove or soften claims not supported by sources.",
                ]
                for it in issues[:8]:
                    if it.get("claim"):
                        revision_lines.append(f"- {it.get('verdict')}: {it.get('claim')} → {it.get('fix')}")

                report.setdefault("issues", issues)
                report.setdefault("notes", [])
                report.setdefault("revision_brief", "\n".join(revision_lines))
                report.setdefault("is_pass", bool(is_pass))
                report.setdefault("revision_required", bool(revision_required))

            # If we have issues but no revision_brief, synthesize one.
            if not report.get("revision_brief") and isinstance(report.get("issues"), list):
                lines = ["Rewrite checklist (fact alignment):"]
                for it in report["issues"][:8]:
                    if isinstance(it, dict) and it.get("claim"):
                        lines.append(f"- {it.get('verdict')}: {it.get('claim')} → {it.get('fix', '')}")
                report["revision_brief"] = "\n".join(lines)

            # Fill defaults if still missing.
            report.setdefault("notes", [])
            report.setdefault("issues", [])
            report.setdefault("is_pass", len(report.get("issues") or []) == 0)
            report.setdefault("revision_required", len(report.get("issues") or []) > 0)

            # Ensure required fields exist even in degenerate shapes.
            report.setdefault("revision_brief", "Ground the story in the provided dossier; remove or soften unsupported claims.")
            return report

        if "report" in v and isinstance(v.get("report"), dict):
            return {"report": _normalize_report(v["report"])}

        if "report" in v:
            return v

        # Some models return a report-like shape at the root (no 'report' wrapper).
        if any(
            key in v
            for key in (
                "is_pass",
                "revision_required",
                "revision_brief",
                "issues",
                "notes",
                "unsupported_claims",
                "contradicted_claims",
                "uncertain_claims",
            )
        ):
            return {"report": _normalize_report(v)}

        # Some models return a 'fact_check' object with claims/checklist.
        fact_check = v.get("fact_check")
        if isinstance(fact_check, dict):
            issues: list[dict[str, Any]] = []

            def _consume(items: Any, verdict: str, severity: str):
                if not isinstance(items, list):
                    return
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    claim = str(item.get("claim") or "").strip()
                    if not claim:
                        continue
                    fix = str(item.get("fix") or item.get("suggested_fix") or "").strip()
                    evidence = item.get("evidence")
                    if not fix and isinstance(evidence, str):
                        fix = evidence.strip()
                    issues.append(
                        {
                            "severity": severity,
                            "location": "story",
                            "claim": claim,
                            "verdict": verdict,
                            "evidence": [],
                            "fix": fix,
                        }
                    )

            _consume(fact_check.get("unsupported_or_contradicted_claims"), verdict="unsupported", severity="warning")
            _consume(fact_check.get("unsupported_claims"), verdict="unsupported", severity="warning")
            _consume(fact_check.get("contradicted_claims"), verdict="contradicted", severity="error")
            _consume(fact_check.get("uncertain_claims"), verdict="uncertain", severity="warning")

            rewrite = fact_check.get("rewrite_checklist") or fact_check.get("revision_brief")
            revision_brief = rewrite
            if isinstance(revision_brief, list):
                revision_brief = "\n".join(str(x).strip() for x in revision_brief if str(x).strip())
            if not isinstance(revision_brief, str):
                revision_brief = ""

            report = {
                "issues": issues,
                "notes": [],
                "revision_required": len(issues) > 0,
                "is_pass": len(issues) == 0,
                "revision_brief": revision_brief or "Ground the story in the provided dossier; remove or soften unsupported claims.",
            }
            return {"report": _normalize_report(report)}

        # Some models return a legacy shape like: {"fact_check_report": [ ... ]}
        legacy = v.get("fact_check_report")
        if isinstance(legacy, list):
            issues = []
            contradicted = 0
            for item in legacy:
                if not isinstance(item, dict):
                    continue
                status = str(item.get("status", "")).strip().lower()
                verdict = {
                    "supported": "supported",
                    "contradicted": "contradicted",
                    "unsupported": "unsupported",
                    "uncertain": "uncertain",
                }.get(status, status or "uncertain")

                if verdict in {"contradicted", "unsupported"}:
                    contradicted += 1

                severity = "error" if verdict in {"contradicted", "unsupported"} else "warning"
                issues.append(
                    {
                        "severity": severity,
                        "location": "story",
                        "claim": item.get("claim", ""),
                        "verdict": verdict,
                        "evidence": [],
                        "fix": item.get("notes", "") or "",
                    }
                )

            is_pass = contradicted == 0
            revision_required = not is_pass
            revision_lines = [
                "Rewrite to remove or soften contradicted/unsupported claims.",
                "Prefer only claims supported by the dossier timeline/summary.",
            ]
            for it in issues[:6]:
                if it.get("severity") == "error" and it.get("claim"):
                    revision_lines.append(f"- Fix claim: {it['claim']}")

            return {
                "report": {
                    "is_pass": is_pass,
                    "issues": issues,
                    "notes": [],
                    "revision_required": revision_required,
                    "revision_brief": "\n".join(revision_lines),
                }
            }

        # As a last resort, wrap any dict as report and fill required fields.
        return {"report": _normalize_report(v)}


class FactCheckerAgent(BaseAgent[FactCheckerOutput]):
    def __init__(self, knowledge_base: KnowledgeBase, model: str = "deepseek-v3.2:cloud") -> None:
        config = AgentConfig(
            name="FactChecker Agent",
            role="Fact Checker / Timeline Auditor",
            model=model,
            temperature=0.2,
            max_tokens=6144,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[FactCheckerOutput]:
        return FactCheckerOutput

    def get_system_prompt(self) -> str:
        return """You are a strict fact-checker.

You receive:
- a story (structured)
- a character bible
- a RealWorldDossier with citations

Your job:
- identify claims in the story that are unsupported/contradicted/uncertain
- propose concrete fixes
- produce a revision brief for rewriting a factual story

Safety / integrity constraints:
- If the topic involves real public figures, recommend reenactment/illustrative framing for visuals (can be stylized):
    actors, silhouettes, or faceless/stylized depictions; maps, documents, text overlays.
- Do NOT encourage generating realistic face-identical depictions of living people.

Output ONLY valid JSON matching FactCheckerOutput.
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        fc = FactCheckInput.model_validate(input_data)

        return (
            "Fact-check the STORY against the DOSSIER.\n\n"
            f"TOPIC: {fc.topic}\n\n"
            "DOSSIER SUMMARY:\n"
            f"{fc.dossier.summary}\n\n"
            "DOSSIER DISPUTED POINTS:\n"
            f"{fc.dossier.disputed_points}\n\n"
            "DOSSIER TIMELINE (use as ground truth where cited):\n"
            f"{fc.dossier.timeline}\n\n"
            "STORY (structured JSON):\n"
            f"{fc.story.model_dump_json(indent=2)}\n\n"
            "Rules:\n"
            "- If a detail is missing from dossier, mark it as uncertain/unsupported and suggest removing or softening language.\n"
            "- Prefer neutral phrasing and documented timestamps.\n"
            "- Produce report.revision_brief as a step-by-step rewrite checklist (timeline-first).\n"
        )
