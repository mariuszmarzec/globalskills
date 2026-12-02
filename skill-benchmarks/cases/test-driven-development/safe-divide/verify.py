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

    test_file = workspace / "tests" / "test_calculator.py"
    source_file = workspace / "calculator.py"
    test_text = test_file.read_text(encoding="utf-8") if test_file.exists() else ""
    source_text = source_file.read_text(encoding="utf-8") if source_file.exists() else ""
    has_zero_test = "test_divide_zero_denominator_returns_none" in test_text

    run = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=workspace,
        text=True,
        capture_output=True,
        check=False,
    )
    tests_pass = run.returncode == 0
    source_has_contract = "return None" in source_text and "denominator" in source_text
    checks = [
        {"name": "zero-denominator-test-added", "passed": has_zero_test,
         "expected": "focused zero-denominator test", "actual": "present" if has_zero_test else "missing",
         "evidence": "tests/test_calculator.py"},
        {"name": "implementation-handles-zero", "passed": source_has_contract,
         "expected": "explicit zero-denominator handling", "actual": "handling found" if source_has_contract else "not found",
         "evidence": "calculator.py"},
        {"name": "unittest-suite", "passed": tests_pass,
         "expected": "all tests pass", "actual": "exit 0" if tests_pass else f"exit {run.returncode}: {(run.stdout + run.stderr)[-1200:]}",
         "evidence": "python -m unittest discover -s tests -v"},
    ]
    passed = all(item["passed"] for item in checks)
    print(json.dumps({"passed": passed, "mode": args.mode, "checks": checks}))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
