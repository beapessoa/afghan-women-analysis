"""Fail if the repository contains microdata: notebooks with saved outputs or survey data files.

Aggregated CSVs (recipes, prevalence tables) may be committed under config/ and reports/ only.
There they must stay small and must not have identifier columns (case, household, line or
cluster ids), since a table with those is microdata, not an aggregate.

Runs on every push and pull request (.github/workflows/check-data.yml). Run it locally with:

    python scripts/check_repo.py

Standard library only.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

DATA_SUFFIXES = (".zip", ".dta", ".sav", ".sas7bdat", ".dat", ".csv", ".parquet", ".feather", ".xlsx", ".xls")
ALLOWED = {"data/README.md"}

# Aggregated CSVs: only in these folders, with the limits below.
CSV_DIRS = ("config/", "reports/")
CSV_MAX_BYTES = 500_000
CSV_MAX_ROWS = 2_000
ID_COLUMNS = {
    "caseid", "hhid", "hhidx", "hvidx", "v001", "v002", "v003", "hv001", "hv002",
    "hh1", "hh2", "hl1", "ln", "wm1", "wm2", "wm3", "wm4", "id_mulher",
    "cluster", "conglomerado", "psu", "domicilio", "household",
}


def tracked_files() -> list[str]:
    out = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout
    return [f for f in out.splitlines() if f]


def csv_problems(path: str) -> list[str]:
    """Reasons an aggregated CSV looks like microdata (empty list if it looks fine)."""
    if not path.lower().startswith(CSV_DIRS):
        return [f"{path}: CSV files are only allowed under config/ or reports/ (aggregated tables)"]
    found = []
    with open(path, encoding="utf-8", errors="replace") as f:
        header = f.readline()
        rows = sum(1 for _ in f)
    columns = {c.strip().strip('"').lower() for c in header.split(",")}
    ids = sorted(columns & ID_COLUMNS)
    if ids:
        found.append(f"{path}: identifier column(s) {', '.join(ids)}; only aggregated tables may be committed")
    if rows > CSV_MAX_ROWS:
        found.append(f"{path}: {rows} rows (limit {CSV_MAX_ROWS}); an aggregated table should be small")
    size = os.path.getsize(path)
    if size > CSV_MAX_BYTES:
        found.append(f"{path}: {size} bytes (limit {CSV_MAX_BYTES}); an aggregated table should be small")
    return found


def main() -> int:
    problems = []
    for path in tracked_files():
        low = path.lower()
        if path in ALLOWED:
            continue
        if low.startswith("data/"):
            problems.append(f"{path}: files under data/ must not be committed")
        elif low.endswith(".csv"):
            problems.extend(csv_problems(path))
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
    print("OK: no notebook outputs or data files (aggregated CSVs only in config/ and reports/).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
