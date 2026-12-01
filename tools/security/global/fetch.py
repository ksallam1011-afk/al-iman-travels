"""Download / refresh the security scanner binaries into the global bin dir.

    sec-fetch            # install or update everything
    sec-fetch --list     # show available versions
"""
from __future__ import annotations

import argparse
import io
import json
import platform
import stat
import sys
import zipfile
from pathlib import Path

import requests

TOOLS_DIR = Path(__file__).resolve().parent
BIN = TOOLS_DIR / "bin"

TOOLS: dict[str, tuple[str, str]] = {
    "gitleaks/gitleaks": ("windows_x64.zip", "gitleaks.exe"),
    "google/osv-scanner": ("windows_amd64.exe", "osv-scanner.exe"),
    "aquasecurity/trivy": ("windows-64bit.zip", "trivy.exe"),
    "anchore/syft": ("windows_amd64.zip", "syft.exe"),
}

ZAP_REPO = "zaproxy/zaproxy"
ZAP_DIR = BIN.parent / "zap"

HEADERS = {"Accept": "application/vnd.github+json", "User-Agent": "sec-fetch/1.0"}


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
        print(f"  ! {repo}: no windows asset matching '{needle}'")
        return None

    print(f"  + {repo} {release['tag_name']} -> {asset['name']}")
    blob = requests.get(asset["browser_download_url"], headers=HEADERS,
                        timeout=300).content
    BIN.mkdir(parents=True, exist_ok=True)

    if asset["name"].lower().endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            member = next((n for n in z.namelist() if n.lower().endswith(".exe")), None)
            if not member:
                print(f"  ! no exe inside {asset['name']}")
                return None
            dest.write_bytes(z.read(member))
    else:
        dest.write_bytes(blob)

    dest.chmod(dest.stat().st_mode | stat.S_IEXEC)
    return dest


def install_zap(force: bool = False) -> Path | None:
    """Download OWASP ZAP (cross-platform build, needs Java 17+)."""
    if ZAP_DIR.exists():
        existing = next(iter(ZAP_DIR.rglob("zap.bat")), None)
        if existing and not force:
            print(f"  = ZAP already present ({existing.parent.name})")
            return existing

    release = latest_release(ZAP_REPO)
    asset = pick_asset(release, "crossplatform.zip")
    if not asset:
        print(f"  ! {ZAP_REPO}: no crossplatform asset in {release['tag_name']}")
        return None

    print(f"  + {ZAP_REPO} {release['tag_name']} -> {asset['name']} "
          f"({asset['size'] / 1e6:.0f} MB)")
    blob = requests.get(asset["browser_download_url"], headers=HEADERS,
                        timeout=1800).content
    ZAP_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        z.extractall(ZAP_DIR)

    bat = next(iter(ZAP_DIR.rglob("zap.bat")), None)
    print(f"    -> {bat}" if bat else "    ! zap.bat not found after extract")
    return bat


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--skip-zap", action="store_true", help="do not fetch OWASP ZAP")
    a = ap.parse_args()

    if a.list:
        for repo, (needle, exe) in TOOLS.items():
            try:
                print(f"{exe:<16} {repo:<24} {latest_release(repo)['tag_name']}")
            except Exception as exc:  # noqa: BLE001
                print(f"{exe:<16} {repo:<24} ! {exc}")
        try:
            print(f"{'zap.bat':<16} {ZAP_REPO:<24} {latest_release(ZAP_REPO)['tag_name']}")
        except Exception as exc:  # noqa: BLE001
            print(f"{'zap.bat':<16} {ZAP_REPO:<24} ! {exc}")
        return 0

    if platform.system() != "Windows":
        print("Assets target Windows x64; edit TOOLS for other platforms.")

    print(f"Installing scanners into {BIN}")
    ok = 0
    for repo, (needle, exe) in TOOLS.items():
        try:
            if install(repo, needle, exe, force=a.force):
                ok += 1
        except Exception as exc:  # noqa: BLE001
            print(f"  ! {repo}: {exc}")

    if not a.skip_zap:
        try:
            if install_zap(force=a.force):
                ok += 1
        except Exception as exc:  # noqa: BLE001
            print(f"  ! {ZAP_REPO}: {exc}")

    BIN.mkdir(parents=True, exist_ok=True)
    (BIN / "versions.json").write_text(json.dumps(
        {"installed": ok, "total": len(TOOLS), "python": sys.version.split()[0]},
        indent=2), encoding="utf-8")
    print(f"\n{ok}/{len(TOOLS)} scanners ready in {BIN}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
