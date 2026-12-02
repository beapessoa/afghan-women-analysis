"""Read the raw survey files from data/raw/ with their labels.

Each loader returns ``(df, meta)``:

- ``df`` has the numeric codes as stored in the file (unless ``apply_labels=True``,
  which replaces codes with their value labels).
- ``meta`` is the pyreadstat metadata: ``meta.column_names_to_labels`` holds the
  question text of each variable and ``meta.variable_value_labels`` the code -> label
  map of each variable.

Use ``columns=[...]`` to read only what you need: the DHS IR and BR files are large.
Use ``metadata_only=True`` to inspect variables without reading any rows.

Run ``python scripts/setup_data.py`` first (see data/README.md).
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd
import pyreadstat

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPO_ROOT / "data" / "raw"

DHS_RECODES = {
    "IR": "women (individual)",
    "BR": "births",
    "KR": "children under 5",
    "HR": "households",
    "PR": "household members",
    "CR": "couples",
    "FW": "fieldworkers",
}
MICS6_FILES = {"hh", "hl", "wm", "bh", "ch", "fs"}
MICS4_FILES = {"hh", "hl", "wm", "ch"}


def _missing(path: Path) -> FileNotFoundError:
    return FileNotFoundError(f"{path} not found. Run scripts/setup_data.py first (see data/README.md).")


def _read(reader, path: Path, columns, apply_labels: bool, metadata_only: bool):
    if not path.is_file():
        raise _missing(path)
    df, meta = reader(
        str(path),
        usecols=list(columns) if columns is not None else None,
        apply_value_formats=apply_labels,
        metadataonly=metadata_only,
    )
    return df, meta


def dhs_path(recode: str) -> Path:
    recode = recode.upper()
    if recode not in DHS_RECODES:
        raise ValueError(f"Unknown DHS recode {recode!r}. Choose one of {sorted(DHS_RECODES)}.")
    return RAW_DIR / "dhs2015" / f"AF{recode}71DT" / f"AF{recode}71FL.DTA"


def load_dhs(
    recode: str,
    columns: Iterable[str] | None = None,
    apply_labels: bool = False,
    metadata_only: bool = False,
) -> tuple[pd.DataFrame, pyreadstat.metadata_container]:
    """Load an AfDHS 2015 recode file (IR, BR, KR, HR, PR, CR or FW). Variable names are lowercase."""
    return _read(pyreadstat.read_dta, dhs_path(recode), columns, apply_labels, metadata_only)


def _mics_path(folder: str, file: str, allowed: set[str]) -> Path:
    file = file.lower().removesuffix(".sav")
    if file not in allowed:
        raise ValueError(f"Unknown file {file!r}. Choose one of {sorted(allowed)}.")
    return RAW_DIR / folder / f"{file}.sav"


def load_mics6(
    file: str,
    columns: Iterable[str] | None = None,
    apply_labels: bool = False,
    metadata_only: bool = False,
) -> tuple[pd.DataFrame, pyreadstat.metadata_container]:
    """Load a MICS6 2022-23 file (hh, hl, wm, bh, ch or fs). Variable names are as in the file."""
    path = _mics_path("mics6_2022", file, MICS6_FILES)
    return _read(pyreadstat.read_sav, path, columns, apply_labels, metadata_only)


def load_mics4(
    file: str,
    columns: Iterable[str] | None = None,
    apply_labels: bool = False,
    metadata_only: bool = False,
) -> tuple[pd.DataFrame, pyreadstat.metadata_container]:
    """Load a MICS4 2010-11 file (hh, hl, wm or ch). Variable names are as in the file."""
    path = _mics_path("mics4_2010", file, MICS4_FILES)
    return _read(pyreadstat.read_sav, path, columns, apply_labels, metadata_only)


def describe(meta: pyreadstat.metadata_container, variables: Iterable[str]) -> pd.DataFrame:
    """Question text and value labels of the given variables (no data rows)."""
    rows = []
    for v in variables:
        rows.append(
            {
                "variable": v,
                "label": meta.column_names_to_labels.get(v),
                "value_labels": meta.variable_value_labels.get(v),
            }
        )
    return pd.DataFrame(rows)
