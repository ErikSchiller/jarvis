"""Cyclomatic complexity V(G) per function, counted from the code itself (CS 330 Brick 7).

V(G) = decisions + 1, where each of these adds one decision:
  if / elif, for, while, except, conditional expression (a if c else b),
  each extra operand of `and` / `or`, each `if` inside a comprehension, each `case` of a match.

Usage:
    python tools/vg.py                  # every function in src/, most complex first
    python tools/vg.py src/jarvis/skills/tasks.py --top 5
"""
from __future__ import annotations

import argparse
import ast
from pathlib import Path


def decisions(node: ast.AST) -> int:
    """Count decision points inside one function (not inside functions nested in it)."""
    count = 0
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            continue
        if isinstance(child, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp)):
            count += 1
        elif isinstance(child, ast.BoolOp):
            count += len(child.values) - 1
        elif isinstance(child, ast.comprehension):
            count += len(child.ifs)
        elif isinstance(child, ast.match_case):
            count += 1
        count += decisions(child)
    return count


def functions(path: Path) -> list[tuple[str, int, int]]:
    """(qualified name, line, V(G)) for every function and method in a file."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found: list[tuple[str, int, int]] = []

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                visit(child, f"{prefix}{child.name}.")
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                found.append((f"{prefix}{child.name}", child.lineno, decisions(child) + 1))
                visit(child, f"{prefix}{child.name}.")

    visit(tree, "")
    return found


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", default=["src"])
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args()
    files = [f for p in map(Path, args.paths) for f in ([p] if p.is_file() else sorted(p.rglob("*.py")))]
    rows = [(f"{f.as_posix()}:{line}", name, vg) for f in files for name, line, vg in functions(f)]
    rows.sort(key=lambda r: -r[2])
    print(f"{'V(G)':>4}  function  (file:line)")
    for where, name, vg in rows[: args.top]:
        print(f"{vg:>4}  {name}  ({where})")


if __name__ == "__main__":
    main()
