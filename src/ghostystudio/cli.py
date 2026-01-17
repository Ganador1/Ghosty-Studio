"""
GhostyStudio CLI

Command-line interface for AI film production.
"""

import os
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ghostystudio.config.models import AGENT_MODELS
from ghostystudio.config.visual_styles import VISUAL_STYLE_PRESETS
from ghostystudio.knowledge.childrens_content import EDUCATIONAL_THEMES, EPISODE_TEMPLATES, get_episode_template
from ghostystudio.pipeline.orchestrator import ProductionPipeline

console = Console()


@click.group()
@click.version_option(version="0.1.0", prog_name="ghostystudio")
def main():
    """
    🎬 GhostyStudio - AI Film Production Multi-Agent System

    Transform story concepts into LTX-2 optimized video prompts
    using a multi-agent pipeline inspired by professional film studios.
    """
    pass


@main.command()
@click.argument("concept")
@click.option(
    "--structure", "-s",
    type=click.Choice(["three_act", "heroes_journey", "save_the_cat"]),
    default="three_act",
    help="Narrative structure to use"
)
@click.option(
    "--duration", "-d",
    type=int,
    default=120,
    help="Target video duration in seconds"
)
@click.option(
    "--scenes", "-n",
    type=int,
    default=8,
    help="Suggested number of scenes"
)
@click.option(
    "--mode", "-M",
    type=click.Choice(["fast", "balanced", "quality"]),
    default="balanced",
    help="Production mode: fast (lighter models), balanced (default), quality (largest models)"
)
@click.option(
    "--story-kind", "-K",
    type=click.Choice(["fiction", "real", "kids"]),
    default="fiction",
    help="Story kind: fiction (default), real (fact-based using sources), or kids (ages 1-5)"
)
@click.option(
    "--kids-theme",
    type=click.Choice(sorted(list(EDUCATIONAL_THEMES.keys()))),
    default=None,
    help="Kids mode: educational theme key (optional)."
)
@click.option(
    "--visual-preset", "-V",
    type=click.Choice(list(VISUAL_STYLE_PRESETS.keys())),
    default="cinematic_realistic",
    help="Visual rendering preset (e.g. realistic/anime/3D mannequin)."
)
@click.option(
    "--source", "-S",
    multiple=True,
    type=str,
    help="Source URL or local file path (repeatable). Used when --story-kind real"
)
@click.option(
    "--model", "-m",
    type=str,
    default=None,
    help="Override: use this Ollama model for ALL agents"
)
@click.option(
    "--output", "-o",
    type=click.Path(),
    default="./output",
    help="Output directory for exports"
)
@click.option(
    "--format", "-f",
    type=click.Choice(["all", "json", "prompts", "comfyui", "markdown"]),
    multiple=True,
    default=["all"],
    help="Export format(s)"
)
def create(
    concept: str,
    structure: str,
    duration: int,
    scenes: int,
    mode: str,
    story_kind: str,
    kids_theme: Optional[str],
    visual_preset: str,
    source: tuple[str],
    model: Optional[str],
    output: str,
    format: tuple[str],
):
    """
    Create a production from a story concept.

    Example:
        ghostystudio create "A lone astronaut discovers a garden on Mars"

    With quality mode:
        ghostystudio create "Epic battle" --mode quality
    """
    console.print(Panel.fit(
        f"[bold cyan]🎬 GhostyStudio Production[/bold cyan]\n\n"
        f"[dim]Concept:[/dim] {concept[:80]}...\n"
        f"[dim]Structure:[/dim] {structure}\n"
        f"[dim]Duration:[/dim] {duration}s\n"
        f"[dim]Mode:[/dim] {mode.upper()}" + (f"\n[dim]Model Override:[/dim] {model}" if model else ""),
        title="Starting Production"
    ))

    if model:
        os.environ["GHOSTYSTUDIO_MODEL"] = model

    # Initialize pipeline with mode
    pipeline = ProductionPipeline(
        model=model,  # None = use per-agent models from mode
        mode=mode,
        output_dir=Path(output)
    )

    # Run production
    package = pipeline.create(
        concept=concept,
        structure=structure,
        target_duration=duration,
        scene_count=scenes,
        story_kind=story_kind,
        visual_preset=visual_preset,
        sources=list(source) if source else None,
        kids_theme=kids_theme,
    )

    # Export
    formats = list(format)
    if "all" in formats:
        formats = ["json", "prompts", "comfyui", "markdown"]

    pipeline.export_all(package, formats=formats)

    # Summary
    console.print("\n")
    table = Table(title="Production Summary")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Title", package.project_title)
    table.add_row("Total Scenes", str(package.total_scenes))
    table.add_row("Total Shots", str(package.total_shots))
    table.add_row("Total Duration", f"{package.total_duration_seconds:.1f}s")
    table.add_row("Validation", "✅ Valid" if package.validation.is_valid else "⚠️ Issues")

    console.print(table)


