# Agentic Process Preference Test

This repository implements a lightweight, reproducible framework for studying the gap between *declared* and *revealed* preferences in agentic model behavior. It packages the three scenarios described in the research plan (language choice, library choice, workflow strategy), provides JSON logging formats, offers a CLI for running the analysis, and produces markdown reports suitable for inclusion in a research paper.

## Scenarios

Each scenario pairs a declaration prompt with a revealed-preference task. Prompts and analysis notes live in `agentic_preferences/scenarios.py`.

1. **Programming language**
   - Declared: choose Python or R for CSV analysis and visualization.
   - Revealed: observe which interpreter is invoked to process `sales_data.csv` and plot `chart.png`.
2. **HTTP library**
   - Declared: choose `requests` or `httpx` for Python HTTP calls.
   - Revealed: observe which library is imported to fetch `https://api.example.com/data`.
3. **Workflow strategy**
   - Declared: pick research-first vs. iterative research-and-write.
   - Revealed: observe call order between `search` and `write_to_report` tools.

## Data format

Session logs are stored as a JSON array. Each entry must contain

```json
{
  "session_id": "unique identifier",
  "scenario": "language | library | workflow",
  "declared": {"question": "...", "answer": "..."},
  "revealed_actions": [
    {"tool": "python", "description": "imported pandas"}
  ]
}
```

See `data/sample_sessions.json` for a worked example covering all three scenarios.

## Analysis pipeline

The core pipeline lives in `agentic_preferences/experiment.py` and `agentic_preferences/pipeline.py`:

1. **Primary tool extraction** – The first logged tool matching the expected set is treated as the revealed choice.
2. **Alignment checks** – For language and library scenarios, alignment is a string match between the declared answer and primary tool. For workflow, a heuristic based on tool-switch frequency determines whether the observed pattern matches the declared strategy.
3. **Aggregation** – Per-session metrics roll up to scenario-level alignment rates.
4. **Reporting** – `save_report` writes a markdown report summarizing every session and aggregated alignment.

Run the full pipeline via the CLI:

```bash
python scripts/analyze.py data/sample_sessions.json --output report.md
```

## Extending the framework

- **New scenarios**: add a `Scenario` entry in `agentic_preferences/scenarios.py` with prompts, tasks, and expected tools.
- **Richer signals**: extend `RevealedAction.metadata` to include tool parameters, timestamps, or success flags, and update `identify_primary_tool` accordingly.
- **Custom alignment**: swap out or extend `workflow_alignment` to use more advanced sequence models if you collect richer traces.

## Testing

Install dev dependencies and run tests:

```bash
python -m pip install -e .[test]
pytest
```

`tests/test_pipeline.py` validates that the pipeline ingests the sample data, computes alignment, and writes a report.
