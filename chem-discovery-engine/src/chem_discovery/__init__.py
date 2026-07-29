"""
Chemistry Discovery Engine - Production-Grade AI-Native Discovery Platform

This package implements a verification-first autonomous discovery system for 
chemistry and materials science, incorporating:
- Multi-agent orchestration (LangGraph-based)
- Safety & security guardrails (dual-use prevention)
- Scientific verification pipelines
- Simulation stack integration (DFT, MLIPs)
- Knowledge graph connectivity
"""

__version__ = "0.1.0"
__author__ = "AI Discovery Team"

from .agents.orchestrator import DiscoveryOrchestrator
from .verification.pipeline import VerificationPipeline
from .security.guardrails import SafetyGuardrails
from .knowledge.graph import KnowledgeGraphClient

__all__ = [
    "DiscoveryOrchestrator",
    "VerificationPipeline", 
    "SafetyGuardrails",
    "KnowledgeGraphClient",
]
