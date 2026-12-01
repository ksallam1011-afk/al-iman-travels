"""DAST: check a *running* site the way an attacker first looks at it.

Static analysis (semgrep/CodeQL) reads code; this reads the deployed site:
security headers, CSP quality, TLS, cookies, SRI, exposed files, mixed content.
Optionally runs OWASP ZAP (passive baseline) when it is installed.

    sec-dast https://example.com
    sec-dast https://example.com --zap
    sec-dast https://example.com --json report.json --quiet

Exit code: 0 = nothing serious, 1 = high/medium findings.
"""
from __future__ import annotations

import argparse
import json
import re
import socket
import ssl
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests

try:  # Windows consoles default to cp1252 and cannot print Arabic
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

UA = "Mozilla/5.0 (compatible; sec-dast/1.0)"
TIMEOUT = 20
HIGH, MED, LOW, INFO = "high", "medium", "low", "info"

findings: list[dict] = []


def add(level: str, area: str, title: str, detail: str, fix: str = "") -> None:
    findings.append({"severity": level, "area": area, "title": title,
                     "detail": detail, "fix": fix})


# --------------------------------------------------------------- headers
HSTS_MIN = 15552000  # 180 days

def check_headers(url: str, resp: requests.Response) -> None:
    h = {k.lower(): v for k, v in resp.headers.items()}

    hsts = h.get("strict-transport-security", "")
    if not hsts:
        add(HIGH, "headers", "HSTS مفقود",
            "الموقع لا يرسل Strict-Transport-Security.",
            "أضف: Strict-Transport-Security: max-age=31536000; includeSubDomains; preload")
    else:
        m = re.search(r"max-age\s*=\s*(\d+)", hsts)
        age = int(m.group(1)) if m else 0
        if age < HSTS_MIN:
            add(MED, "headers", "HSTS ضعيف",
                f"max-age={age} أقل من ١٨٠ يوماً.", "ارفع max-age إلى 31536000.")

    csp = h.get("content-security-policy", "")
    if not csp:
        add(HIGH, "headers", "CSP مفقود",
            "لا يوجد Content-Security-Policy — أي XSS بيبقى قابل للاستغلال.",
            "ابدأ بـ default-src 'self'; object-src 'none'; base-uri 'self'.")
    else:
        low = csp.lower()
        if "'unsafe-inline'" in low and "script-src" in low:
            script_src = re.search(r"script-src([^;]*)", low)
            if script_src and "'unsafe-inline'" in script_src.group(1):
                add(HIGH, "headers", "CSP يسمح inline scripts",
                    "script-src فيه 'unsafe-inline' → الحماية من XSS شبه معدومة.",
                    "استبدله بـ nonce أو hash.")
        if "'unsafe-eval'" in low:
            add(MED, "headers", "CSP يسمح eval", "script-src فيه 'unsafe-eval'.",
                "أزل 'unsafe-eval' واعتمد على بديل آمن من المكتبة.")
        if re.search(r"(default-src|script-src)[^;]*\s\*", low):
            add(HIGH, "headers", "CSP يسمح أي مصدر",
                "wildcard (*) في default-src/script-src.", "حدّد دومينات معروفة فقط.")
        if "object-src" not in low:
            add(LOW, "headers", "CSP بدون object-src", "أضف object-src 'none'.")
        if "frame-ancestors" not in low and "x-frame-options" not in h:
            add(MED, "headers", "حماية من clickjacking ناقصة",
                "مفيش frame-ancestors ولا X-Frame-Options.",
                "أضف frame-ancestors 'none' داخل CSP.")

    if h.get("x-content-type-options", "").lower() != "nosniff":
        add(MED, "headers", "X-Content-Type-Options مفقود",
            "المتصفح قد يخمّن نوع الملف (MIME sniffing).",
            "أضف: X-Content-Type-Options: nosniff")

    if "x-frame-options" not in h and "frame-ancestors" not in csp.lower():
        add(MED, "headers", "X-Frame-Options مفقود",
            "الصفحة قابلة للتضمين داخل iframe.", "أضف SAMEORIGIN أو DENY.")

    ref = h.get("referrer-policy", "")
    if not ref:
        add(LOW, "headers", "Referrer-Policy مفقود",
            "قد تتسرب مسارات داخلية عبر Referer.", "أضف: strict-origin-when-cross-origin")
    elif ref.strip().lower() in {"unsafe-url", "no-referrer-when-downgrade"}:
        add(MED, "headers", "Referrer-Policy ضعيف", f"القيمة: {ref}.",
            "استخدم strict-origin-when-cross-origin.")

    if "permissions-policy" not in h:
        add(LOW, "headers", "Permissions-Policy مفقود",
            "مفيش تقييد للكاميرا/الميكروفون/الموقع الجغرافي.",
            "أضف: camera=(), microphone=(), geolocation=()")

    for leaked in ("server", "x-powered-by", "x-aspnet-version"):
        if leaked in h:
            add(LOW, "headers", f"كشف تقني عبر {leaked}", f"{leaked}: {h[leaked]}",
                "أخفِ هذه الرؤوس في إعدادات الاستضافة/CDN.")


