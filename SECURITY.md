# Security Policy

## Supported versions

| Version | Supported |
| ------- | --------- |
| latest `main` | ✅ |
| older tags | ❌ (use `main`) |

## Reporting a vulnerability

Please **do not** open a public issue for security problems.

- Email: ksallam1011@gmail.com
- Or open a private report: **Security → Advisories → Report a vulnerability**

Include: affected page/endpoint, reproduction steps, impact, and the version/commit.
You can expect an initial reply within 72 hours.

## What runs automatically

| Layer | Tool | Where |
|---|---|---|
| SAST (JS/TS) | CodeQL `security-extended` | `.github/workflows/codeql.yml` |
| Secret scanning | GitHub secret scanning + Gitleaks | repository settings |
| Updates | Dependabot (npm, actions) | `.github/dependabot.yml` |

Local pipeline before every commit: `pwsh tools/security/audit.ps1` — Gitleaks, Semgrep, OSV-Scanner, Trivy and `npm audit` in one pass (see `tools/security/README.md`).

## Secrets hygiene

- Never commit `.env*` files; only `.env.example` with placeholder values.
- Rotate any key that ever appeared in a commit — removing it later does not undo the leak.
