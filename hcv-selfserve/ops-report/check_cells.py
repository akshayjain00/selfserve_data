#!/usr/bin/env python3
"""Prove a presentation change did not move a number.

    python3 check_cells.py BEFORE.html AFTER.html

Extracts the text of every table cell (th/td), in page order, ignoring anything
inside an <svg>, and diffs the two lists. Exit 0 and "IDENTICAL" when every cell
matches; otherwise prints the first differences and exits 1. Build both pages
from the same data/ (and the generated-at stamp lives outside the tables).
"""

from __future__ import annotations

import sys
from html.parser import HTMLParser


class Cells(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells: list[str] = []
        self._buf: list[str] | None = None
        self._svg = 0

    def handle_starttag(self, tag, attrs):
        if tag == "svg":
            self._svg += 1
        elif tag in ("td", "th"):
            self._buf = []

    def handle_endtag(self, tag):
        if tag == "svg":
            self._svg -= 1
        elif tag in ("td", "th") and self._buf is not None:
            self.cells.append(" ".join("".join(self._buf).split()))
            self._buf = None

    def handle_data(self, data):
        if self._buf is not None and not self._svg:
            self._buf.append(data)


def cells(path: str) -> list[str]:
    p = Cells()
    p.feed(open(path, encoding="utf-8").read())
    return p.cells


def main() -> int:
    a, b = cells(sys.argv[1]), cells(sys.argv[2])
    if a == b:
        print(f"IDENTICAL: {len(a)} table cells")
        return 0
    print(f"DIFFERENT: {len(a)} cells before, {len(b)} after")
    shown = 0
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y and shown < 10:
            print(f"  cell {i}: {x!r} -> {y!r}")
            shown += 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
