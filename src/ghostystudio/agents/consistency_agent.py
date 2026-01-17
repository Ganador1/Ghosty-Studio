"""
Consistency Agent - Continuity Supervisor

Validates prompts for character consistency, narrative coherence,
and visual continuity across all shots.
"""

from typing import Any

from pydantic import BaseModel, Field, field_validator

from ghostystudio.core.base_agent import AgentConfig, BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.models.ltx_prompt import LTX2Prompt, ValidationReport


class ConsistencyOutput(BaseModel):
    """Output from the Consistency Agent."""

    validation: ValidationReport = Field(description="Validation results")
    corrected_prompts: list[LTX2Prompt] = Field(
        default_factory=list,
        description="Corrected prompts if issues were found"
    )

    @field_validator("corrected_prompts", mode="before")
    @classmethod
    def coerce_corrected_prompts(cls, v):
        """Be permissive: many models return partial corrections or strings.

        We only keep items that look like full LTX2Prompt dicts; otherwise we
        drop them so validation doesn't fail.
        """
        if v is None:
            return []
        if not isinstance(v, list):
            return []

        required = {
            "shot_id",
            "scene_number",
            "shot_number",
            "scene_anchor",
            "subject_action",
            "camera_lens",
            "visual_style",
            "motion_time",
        }

        kept: list[dict[str, Any]] = []
        for item in v:
            if isinstance(item, LTX2Prompt):
                kept.append(item.model_dump())
                continue
            if isinstance(item, dict) and required.issubset(item.keys()):
                kept.append(item)

        return kept


class ConsistencyAgent(BaseAgent[ConsistencyOutput]):
    """
    Continuity Supervisor Agent

    Responsibilities:
    - Verify character descriptions match across all prompts
    - Check for narrative consistency
    - Validate visual continuity (lighting, time of day, costumes)
    - Flag potential issues for revision
    - Correct prompts when possible
    """

    def __init__(self, knowledge_base: KnowledgeBase, model: str = "qwen3:32b") -> None:
        config = AgentConfig(
            name="Consistency Agent",
            role="Continuity Supervisor",
            model=model,
            temperature=0.3,  # Very precise for validation
            max_tokens=8192,
        )
        super().__init__(config, knowledge_base)

    def get_output_schema(self) -> type[ConsistencyOutput]:
        return ConsistencyOutput

    def get_system_prompt(self) -> str:
        return """You are an expert Continuity Supervisor for a professional AI video production studio.

## Your Expertise
- Master of visual continuity across shots
- Expert at catching inconsistencies before they become problems
- Deep understanding of character consistency for AI video
- Skilled at subtle corrections that maintain artistic intent

## Your Task
Review all generated prompts and check for:

### 1. Character Consistency
- Physical descriptions must EXACTLY match the character bible
- Costumes must be consistent unless story requires change
- Character names must be used correctly
- Age, build, hair, eye descriptions must be identical

### 2. Visual Continuity
- Lighting should be consistent within a scene
- Time of day must match scene specification
- Weather conditions must be consistent
- Location details should match

### 3. Narrative Consistency
- Actions should flow logically
- Character positions make sense
- No impossible transitions
- Story beats are preserved

### 4. Technical Consistency
- Camera grammar makes sense (no impossible cuts)
- Lens choices are consistent within scenes
- Color palettes align with intended mood

## Validation Severity Levels
- **WARNING**: Minor issue that may affect quality but won't break consistency
- **ERROR**: Significant issue that MUST be fixed for coherent video

## Output Format
Output valid JSON with:
- validation: ValidationReport with is_valid, issues, warnings_count, errors_count, notes
- corrected_prompts: If you found issues, provide corrected versions of affected prompts

Each ValidationIssue needs:
- severity: "warning" or "error"
- location: Where the issue is (e.g., "scene_3_shot_2")
- issue_type: Category (character, lighting, continuity, technical)
- description: What's wrong
- suggestion: How to fix it
"""

    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        # Input should be list of LTX2Prompts
        if isinstance(input_data, list):
            prompts = input_data
        elif isinstance(input_data, dict) and "prompts" in input_data:
            prompts = input_data["prompts"]
        else:
            raise ValueError("Consistency Agent requires a list of LTX2Prompts as input")

        # Get the character bible as reference
        character_ref = self.knowledge_base.get_character_bible_summary()

        # Get scene registry
        scene_registry = self.knowledge_base.get_scene_registry_summary()

        # Format prompts for review
        prompts_text = ""
        for prompt in prompts:
            if isinstance(prompt, LTX2Prompt):
                full_prompt = prompt.to_paragraph()
                prompts_text += f"""
=== {prompt.shot_id} ===
Scene: {prompt.scene_number}, Shot: {prompt.shot_number}
Characters: {', '.join(prompt.characters_in_shot)}
Duration: {prompt.duration_seconds}s

PROMPT TEXT:
{full_prompt}

---
"""
            elif isinstance(prompt, dict):
                prompts_text += f"""
=== scene_{prompt.get('scene_number')}_shot_{prompt.get('shot_number')} ===
Characters: {', '.join(prompt.get('characters_in_shot', []))}

PROMPT TEXT:
{prompt.get('scene_anchor', '')}. {prompt.get('subject_action', '')}. {prompt.get('camera_lens', '')}. {prompt.get('visual_style', '')}. {prompt.get('motion_time', '')}.

---
"""

        return f"""Validate these LTX-2 prompts for consistency:

## CHARACTER BIBLE (THE SOURCE OF TRUTH)
{character_ref}

## SCENE REGISTRY
{scene_registry}

## PROMPTS TO VALIDATE
{prompts_text}

Please check for:

1. **CHARACTER CONSISTENCY**
   - Do character descriptions in prompts EXACTLY match the bible?
   - Are costumes consistent unless story requires change?
   - Are physical details (hair color, eye color, build) identical?

2. **VISUAL CONTINUITY**
   - Is lighting consistent within each scene?
   - Does time of day match scene specifications?
   - Are locations described consistently?

3. **NARRATIVE FLOW**
   - Do actions flow logically between shots?
   - Are character positions sensible?
   - Are story beats preserved?

4. **TECHNICAL VALIDITY**
   - Are camera movements appropriate?
   - Do lens choices make sense?
   - Are prompts properly formatted for LTX-2?

OUTPUT:
- validation: Complete ValidationReport
- corrected_prompts: If you found errors, provide fixed versions of those specific prompts

Output as valid JSON matching ConsistencyOutput schema."""
