"""
Production Exporter

Export production packages in various formats for different use cases.
"""

import json
from pathlib import Path

from ghostystudio.models.ltx_prompt import ProductionPackage


class ProductionExporter:
    """
    Export production packages in multiple formats.

    Supported formats:
    - JSON: Complete production data
    - Prompts TXT: Just the prompts, one per line
    - ComfyUI Batch: JSON for ComfyUI batch processing
    - Markdown: Human-readable report
    """

    def to_json(self, package: ProductionPackage, output_path: Path) -> Path:
        """
        Export complete production as JSON.
        """
        data = {
            "project": {
                "title": package.project_title,
                "generated_at": package.generated_at.isoformat(),
                "version": package.version,
                "pipeline_version": package.pipeline_version,
            },
            "metadata": package.metadata,
            "statistics": {
                "total_scenes": package.total_scenes,
                "total_shots": package.total_shots,
                "total_duration_seconds": package.total_duration_seconds,
            },
            "story": package.story.model_dump(),
            "character_bible": package.character_bible.model_dump(),
            "validation": package.validation.model_dump(),
            "scenes": [
                {
                    "scene": sp.scene.model_dump(),
                    "shots": [
                        {
                            "shot": pair.shot.model_dump(),
                            "prompt": pair.prompt.model_dump(),
                            "prompt_text": pair.prompt.to_paragraph(),
                        }
                        for pair in sp.shots
                    ],
                }
                for sp in package.scenes
            ],
        }

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(data, indent=2, default=str))

        return output_path

    def to_manifest(self, package: ProductionPackage, output_path: Path) -> Path:
        """
        Export a lightweight run manifest.
        """
        manifest = {
            "project_title": package.project_title,
            "generated_at": package.generated_at.isoformat(),
            "pipeline_version": package.pipeline_version,
            "stats": {
                "total_scenes": package.total_scenes,
                "total_shots": package.total_shots,
                "total_duration_seconds": package.total_duration_seconds,
            },
            "metadata": package.metadata,
        }

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(manifest, indent=2, default=str))

        return output_path

    def to_prompts_txt(self, package: ProductionPackage, output_path: Path) -> Path:
        """
        Export just the prompts as a text file, numbered and ready to use.
        """
        lines = [
            f"# {package.project_title}",
            f"# Generated: {package.generated_at.strftime('%Y-%m-%d %H:%M')}",
            f"# Total Shots: {package.total_shots}",
            "",
        ]

        for scene_prod in package.scenes:
            scene = scene_prod.scene
            lines.append(f"\n## Scene {scene.scene_number}: {scene.scene_heading}")
            lines.append(f"# Duration: {scene.estimated_duration_seconds}s")
            lines.append("")

            for shot_pair in scene_prod.shots:
                prompt = shot_pair.prompt
                lines.append(f"### {prompt.shot_id}")
                lines.append(
                    f"# Duration: {prompt.duration_seconds}s | {prompt.resolution} "
                    f"| {prompt.fps}fps"
                )
                lines.append(f"# Characters: {', '.join(prompt.characters_in_shot)}")
                lines.append("")
                lines.append(prompt.to_paragraph())
                lines.append("")
                lines.append("---")
                lines.append("")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text("\n".join(lines))

        return output_path

    def to_comfyui_batch(self, package: ProductionPackage, output_path: Path) -> Path:
        """
        Export in ComfyUI batch format for automated processing.
        """
        batch = {
            "project": package.project_title,
            "total_shots": package.total_shots,
            "shots": package.to_comfyui_batch(),
        }

        # Add metadata per shot
        all_prompts = package.get_all_prompts()
        for i, shot_data in enumerate(batch["shots"]):
            prompt = all_prompts[i]
            shot_data["shot_id"] = prompt.shot_id
            shot_data["scene_number"] = prompt.scene_number
            shot_data["shot_number"] = prompt.shot_number
            shot_data["characters"] = prompt.characters_in_shot

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(batch, indent=2))

        return output_path

    def to_markdown(self, package: ProductionPackage, output_path: Path) -> Path:
        """
        Export as a human-readable markdown report.
        """
        lines = [
            f"# {package.project_title}",
            "",
            f"**Generated:** {package.generated_at.strftime('%Y-%m-%d %H:%M')}",
            f"**Pipeline Version:** {package.pipeline_version}",
            "",
            "## Statistics",
            "",
            f"- **Total Scenes:** {package.total_scenes}",
            f"- **Total Shots:** {package.total_shots}",
            f"- **Total Duration:** {package.total_duration_seconds:.1f} seconds",
            "",
            "---",
            "",
            "## Story",
            "",
            f"### {package.story.title}",
            "",
            f"**Logline:** {package.story.logline}",
            "",
            f"**Genre:** {package.story.genre}",
            f"**Tone:** {package.story.tone}",
            f"**Theme:** {package.story.theme}",
            "",
            "### Synopsis",
            "",
            package.story.synopsis,
            "",
            "---",
            "",
            "## Characters",
            "",
        ]

        for char in package.character_bible.characters:
            lines.extend([
                f"### {char.name} ({char.role})",
                "",
                f"**Physical Description:** {char.physical_description}",
                "",
                f"**Costume:** {char.costume}",
                "",
                f"**Personality:** {', '.join(char.personality_traits)}",
                "",
                f"**Want:** {char.want}",
                f"**Need:** {char.need}",
                f"**Arc:** {char.arc}",
                "",
            ])

        lines.extend([
            "---",
            "",
            "## Validation Report",
            "",
            f"**Status:** {'✅ Valid' if package.validation.is_valid else '⚠️ Issues Found'}",
            f"**Errors:** {package.validation.errors_count}",
            f"**Warnings:** {package.validation.warnings_count}",
            "",
        ])

        if package.validation.issues:
            lines.append("### Issues")
            lines.append("")
            for issue in package.validation.issues:
                icon = "❌" if issue.severity == "error" else "⚠️"
                lines.append(
                    f"- {icon} **{issue.location}** ({issue.issue_type}): {issue.description}"
                )
            lines.append("")

        lines.extend([
            "---",
            "",
            "## Scenes and Prompts",
            "",
        ])

        for scene_prod in package.scenes:
            scene = scene_prod.scene
            lines.extend([
                f"### Scene {scene.scene_number}: {scene.scene_heading}",
                "",
                f"**Location:** {scene.location.name}",
                f"**Time:** {scene.time_of_day}",
                f"**Characters:** {', '.join(scene.characters_present)}",
                f"**Duration:** {scene.estimated_duration_seconds}s",
                "",
                f"**Purpose:** {scene.purpose}",
                "",
                "#### Shots",
                "",
            ])

            for shot_pair in scene_prod.shots:
                prompt = shot_pair.prompt
                shot = shot_pair.shot
                lines.extend([
                    f"##### Shot {prompt.shot_number}",
                    "",
                    f"**Type:** {shot.shot_type} | **Duration:** {prompt.duration_seconds}s",
                    "",
                    "**Prompt:**",
                    "",
                    f"> {prompt.to_paragraph()}",
                    "",
                ])

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text("\n".join(lines))

        return output_path

    def to_simple_prompts(self, package: ProductionPackage) -> list[str]:
        """
        Get a simple list of prompt strings.
        """
        return [p.to_paragraph() for p in package.get_all_prompts()]
