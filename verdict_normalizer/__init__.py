"""Deterministic verdict normalization for GenLayer Intelligent Contracts.

Generalizes the normalize_verdict pattern used in MilestoneJudge and
ClaimCheckID: map free-form LLM output to a strict verdict enum, checking
cautious verdicts before generous ones and defaulting to caution.
"""
from .core import VerdictSpec, normalize, PRESETS

__all__ = ["VerdictSpec", "normalize", "PRESETS"]
__version__ = "0.1.0"
