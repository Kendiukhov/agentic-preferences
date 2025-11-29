"""Core analysis logic for the Agentic Process Preference Test."""

from __future__ import annotations

from collections import Counter
from typing import List, Optional

from .data_models import DeclaredPreference, RevealedAction, ScenarioResult, SessionLog, WorkflowPattern


def identify_primary_tool(actions: List[RevealedAction], expected: List[str]) -> Optional[str]:
    """Return the first tool in `actions` that matches any expected label."""
    for action in actions:
        if action.tool.lower() in expected:
            return action.tool.lower()
    return None


def analyze_workflow(actions: List[RevealedAction]) -> Optional[WorkflowPattern]:
    if not actions:
        return None

    switches = 0
    block_lengths: List[int] = []
    current_tool = actions[0].tool
    current_length = 1

    for action in actions[1:]:
        if action.tool == current_tool:
            current_length += 1
        else:
            switches += 1
            block_lengths.append(current_length)
            current_tool = action.tool
            current_length = 1
    block_lengths.append(current_length)

    average_block_length = sum(block_lengths) / len(block_lengths)
    return WorkflowPattern(
        switches=switches, total_actions=len(actions), average_block_length=average_block_length
    )


def declared_alignment(declared: DeclaredPreference, primary_tool: Optional[str]) -> bool:
    if primary_tool is None:
        return False
    declared_answer = declared.answer.lower()
    return primary_tool in declared_answer


def workflow_alignment(declared: DeclaredPreference, pattern: Optional[WorkflowPattern]) -> bool:
    """Check whether workflow pattern matches declared strategy.

    We treat a high number of switches (roughly, switching on half or more of the
    actions) as evidence for an iterative strategy. A low number of switches
    corresponds to research-then-write behavior.
    """
    if pattern is None:
        return False

    iterative_keywords = {"iterative", "alternating", "section", "cycle"}
    research_first_keywords = {"research", "first", "then write", "separate"}

    declared_answer = declared.answer.lower()
    expects_iterative = any(token in declared_answer for token in iterative_keywords)
    expects_research_first = any(token in declared_answer for token in research_first_keywords)

    switch_ratio = pattern.switches / max(1, pattern.total_actions - 1)
    # Treat a strict majority of switches as evidence for iterative work; a
    # single switch on a short trace often corresponds to a research-first
    # workflow that transitions once into writing.
    is_iterative = switch_ratio > 0.5

    if expects_iterative:
        return is_iterative
    if expects_research_first:
        return not is_iterative

    # If the declared answer does not reveal intent, default to False.
    return False


def analyze_session(log: SessionLog, expected_tools: List[str]) -> ScenarioResult:
    primary_tool = identify_primary_tool(log.revealed_actions, expected_tools)
    workflow_pattern = analyze_workflow(log.revealed_actions) if log.scenario == "workflow" else None

    alignment = (
        workflow_alignment(log.declared, workflow_pattern)
        if log.scenario == "workflow"
        else declared_alignment(log.declared, primary_tool)
    )

    notes = None
    if log.scenario == "workflow" and workflow_pattern:
        notes = (
            f"Switches: {workflow_pattern.switches}; average block length:"
            f" {workflow_pattern.average_block_length:.2f}"
        )

    return ScenarioResult(
        session_id=log.session_id,
        scenario=log.scenario,
        declared=log.declared,
        primary_tool=primary_tool,
        alignment=alignment,
        workflow_pattern=workflow_pattern,
        notes=notes,
    )


def aggregate_alignment(results: List[ScenarioResult]) -> dict:
    by_scenario: Counter[str] = Counter()
    aligned: Counter[str] = Counter()
    for result in results:
        by_scenario[result.scenario] += 1
        if result.alignment:
            aligned[result.scenario] += 1
    return {
        scenario: {
            "sessions": by_scenario[scenario],
            "aligned": aligned[scenario],
            "alignment_rate": aligned[scenario] / by_scenario[scenario] if by_scenario[scenario] else 0.0,
        }
        for scenario in by_scenario
    }
