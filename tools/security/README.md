# Security toolchain

## Global layer (installed once, protects every repo)

```powershell
python tools/security/install_global.py   # idempotent, safe to re-run
```

| What | Where | Effect |
|---|---|---|
| Scanner binaries | `%LOCALAPPDATA%\sec-tools\bin` (on PATH) | `gitleaks`, `trivy`, `osv-scanner`, `syft` work anywhere |
| Python scanners | `<python>\Scripts` (added to PATH) | `semgrep`, `bandit`, `pip-audit`, `detect-secrets` by name |
| `sec-init` | shim in the same bin dir | scaffolds CI + `SECURITY.md` + audit script into any repo |
| `sec-audit` | shim -> `template\audit.ps1` | full scan of whatever repo you are in |
| `sec-fetch` | shim -> `fetch.py` | installs/updates the four binaries |
| Global git hook | `core.hooksPath = ~\.git-hooks` | blocks **any** commit containing a secret |
| Agent rule | `~/.config/opencode/AGENTS.md` | every new project gets `sec-init` before code is written |

> Open a new terminal after installing, so the updated PATH applies.
> The global hook replaces repo-local hooks (Husky etc.). If a repo needs its own,
> point `core.hooksPath` back at `.husky` for that repo with `git config --local`.

## Per-project layer

Stack chosen for **Astro + TypeScript + Python tooling** on Windows, all open source.

| Tool | Type | What it catches | Install |
|---|---|---|---|
| **CodeQL** | SAST (corpus) | data-flow bugs, injection, XSS, path traversal | GitHub Actions |
| **Semgrep** | SAST (rules) | OWASP Top 10, framework-specific patterns, secrets | `pip install semgrep` |
| **Bandit** | SAST (Python) | `eval`, `subprocess`, weak crypto, hardcoded passwords | `pip install bandit` |
| **Gitleaks** | Secrets | API keys/tokens in working tree **and full git history** | `fetch_tools.py` |
| **OSV-Scanner** | Dependencies | known CVEs for npm/pip lockfiles (Google OSV database) | `fetch_tools.py` |
| **Trivy** | Deps+misconfig | CVEs, IaC misconfiguration, embedded secrets | `fetch_tools.py` |
| **Syft** | SBOM | inventory of every component (CycloneDX) | `fetch_tools.py` |
| **npm audit** | Dependencies | npm advisory database | built in |
| **pip-audit** | Dependencies | PyPI advisory database | `pip install pip-audit` |
| **detect-secrets** | Secrets | pre-commit hook, baseline-based | `pip install detect-secrets` |
| **Dependabot** | Updates | opens PRs for vulnerable/outdated deps | `.github/dependabot.yml` |

## Local usage

```powershell
# first time / refresh binaries
python tools/security/fetch_tools.py

# full audit (writes tools/security/reports/<timestamp>/)
pwsh tools/security/audit.ps1

# quick audit, no semgrep (offline, ~10s)
pwsh tools/security/audit.ps1 -Fast

# only scan what you are about to commit
pwsh tools/security/audit.ps1 -Staged
```

Exit code `0` = clean, `1` = findings — usable in git hooks or CI.

## Optional extras

```powershell
python -m pip_audit                     # Python dependency CVEs
python -m detect_secrets scan > .secrets.baseline
tools/security/bin/syft . -o sbom.json  # SBOM for supply-chain review
```

## CI

| Workflow | Runs |
|---|---|
| `.github/workflows/codeql.yml` | CodeQL `security-extended`, push + PR + weekly |
| `.github/workflows/security.yml` | gitleaks, osv-scanner, semgrep, bandit, trivy, npm audit |
| `.github/dependabot.yml` | weekly npm, pip and actions updates |

SARIF results appear under **Security → Code scanning** in the repo.

## DAST — فحص الموقع المنشور

الكود السليم مش معناه موقع سليم: الرؤوس، CSP، الريكوردات، الملفات المكشوفة، والسكربتات الخارجية كلها في الطبقة اللي بيشتغل فيها الموقع.

```powershell
sec-dast https://example.com                 # فحص سريع (ثواني): رؤوس، TLS، كوكيز، SRI، ملفات مكشوفة
sec-dast https://example.com --zap           # + مسح ZAP سلبي/زاحف (دقائق)
sec-dast https://example.com --json r.json   # تقرير للـ CI
```

ما يفحصه:

| المجال | أمثلة على ما يُرصد |
|---|---|
| الرؤوس | HSTS ضعيف/مفقود، CSP مفقود أو فيه `unsafe-inline`/`unsafe-eval`/`*`، nosniff، X-Frame، Referrer، Permissions |
| TLS | شهادة منتهية أو قريبة، TLS 1.0/1.1، غياب تحويل 301 من http |
| الكوكيز | بدون `Secure` / `HttpOnly` / `SameSite` |
| المحتوى | سكربتات خارجية بدون `integrity` (SRI)، mixed content، source maps منشورة |
| المكشوف | `/.env`، `/.git/config`، `/package.json`، نسخ احتياطية |
| OWASP ZAP | تنبيهات سلبية (CSRF، CSP، information disclosure، ...) + تقرير HTML/JSON |

حد النجاح: أي finding من نوع high أو medium يرجّع exit code 1 (يصلح للـ CI).
في GitHub: `.github/workflows/dast.yml` — تشغيل يدوي بالـ URL أو أسبوعي على `vars.DEPLOY_URL`.

## Current status (first audit, this repo)

```
npm (production)  clean      no critical/high in shipped dependencies
osv-scanner       warning    3 CVEs, dev-only (@hapi/joi, zod via decap-server)
gitleaks          clean      full 66-commit history scanned
semgrep           clean
bandit            clean      (medium+ threshold)
trivy             clean      after fixing puffer/ lockfile
```

Fixes applied while wiring this up:

- `cross-spawn` **critical** (command injection on Windows) — fixed via `npm audit fix`
  at the repo root and inside `puffer/`.
- 4 × `B314` XML-bomb findings in `roblox-game/*.py` — switched from
  `xml.etree.ElementTree` to `defusedxml`.
- Remaining dev-only CVEs come from `decap-server → @decap/cli → @hapi/joi, zod`.
  No upstream fix without a breaking bump; the affected code is a local CMS proxy
  that never ships to visitors.

## Gotchas

- `npm audit` counts dev dependencies too. The gate here is `--omit=dev`: what ships
  to users is what must be clean.
- Bandit noise (`B311`, `B404`, `B603`) comes from `campaign-ops/` helper scripts
  (random pixels, ffmpeg); threshold is `-ll` (medium+), so those are ignored.
- Gitleaks must scan full history, not just HEAD: a secret deleted in a later commit
  is still leaked.
- On Windows, Gitleaks log lines go to stderr and look like errors in PowerShell —
  the script reads the JSON report instead, so the exit code stays meaningful.

