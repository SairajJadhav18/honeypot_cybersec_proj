"""Check that the website does what its privacy label says.

My privacy labels research found that a label is only useful if it is true:
app stores mostly take the developer's word for it, and studies keep finding
apps whose behaviour does not match their label. So this project's label
(docs/privacy-label.html) is not just a promise. Each claim below is tested
against the files that actually get published in docs/.

Run it after build_dashboard_data.py and before you push:
    python pipeline/check_privacy_label.py
It exits with an error if any claim is false, so it can also run in CI.

Lesson: lessons/16-privacy-label.md
"""
import ipaddress
import json
import pathlib
import re
import sys
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SUMMARY = DOCS / "data/summary.json"
RESULT = DOCS / "data/label-check.json"   # the privacy label page shows this

sys.path.insert(0, str(ROOT / "pipeline"))
from build_dashboard_data import PUBLIC_DEFAULT_PASSWORDS  # noqa: E402  (one rule, defined once)

IPV4 = re.compile(r"(?<![\d.])(\d{1,3}(?:\.\d{1,3}){3})(?![\d.])")
IPV6 = re.compile(r"(?<![0-9A-Fa-f:])((?:[0-9A-Fa-f]{1,4}:){2,7}[0-9A-Fa-f]{1,4})(?![0-9A-Fa-f:])")
# Things a page can make the browser fetch: scripts, stylesheets, images, frames, fonts.
LOADS = re.compile(r"<(?:script|link|img|iframe|source|video|audio)\b[^>]*?(?:src|href)\s*=\s*[\"'](https?:)?//", re.I)
CSS_URL = re.compile(r"url\(\s*[\"']?(https?:)?//", re.I)
TRACKING = re.compile(r"document\.cookie|localStorage|indexedDB|navigator\.sendBeacon|gtag\(|"
                      r"google-analytics|googletagmanager|plausible|matomo|hotjar|clarity\.ms", re.I)
SCRIPTS = re.compile(r"<script\b[^>]*>.*?</script>", re.I | re.S)  # only code can track, not page text


def full_ips(text: str):
    """Real, routable-looking addresses. Documentation ranges and masked ones (1.2.3.x) don't match."""
    found = []
    for m in IPV4.findall(text):
        try:
            ip = ipaddress.ip_address(m)
        except ValueError:
            continue  # e.g. a version number like 999.1.2.3
        if not ip.is_loopback and not ip.is_unspecified:
            found.append(m)
    for m in IPV6.findall(text):
        try:
            ipaddress.ip_address(m)
            found.append(m)
        except ValueError:
            pass
    return found


def main() -> int:
    summary_text = SUMMARY.read_text(encoding="utf-8")
    summary = json.loads(summary_text)
    pages = {p.name: p.read_text(encoding="utf-8") for p in DOCS.glob("*.html")}
    css = {p.name: p.read_text(encoding="utf-8") for p in DOCS.rglob("*.css")}
    local = summary.get("local") or {}

    checks = []

    def claim(text, problems):
        checks.append((text, problems))

    claim("No full IP address is published (only masked ones like 203.0.113.x)",
          [f"summary.json: {ip}" for ip in full_ips(summary_text)])

    shown = [pw for pw, _ in local.get("passwords", [])] + [r.get("password", "") for r in local.get("recent", [])]
    claim("Only well-known default passwords are shown; any other password is hidden",
          [f"password shown: {pw!r}" for pw in shown
           if pw not in PUBLIC_DEFAULT_PASSWORDS and not pw.startswith("(hidden")])

    claim("Pages load nothing from other websites (no CDNs, Google Fonts, embeds)",
          [f"{name}: loads an external file" for name, html in pages.items() if LOADS.search(html)] +
          [f"{name}: external url() in CSS" for name, text in {**pages, **css}.items() if CSS_URL.search(text)])

    own_js = {p.name: p.read_text(encoding="utf-8") for p in DOCS.glob("*.js")}  # our scripts (not vendor/ libraries)
    # The one allowed exception: the day/night choice in sessionStorage (this tab only, cleared on close).
    SESSION = re.compile(r"sessionStorage(?!\.(?:getItem|setItem)\(\s*(?:KEY|[\"']forest-theme[\"'])\s*[,)])")
    claim("No cookies, local storage, analytics or tracking scripts; the only session storage is the day/night choice",
          [f"{name}: sessionStorage used for something other than the theme" for name, js in own_js.items() if SESSION.search(js)] +
          [f"{name}: sessionStorage in page script" for name, html in pages.items() if "sessionStorage" in " ".join(SCRIPTS.findall(html))] +
          [f"{name}: uses {m.group(0)}" for name, html in pages.items()
           for m in [TRACKING.search(" ".join(SCRIPTS.findall(html)))] if m] +
          [f"{name}: uses {m.group(0)}" for name, js in own_js.items() for m in [TRACKING.search(js)] if m])

    # The tour and chat (forest.js) only read files from this same site and never send what you type.
    claim("The tour and chat send nothing out: no requests to other sites, no uploads of what you type",
          [f"{name}: {m.group(0)}" for name, js in own_js.items()
           for m in re.finditer(r"fetch\(\s*[\"'`]?(?:https?:)?//|XMLHttpRequest|WebSocket|EventSource|method\s*:\s*[\"']POST", js, re.I)])

    more_text = json.dumps(summary.get("more") or {})
    claim("The second dataset's attacker URLs, SSH keys and typed passwords are not published (counts only)",
          [f"summary.json more: {m.group(0)[:40]}" for m in re.finditer(r"https?://(?!huggingface\.co/|doi\.org/|creativecommons\.org/)\S+|ssh-(?:rsa|ed25519)|\|\s*(?:chpasswd|passwd)\b|\broot:\S+", more_text)])

    raw_fields = {"src_ip", "dst_ip", "ip", "password"}
    def walk(o, path="$"):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in raw_fields:
                    yield f"{path}.{k}"
                yield from walk(v, f"{path}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                yield from walk(v, f"{path}[{i}]")
    leaked = [p for p in walk(summary) if not p.startswith("$.local.recent")]  # recent: masked/checked above
    claim("The public summary holds counts, not raw log records", leaked)

    failed = 0
    for text, problems in checks:
        print(f"{'PASS' if not problems else 'FAIL'}  {text}")
        for p in problems[:10]:
            print(f"        - {p}")
        failed += bool(problems)
    print(f"\n{len(checks) - failed} of {len(checks)} label claims verified against docs/.")
    RESULT.write_text(json.dumps({
        "checked": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "script": "pipeline/check_privacy_label.py",
        "results": [{"claim": t, "pass": not p, "problems": len(p)} for t, p in checks],
    }, indent=1), encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