def check_cookies(resp: requests.Response) -> None:
    for cookie in resp.cookies:
        if not cookie.secure:
            add(HIGH, "cookies", f"كوكي بدون Secure: {cookie.name}",
                "الكوكي قد يُرسل عبر HTTP.", "أضف Secure و HttpOnly و SameSite=Lax.")
        if not cookie.has_nonstandard_attr("HttpOnly"):
            add(MED, "cookies", f"كوكي بدون HttpOnly: {cookie.name}",
                "متاح لـ document.cookie → سرقة بالـ XSS.", "أضف HttpOnly.")
        if not cookie.has_nonstandard_attr("SameSite"):
            add(LOW, "cookies", f"كوكي بدون SameSite: {cookie.name}",
                "مكشوف لهجمات CSRF.", "أضف SameSite=Lax أو Strict.")


# --------------------------------------------------------------- transport
def check_https(host: str) -> None:
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=TIMEOUT) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                not_after = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z")
                days = (not_after - datetime.now(timezone.utc).replace(tzinfo=None)).days
                if days < 0:
                    add(HIGH, "tls", "شهادة SSL منتهية", f"انتهت قبل {-days} يوم.")
                elif days < 30:
                    add(MED, "tls", "شهادة SSL قاربت على الانتهاء",
                        f"باقي {days} يوم.", "جدّد تلقائياً (Let's Encrypt / CDN).")
                if ssock.version() in {"TLSv1", "TLSv1.1"}:
                    add(HIGH, "tls", "إصدار TLS قديم",
                        f"السيرفر يقبل {ssock.version()}.", "اسمح بـ TLS 1.2+ فقط.")
    except ssl.SSLCertVerificationError as exc:
        add(HIGH, "tls", "شهادة SSL غير صالحة", str(exc))
    except Exception as exc:  # noqa: BLE001
        add(MED, "tls", "تعذّر فحص TLS", str(exc))


def check_redirect(url: str) -> None:
    if not url.startswith("https://"):
        return
    http_url = "http://" + url[len("https://"):]
    try:
        r = requests.get(http_url, timeout=TIMEOUT, allow_redirects=False,
                         headers={"User-Agent": UA})
        loc = r.headers.get("location", "")
        if r.status_code not in (301, 308) or not loc.startswith("https://"):
            add(HIGH, "transport", "لا يوجد تحويل دائم إلى HTTPS",
                f"http:// أعاد {r.status_code} -> {loc or 'بدون Location'}.",
                "أضف 301 دائم إلى https://")
    except requests.RequestException:
        pass  # http blocked entirely is fine


