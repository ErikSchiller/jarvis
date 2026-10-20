import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import cocomo  # noqa: E402


def test_lab_worked_example():
    e = cocomo.effort(3.0)
    assert round(e, 1) == 7.6
    assert round(cocomo.duration(e), 1) == 5.4


def test_capacity():
    # 4 people × 120+100 min/week... lab example ≈ 205 h ≈ 1.35 PM
    assert round(205 / cocomo.HOURS_PER_PERSON_MONTH, 2) == 1.35
    assert round(cocomo.capacity_pm(4, 3.0, 14), 2) == 1.11
