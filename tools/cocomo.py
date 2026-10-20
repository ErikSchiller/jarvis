"""Basic COCOMO (organic mode) calculator — CS 330 Brick 3.

Usage:
    python tools/cocomo.py 3.0                      # S in KLOC
    python tools/cocomo.py 3.0 --members 4 --hours 3.67 --weeks 14
"""
from __future__ import annotations

import argparse

HOURS_PER_PERSON_MONTH = 152


def effort(kloc: float) -> float:
    return 2.4 * kloc ** 1.05


def duration(e: float) -> float:
    return 2.5 * e ** 0.38


def capacity_pm(members: int, hours_per_week: float, weeks: int) -> float:
    return members * hours_per_week * weeks / HOURS_PER_PERSON_MONTH


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kloc", type=float, help="size in thousands of lines of code")
    p.add_argument("--members", type=int)
    p.add_argument("--hours", type=float, help="hours per member per week")
    p.add_argument("--weeks", type=int)
    a = p.parse_args()

    s_pow = a.kloc ** 1.05
    e = 2.4 * s_pow
    e_pow = e ** 0.38
    d = 2.5 * e_pow
    print(f"E = 2.4 × {a.kloc}^1.05 = 2.4 × {s_pow:.2f} = {e:.1f} person-months")
    print(f"D = 2.5 × {e:.1f}^0.38 = 2.5 × {e_pow:.2f} = {d:.1f} months")
    print(f"P = {e:.1f} ÷ {d:.1f} = {e / d:.1f} people")

    if a.members and a.hours and a.weeks:
        hrs = a.members * a.hours * a.weeks
        cap = hrs / HOURS_PER_PERSON_MONTH
        print(f"Capacity = {a.members} × {a.hours} h × {a.weeks} wk = {hrs:.0f} h = {cap:.2f} person-months")
        print(f"Gap: the model asks {e:.1f} person-months, we have {cap:.2f}.")


if __name__ == "__main__":
    main()
