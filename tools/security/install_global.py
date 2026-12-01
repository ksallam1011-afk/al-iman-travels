"""Install the global security layer (Windows).

Makes every repo on this machine protected:

  1. %LOCALAPPDATA%\\sec-tools\\bin       scanners on PATH      -> sec-fetch
  2. %LOCALAPPDATA%\\sec-tools\\template  CI files to copy      -> sec-init
  3. %USERPROFILE%\\.git-hooks            gitleaks pre-commit   (all repos)
  4. ~/.config/opencode/AGENTS.md         rule: init+audit every project

    python tools/security/install_global.py
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC_GLOBAL = Path(__file__).resolve().parent / "global"
SRC_BIN = ROOT / "tools" / "security" / "bin"

SEC = Path(os.environ["LOCALAPPDATA"]) / "sec-tools"
BIN = SEC / "bin"
TEMPLATE = SEC / "template"
HOOKS = Path(os.environ["USERPROFILE"]) / ".git-hooks"
AGENTS = Path(os.environ["USERPROFILE"]) / ".config" / "opencode" / "AGENTS.md"

AGENTS_RULE = """
## الأمان — إلزامي في كل مشروع

- **أول أمر في أي مشروع جديد** (قبل كتابة كود): شغّل `sec-init` في جذر المشروع.
  يضيف CodeQL + Semgrep + Gitleaks + OSV + Trivy + Dependabot + SECURITY.md.
- بعد أي تعديل في التبعيات أو مدخلات المستخدم أو المصادقة: `sec-audit -Fast`.
- قبل أي commit مهم: `sec-audit`.
- ممنوع كتابة أي مفتاح/توكن في الكود أو في `.env` متتبَّع؛ استخدم متغيرات البيئة فقط.
- أي CVE في تبعية تُشحن للمستخدم = حرجة: أصلحها أو اقترح بديلاً.
- لا تعطّل `core.hooksPath` ولا تتجاوز الفحص بـ `--no-verify` إلا بطلب صريح من المستخدم.
"""


def ensure_dirs() -> None:
    for d in (BIN, TEMPLATE, HOOKS):
        d.mkdir(parents=True, exist_ok=True)
    (TEMPLATE / ".github" / "workflows").mkdir(parents=True, exist_ok=True)


def copy_binaries() -> list[str]:
    done = []
    if not SRC_BIN.exists():
        return ["no local binaries to copy (run sec-fetch)"]
    for exe in SRC_BIN.glob("*.exe"):
        dest = BIN / exe.name
        if not dest.exists():
            shutil.copy2(exe, dest)
            done.append(exe.name)
        else:
            done.append(f"{exe.name} (kept)")
    return done


def copy_template() -> list[str]:
    pairs = {
        ROOT / ".github" / "workflows" / "codeql.yml": TEMPLATE / ".github" / "workflows" / "codeql.yml",
        ROOT / ".github" / "workflows" / "security.yml": TEMPLATE / ".github" / "workflows" / "security.yml",
        ROOT / ".github" / "workflows" / "dast.yml": TEMPLATE / ".github" / "workflows" / "dast.yml",
        ROOT / ".github" / "dependabot.yml": TEMPLATE / ".github" / "dependabot.yml",
        ROOT / "SECURITY.md": TEMPLATE / "SECURITY.md",
        SRC_GLOBAL / "audit.ps1": TEMPLATE / "audit.ps1",
        SRC_GLOBAL / "sec_init.py": SEC / "sec-init.py",
        SRC_GLOBAL / "fetch.py": SEC / "fetch.py",
        SRC_GLOBAL / "dast.py": SEC / "dast.py",
        SRC_GLOBAL / "pre-commit": HOOKS / "pre-commit",
    }
    out = []
    for src, dest in pairs.items():
        if not src.exists():
            out.append(f"missing: {src}")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        out.append(f"{dest}")
    return out


def write_shims() -> list[str]:
    shims = {
        "sec-init.cmd": '@echo off\r\npython "%LOCALAPPDATA%\\sec-tools\\sec-init.py" %*\r\n',
        "sec-fetch.cmd": '@echo off\r\npython "%LOCALAPPDATA%\\sec-tools\\fetch.py" %*\r\n',
        "sec-dast.cmd": ('@echo off\r\nset PYTHONIOENCODING=utf-8\r\nchcp 65001 >nul\r\n'
                         'python "%LOCALAPPDATA%\\sec-tools\\dast.py" %*\r\n'),
        "sec-audit.cmd": ('@echo off\r\npowershell -NoProfile -ExecutionPolicy Bypass '
                          '-File "%LOCALAPPDATA%\\sec-tools\\template\\audit.ps1" %*\r\n'),
    }
    out = []
    for name, body in shims.items():
        p = BIN / name
        p.write_text(body, encoding="utf-8", newline="")
        out.append(str(p))
    return out


def add_to_path() -> list[str]:
    scripts = Path(sys.executable).parent / "Scripts"
    wanted = [str(BIN), str(scripts)]
    current = os.environ.get("PATH", "")
    user_path = subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "[Environment]::GetEnvironmentVariable('Path','User')"],
        capture_output=True, text=True).stdout.strip()
    parts = [p for p in user_path.split(";") if p]
    added = []
    for w in wanted:
        if w.lower() not in [p.lower() for p in parts]:
            parts.append(w)
            added.append(w)
    if added:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             f"[Environment]::SetEnvironmentVariable('Path','{';'.join(parts)}','User')"],
            check=False)
    env_parts = [p for p in current.split(os.pathsep) if p]
    for w in wanted:
        if w.lower() not in [p.lower() for p in env_parts]:
            env_parts.append(w)
    os.environ["PATH"] = os.pathsep.join(env_parts)
    return added or ["PATH already up to date"]


def install_git_hook() -> str:
    subprocess.run(["git", "config", "--global", "core.hooksPath", str(HOOKS)],
                   check=False, capture_output=True, text=True)
    hook = HOOKS / "pre-commit"
    try:
        hook.chmod(hook.stat().st_mode | 0o111)
    except Exception:
        pass
    return f"core.hooksPath = {HOOKS}"


def write_agents_rule() -> str:
    AGENTS.parent.mkdir(parents=True, exist_ok=True)
    existing = AGENTS.read_text(encoding="utf-8") if AGENTS.exists() else ""
    if "sec-init" in existing:
        return "AGENTS.md already contains the security rule"
    AGENTS.write_text(existing + ("\n" if existing else "") + AGENTS_RULE,
                      encoding="utf-8")
    return f"rule appended to {AGENTS}"


def main() -> int:
    print("Installing the global security layer\n")
    ensure_dirs()

    print("binaries:")
    for line in copy_binaries():
        print("  " + line)

    print("\ntemplates:")
    for line in copy_template():
        print("  " + line)

    print("\ncommands:")
    for line in write_shims():
        print("  " + line)

    print("\nPATH:")
    for line in add_to_path():
        print("  " + line)

    print("\ngit hook:")
    print("  " + install_git_hook())

    print("\nagent rule:")
    print("  " + write_agents_rule())

    print("\nDone. Open a NEW terminal, then:")
    print("  sec-init          # secure the current project")
    print("  sec-audit -Fast   # scan it")
    print("  sec-fetch --list  # scanner versions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