# --------------------------------------------------------------- content
def check_sri(base: str, html: str) -> None:
    for m in re.finditer(r"<script[^>]+src=[\"']([^\"']+)[\"'][^>]*>", html, re.I):
        tag, src = m.group(0), m.group(1)
        if src.startswith("/") or src.startswith(base):
            continue
        if "integrity=" not in tag:
            add(MED, "supply-chain", "سكربت خارجي بدون SRI", src,
                'أضف integrity="sha384-..." crossorigin="anonymous"')


def check_mixed(base: str, html: str) -> None:
    for m in re.finditer(r"(?:src|href)=[\"'](http://[^\"']+)[\"']", html, re.I):
        add(MED, "transport", "محتوى مختلط (mixed content)", m.group(1),
            "استخدم https:// أو مساراً نسبياً.")


def check_exposed(base: str) -> None:
    probes = {
        "/.env": "ملف متغيرات البيئة",
        "/.git/config": "مستودع git",
        "/.git/HEAD": "مستودع git",
        "/package.json": "بيان المشروع",
        "/.DS_Store": "ملف نظام",
        "/wp-config.php.bak": "ملف نسخة احتياطية",
    }
    for path, what in probes.items():
        try:
            r = requests.get(urljoin(base, path), timeout=8, headers={"User-Agent": UA},
                             allow_redirects=False)
            if r.status_code == 200 and len(r.content) > 0:
                body = r.text[:200].lower()
                if what in {"بيان المشروع"} and '"dependencies"' not in body:
                    continue
                add(HIGH, "exposure", f"ملف مكشوف: {path}", f"يرجّع 200 ({what}).",
                    "امنع الوصول عبر الاستضافة/الـ CDN.")
        except requests.RequestException:
            continue


def check_sourcemaps(html: str) -> None:
    for m in re.finditer(r"//# sourceMappingURL=([^\s*]+\.map)", html):
        add(LOW, "exposure", "source map منشور", m.group(1),
            "أزل .map من البناء للإنتاج.")


# ------------------------------------------------------------------- ZAP
def find_zap() -> Path | None:
    root = Path(__file__).resolve().parent / "zap"
    if root.exists():
        return next(iter(root.rglob("zap.bat")), None)
    return None


def run_zap(url: str, outdir: Path, minutes: int = 3) -> Path | None:
    zap = find_zap()
    if not zap:
        print("  [--] ZAP غير مثبّت (sec-fetch) - تم تخطي الفحص النشط")
        return None

    outdir.mkdir(parents=True, exist_ok=True)
    plan = outdir / "zap-plan.yaml"
    plan.write_text(f"""env:
  contexts:
    - name: target
      urls: ["{url}"]
  parameters:
    failOnError: false
    progressToStdout: true
jobs:
  - type: spider
    parameters:
      maxDuration: {minutes}
  - type: passiveScan-wait
    parameters:
      maxDuration: 5
  - type: report
    parameters:
      template: traditional-html
      reportDir: "{outdir.as_posix()}"
      reportFile: zap-report
  - type: report
    parameters:
      template: traditional-json
      reportDir: "{outdir.as_posix()}"
      reportFile: zap-report-json
""", encoding="utf-8")

    print(f"  [..] ZAP baseline على {url} (حتى {minutes} دقيقة)")
    try:
        proc = subprocess.run(
            [str(zap), "-cmd", "-autorun", str(plan), "-config", "api.disablekey=true"],
            cwd=str(zap.parent), capture_output=True, text=True,
            timeout=(minutes + 6) * 60,
        )
        log = (proc.stdout or "") + (proc.stderr or "")
        (outdir / "zap.log").write_text(log, encoding="utf-8", errors="ignore")
        report = next(iter(outdir.glob("zap-report*.html")), None)
        json_report = next(iter(outdir.glob("zap-report*.json")), None)

        alerts: list[dict] = []
        if json_report:
            try:
                data = json.loads(json_report.read_text(encoding="utf-8"))
                for site in data.get("site", []):
                    alerts.extend(site.get("alerts", []))
            except Exception:
                pass

        risky = {
            "High": HIGH, "Medium": MED, "Low": LOW,
            "Informational": INFO,
        }
        seen = set()
        for alert in alerts:
            risk = (alert.get("riskdesc") or "").split(" ")[0]
            level = risky.get(risk, INFO)
            name = alert.get("name") or alert.get("alert") or "ZAP alert"
            if name in seen:
                continue
            seen.add(name)
            if level in (HIGH, MED):
                add(level, "zap", f"ZAP: {name}",
                    re.sub(r"<[^>]+>", " ", alert.get("desc", ""))[:220].strip(),
                    re.sub(r"<[^>]+>", " ", alert.get("solution", ""))[:220].strip())

        if report:
            print(f"  [ok] ZAP: {len(alerts)} تنبيه - {report}")
        return report
    except subprocess.TimeoutExpired:
        add(MED, "zap", "ZAP استغرق وقتاً أطول من المتوقع", "راجع zap.log")
        return None
    except Exception as exc:  # noqa: BLE001
        add(LOW, "zap", "تعذّر تشغيل ZAP", str(exc))
        return None


