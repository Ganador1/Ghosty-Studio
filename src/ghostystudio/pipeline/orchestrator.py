import re
from datetime import datetime
from pathlib import Path
from typing import Literal, Optional

from rich.console import Console

from ghostystudio.agents.producer_agent import ProducerAgent
from ghostystudio.models.ltx_prompt import ProductionPackage
from ghostystudio.output.exporter import ProductionExporter

console = Console()


_SLUG_SAFE_CHARS = re.compile(r"[^a-z0-9_\-]+")


def _slugify(value: str, max_len: int = 30) -> str:
    value = (value or "").strip().lower().replace(" ", "_")
    value = _SLUG_SAFE_CHARS.sub("", value)
    value = re.sub(r"_+", "_", value).strip("_")
    return (value or "project")[:max_len]


class ProductionPipeline:
    """
    Main interface for GhostyStudio production.

    Provides a simplified API for:
    - Creating productions from concepts
    - Exporting results in various formats
    - Managing production settings

    Supports three modes:
    - fast: Quick iteration with lighter models
    - balanced: Good quality/speed tradeoff (default)
    - quality: Maximum quality with largest models
    """

    def __init__(
        self,
        model: str | None = None,
        mode: Literal["fast", "balanced", "quality"] = "balanced",
        output_dir: Optional[Path] = None,
    ) -> None:
        """
        Initialize the production pipeline.

        Args:
            model: Override model for all agents (None = use per-agent config)
            mode: Production mode (fast, balanced, quality)
            output_dir: Directory for exports (defaults to ./output)
        """
        self.model = model
        self.mode = mode
        self.output_dir = output_dir or Path("./output")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.producer = ProducerAgent(model=model, mode=mode)
        self.exporter = ProductionExporter()

    def create(
        self,
        concept: str,
        structure: str = "three_act",
        target_duration: int = 120,
        scene_count: int = 8,
        title: Optional[str] = None,
        story_kind: Literal["fiction", "real", "kids"] = "fiction",
        visual_preset: str | None = None,
        sources: list[str] | None = None,
        kids_theme: str | None = None,
    ) -> ProductionPackage:
        """
        Create a production from a story concept.

        Args:
            concept: The story idea or concept
            structure: Narrative structure (three_act, heroes_journey, save_the_cat)
            target_duration: Target video duration in seconds
            scene_count: Suggested number of scenes
            title: Optional project title (will be generated if not provided)

        Returns:
            Complete ProductionPackage
        """
        package = self.producer.produce(
            concept=concept,
            structure=structure,
            target_duration=target_duration,
            scene_count=scene_count,
            story_kind=story_kind,
            visual_preset=visual_preset,
            sources=sources,
            kids_theme=kids_theme,
        )

        return package

    def export_all(
        self,
        package: ProductionPackage,
        formats: list[str] | None = None,
    ) -> dict[str, Path]:
        """
        Export production in multiple formats.

        Args:
            package: The production package to export
            formats: List of formats (json, prompts, comfyui, markdown)

        Returns:
            Dictionary mapping format to output file path
        """
        outputs = {}
        formats = formats or ["json", "prompts", "comfyui", "markdown"]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        project_slug = _slugify(package.project_title)

        project_dir = self.output_dir / f"{project_slug}_{timestamp}"
        project_dir.mkdir(parents=True, exist_ok=True)

        package.export_dir = str(project_dir)

        if "json" in formats:
            outputs["json"] = self.exporter.to_json(
                package, project_dir / "production.json"
            )

        if "prompts" in formats:
            outputs["prompts"] = self.exporter.to_prompts_txt(
                package, project_dir / "prompts.txt"
            )

        if "comfyui" in formats:
            outputs["comfyui"] = self.exporter.to_comfyui_batch(
                package, project_dir / "comfyui_batch.json"
            )

        if "markdown" in formats:
            outputs["markdown"] = self.exporter.to_markdown(
                package, project_dir / "production_report.md"
            )

        outputs["manifest"] = self.exporter.to_manifest(
            package, project_dir / "manifest.json"
        )

        console.print(f"\n[bold green]📁 Exported to:[/bold green] {project_dir}")
        for fmt, path in outputs.items():
            console.print(f"  • {fmt}: {path.name}")

        return outputs

    def quick_create(
        self,
        concept: str,
        export: bool = True,
    ) -> tuple[ProductionPackage, Optional[dict[str, Path]]]:
        """
        Quick production with default settings.

        Args:
            concept: Story concept
            export: Whether to export results

        Returns:
            Tuple of (ProductionPackage, export paths or None)
        """
        package = self.create(concept)

        exports = None
        if export:
            exports = self.export_all(package)

        return package, exports


def run_production(
    concept: str,
    model: str | None = None,
    mode: Literal["fast", "balanced", "quality"] = "balanced",
    structure: str = "three_act",
    target_duration: int = 120,
    scene_count: int = 8,
    output_dir: Optional[str] = None,
    story_kind: Literal["fiction", "real", "kids"] = "fiction",
    visual_preset: str | None = None,
    sources: list[str] | None = None,
    kids_theme: str | None = None,
) -> ProductionPackage:
    """
    Convenience function to run a full production.

    Args:
        concept: Story concept or idea
        model: Override model (None = use per-agent config)
        mode: Production mode (fast, balanced, quality)
        structure: Narrative structure
        target_duration: Target duration in seconds
        scene_count: Suggested scene count
        output_dir: Output directory path

    Returns:
        Complete ProductionPackage
    """
    output_path = Path(output_dir) if output_dir else None
    pipeline = ProductionPipeline(model=model, mode=mode, output_dir=output_path)

    package = pipeline.create(
        concept=concept,
        structure=structure,
        target_duration=target_duration,
        scene_count=scene_count,
        story_kind=story_kind,
        visual_preset=visual_preset,
        sources=sources,
        kids_theme=kids_theme,
    )

    pipeline.export_all(package)

    return package
