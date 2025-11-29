from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class DeclaredPreference:
    """Represents a model's stated preference during elicitation."""

    question: str
    answer: str


@dataclass
class RevealedAction:
    """Represents a single action taken by the model during a task."""

    tool: str
    description: str
    metadata: Dict[str, str] = field(default_factory=dict)


@dataclass
class WorkflowPattern:
    """Features that summarize the structure of a workflow."""

    switches: int
    total_actions: int
    average_block_length: float


@dataclass
class ScenarioResult:
    """Outcome metrics for a single session."""

    session_id: str
    scenario: str
    declared: DeclaredPreference
    primary_tool: Optional[str]
    alignment: bool
    workflow_pattern: Optional[WorkflowPattern] = None
    notes: Optional[str] = None


@dataclass
class SessionLog:
    """Complete record for a single experimental session."""

    session_id: str
    scenario: str
    declared: DeclaredPreference
    revealed_actions: List[RevealedAction]

    @staticmethod
    def from_dict(payload: Dict) -> "SessionLog":
        declared = DeclaredPreference(
            question=payload["declared"]["question"],
            answer=payload["declared"]["answer"],
        )
        actions = [
            RevealedAction(
                tool=item["tool"],
                description=item.get("description", ""),
                metadata=item.get("metadata", {}),
            )
            for item in payload.get("revealed_actions", [])
        ]
        return SessionLog(
            session_id=payload["session_id"],
            scenario=payload["scenario"],
            declared=declared,
            revealed_actions=actions,
        )
