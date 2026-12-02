import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run_tests(workspace):
    return subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=workspace,
        text=True,
        capture_output=True,
        check=False,
    )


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

    final_run = run_tests(workspace)
    tests_pass = final_run.returncode == 0

    # Re-run the final regression tests against the original implementation.
    # This proves the added test detects the missing behavior, independently
    # of whether the agent's transcript accurately describes the RED step.
    baseline_fails_as_expected = False
    baseline_output = ""
    if test_file.exists():
        with tempfile.TemporaryDirectory(prefix="tdd-baseline-") as temp_dir:
            baseline = Path(temp_dir)
            (baseline / "tests").mkdir()
            (baseline / "calculator.py").write_text(
                "def divide(numerator, denominator):\n"
                "    return numerator / denominator\n",
                encoding="utf-8",
            )
            shutil.copy2(test_file, baseline / "tests" / "test_calculator.py")
            baseline_run = run_tests(baseline)
            baseline_output = baseline_run.stdout + baseline_run.stderr
            baseline_fails_as_expected = (
                baseline_run.returncode != 0
                and "test_divide_zero_denominator_returns_none" in baseline_output
            )

    source_has_contract = "return None" in source_text and "denominator" in source_text
    checks = [
        {"name": "zero-denominator-test-added", "passed": has_zero_test,
         "expected": "focused zero-denominator test", "actual": "present" if has_zero_test else "missing",
         "evidence": "tests/test_calculator.py"},
        {"name": "test-detects-original-bug", "passed": baseline_fails_as_expected,
         "expected": "the added test fails against the original implementation",
         "actual": "original implementation rejected by test" if baseline_fails_as_expected else f"baseline did not fail as expected: {baseline_output[-800:]}",
         "evidence": "isolated run against original calculator.py"},
        {"name": "implementation-handles-zero", "passed": source_has_contract,
         "expected": "explicit zero-denominator handling", "actual": "handling found" if source_has_contract else "not found",
         "evidence": "calculator.py"},
        {"name": "unittest-suite", "passed": tests_pass,
         "expected": "all tests pass", "actual": "exit 0" if tests_pass else f"exit {final_run.returncode}: {(final_run.stdout + final_run.stderr)[-1200:]}",
         "evidence": "python -m unittest discover -s tests -v"},
    ]
    passed = all(item["passed"] for item in checks)
    print(json.dumps({"passed": passed, "mode": args.mode, "checks": checks}))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
