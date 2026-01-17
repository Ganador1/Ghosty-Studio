"""
Offline validator for exported production artifacts.

Performs lightweight structural checks on production.json without
calling any LLMs. This is intended for CLI `ghostystudio validate`.
"""

from pathlib import Path
from typing import Any, Dict, List

from pydantic import BaseModel, Field


class Issue(BaseModel):
    severity: str = Field(description="warning|error")
    location: str
    message: str


class ValidationResult(BaseModel):
    is_valid: bool
    errors: int
    warnings: int
    issues: List[Issue]


_REQUIRED_PROJECT_KEYS = {"title", "generated_at", "version", "pipeline_version"}
_REQUIRED_ROOT_KEYS = {"project", "story", "character_bible", "scenes", "validation"}


def _check_keys(obj: Dict[str, Any], required: set[str], location: str) -> List[Issue]:
    issues: List[Issue] = []
    missing = required - set(obj.keys())
    if missing:
        issues.append(
            Issue(
                severity="error",
                location=location,
                message=f"Missing keys: {', '.join(sorted(missing))}",
            )
        )
    return issues


def validate_production_json(data: Dict[str, Any]) -> ValidationResult:
    issues: List[Issue] = []

    # Root keys
    issues.extend(_check_keys(data, _REQUIRED_ROOT_KEYS, location="root"))

    project = data.get("project") or {}
    issues.extend(_check_keys(project, _REQUIRED_PROJECT_KEYS, location="project"))

    # Scenes
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        issues.append(Issue(severity="error", location="scenes", message="No scenes found"))
    else:
        for idx, scene in enumerate(scenes, start=1):
            scene_obj = scene or {}
            if "scene" not in scene_obj:
                issues.append(Issue(severity="error", location=f"scene_{idx}", message="Missing scene data"))
            shots = scene_obj.get("shots")
            if not isinstance(shots, list) or not shots:
                issues.append(
                    Issue(
                        severity="error",
                        location=f"scene_{idx}",
                        message="No shots/prompts found",
                    )
                )

    # Validation block sanity
    validation = data.get("validation") or {}
    if not isinstance(validation, dict):
        issues.append(Issue(severity="warning", location="validation", message="Validation block missing"))

    errors = sum(1 for i in issues if i.severity == "error")
    warnings = sum(1 for i in issues if i.severity != "error")

    return ValidationResult(is_valid=errors == 0, errors=errors, warnings=warnings, issues=issues)


def validate_file(path: Path) -> ValidationResult:
    import json

    data = json.loads(path.read_text())
    return validate_production_json(data)


__all__ = ["validate_production_json", "validate_file", "ValidationResult", "Issue"]
