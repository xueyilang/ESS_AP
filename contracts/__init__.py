"""
冻结的跨模块契约。其他模块从这里 import，**不要复制定义**。

    from contracts.schemas import Case, Finding, TimelineEvent
    from contracts.actions import ResolutionTier, RecommendedAction
"""
from .actions import ParameterChange, RecommendedAction, ResolutionTier
from .schemas import (
    Case,
    DataSource,
    Evidence,
    Finding,
    HumanDecision,
    Hypothesis,
    Provenance,
    Severity,
    SystemContext,
    TemporalStatus,
    TimelineEvent,
    VerifiedOutcome,
)

__all__ = [
    "ParameterChange",
    "RecommendedAction",
    "ResolutionTier",
    "Case",
    "DataSource",
    "Evidence",
    "Finding",
    "HumanDecision",
    "Hypothesis",
    "Provenance",
    "Severity",
    "SystemContext",
    "TemporalStatus",
    "TimelineEvent",
    "VerifiedOutcome",
]