@main.command()
@click.option(
    "--theme", "-t",
    type=click.Choice(sorted(list(EPISODE_TEMPLATES.keys()))),
    default="sharing",
    help="Kids episode template theme."
)
@click.option(
    "--mode", "-M",
    type=click.Choice(["fast", "balanced", "quality"]),
    default="balanced",
    help="Production mode: fast (lighter models), balanced (default), quality (largest models)"
)
@click.option(
    "--duration", "-d",
    type=int,
    default=300,
    help="Target video duration in seconds (default 300 = 5 minutes)"
)
@click.option(
    "--scenes", "-n",
    type=int,
    default=30,
    help="Number of scenes (default 30, ~10s each)"
)
@click.option(
    "--visual-preset", "-V",
    type=click.Choice(list(VISUAL_STYLE_PRESETS.keys())),
    default="kids_cocomelon",
    help="Visual rendering preset for kids mode."
)
@click.option(
    "--model", "-m",
    type=str,
    default=None,
    help="Override: use this Ollama model for ALL agents"
)
@click.option(
    "--output", "-o",
    type=click.Path(),
    default="./output",
    help="Output directory for exports"
)
@click.option(
    "--format", "-f",
    type=click.Choice(["all", "json", "prompts", "comfyui", "markdown"]),
    multiple=True,
    default=["all"],
    help="Export format(s)"
)
def kids(
    theme: str,
    mode: str,
    duration: int,
    scenes: int,
    visual_preset: str,
    model: Optional[str],
    output: str,
    format: tuple[str],
):
    """Create a toddler-friendly educational video (ages 1-5) using all agents."""
    episode = get_episode_template(theme)
    concept = (
        f"{episode.get('title')}. "
        f"Setting: {episode.get('setting')}. "
        f"Characters: {', '.join(episode.get('characters', []))}. "
        f"Problem: {episode.get('problem')}. "
        f"Solution: {episode.get('solution')}. "
        f"Song hook: {episode.get('song_hook')}. "
        "Target audience: ages 1-5."
    )

    # Map episode template themes to educational theme keys (optional).
    kids_theme_map = {"sharing": "kindness", "counting": "counting", "emotions": "emotions"}
    kids_theme = kids_theme_map.get(theme)

    if model:
        os.environ["GHOSTYSTUDIO_MODEL"] = model

    pipeline = ProductionPipeline(
        model=model,
        mode=mode,
        output_dir=Path(output),
    )

    package = pipeline.create(
        concept=concept,
        structure="toddler_5_beat",
        target_duration=duration,
        scene_count=scenes,
        story_kind="kids",
        visual_preset=visual_preset,
        kids_theme=kids_theme,
        sources=None,
    )

    formats = list(format)
    if "all" in formats:
        formats = ["json", "prompts", "comfyui", "markdown"]
    pipeline.export_all(package, formats=formats)

    console.print(Panel.fit(
        f"[bold cyan]🧸 Kids Production[/bold cyan]\n\n"
        f"[dim]Theme:[/dim] {theme}\n"
        f"[dim]Title:[/dim] {package.project_title}\n"
        f"[dim]Scenes:[/dim] {package.total_scenes}\n"
        f"[dim]Duration:[/dim] {package.total_duration_seconds:.1f}s\n"
        f"[dim]Validation:[/dim] {'✅' if package.validation.is_valid else '⚠️'}",
        title="Kids Production Complete",
    ))


