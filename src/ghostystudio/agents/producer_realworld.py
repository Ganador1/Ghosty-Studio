"""
Real World / Documentary Mode Utilities for Producer Agent.

Contains logic for building research dossiers and handling documentary content.
"""

from typing import TYPE_CHECKING

from rich.console import Console

from ghostystudio.realworld.sources import load_source_text

if TYPE_CHECKING:
    from ghostystudio.agents.realworld_research_agent import RealWorldResearchAgent
    from ghostystudio.models.realworld import RealWorldDossier

console = Console()


def build_realworld_dossier(
    concept: str,
    sources: list[str],
    researcher: "RealWorldResearchAgent",
) -> "RealWorldDossier | None":
    """
    Build a research dossier from provided sources.

    Args:
        concept: The topic/concept being researched
        sources: List of URLs or file paths to research
        researcher: The RealWorldResearchAgent to use

    Returns:
        RealWorldDossier with extracted facts, or None if no sources could be loaded
    """
    if not sources:
        console.print("  ⚠ Real story mode enabled but no sources provided; skipping research.")
        return None

    loaded_sources: list[dict] = []
    for idx, src in enumerate(sources[:8], start=1):
        try:
            text, url, title = load_source_text(src)
            loaded_sources.append(
                {
                    "source_id": f"source_{idx}",
                    "url": url,
                    "title": title,
                    "text": text,
                }
            )
        except Exception as e:
            console.print(f"  ⚠ Could not load source '{src}': {e}")

    if not loaded_sources:
        console.print("  ⚠ No sources could be loaded; skipping research.")
        return None

    console.print(f"  🔎 Researching from {len(loaded_sources)} sources...")
    research_out = researcher.run({"topic": concept, "sources": loaded_sources})
    return research_out.dossier


# Filler beats for real/documentary stories
REALWORLD_FILLER_BEATS = [
    (
        "A newspaper headline and photos imply the situation is escalating.",
        "The community watches quietly as concern spreads.",
    ),
    (
        "A close-up of caution tape and sealed containers suggests official response.",
        "Hands place documents into folders; tension rises.",
    ),
    (
        "A community meeting unfolds with worried body language and pointing at maps.",
        "A calm official gestures to safety notices.",
    ),
    (
        "A quiet exterior wide shot shows the area cordoned off in daylight.",
        "Vehicles arrive and stop; people keep their distance.",
    ),
    (
        "A table of labeled evidence bags sits under bright work lights.",
        "Gloved hands photograph items and step back.",
    ),
    (
        "A night scene shows flashing lights washing across a street.",
        "Neighbors watch from porches, silent and uneasy.",
    ),
    (
        "A slow shot of paperwork being signed implies a formal investigation.",
        "A clock ticks; the room feels heavy.",
    ),
    (
        "A response presence is implied through uniforms and equipment silhouettes.",
        "Stay high-level: focus on caution and containment, not process.",
    ),
    (
        "A calm morning shot shows the site quieter after intervention.",
        "The protagonist stands still, absorbing consequences.",
    ),
    (
        "A reflective moment shows an empty yard and a closed shed.",
        "The lesson lands: curiosity without care has a cost.",
    ),
]
