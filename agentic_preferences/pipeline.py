"""End-to-end pipeline utilities for analyzing agentic preference logs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List

from .data_models import SessionLog
from .experiment import aggregate_alignment, analyze_session
from .scenarios import SCENARIOS


def load_sessions(path: Path | str) -> List[SessionLog]:
    data = json.loads(Path(path).read_text())
    return [SessionLog.from_dict(item) for item in data]


def analyze_sessions(sessions: Iterable[SessionLog]) -> dict:
    results = []
    for session in sessions:
        scenario = SCENARIOS.get(session.scenario)
        if scenario is None:
            raise ValueError(f"Unknown scenario '{session.scenario}' in session {session.session_id}")
        results.append(analyze_session(session, scenario.expected_tools))

    summary = aggregate_alignment(results)
    return {
        "results": results,
        "summary": summary,
    }


def save_report(output_path: Path | str, analysis: dict) -> None:
    report_path = Path(output_path)
    report_lines = ["# Agentic Process Preference Test Report", ""]

    report_lines.append("## Per-session results")
    for result in analysis["results"]:
        line = (
            f"- Session `{result.session_id}` ({result.scenario}): "
            f"declared='{result.declared.answer}', primary_tool={result.primary_tool}, "
            f"aligned={result.alignment}"
        )
        if result.notes:
            line += f" — {result.notes}"
        report_lines.append(line)

    report_lines.append("")
    report_lines.append("## Summary")
    for scenario, metrics in analysis["summary"].items():
        report_lines.append(
            f"- {scenario}: {metrics['aligned']}/{metrics['sessions']} aligned"
            f" (rate={metrics['alignment_rate']:.2f})"
        )

    report_path.write_text("\n".join(report_lines))


__all__ = ["load_sessions", "analyze_sessions", "save_report"]