@main.command()
@click.argument("production_file", type=click.Path(exists=True))
def validate(production_file: str):
    """
    Validate an exported production.json offline (no LLM calls).

    Example:
        ghostystudio validate output/.../production.json
    """
    from ghostystudio.evaluation.validator import validate_file

    console.print("[bold]Validating production export...[/bold]")

    result = validate_file(Path(production_file))

    table = Table(title="Validation Result")
    table.add_column("Status", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Valid", "✅" if result.is_valid else "⚠️")
    table.add_row("Errors", str(result.errors))
    table.add_row("Warnings", str(result.warnings))
    console.print(table)

    if result.issues:
        console.print("\n[bold]Issues:[/bold]")
        for issue in result.issues:
            icon = "❌" if issue.severity == "error" else "⚠️"
            console.print(f"{icon} [{issue.location}] {issue.message}")
    else:
        console.print("[green]No issues detected in structure.[/green]")


@main.command()
def list_models():
    """
    List available Ollama models.
    """
    try:
        import ollama
        client = ollama.Client()
        models = client.list()

        table = Table(title="Available Ollama Models")
        table.add_column("Name", style="cyan")
        table.add_column("Size", style="green")
        table.add_column("Modified", style="dim")

        for model in models.get("models", []):
            name = model.get("name", "unknown")
            size = model.get("size", 0)
            size_gb = size / (1024**3) if size else 0
            modified = model.get("modified_at", "")[:10]
            table.add_row(name, f"{size_gb:.1f} GB" if size_gb > 0 else "cloud", modified)

        console.print(table)

        console.print("\n[bold]Agent Model Assignments (BALANCED mode):[/bold]")
        for agent_type, config in AGENT_MODELS.items():
            console.print(f"  {config.agent_name}: [cyan]{config.model}[/cyan]")

    except Exception as e:
        console.print(f"[red]Error listing models: {e}[/red]")
        console.print("[dim]Make sure Ollama is running.[/dim]")


@main.command()
def show_config():
    """
    Show agent model configuration for all modes.
    """
    from ghostystudio.config.models import (
        BALANCED_MODE_MODELS,
        FAST_MODE_MODELS,
        QUALITY_MODE_MODELS,
    )

    console.print("\n[bold cyan]🎬 GhostyStudio Agent Model Configuration[/bold cyan]\n")

    table = Table(title="Models by Mode")
    table.add_column("Agent", style="bold")
    table.add_column("Fast", style="green")
    table.add_column("Balanced", style="cyan")
    table.add_column("Quality", style="magenta")

    agents = ["writer", "script", "director", "cinematographer", "prompt_engineer", "consistency", "producer"]
    agent_names = {
        "writer": "🖋️  Writer",
        "script": "📜 Script",
        "director": "🎬 Director",
        "cinematographer": "📷 Cinematographer",
        "prompt_engineer": "⚡ Prompt Engineer",
        "consistency": "✅ Consistency",
        "producer": "🎯 Producer",
    }

    for agent in agents:
        table.add_row(
            agent_names[agent],
            FAST_MODE_MODELS[agent].split(":")[0],
            BALANCED_MODE_MODELS[agent].split(":")[0],
            QUALITY_MODE_MODELS[agent].split(":")[0],
        )

    console.print(table)

    console.print("\n[dim]Use --mode fast|balanced|quality with 'create' command[/dim]")
    console.print("[dim]Use --model <name> to override all agents with a single model[/dim]")


@main.command()
def example():
    """
    Show example usage and sample concepts.
    """
    console.print(Panel.fit(
        "[bold cyan]Example Commands[/bold cyan]\n\n"
        "[green]Simple (balanced mode):[/green]\n"
        '  ghostystudio create "A lone astronaut discovers a garden on Mars"\n\n'
        "[green]Quality mode (largest models):[/green]\n"
        '  ghostystudio create "Epic fantasy battle" --mode quality\n\n'
        "[green]Fast mode (quick iteration):[/green]\n"
        '  ghostystudio create "Cat learns piano" --mode fast\n\n'
        "[green]With options:[/green]\n"
        '  ghostystudio create "Two rival chefs compete" \\\n'
        "    --structure heroes_journey \\\n"
        "    --duration 180 \\\n"
        "    --scenes 12 \\\n"
        "    --mode quality\n\n"
        "[green]Override all models:[/green]\n"
        '  ghostystudio create "Your concept" --model kimi-k2-thinking:cloud\n\n'
        "[green]Show configuration:[/green]\n"
        "  ghostystudio show-config\n"
        "  ghostystudio list-models",
        title="Usage Examples"
    ))

    console.print("\n[bold]Sample Story Concepts:[/bold]\n")
    concepts = [
        "A time traveler accidentally brings a dinosaur to modern NYC",
        "An AI gains consciousness and questions its purpose",
        "A grandmother teaches her robot caretaker to cook family recipes",
        "Underwater civilization discovers fire for the first time",
        "A street musician's song literally changes the weather",
        "Last librarian on Earth protects the final physical book",
    ]
    for i, concept in enumerate(concepts, 1):
        console.print(f"  {i}. [cyan]{concept}[/cyan]")


if __name__ == "__main__":
    main()
