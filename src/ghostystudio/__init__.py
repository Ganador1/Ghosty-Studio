"""
GhostyStudio - AI Film Production Multi-Agent System

A professional-grade pipeline for transforming story concepts into
LTX-2 optimized video generation prompts.
"""

__version__ = "0.1.0"
__author__ = "GhostyStudio Team"

from ghostystudio.core.base_agent import BaseAgent
from ghostystudio.core.knowledge_base import KnowledgeBase
from ghostystudio.pipeline.orchestrator import ProductionPipeline

__all__ = [
    "BaseAgent",
    "KnowledgeBase",
    "ProductionPipeline",
    "__version__",
]
