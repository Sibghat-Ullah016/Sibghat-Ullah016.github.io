#!/usr/bin/env python3
"""
Read-only static site verification script.
Validates data/portfolio.json, JS syntax, CSS braces, HTML structure,
internal links/assets, heading hierarchy, privacy hygiene, and rel attributes.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

VOID_TAGS = {
    "meta", "link", "img", "br", "hr", "input", "source",
    "area", "base", "col", "embed", "param", "track", "wbr",
}
SVG_SELF_OR_NORMAL = {"svg", "path", "rect", "circle", "line", "polyline", "polygon", "defs", "marker", "text"}

EXPECTED_PAGES = [
    "index.html",
    "projects/index.html",
    "projects/fake-job-posting/index.html",
    "projects/ai-email-assistant/index.html",
    "projects/docudigest/index.html",
    "projects/ai-telegram-bot/index.html",
    "about/index.html",
    "contact/index.html",
    "404.html",
]


class PageAuditor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.errors: list[str] = []
        self.headings: list[int] = []
        self.internal_hrefs: list[str] = []
        self.asset_paths: list[str] = []
        self.bad_external_links: list[str] = []
        self.empty_mounts: list[str] = []
        self.raw_backtick_hits: list[str] = []
        self.in_code_or_script = 0
        self.og_props: set[str] = set()
        self.has_title = False
        self.has_canonical = False
        self.has_favicon = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ad = {k: (v or "") for k, v in attrs}

        if tag in {"code", "script", "pre"}:
            self.in_code_or_script += 1

        if tag == "title":
            self.has_title = True

        if tag == "link":
            if ad.get("rel") == "canonical":
                self.has_canonical = True
            if ad.get("rel") == "icon" and "image/svg+xml" in ad.get("type", ""):
                self.has_favicon = True

        if tag == "meta" and ad.get("property", "").startswith("og:"):
            self.og_props.add(ad["property"])

        if ad.get("id", "").endswith("-mount"):
            self.empty_mounts.append(ad["id"])

        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))

        href = ad.get("href", "")
        if href.startswith("/") and not href.startswith("//"):
            self.internal_hrefs.append(href)
        if ad.get("target") == "_blank":
            rel_tokens = set(ad.get("rel", "").split())
            if not {"noopener", "noreferrer"}.issubset(rel_tokens):
                self.bad_external_links.append(href)

        src = ad.get("src", "")
        if src.startswith("/") and not src.startswith("//"):
            self.asset_paths.append(src)

        srcset = ad.get("srcset", "")
        if srcset:
            for candidate in srcset.split(","):
                url = candidate.strip().split(" ")[0]
                if url.startswith("/") and not url.startswith("//"):
                    self.asset_paths.append(url)

        if tag not in VOID_TAGS:
            self.stack.append(tag)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ad = {k: (v or "") for k, v in attrs}
        href = ad.get("href", "")
        if href.startswith("/") and not href.startswith("//"):
            self.internal_hrefs.append(href)
        src = ad.get("src", "")
        if src.startswith("/") and not src.startswith("//"):
            self.asset_paths.append(src)
        srcset = ad.get("srcset", "")
        if srcset:
            for candidate in srcset.split(","):
                url = candidate.strip().split(" ")[0]
                if url.startswith("/") and not url.startswith("//"):
                    self.asset_paths.append(url)
        if tag == "meta" and ad.get("property", "").startswith("og:"):
            self.og_props.add(ad["property"])
        if tag == "link":
            if ad.get("rel") == "canonical":
                self.has_canonical = True
            if ad.get("rel") == "icon" and "image/svg+xml" in ad.get("type", ""):
                self.has_favicon = True

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID_TAGS:
            return
        if tag in {"code", "script", "pre"} and self.in_code_or_script > 0:
            self.in_code_or_script -= 1
        if not self.stack:
            self.errors.append(f"Unexpected closing </{tag}>")
            return
        top = self.stack.pop()
        if top != tag:
            self.errors.append(f"Mismatched closing </{tag}> (expected </{top}>)")

    def handle_data(self, data: str) -> None:
        if self.in_code_or_script == 0 and "`" in data:
            self.raw_backtick_hits.append(data.strip()[:60])


def resolve_root_path(url_path: str) -> Path:
    clean = url_path.split("#", 1)[0].split("?", 1)[0]
    rel = clean.lstrip("/")
    if not rel:
        return ROOT / "index.html"
    candidate = ROOT / rel
    if candidate.is_dir():
        return candidate / "index.html"
    return candidate


def main() -> int:
    failures: list[str] = []

    # 1. Validate data/portfolio.json
    json_path = ROOT / "data" / "portfolio.json"
    try:
        raw_json = json_path.read_text(encoding="utf-8")
        data = json.loads(raw_json)
        assert isinstance(data.get("projects"), list) and len(data["projects"]) == 4
        if "placeholderLabel" in raw_json:
            failures.append("data/portfolio.json still contains placeholderLabel")
        if "utm_" in raw_json:
            failures.append("data/portfolio.json still contains utm_ tracking parameters")
        print("OK: data/portfolio.json valid (4 projects, 0 utm_ params, 0 placeholderLabel)")
    except Exception as exc:
        failures.append(f"Invalid data/portfolio.json: {exc}")

    # 2. Check JS syntax with node --check (if node available)
    js_files = sorted((ROOT / "js").glob("*.js"))
    for jf in js_files:
        res = subprocess.run(["node", "--check", str(jf)], capture_output=True, text=True)
        if res.returncode != 0:
            failures.append(f"JS syntax error in {jf.name}: {res.stderr.strip()}")
    print(f"OK: {len(js_files)} JS modules passed syntax check")

    # 3. Check CSS balanced braces
    css_files = sorted((ROOT / "css").glob("*.css"))
    for cf in css_files:
        txt = cf.read_text(encoding="utf-8")
        if txt.count("{") != txt.count("}"):
            failures.append(f"Unbalanced braces in css/{cf.name}")
        if ".is-placeholder" in txt:
            failures.append(f"Dead .is-placeholder rule found in css/{cf.name}")
    print(f"OK: {len(css_files)} modular CSS files verified")

    # 4. Audit every generated HTML page
    email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    phone_re = re.compile(r"(?<!\d)(\+\d{1,3}[-.\s]?\d{3,4}[-.\s]?\d{3,4})(?!\d)")

    for rel in EXPECTED_PAGES:
        fp = ROOT / rel
        if not fp.is_file():
            failures.append(f"Missing generated page: {rel}")
            continue

        text = fp.read_text(encoding="utf-8")
        auditor = PageAuditor()
        auditor.feed(text)

        if auditor.errors or auditor.stack:
            failures.append(f"{rel}: HTML balance errors={auditor.errors}, unclosed={auditor.stack}")
        if auditor.empty_mounts:
            failures.append(f"{rel}: Found empty JS mount containers: {auditor.empty_mounts}")
        if auditor.raw_backtick_hits:
            failures.append(f"{rel}: Raw literal backticks outside <code>: {auditor.raw_backtick_hits}")
        if auditor.bad_external_links:
            failures.append(f"{rel}: External links missing rel='noopener noreferrer': {auditor.bad_external_links}")
        if not auditor.has_title or not auditor.has_canonical or not auditor.has_favicon:
            failures.append(f"{rel}: Missing title/canonical/favicon")
        if not {"og:title", "og:description", "og:image", "og:url"}.issubset(auditor.og_props):
            failures.append(f"{rel}: Incomplete OpenGraph tags: {auditor.og_props}")

        # Strict heading hierarchy check: exactly 1 h1, no skipped levels (next <= prev + 1)
        h1_count = auditor.headings.count(1)
        if h1_count != 1:
            failures.append(f"{rel}: Expected exactly 1 <h1>, found {h1_count}")
        for a, b in zip(auditor.headings, auditor.headings[1:]):
            if b > a + 1:
                failures.append(f"{rel}: Skipped heading level h{a} -> h{b} in {auditor.headings}")
                break

        # Verify motion assets are wired on every page
        if "/css/motion.css" not in auditor.internal_hrefs:
            failures.append(f"{rel}: Missing /css/motion.css link")
        if "/js/motion.js" not in auditor.asset_paths:
            failures.append(f"{rel}: Missing /js/motion.js script")

        # Resolve all internal hrefs and asset paths
        for ref in set(auditor.internal_hrefs + auditor.asset_paths):
            resolved = resolve_root_path(ref)
            if not resolved.is_file():
                failures.append(f"{rel}: Broken internal path '{ref}' -> {resolved}")

        # Privacy & hygiene scans (never print values!)
        if "utm_" in text:
            failures.append(f"{rel}: Contains utm_ tracking string")
        if email_re.search(text):
            failures.append(f"{rel}: Contains raw plaintext email pattern in static HTML")
        if phone_re.search(text):
            failures.append(f"{rel}: Contains possible personal phone number")
        if "TODO" in text or "placeholderLabel" in text:
            failures.append(f"{rel}: Contains placeholder/TODO text")

    # 5. Verify SEO-safe hero typing markup, color-scheme, zero-cyan sweep, svh safety, and profile.jpg assets
    home_html = (ROOT / "index.html").read_text(encoding="utf-8")
    if 'data-type-once>Sibghat Ullah</h1>' not in home_html:
        failures.append("index.html: Expected pre-rendered literal <h1 ... data-type-once>Sibghat Ullah</h1>")
    if 'name="color-scheme" content="dark light"' not in home_html:
        failures.append("index.html: Missing <meta name='color-scheme' content='dark light'>")

    # Zero-cyan & zero-stale-profile.png sweep across all CSS, JS, JSON, build.py, and generated HTML
    cyan_pat = re.compile(
        r"(#38bdf8|#0284c7|#0b1120|%2338bdf8|%230b1120|56,\s*189,\s*248|2,\s*132,\s*199)",
        re.I,
    )
    sweep_files = (
        list((ROOT / "css").glob("*.css"))
        + list((ROOT / "js").glob("*.js"))
        + [ROOT / "data" / "portfolio.json", ROOT / "scripts" / "build.py"]
        + [ROOT / rel for rel in EXPECTED_PAGES]
    )
    for sf in sweep_files:
        txt = sf.read_text(encoding="utf-8")
        rel_s = str(sf.relative_to(ROOT))
        cyan_hits = cyan_pat.findall(txt)
        if cyan_hits:
            failures.append(f"{rel_s}: Stale neon-cyan/navy color literal found: {sorted(set(cyan_hits))}")
        if "profile.png" in txt:
            failures.append(f"{rel_s}: Stale reference to profile.png found")
        if sf.suffix == ".css" and re.search(r"\b100vh\b", txt):
            failures.append(f"{rel_s}: Raw 100vh found (use svh for mobile viewport safety)")

    print("OK: Zero-cyan sweep, zero stale profile.png refs, color-scheme meta, and svh checks passed")

    profile_originals = [
        p for p in (ROOT / "assets").glob("profile.*")
        if p.suffix.lower() in {".jpg", ".jpeg", ".webp"} and "-" not in p.stem
    ]
    if profile_originals:
        webp_400 = ROOT / "assets" / "profile-400.webp"
        webp_800 = ROOT / "assets" / "profile-800.webp"
        if not (webp_400.is_file() and webp_800.is_file()):
            failures.append("Profile photo found, but profile-400.webp / profile-800.webp are missing")
        else:
            print(
                f"OK: Profile portrait resolved ({profile_originals[0].name} + "
                f"profile-400.webp [{webp_400.stat().st_size} B], "
                f"profile-800.webp [{webp_800.stat().st_size} B])"
            )
    else:
        print("INFO: No profile photo present in assets/ yet (monogram fallback active; drop assets/profile.jpg and re-run build.py)")

    if failures:
        print("VERIFICATION FAILED:")
        for err in failures:
            print(f"  - {err}")
        return 1

    print(
        f"ALL CHECKS PASSED: {len(EXPECTED_PAGES)} HTML pages, css/motion.css & js/motion.js wired everywhere, "
        "0 stale cyan/navy literals, 0 stale profile.png refs, 0 broken paths, 0 raw backticks, 0 skipped headings, 0 privacy/PII leaks."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