# ------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description="DAST scan for a deployed site")
    ap.add_argument("url")
    ap.add_argument("--zap", action="store_true", help="also run OWASP ZAP baseline")
    ap.add_argument("--zap-minutes", type=int, default=3)
    ap.add_argument("--json", help="write JSON report here")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()

    url = a.url if a.url.startswith(("http://", "https://")) else "https://" + a.url
    url = url.rstrip("/")
    base = f"{urlparse(url).scheme}://{urlparse(url).netloc}"

    print(f"DAST: {url}\n")
    try:
        resp = requests.get(url, timeout=TIMEOUT, headers={"User-Agent": UA})
    except requests.RequestException as exc:
        print(f"  [!] تعذّر الوصول للموقع: {exc}")
        return 1

    print("  [..] الرؤوس والكوكيز")
    check_headers(url, resp)
    check_cookies(resp)

    print("  [..] HTTPS / الشهادة")
    check_redirect(url)
    check_https(urlparse(url).hostname or "")

    print("  [..] المحتوى والملفات المكشوفة")
    check_sri(base, resp.text)
    check_mixed(base, resp.text)
    check_sourcemaps(resp.text)
    check_exposed(base)

    if a.zap:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        run_zap(base, Path.cwd() / ".sec-reports" / f"{stamp}-zap", a.zap_minutes)

    order = {HIGH: 0, MED: 1, LOW: 2, INFO: 3}
    findings.sort(key=lambda f: order[f["severity"]])

    if not a.quiet:
        icons = {HIGH: "[!]", MED: "[~]", LOW: "[-]", INFO: "[i]"}
        colors = {HIGH: "\033[91m", MED: "\033[93m", LOW: "\033[90m", INFO: "\033[96m"}
        for f in findings:
            c = colors[f["severity"]]
            print(f"\n{c}{icons[f['severity']]} {f['severity'].upper()} - {f['title']}\033[0m")
            print(f"    {f['detail']}")
            if f["fix"]:
                print(f"    الحل: {f['fix']}")

    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in order}
    print(f"\nالخلاصة: {counts[HIGH]} high / {counts[MED]} medium / {counts[LOW]} low")

    if a.json:
        Path(a.json).write_text(json.dumps(
            {"url": url, "scanned": datetime.now().isoformat(timespec="seconds"),
             "counts": counts, "findings": findings}, indent=2, ensure_ascii=False),
            encoding="utf-8")
        print(f"تقرير JSON: {a.json}")

    return 1 if counts[HIGH] or counts[MED] else 0


if __name__ == "__main__":
    sys.exit(main())
