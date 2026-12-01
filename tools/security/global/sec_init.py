"""Scaffold the security setup into any repository.

Copies from %LOCALAPPDATA%\\sec-tools\\template into the target directory:
  .github/workflows/codeql.yml
  .github/workflows/security.yml
  .github/dependabot.yml
  SECURITY.md
  tools/security/audit.ps1

Never overwrites a file that already exists. Adds a `security` npm script when a
package.json is present, and the report/secret paths to .gitignore.

    sec-init                 # current directory
    sec-init C:\\path\\repo    # another repo
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
TEMPLATE = TOOLS / "template"

FILES = [
    ".github/workflows/codeql.yml",
    ".github/workflows/security.yml",
    ".github/workflows/dast.yml",
    ".github/dependabot.yml",
    "SECURITY.md",
]

IGNORE_LINES = [".sec-reports/", "tools/security/reports/", "tools/security/bin/",
                "tools/security/global/bin/", "tools/security/global/zap/"]

NPM_SCRIPT = (
    "powershell -NoProfile -ExecutionPolicy Bypass "
    "-File tools/security/audit.ps1"
)


def copy_file(rel: str, dest_root: Path) -> str:
    src = TEMPLATE / rel
    dest = dest_root / rel
    if not src.exists():
        return f"missing template: {rel}"
    if dest.exists():
        return f"kept existing: {rel}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return f"added: {rel}"


def add_npm_script(dest_root: Path) -> str:
    pkg = dest_root / "package.json"
    if not pkg.exists():
        return "no package.json (skipped npm script)"
    try:
        data = json.loads(pkg.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return f"package.json unreadable ({exc})"
    scripts = data.setdefault("scripts", {})
    if "security" in scripts:
        return "npm script already present"
    scripts["security"] = NPM_SCRIPT
    pkg.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return 'added npm script: "security"'


def add_gitignore(dest_root: Path) -> str:
    gi = dest_root / ".gitignore"
    existing = gi.read_text(encoding="utf-8") if gi.exists() else ""
    missing = [line for line in IGNORE_LINES if line not in existing]
    if not missing:
        return ".gitignore already covers reports"
    block = ("\n# security tooling output\n" if existing and not existing.endswith("\n")
             else "\n# security tooling output\n")
    gi.write_text(existing + block + "\n".join(missing) + "\n", encoding="utf-8")
    return f".gitignore += {len(missing)} entr(y/ies)"


def install_audit_script(dest_root: Path) -> str:
    src = TEMPLATE / "audit.ps1"
    dest = dest_root / "tools" / "security" / "audit.ps1"
    if dest.exists():
        return "kept existing: tools/security/audit.ps1"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return "added: tools/security/audit.ps1"


def main() -> int:
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd().resolve()
    if not target.exists():
        print(f"target does not exist: {target}")
        return 1

    print(f"Securing {target}\n")
    for rel in FILES:
        print("  " + copy_file(rel, target))
    print("  " + install_audit_script(target))
    print("  " + add_npm_script(target))
    print("  " + add_gitignore(target))

    print("\nNext:")
    print("  sec-audit          # full scan of this repo")
    print("  git add -A && git commit -m 'chore: security tooling'")
    print("  push to GitHub, then Security -> Code scanning")
    return 0


if __name__ == "__main__":
    sys.exit(main())
