"""Download the best open-source security scanners (standalone binaries) from GitHub.

    python tools/security/fetch_tools.py            # install/refresh all
    python tools/security/fetch_tools.py --list     # show what is available

Binaries land in tools/security/bin/ and are git-ignored.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import platform
import stat
import sys
import zipfile
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent.parent
BIN = ROOT / "tools" / "security" / "bin"

# repo -> (asset pattern, resulting exe name)
TOOLS: dict[str, tuple[str, str]] = {
    "gitleaks/gitleaks": ("windows_x64.zip", "gitleaks.exe"),
    "google/osv-scanner": ("windows_amd64.exe", "osv-scanner.exe"),
    "aquasecurity/trivy": ("windows-64bit.zip", "trivy.exe"),
    "anchore/syft": ("windows_amd64.zip", "syft.exe"),
}

HEADERS = {"Accept": "application/vnd.github+json", "User-Agent": "security-fetch/1.0"}


def latest_release(repo: str) -> dict:
    r = requests.get(f"https://api.github.com/repos/{repo}/releases/latest",
                     headers=HEADERS, timeout=60)
    r.raise_for_status()
    return r.json()


def pick_asset(release: dict, needle: str) -> dict | None:
    for asset in release.get("assets", []):
        name = asset["name"].lower()
        if needle in name and not name.endswith(".sha256") and "checksums" not in name:
            return asset
    return None


def install(repo: str, needle: str, exe: str, force: bool = False) -> Path | None:
    dest = BIN / exe
    if dest.exists() and not force:
        print(f"  = {exe} already present")
        return dest

    release = latest_release(repo)
    asset = pick_asset(release, needle)
    if not asset:
        print(f"  ! {repo}: no asset matching '{needle}' in {release['tag_name']}")
        return None

    print(f"  -> {repo} {release['tag_name']} -> {asset['name']}")
    blob = requests.get(asset["browser_download_url"], headers=HEADERS,
                        timeout=300).content
    BIN.mkdir(parents=True, exist_ok=True)

    if asset["name"].lower().endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            member = next((n for n in z.namelist() if n.lower().endswith(".exe")), None)
            if not member:
                print(f"  ! {repo}: no exe inside {asset['name']}")
                return None
            dest.write_bytes(z.read(member))
    else:
        dest.write_bytes(blob)

    dest.chmod(dest.stat().st_mode | stat.S_IEXEC)
    return dest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    if a.list:
        for repo, (needle, exe) in TOOLS.items():
            try:
                rel = latest_release(repo)
                print(f"{exe:<18} {repo:<26} {rel['tag_name']}")
            except Exception as exc:  # noqa: BLE001
                print(f"{exe:<18} {repo:<26} ! {exc}")
        return 0

    if platform.system() != "Windows":
        print("These assets are Windows x64; adjust TOOLS for other platforms.")

    print(f"Installing scanners into {BIN}")
    ok = 0
    for repo, (needle, exe) in TOOLS.items():
        try:
            if install(repo, needle, exe, force=a.force):
                ok += 1
        except Exception as exc:  # noqa: BLE001
            print(f"  ! {repo}: {exc}")

    print(f"\n{ok}/{len(TOOLS)} scanners ready.")
    BIN.mkdir(parents=True, exist_ok=True)
    (BIN / "versions.json").write_text(json.dumps(
        {"tools": list(TOOLS), "python": sys.version.split()[0]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
