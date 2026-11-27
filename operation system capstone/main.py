from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from os_simulator.reporting import render_report
from os_simulator.simulation import run_simulation


ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT = ROOT / "config" / "sample.json"
TEST_CASES = (
    ("CPU scheduling", "checks waiting-time metrics, idle time and invalid bursts"),
    ("Memory allocation", "compares fit strategies and oversized requests"),
    ("Deadlock avoidance", "checks safe and unsafe resource states"),
    ("Disk scheduling", "checks movement, empty queues and invalid tracks"),
    ("Integration", "runs all modules together and checks missing input sections"),
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Integrated operating-system resource-management simulator."
    )
    parser.add_argument("--input", type=Path, help="Path to a simulation JSON file.")
    parser.add_argument("--output", type=Path, help="Write the report to this file.")
    parser.add_argument(
        "--format", choices=("text", "json"), default="text", help="Report format."
    )
    parser.add_argument(
        "--menu", action="store_true", help="Open the interactive console menu."
    )
    return parser


def load_config(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as source:
        config = json.load(source)
    if not isinstance(config, dict):
        raise ValueError("The input file must contain a JSON object.")
    return config


def execute(input_path: Path, output_path: Path | None, report_format: str) -> int:
    result = run_simulation(load_config(input_path))
    if report_format == "json":
        report = json.dumps(result, indent=2) + "\n"
    else:
        report = render_report(result)

    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(report, encoding="utf-8")
        print("Report written to {}".format(output_path))
    else:
        print(report, end="")
    return 0


def show_test_cases() -> None:
    print("\nAutomated Test Cases")
    print("--------------------")
    for number, (name, description) in enumerate(TEST_CASES, start=1):
        print("{}. {}: {}".format(number, name, description))


def run_test_suite() -> int:
    print("\nRunning the automated test suite...\n")
    completed = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=ROOT,
        check=False,
    )
    if completed.returncode == 0:
        print("\nAll test cases passed.")
    else:
        print("\nSome test cases failed. See the messages above.")
    return completed.returncode


def run_menu() -> int:
    while True:
        print(
            "\nOS Resource Management Simulator\n"
            "1. Run all modules with sample data\n"
            "2. Show test cases\n"
            "3. Run automated test cases\n"
            "4. Run all modules with a custom JSON file\n"
            "5. Exit"
        )
        try:
            choice = input("Select an option: ").strip()
        except EOFError:
            print()
            return 0

        if choice == "1":
            action = "sample"
        elif choice == "2":
            show_test_cases()
            continue
        elif choice == "3":
            run_test_suite()
            continue
        elif choice == "4":
            action = "custom"
        elif choice == "5":
            print("Goodbye.")
            return 0
        else:
            print("Invalid choice. Enter a number from 1 to 5.")
            continue

        try:
            if action == "sample":
                execute(DEFAULT_INPUT, None, "text")
            elif action == "custom":
                try:
                    input_path = Path(input("Input JSON path: ").strip()).expanduser()
                except EOFError:
                    print("\nReturning to menu.")
                    continue
                execute(input_path, None, "text")
        except (OSError, json.JSONDecodeError, ValueError) as error:
            print("Error: {}".format(error), file=sys.stderr)


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.menu or args.input is None:
            return run_menu()
        return execute(args.input, args.output, args.format)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print("Error: {}".format(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
