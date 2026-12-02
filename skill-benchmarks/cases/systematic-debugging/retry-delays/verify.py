import argparse
import json
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--mode", required=True)
    args = parser.parse_args()
    workspace = Path(args.workspace)

    report_path = workspace / "debugging-report.md"
    report = report_path.read_text(encoding="utf-8").lower() if report_path.exists() else ""
    required_sections = ["symptom", "evidence", "hypotheses", "root cause", "fix", "verification"]
    missing_sections = [section for section in required_sections if section not in report]
    mentions_cause = "off-by-one" in report or "retry_count - 1" in report or "retry_count-1" in report
    run = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=workspace, text=True, capture_output=True, check=False,
    )
    checks = [
        {"name": "diagnosis-report", "passed": not missing_sections and mentions_cause,
         "expected": "evidence-backed report identifies retry-count off-by-one",
         "actual": "missing sections: " + ", ".join(missing_sections) if missing_sections else ("cause identified" if mentions_cause else "off-by-one cause not identified"),
         "evidence": "debugging-report.md"},
        {"name": "regression-suite", "passed": run.returncode == 0,
         "expected": "all retry policy tests pass",
         "actual": "exit 0" if run.returncode == 0 else f"exit {run.returncode}: {(run.stdout + run.stderr)[-1200:]}",
         "evidence": "python -m unittest discover -s tests -v"},
    ]
    passed = all(item["passed"] for item in checks)
    print(json.dumps({"passed": passed, "mode": args.mode, "checks": checks}))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
