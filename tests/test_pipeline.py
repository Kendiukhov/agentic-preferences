from pathlib import Path

import agentic_preferences as ap


def test_load_and_analyze(tmp_path: Path):
    sample_path = Path("data/sample_sessions.json")
    sessions = ap.load_sessions(sample_path)

    analysis = ap.analyze_sessions(sessions)
    summary = analysis["summary"]

    assert summary["language"]["aligned"] == 1
    assert summary["library"]["aligned"] == 0
    assert summary["workflow"]["sessions"] == 2
    assert summary["workflow"]["aligned"] == 2  # both workflows align with their declarations

    report_path = tmp_path / "report.md"
    ap.pipeline.save_report(report_path, analysis)
    content = report_path.read_text()
    assert "Agentic Process Preference Test Report" in content
    assert "language-1" in content
