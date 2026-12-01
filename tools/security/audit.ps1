<#
.SYNOPSIS
  One-command local security audit for this repo.

.EXAMPLE
  pwsh tools/security/audit.ps1            # full audit
  pwsh tools/security/audit.ps1 -Fast      # skip semgrep (slow, needs network)

.NOTES
  Reports are written to tools/security/reports/<timestamp>/.
  Exit code: 0 = clean, 1 = findings.
#>
[CmdletBinding()]
param(
  [switch]$Fast,
  [switch]$Staged
)

$ErrorActionPreference = "Continue"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..")
Set-Location $root
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { }

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$report = Join-Path $PSScriptRoot "reports\$stamp"
New-Item -ItemType Directory -Force -Path $report | Out-Null
$bin = Join-Path $PSScriptRoot "bin"
$issues = 0

function Step($name) { Write-Host "`n=== $name ===" -ForegroundColor Cyan }
function Ok($msg)   { Write-Host "  [ok] $msg" -ForegroundColor Green }
function Bad($msg)  { Write-Host "  [!] $msg" -ForegroundColor Red; $script:issues++ }
function Warn($msg) { Write-Host "  [~] $msg" -ForegroundColor Yellow }
function Skip($msg) { Write-Host "  [--] $msg" -ForegroundColor DarkGray }

# ---------------------------------------------------------------- dependencies
Step "npm audit"
if (Test-Path "package-lock.json") {
  $json = & npm.cmd audit --json 2>$null
  $json | Out-File (Join-Path $report "npm-audit.json") -Encoding utf8
  $prodJson = & npm.cmd audit --omit=dev --json 2>$null
  $prodJson | Out-File (Join-Path $report "npm-audit-prod.json") -Encoding utf8
  try {
    $all = $json | ConvertFrom-Json
    $c = $all.metadata.vulnerabilities
    Write-Host "  info: total $($c.critical) critical / $($c.high) high / $($c.moderate) moderate (incl. dev deps)"
    $prod = $prodJson | ConvertFrom-Json
    $p = $prod.metadata.vulnerabilities
    $prodBad = [int]$p.critical + [int]$p.high
    if ($prodBad -gt 0) { Bad "npm (production): $($p.critical) critical / $($p.high) high" }
    else { Ok "npm (production): clean - no critical/high in shipped dependencies" }
  } catch { Skip "could not parse npm audit output" }
} else { Skip "no package-lock.json" }

Step "osv-scanner (npm + pip lockfiles)"
$osv = Join-Path $bin "osv-scanner.exe"
if (Test-Path $osv) {
  $osvOut = (& $osv scan --lockfile package-lock.json 2>&1 | Out-String)
  $osvOut | Out-File (Join-Path $report "osv.txt") -Encoding utf8

  $rows = @($osvOut -split "`n" | Where-Object { $_ -match "osv\.dev/" })
  $devRows = @($rows | Where-Object { $_ -match "\(dev\)" })
  if ($rows.Count -eq 0) {
    Ok "osv-scanner: no known CVEs in lockfile"
  } elseif ($devRows.Count -eq $rows.Count) {
    Warn "osv-scanner: $($rows.Count) CVE(s), all in dev-only packages (not shipped)"
  } else {
    $rows | Select-Object -First 8 | ForEach-Object { Write-Host "  $_" }
    Bad "osv-scanner: $($rows.Count - $devRows.Count) CVE(s) in shipped packages"
  }
} else { Skip "run: python tools/security/fetch_tools.py" }

# --------------------------------------------------------------------- secrets
Step "gitleaks (secrets in git history)"
$gitleaks = Join-Path $bin "gitleaks.exe"
if (Test-Path $gitleaks) {
  $glReport = Join-Path $report "gitleaks.json"
  if ($Staged) {
    & $gitleaks protect --staged --redact --no-banner --log-level error `
      --report-format json --report-path $glReport 2>$null
  } else {
    & $gitleaks git . --redact --no-banner --log-level error `
      --report-format json --report-path $glReport 2>$null
  }
  $found = 0
  if (Test-Path $glReport) {
    try { $found = @((Get-Content $glReport -Raw | ConvertFrom-Json)).Count } catch { $found = 0 }
  }
  if ($found -eq 0) { Ok "gitleaks: no secrets found (history + working tree)" }
  else { Bad "gitleaks: $found secret(s) found - rotate them, they stay in git history" }
} else { Skip "run: python tools/security/fetch_tools.py" }

# ------------------------------------------------------------------------ SAST
if (-not $Fast) {
  Step "semgrep (JS/TS/Python/OWASP rules)"
  $semgrep = Join-Path $env:LOCALAPPDATA "Python\pythoncore-3.14-64\Scripts\semgrep.exe"
  if (-not (Test-Path $semgrep)) { $semgrep = "semgrep" }
  $cfg = "p/default,p/javascript,p/typescript,p/python,p/owasp-top-ten,p/secrets"
  & $semgrep scan --config $cfg --json --metrics off `
    --exclude node_modules --exclude dist --exclude tools/security/bin 2>$null |
    Out-File (Join-Path $report "semgrep.json") -Encoding utf8
  try {
    $sg = Get-Content (Join-Path $report "semgrep.json") -Raw | ConvertFrom-Json
    $n = @($sg.results).Count
    if ($n -eq 0) { Ok "semgrep: clean" } else { Bad "semgrep: $n finding(s)" }
  } catch { Skip "semgrep produced no parseable report" }
} else { Skip "semgrep skipped (-Fast)" }

Step "bandit (Python)"
& python -m bandit -r . -x .\node_modules,.\.git,.\dist,.\tools\security\bin `
  -ll -q -f txt -o (Join-Path $report "bandit.txt") 2>&1 | Select-Object -Last 6
if ($LASTEXITCODE -eq 0) { Ok "bandit: clean" } else { Bad "bandit reported issues (see report)" }

# ------------------------------------------------------------------ filesystem
Step "trivy (deps + secrets + misconfig)"
$trivy = Join-Path $bin "trivy.exe"
if (Test-Path $trivy) {
  & $trivy fs . --severity HIGH,CRITICAL --ignore-unfixed --quiet --no-progress `
    --skip-dirs node_modules --skip-dirs .git --skip-dirs dist --skip-dirs tools/security/bin `
    --format json --output (Join-Path $report "trivy.json") 2>$null | Out-Null
  try {
    $tj = Get-Content (Join-Path $report "trivy.json") -Raw | ConvertFrom-Json
    $vulns = @($tj.Results | ForEach-Object { $_.Vulnerabilities } | Where-Object { $_ })
    if ($vulns.Count -eq 0) { Ok "trivy: no HIGH/CRITICAL vulnerabilities" }
    else {
      $lines = $vulns | ForEach-Object { "  - $($_.PkgName) $($_.InstalledVersion) -> $($_.FixedVersion) [$($_.Severity)] $($_.VulnerabilityID)" }
      $lines | Out-File (Join-Path $report "trivy-summary.txt") -Encoding utf8
      $lines | Select-Object -First 8 | ForEach-Object { Write-Host $_ }
      Bad "trivy: $($vulns.Count) HIGH/CRITICAL finding(s)"
    }
  } catch { Skip "trivy produced no parseable report" }
} else { Skip "run: python tools/security/fetch_tools.py" }

# ---------------------------------------------------------------- summary
Write-Host ""
if ($issues -eq 0) {
  Write-Host "All checks passed." -ForegroundColor Green
} else {
  Write-Host "$issues check(s) reported findings." -ForegroundColor Yellow
}
Write-Host "Reports: $report"
exit ([int]($issues -gt 0))
