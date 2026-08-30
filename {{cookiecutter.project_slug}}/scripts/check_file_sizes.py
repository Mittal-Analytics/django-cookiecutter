#!/usr/bin/env python3
"""Reject generated project source files over the hard 500-line boundary."""

from pathlib import Path

SKIP_PARTS = {".venv", "migrations", "node_modules", "var"}
SUFFIXES = {".py", ".html", ".css", ".js"}
violations = []
for path in Path.cwd().rglob("*"):
    if not path.is_file() or path.suffix not in SUFFIXES:
        continue
    if SKIP_PARTS.intersection(path.parts):
        continue
    lines = sum(1 for _ in path.open(encoding="utf-8", errors="replace"))
    if lines > 500:
        violations.append((path, lines))
for path, lines in violations:
    print(f"REJECT {lines:4d} {path}")
if violations:
    raise SystemExit("Generated source files must stay below 500 lines.")
print("File-size check passed.")
