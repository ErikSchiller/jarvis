"""Run the black-box test sheet and turn it into Markdown tables (CS 330 Brick 7).

Reads docs/07-blackbox.csv, runs the pytest test linked to every row, fills in the
`actual` and `status` columns, writes the CSV back, and replaces the tables between
<!-- blackbox:start --> and <!-- blackbox:end --> in docs/07-testing.md.

Usage:
    python tools/blackbox.py            # run, update CSV and docs/07-testing.md
    python tools/blackbox.py --print    # only print the Markdown tables
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "docs" / "07-blackbox.csv"
DOC_PATH = ROOT / "docs" / "07-testing.md"
START, END = "<!-- blackbox:start -->", "<!-- blackbox:end -->"


def run_tests(node_ids: list[str]) -> dict[str, tuple[bool, str]]:
    """Run the given pytest node ids once; return {node id: (passed, failure message)}."""
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.xml"
        subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={report}", *node_ids],
            cwd=ROOT, capture_output=True, text=True,
        )
        results: dict[str, tuple[bool, str]] = {}
        for case in ET.parse(report).getroot().iter("testcase"):
            module = case.get("classname", "").replace(".", "/") + ".py"
            node = f"{module}::{case.get('name')}"
            failure = case.find("failure")
            if failure is None:
                failure = case.find("error")
            results[node] = (failure is None, "" if failure is None else (failure.get("message") or "failed")[:120])
        return results


def to_markdown(rows: list[dict[str, str]]) -> str:
    by_case: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in rows:
        by_case[r["use_case"]].append(r)
    out = []
    for use_case, items in by_case.items():
        out.append(f"#### {use_case} ({items[0]['requirement']})\n")
        out.append("| ID | Input | Partition | Expected | Actual | Status |")
        out.append("|---|---|---|---|---|---|")
        for r in items:
            mark = "✅ Pass" if r["status"] == "Pass" else ("❌ Fail" if r["status"] == "Fail" else "")
            cells = [r["id"], r["input"], r["partition"], r["expected"], r["actual"], mark]
            out.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
        out.append("")
    passed = sum(r["status"] == "Pass" for r in rows)
    out.append(f"**{passed} of {len(rows)} black-box cases pass.** Each row is run by the linked test in `docs/07-blackbox.csv`.")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--print", action="store_true", help="only print the Markdown, don't run or write")
    args = ap.parse_args()

    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())

    if not args.print:
        results = run_tests([r["test"] for r in rows])
        for r in rows:
            passed, message = results.get(r["test"], (False, "test not found"))
            r["actual"] = r["expected"] if passed else message
            r["status"] = "Pass" if passed else "Fail"
        with CSV_PATH.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    md = to_markdown(rows)
    if args.print or not DOC_PATH.exists():
        print(md)
        return
    doc = DOC_PATH.read_text(encoding="utf-8")
    if START in doc and END in doc:
        head, rest = doc.split(START, 1)
        _, tail = rest.split(END, 1)
        DOC_PATH.write_text(f"{head}{START}\n{md}\n{END}{tail}", encoding="utf-8")
    passed = sum(r["status"] == "Pass" for r in rows)
    print(f"{passed}/{len(rows)} black-box cases pass — CSV and {DOC_PATH.name} updated.")


if __name__ == "__main__":
    main()
