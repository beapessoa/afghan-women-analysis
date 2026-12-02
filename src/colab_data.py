"""Get the three survey zips inside Google Colab and extract them.

Usage in a Colab notebook, after cloning the repository and ``%cd`` into it:

    from src.colab_data import get_zips, extract
    zips = get_zips()   # tries the Drive API, then mounting Drive, then asks for an upload
    extract(zips)       # runs scripts/setup_data.py

The zips are found by file name, so they can be anywhere in your Drive or in a folder
shared with you; nobody needs to type paths. The MICS zips must be your own copies
(MICS terms), so only files you own are used for them.

The zips go to the runtime's temporary disk (/content/zips) and disappear when the
runtime is deleted. Nothing here works outside Colab.
"""

from __future__ import annotations

import glob
import io
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEST = Path("/content/zips")
MOUNT = Path("/content/drive")

# key -> (file name stem, must be owned by you)
ZIPS = {
    "dhs": ("AF_2015_DHS_12022026_930_266989", False),
    "mics6": ("AFG_2022_MICS6_v01_M", True),
    "mics4": ("AFG_2010_MICS4_v01_M", True),
}
METHODS = {
    "auto": ["cache", "api", "mount", "upload"],
    "api": ["cache", "api"],
    "mount": ["cache", "mount"],
    "upload": ["cache", "upload"],
}


def _first_line(e: Exception) -> str:
    text = str(e).strip().splitlines()
    return f"{type(e).__name__}: {text[0] if text else ''}"


def _from_cache(keys: list[str]) -> dict[str, str]:
    """Zips already fetched in this runtime (a rerun should not download or upload again)."""
    found = {}
    for key in keys:
        hits = sorted(DEST.glob(f"{ZIPS[key][0]}*.zip"))
        if hits:
            found[key] = str(hits[0])
    return found


def _drive_service():
    from google.colab import auth
    from googleapiclient.discovery import build

    auth.authenticate_user()
    return build("drive", "v3", cache_discovery=False)


def _download(service, file_id: str, target: Path) -> None:
    from googleapiclient.http import MediaIoBaseDownload

    request = service.files().get_media(fileId=file_id)
    with io.FileIO(target, "wb") as fh:
        downloader = MediaIoBaseDownload(fh, request, chunksize=16 * 1024 * 1024)
        done = False
        while not done:
            _, done = downloader.next_chunk()


def _from_api(keys: list[str]) -> dict[str, str]:
    """Log in with your Google account and download the zips by name (no mount needed)."""
    service = _drive_service()
    DEST.mkdir(parents=True, exist_ok=True)
    found = {}
    for key in keys:
        stem, own = ZIPS[key]
        q = f"name contains '{stem}' and name contains '.zip' and trashed = false"
        if own:
            q += " and 'me' in owners"
        files = service.files().list(q=q, fields="files(id, name)", pageSize=10).execute().get("files", [])
        if not files:
            print(f"  {stem}.zip: not found in your Drive" + (" (it must be your own copy)" if own else ""))
            continue
        target = DEST / f"{stem}.zip"
        print(f"  downloading {files[0]['name']} ...")
        _download(service, files[0]["id"], target)
        found[key] = str(target)
    return found


def _from_mount(keys: list[str]) -> dict[str, str]:
    """Mount Drive and look for the zips by name anywhere in My Drive."""
    from google.colab import drive

    drive.mount(str(MOUNT))
    found = {}
    for key in keys:
        hits = sorted(glob.glob(str(MOUNT / "MyDrive" / "**" / f"{ZIPS[key][0]}*.zip"), recursive=True))
        if hits:
            found[key] = hits[0]
    return found


def _from_upload(keys: list[str]) -> dict[str, str]:
    """Ask you to pick the zips from your computer."""
    from google.colab import files

    DEST.mkdir(parents=True, exist_ok=True)
    print("Choose these zips from your computer (you can select them together):")
    for key in keys:
        print(f"  {ZIPS[key][0]}.zip")
    cwd = os.getcwd()
    os.chdir(DEST)
    try:
        files.upload()
    finally:
        os.chdir(cwd)
    return _from_cache(keys)


_FETCHERS = {"cache": _from_cache, "api": _from_api, "mount": _from_mount, "upload": _from_upload}
_LABELS = {"cache": "already in this runtime", "api": "Google Drive (API)",
           "mount": "Google Drive (mount)", "upload": "upload"}


def get_zips(method: str = "auto") -> dict[str, str]:
    """Return {"dhs": path, "mics6": path, "mics4": path}.

    method: "auto" (Drive API, then Drive mount, then upload), "api", "mount" or "upload".
    """
    if method not in METHODS:
        raise ValueError(f"method must be one of {sorted(METHODS)}")
    found: dict[str, str] = {}
    for step in METHODS[method]:
        missing = [k for k in ZIPS if k not in found]
        if not missing:
            break
        if step != "cache":
            print(f"Trying {_LABELS[step]}...")
        try:
            got = _FETCHERS[step](missing)
        except Exception as e:  # noqa: BLE001 - any failure moves on to the next method
            print(f"  {_LABELS[step]} did not work ({_first_line(e)})")
            continue
        for key, path in got.items():
            print(f"  OK  {Path(path).name}  ({_LABELS[step]})")
        found.update(got)

    missing = [k for k in ZIPS if k not in found]
    if missing:
        names = ", ".join(f"{ZIPS[k][0]}.zip" for k in missing)
        raise FileNotFoundError(
            f"Could not get: {names}. Check the one-time setup in the README "
            "(the DHS folder shared with you, your own MICS zips in your Drive), "
            'or run get_zips("upload").'
        )
    return found


def extract(zips: dict[str, str]) -> None:
    """Extract the zips into data/raw/ with scripts/setup_data.py and check the files."""
    cmd = [sys.executable, str(REPO_ROOT / "scripts" / "setup_data.py"),
           "--dhs", zips["dhs"], "--mics6", zips["mics6"], "--mics4", zips["mics4"]]
    subprocess.run(cmd, check=True, cwd=REPO_ROOT)
