"""Run the JavaScript unit tests (voice helpers) from pytest, so one command runs everything."""
import shutil
import subprocess
from pathlib import Path

import pytest

JS_TESTS = sorted((Path(__file__).parent / "js").glob("*.test.cjs"))


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js not installed")
def test_javascript_unit_tests_pass():
    result = subprocess.run(["node", "--test", *map(str, JS_TESTS)], capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stdout[-2000:] + result.stderr[-2000:]
