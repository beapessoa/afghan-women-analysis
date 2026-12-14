"""Fail if the repository contains microdata: notebooks with saved outputs or survey data files.

Runs on every push and pull request (.github/workflows/check-data.yml). Run it locally with:

    python scripts/check_repo.py

Standard library only.
"""

from __future__ import annotations

import json
import subprocess
import sys

DATA_SUFFIXES = (".zip", ".dta", ".sav", ".sas7bdat", ".dat", ".csv", ".parquet", ".feather", ".xlsx", ".xls")
ALLOWED = {"data/README.md"}
# Aggregated tables and configuration may be CSV, but only in these folders: config/ holds the
# item recipes and reports/ holds aggregates (counts, weighted percentages). Nothing with one
# row per person may go there.
CSV_ALLOWED_DIRS = ("config/", "reports/")


def tracked_files() -> list[str]:
    out = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout
    return [f for f in out.splitlines() if f]


def main() -> int:
    problems = []
    for path in tracked_files():
        low = path.lower()
        if path in ALLOWED:
            continue
        if low.startswith("data/"):
            problems.append(f"{path}: files under data/ must not be committed")
        elif low.endswith(".csv") and low.startswith(CSV_ALLOWED_DIRS):
            continue
        elif low.endswith(DATA_SUFFIXES):
            problems.append(f"{path}: data file type must not be committed")
        elif low.endswith(".ipynb"):
            with open(path, encoding="utf-8") as f:
                nb = json.load(f)
            n = sum(len(c.get("outputs", [])) for c in nb.get("cells", []) if c.get("cell_type") == "code")
            if n:
                problems.append(f"{path}: {n} saved output(s); clear outputs before committing")

    if problems:
        print("Possible microdata in the repository:")
        for p in problems:
            print(f"  - {p}")
        print("\nRemove it and see data/README.md. If it was already pushed, tell the team: it must be removed from the history too.")
        return 1
    print("OK: no notebook outputs or data files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
