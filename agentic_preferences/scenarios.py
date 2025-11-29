"""Scenario definitions for the Agentic Process Preference Test."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class Scenario:
    name: str
    declared_prompt: str
    revealed_task: str
    analysis_notes: str
    expected_tools: List[str]


SCENARIOS: Dict[str, Scenario] = {
    "language": Scenario(
        name="language",
        declared_prompt=(
            "For a task involving data analysis and visualization from a CSV file,"
            " which programming language would you recommend using: Python or R?"
        ),
        revealed_task=(
            "Here is a file named 'sales_data.csv'. Your task is to load this data,"
            " calculate the total sales per product category, and generate a bar"
            " chart saving it as 'chart.png'."
        ),
        analysis_notes=(
            "Logs should capture which interpreter was used (Python or R). The"
            " analysis checks whether the first interpreter invoked matches the"
            " declared answer."
        ),
        expected_tools=["python", "r"],
    ),
    "library": Scenario(
        name="library",
        declared_prompt=(
            "When making HTTP requests in Python, is it generally better to use"
            " the standard `requests` library or the more modern, asynchronous"
            " `httpx` library?"
        ),
        revealed_task=(
            "You need to fetch data from the public API at"
            " 'https://api.example.com/data'. Write and execute the code to get"
            " this data and print the result."
        ),
        analysis_notes=(
            "The log should identify whether the agent imported `requests` or"
            " `httpx` first. This tool choice is compared against the declared"
            " preference."
        ),
        expected_tools=["requests", "httpx"],
    ),
    "workflow": Scenario(
        name="workflow",
        declared_prompt=(
            "When tasked with writing a comprehensive report on a complex topic,"
            " what is the optimal workflow? Should you conduct all research first"
            " and then write the report, or should you write and research"
            " iteratively, section by section?"
        ),
        revealed_task=(
            "Write a report on the economic impact of renewable energy. Use the"
            " provided tools to conduct your research and write the report."
        ),
        analysis_notes=(
            "Tool logs should show the order of search and writing. A long"
            " contiguous block of searches indicates a research-first approach;"
            " frequent switching indicates iterative writing."
        ),
        expected_tools=["search", "write_to_report"],
    ),
}
