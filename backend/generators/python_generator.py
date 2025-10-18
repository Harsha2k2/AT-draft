"""Small Python test generator for the MVP.

This generator uses simple heuristics to create a few useful pytest tests for
well-known function names and otherwise emits safe existence tests.
"""
from typing import Tuple
import ast


def generate_tests_from_code(code: str) -> Tuple[str, int]:
    """Return (test_code, tests_generated_count).

    The generated tests import from `code_under_test` (the runner writes the
    submitted source to that module name).
    """
    tree = ast.parse(code)
    top_level_funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef)]

    lines = ["import pytest", "from code_under_test import *", ""]
    count = 0

    for fn in top_level_funcs:
        name = fn.name
        lname = name.lower()
        args = fn.args.args if fn.args else []

        if "add" in lname and len(args) >= 2:
            lines.append(f"def test_{name}_basic():\n    assert {name}(1, 2) == 3\n    assert {name}(0, 0) == 0")
            count += 1
            continue

        if "factorial" in lname or "fact" in lname:
            lines.append(f"def test_{name}_basic():\n    assert {name}(0) == 1\n    assert {name}(5) == 120")
            count += 1
            continue

        # safe existence test for unknown functions
        lines.append(
            f"def test_{name}_defined():\n    mod = __import__('code_under_test')\n    assert hasattr(mod, '{name}')"
        )
        count += 1

    if count == 0:
        # no top-level functions found: emit a harmless placeholder test
        lines.append("def test_placeholder():\n    assert True")
        count = 1

    test_code = "\n\n".join(lines) + "\n"
    return test_code, count
