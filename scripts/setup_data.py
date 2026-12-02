"""Extract the raw survey zips into data/raw/ and check that every expected file is there.

Usage (from the repository root):

    python scripts/setup_data.py \
        --dhs   ~/Downloads/AF_2015_DHS_12022026_930_266989.zip \
        --mics6 ~/Downloads/AFG_2022_MICS6_v01_M.zip \
        --mics4 ~/Downloads/AFG_2010_MICS4_v01_M.zip

Each argument is optional, so you can set up one survey at a time.
Run with no arguments (or --check-only) to only check what is already in data/raw/.

Nothing here is versioned: data/ is ignored by Git.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import sys
import zipfile
from pathlib import Path, PurePosixPath

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPO_ROOT / "data" / "raw"

DHS_DIR = "dhs2015"
MICS6_DIR = "mics6_2022"
MICS4_DIR = "mics4_2010"

DHS_RECODES = ["IR", "BR", "KR", "HR", "PR", "CR", "FW"]

EXPECTED = {
    DHS_DIR: [f"AF{r}71DT/AF{r}71FL.DTA" for r in DHS_RECODES],
    MICS6_DIR: ["hh.sav", "hl.sav", "wm.sav", "bh.sav", "ch.sav", "fs.sav"],
    MICS4_DIR: ["hh.sav", "hl.sav", "wm.sav", "ch.sav"],
}

# SHA-256 of the zips as downloaded (see data/README.md). Used only to warn.
KNOWN_ZIP_SHA256 = {
    "AF_2015_DHS_12022026_930_266989.zip": "7d230dff25d5b1d9e381eda84da02bb68ee406f0dc40e832be7b96efaf55cb4b",
    "AFG_2022_MICS6_v01_M.zip": "725ad77a7d5dae01c099949f2962d3c5b13d1316c30bda5d3a021b6a2f4fce9d",
    "AFG_2010_MICS4_v01_M.zip": "92e0da69a6e654b0c2393a2854325730774b97a42c827cb188127554927e3704",
}

# Files from the MICS zips that are worth keeping next to the data.
MICS_KEEP_SUFFIXES = {".sav", ".rtf", ".txt"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_member(name: str) -> PurePosixPath:
    """Return the member path, refusing absolute paths and '..' (zip slip)."""
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts:
        raise ValueError(f"Unsafe path inside zip: {name!r}")
    return p


def check_zip_hash(zip_path: Path) -> None:
    digest = sha256(zip_path)
    known = KNOWN_ZIP_SHA256.get(zip_path.name)
    if known is None:
        print(f"  sha256 {digest}")
    elif digest == known:
        print("  sha256 matches the reference value")
    else:
        print(f"  WARNING: sha256 {digest} differs from the reference value {known}")


def extract_dhs(zip_path: Path, out_dir: Path) -> None:
    """The DHS zip already has one folder per recode (AFIR71DT/, ...): keep that layout."""
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            member = safe_member(info.filename)
            if info.is_dir():
                continue
            target = out_dir.joinpath(*member.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(z.read(info))


def extract_mics(zip_path: Path, out_dir: Path) -> None:
    """MICS zips contain another zip; write its .sav files (and readme) flat into out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)

    def walk(z: zipfile.ZipFile) -> None:
        for info in z.infolist():
            member = safe_member(info.filename)
            if info.is_dir():
                continue
            if member.suffix.lower() == ".zip":
                with zipfile.ZipFile(io.BytesIO(z.read(info))) as inner:
                    walk(inner)
            elif member.suffix.lower() in MICS_KEEP_SUFFIXES:
                (out_dir / member.name).write_bytes(z.read(info))

    with zipfile.ZipFile(zip_path) as z:
        walk(z)


def check(raw_dir: Path) -> bool:
    ok = True
    for folder, files in EXPECTED.items():
        missing = [f for f in files if not (raw_dir / folder / f).is_file()]
        status = "OK" if not missing else f"missing {len(missing)} of {len(files)}"
        print(f"data/raw/{folder}/: {status}")
        for f in missing:
            print(f"  - {f}")
        ok = ok and not missing
    return ok


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dhs", type=Path, help="AfDHS 2015 zip (AF_2015_DHS_...zip)")
    parser.add_argument("--mics6", type=Path, help="MICS6 2022-23 zip (AFG_2022_MICS6_v01_M.zip)")
    parser.add_argument("--mics4", type=Path, help="MICS4 2010-11 zip (AFG_2010_MICS4_v01_M.zip)")
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR, help="where to extract (default: data/raw)")
    parser.add_argument("--check-only", action="store_true", help="only check data/raw, extract nothing")
    args = parser.parse_args(argv)

    jobs = [
        (args.dhs, DHS_DIR, extract_dhs),
        (args.mics6, MICS6_DIR, extract_mics),
        (args.mics4, MICS4_DIR, extract_mics),
    ]

    if not args.check_only:
        for zip_path, folder, extract in jobs:
            if zip_path is None:
                continue
            zip_path = zip_path.expanduser()
            if not zip_path.is_file():
                print(f"ERROR: {zip_path} not found", file=sys.stderr)
                return 2
            print(f"Extracting {zip_path.name} -> data/raw/{folder}/")
            check_zip_hash(zip_path)
            extract(zip_path, args.raw_dir / folder)

    print()
    if check(args.raw_dir):
        print("\nAll expected files are present.")
        return 0
    print("\nSome files are missing. See data/README.md.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
