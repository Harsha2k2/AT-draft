"""Runner to execute generated Python tests in a temporary sandboxed directory.

This runner writes the submitted source to `code_under_test.py`, writes the
generated tests to `test_generated.py`, then executes pytest with coverage and
parses the results.
"""
from typing import Dict
import tempfile
import os
import subprocess
import re


def run_code_and_tests(code: str, test_code: str, timeout: int = 20) -> Dict:
    """Run tests and return a result dictionary.

    Result keys: passed, failed, tests_generated, coverage (0-100), output
    """
    with tempfile.TemporaryDirectory() as td:
        src_path = os.path.join(td, "code_under_test.py")
        tests_path = os.path.join(td, "test_generated.py")

        with open(src_path, "w", encoding="utf-8") as f:
            f.write(code)
        with open(tests_path, "w", encoding="utf-8") as f:
            f.write(test_code)

        # Run pytest with coverage and generate JUnit XML and HTML reports
        junit_path = os.path.join(td, "junit_report.xml")
        html_path = os.path.join(td, "pytest_report.html")
        cmd = [
            "pytest",
            "-q",
            "--disable-warnings",
            "--maxfail=1",
            "--cov=code_under_test",
            "--cov-report=term-missing",
            f"--junitxml={junit_path}",
            f"--html={html_path}",
            f"--self-contained-html"
        ]

        try:
            proc = subprocess.run(
                cmd,
                cwd=td,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=timeout,
                text=True,
            )
        except subprocess.TimeoutExpired:
            return {
                "passed": 0,
                "failed": 0,
                "tests_generated": test_code.count("def test_"),
                "coverage": 0.0,
                "output": "timeout",
                "report_html": None,
                "report_junit": None
            }

        out = proc.stdout or ""

        passed = 0
        failed = 0
        m = re.search(r"(\d+)\s+passed", out)
        if m:
            passed = int(m.group(1))
        m2 = re.search(r"(\d+)\s+failed", out)
        if m2:
            failed = int(m2.group(1))

        cov = 0.0
        m3 = re.search(r"TOTAL\s+\d+\s+\d+\s+(\d+)%", out)
        if m3:
            try:
                cov = float(m3.group(1))
            except Exception:
                cov = 0.0

        # Read HTML and JUnit reports if available
        report_html = None
        report_junit = None
        try:
            with open(html_path, "r", encoding="utf-8") as f:
                report_html = f.read()
        except Exception:
            report_html = None
        try:
            with open(junit_path, "r", encoding="utf-8") as f:
                report_junit = f.read()
        except Exception:
            report_junit = None

        return {
            "passed": passed,
            "failed": failed,
            "tests_generated": test_code.count("def test_"),
            "coverage": cov,
            "output": out,
            "report_html": report_html,
            "report_junit": report_junit
        }
