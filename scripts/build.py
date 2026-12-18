#!/usr/bin/env python3
"""
Zero-dependency static multi-page portfolio generator.
Reads data/portfolio.json, optimizes profile portrait variants via Pillow
when available, and renders full SEO-complete semantic HTML5 pages for
GitHub Pages using root-relative asset paths.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "portfolio.json"
ASSETS_DIR = ROOT / "assets"

FAVICON_URI = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' rx='14' fill='%2309090B'/%3E"
    "%3Crect x='2' y='2' width='60' height='60' rx='12' fill='none' stroke='%235B7CFA' "
    "stroke-opacity='0.55' stroke-width='2'/%3E"
    "%3Ctext x='32' y='41' text-anchor='middle' font-family='ui-monospace,Menlo,Consolas,monospace' "
    "font-size='26' font-weight='700' fill='%23F4F4F5'%3ESU%3C/text%3E%3C/svg%3E"
)

ICONS: dict[str, str] = {
    "github": '<path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"/>',
    "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "map-pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "copy": '<rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "external-link": '<path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/>',
    "arrow-right": '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
    "arrow-left": '<line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/>',
    "maximize": '<polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
    "moon": '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>',
    "menu": '<line x1="4" y1="6" x2="20" y2="6"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="18" x2="20" y2="18"/>',
    "x": '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/>',
    "terminal": '<polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "check-circle": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
    "alert-triangle": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
    "tag": '<path d="M12 2H2v10l9.29 9.29c.94.94 2.48.94 3.42 0l6.58-6.58c.94-.94.94-2.48 0-3.42L12 2Z"/><path d="M7 7h.01"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>',
}


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def render_inline(text: str) -> str:
    """Safely convert backtick-wrapped tokens into HTML <code> elements."""
    parts = re.split(r"`([^`]+)`", str(text))
    out: list[str] = []
    for idx, segment in enumerate(parts):
        if idx % 2 == 1:
            out.append(f"<code>{esc(segment)}</code>")
        else:
            out.append(esc(segment))
    return "".join(out)


def icon(name: str, extra_class: str = "") -> str:
    nudge = ""
    if name == "arrow-right":
        nudge = "icon-arrow-right"
    elif name == "arrow-left":
        nudge = "icon-arrow-left"
    elif name == "external-link":
        nudge = "icon-external"
    cls = " ".join(c for c in ["icon", nudge, extra_class] if c)
    body = ICONS[name]
    return (
        f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        f"{body}</svg>"
    )


def prepare_profile_media() -> dict:
    """Locate assets/profile.{jpg,jpeg,webp} and emit natural WebP variants."""
    source_path: Path | None = None
    for candidate in ("profile.jpg", "profile.jpeg", "profile.webp"):
        p = ASSETS_DIR / candidate
        if p.is_file():
            source_path = p
            break

    if source_path is None:
        print(
            "INFO: No profile photo found in assets/. Drop assets/profile.jpg "
            "and re-run `python scripts/build.py` to activate portrait rendering."
        )
        return {"exists": False}

    info: dict = {
        "exists": True,
        "fallback_src": f"/assets/{source_path.name}",
        "width": 768,
        "height": 960,
        "webp_sources": [],
    }

    try:
        from PIL import Image, ImageOps, features  # type: ignore

        with Image.open(source_path) as raw_im:
            im = ImageOps.exif_transpose(raw_im)
            if im.mode not in ("RGB", "RGBA"):
                im = im.convert("RGB")
            orig_w, orig_h = im.size
            info["width"] = orig_w
            info["height"] = orig_h

            # Emit compressed <=75 KB progressive JPEG fallback instead of referencing raw 1.46 MB original
            jpg_w = min(800, orig_w)
            jpg_h = int(round(orig_h * (jpg_w / float(orig_w))))
            jpg_img = (
                im.resize((jpg_w, jpg_h), Image.Resampling.LANCZOS)
                if jpg_w < orig_w
                else im
            )
            if jpg_img.mode != "RGB":
                jpg_img = jpg_img.convert("RGB")
            jpg_out = ASSETS_DIR / "profile-800.jpg"
            for q in (82, 78, 74, 70, 66, 62):
                jpg_img.save(
                    jpg_out,
                    format="JPEG",
                    quality=q,
                    optimize=True,
                    progressive=True,
                )
                if jpg_out.stat().st_size <= 75 * 1024:
                    break
            info["fallback_src"] = "/assets/profile-800.jpg"
            info["width"] = jpg_w
            info["height"] = jpg_h
            print(
                f"PROFILE_JPG: {jpg_out.name} ({jpg_w}x{jpg_h}, "
                f"{jpg_out.stat().st_size} bytes, q={q})"
            )

            if features.check("webp"):
                for target_w in (400, 800):
                    actual_w = min(target_w, orig_w)
                    actual_h = int(round(orig_h * (actual_w / float(orig_w))))
                    resized = (
                        im.resize((actual_w, actual_h), Image.Resampling.LANCZOS)
                        if actual_w < orig_w
                        else im
                    )
                    out_file = ASSETS_DIR / f"profile-{target_w}.webp"
                    resized.save(out_file, format="WEBP", quality=86, method=6)
                    info["webp_sources"].append(
                        (f"/assets/profile-{target_w}.webp", actual_w)
                    )
                    print(
                        f"PROFILE_WEBP: {out_file.name} ({actual_w}x{actual_h}, "
                        f"{out_file.stat().st_size} bytes)"
                    )
            else:
                print("INFO: Pillow WebP codec unavailable; using original profile fallback.")
    except ImportError:
        print("INFO: Pillow not installed; serving original profile image directly.")

    return info


def render_portrait(
    media: dict,
    profile: dict,
    loading: str = "eager",
    fetchpriority: str | None = None,
) -> str:
    """Render natural <picture> portrait with explicit dimensions or clean monogram fallback."""
    if not media.get("exists"):
        return f"""<div class="portrait-ring">
            <div class="portrait-frame">
              <div class="portrait-monogram" aria-label="{esc(profile['name'])} monogram">{esc(profile['monogram'])}</div>
            </div>
          </div>"""

    alt = f"Portrait of {profile['name']}, {profile['positioning']}"
    source_tag = ""
    if media.get("webp_sources"):
        # Deduplicate descriptors cleanly while referencing both generated WebP variants
        srcset = ", ".join(f"{src} {w}w" for src, w in media["webp_sources"])
        source_tag = (
            f'<source type="image/webp" srcset="{esc(srcset)}" '
            f'sizes="(max-width: 899px) 300px, 360px" />'
        )

    prio_attr = (
        f'\n                  fetchpriority="{esc(fetchpriority)}"'
        if fetchpriority
        else ""
    )

    return f"""<div class="portrait-ring">
            <div class="portrait-frame">
              <picture>
                {source_tag}
                <img
                  src="{esc(media['fallback_src'])}"
                  alt="{esc(alt)}"
                  width="{media['width']}"
                  height="{media['height']}"
                  loading="{esc(loading)}"{prio_attr}
                  decoding="async"
                />
              </picture>
            </div>
          </div>"""


def render_case_emblem(slug: str) -> tuple[str, str]:
    """Return (mobile 56x56 icon tile HTML, desktop emblem card HTML) for each case study."""
    emblems: dict[str, tuple[str, str]] = {
        "fake-job-posting": (
            "ML-01 · FRAUD SHIELD",
            """<svg class="case-emblem-svg" viewBox="0 0 120 120" fill="none" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <circle cx="60" cy="60" r="46" stroke="var(--border-hover)" stroke-dasharray="3 5" />
                <path d="M60 14 A46 46 0 0 1 103 44" stroke="var(--accent)" />
                <path d="M60 106 A46 46 0 0 1 17 76" stroke="var(--warm)" />
                <line x1="60" y1="8" x2="60" y2="16" stroke="var(--border-hover)" />
                <line x1="60" y1="104" x2="60" y2="112" stroke="var(--border-hover)" />
                <line x1="8" y1="60" x2="16" y2="60" stroke="var(--border-hover)" />
                <line x1="104" y1="60" x2="112" y2="60" stroke="var(--border-hover)" />
                <path d="M60 25 L87 35 V57 C87 74 75 88 60 95 C45 88 33 74 33 57 V35 Z" stroke="var(--text)" />
                <circle cx="60" cy="58" r="15" stroke="var(--accent)" />
                <path d="M54 58 L58 62 L67 53" stroke="var(--warm)" />
                <circle cx="103" cy="44" r="2.2" fill="var(--accent)" stroke="none" />
                <circle cx="17" cy="76" r="2.2" fill="var(--warm)" stroke="none" />
              </svg>""",
        ),
        "ai-email-assistant": (
            "SYS-02 · MAIL DAEMON",
            """<svg class="case-emblem-svg" viewBox="0 0 120 120" fill="none" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <line x1="22" y1="22" x2="48" y2="22" stroke="var(--border-hover)" />
                <circle cx="18" cy="22" r="2" fill="var(--warm)" stroke="none" />
                <rect x="16" y="30" width="76" height="54" rx="6" stroke="var(--text)" />
                <path d="M18 34 L54 59 L90 34" stroke="var(--text)" />
                <line x1="18" y1="80" x2="41" y2="57" stroke="var(--border-hover)" />
                <line x1="67" y1="57" x2="73" y2="63" stroke="var(--border-hover)" />
                <path d="M86 56 L104 62 V75 C104 86 96 94 86 99 C76 94 68 86 68 75 V62 Z" fill="var(--bg-elevated)" stroke="var(--accent)" />
                <circle cx="86" cy="74" r="3.2" stroke="var(--warm)" />
                <line x1="86" y1="77.5" x2="86" y2="85" stroke="var(--warm)" />
                <line x1="16" y1="96" x2="54" y2="96" stroke="var(--border-hover)" stroke-dasharray="3 4" />
              </svg>""",
        ),
        "docudigest": (
            "PIPE-03 · DOCU DIGEST",
            """<svg class="case-emblem-svg" viewBox="0 0 120 120" fill="none" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <rect x="16" y="20" width="44" height="58" rx="4" stroke="var(--border-hover)" />
                <rect x="24" y="28" width="44" height="58" rx="4" fill="var(--bg-elevated)" stroke="var(--text)" />
                <line x1="33" y1="42" x2="58" y2="42" stroke="var(--accent)" />
                <line x1="33" y1="52" x2="55" y2="52" stroke="var(--border-hover)" />
                <line x1="33" y1="62" x2="52" y2="62" stroke="var(--border-hover)" />
                <line x1="33" y1="72" x2="47" y2="72" stroke="var(--warm)" />
                <line x1="68" y1="44" x2="80" y2="57" stroke="var(--warm)" />
                <line x1="68" y1="57" x2="76" y2="57" stroke="var(--accent)" />
                <line x1="68" y1="70" x2="80" y2="57" stroke="var(--warm)" />
                <polygon points="88,37 107,57 88,77 69,57" fill="var(--bg-elevated)" stroke="var(--accent)" />
                <line x1="88" y1="37" x2="88" y2="77" stroke="var(--border-hover)" />
                <polygon points="88,49 95,57 88,65 81,57" stroke="var(--warm)" />
                <line x1="28" y1="98" x2="92" y2="98" stroke="var(--border-hover)" />
                <circle cx="28" cy="98" r="2.2" fill="var(--border-hover)" stroke="none" />
                <circle cx="60" cy="98" r="2.2" fill="var(--warm)" stroke="none" />
                <circle cx="92" cy="98" r="2.2" fill="var(--accent)" stroke="none" />
              </svg>""",
        ),
        "ai-telegram-bot": (
            "BOT-04 · EDGE RELAY",
            """<svg class="case-emblem-svg" viewBox="0 0 120 120" fill="none" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <circle cx="60" cy="60" r="39" stroke="var(--border-hover)" stroke-dasharray="3 5" />
                <circle cx="60" cy="60" r="21" stroke="var(--border)" />
                <line x1="60" y1="47" x2="60" y2="27" stroke="var(--warm)" />
                <line x1="71" y1="67" x2="88" y2="77" stroke="var(--accent)" />
                <line x1="49" y1="67" x2="32" y2="77" stroke="var(--accent)" />
                <circle cx="60" cy="21" r="6" fill="var(--bg-elevated)" stroke="var(--warm)" />
                <circle cx="60" cy="21" r="2" fill="var(--warm)" stroke="none" />
                <circle cx="93" cy="80" r="6" fill="var(--bg-elevated)" stroke="var(--text)" />
                <circle cx="93" cy="80" r="2" fill="var(--accent)" stroke="none" />
                <circle cx="27" cy="80" r="6" fill="var(--bg-elevated)" stroke="var(--text)" />
                <circle cx="27" cy="80" r="2" fill="var(--accent)" stroke="none" />
                <circle cx="60" cy="60" r="13" fill="var(--bg-elevated)" stroke="var(--accent)" />
                <path d="M54 60 L66 54 L62 66 L59.5 61 Z" stroke="var(--text)" />
              </svg>""",
        ),
    }
    codename, svg = emblems.get(slug, emblems["fake-job-posting"])
    mobile_tile = f"""<div class="case-emblem-tile" aria-hidden="true">
                {svg}
              </div>"""
    desktop_card = f"""          <aside class="case-emblem-card" aria-label="{esc(codename)}">
            <div class="case-emblem-stage">
              <span class="emblem-tick emblem-tick-tl" aria-hidden="true"></span>
              <span class="emblem-tick emblem-tick-tr" aria-hidden="true"></span>
              <span class="emblem-tick emblem-tick-bl" aria-hidden="true"></span>
              <span class="emblem-tick emblem-tick-br" aria-hidden="true"></span>
              {svg}
            </div>
            <div class="case-emblem-footer">{esc(codename)}</div>
          </aside>"""
    return mobile_tile, desktop_card


def render_svg_diagram(diagram_type: str) -> str:
    """Return responsive, theme-aware inline SVG architecture diagrams for Python systems."""
    if diagram_type == "svg-email":
        return """
<svg class="svg-diagram" viewBox="0 0 920 230" role="img" aria-label="AI Email Assistant pipeline: IMAP BODY.PEEK[] to RFC-3834 Loop Guard to Pydantic Fail-Closed Gate to Message-ID Dedup and 120s Cooldown to Guarded SMTP Dispatch">
  <defs>
    <marker id="arr-sky" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)"/>
    </marker>
    <marker id="arr-em" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--emerald)"/>
    </marker>
  </defs>
  <rect x="12" y="42" width="152" height="116" rx="12" fill="var(--bg-elevated)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="88" y="76" text-anchor="middle" fill="var(--accent)" font-family="var(--font-mono)" font-size="11" font-weight="700">STAGE 01</text>
  <text x="88" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">IMAP Poller</text>
  <text x="88" y="122" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="11">BODY.PEEK[]</text>
  <text x="88" y="140" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">Non-destructive</text>

  <line x1="164" y1="100" x2="196" y2="100" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr-sky)"/>

  <rect x="200" y="42" width="156" height="116" rx="12" fill="var(--bg-elevated)" stroke="var(--amber)" stroke-width="1.5"/>
  <text x="278" y="76" text-anchor="middle" fill="var(--amber)" font-family="var(--font-mono)" font-size="11" font-weight="700">STAGE 02</text>
  <text x="278" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">RFC-3834 Guard</text>
  <text x="278" y="122" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="11">Loop Prevention</text>
  <text x="278" y="140" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">Drops bot storms</text>

  <line x1="356" y1="100" x2="388" y2="100" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr-sky)"/>

  <rect x="392" y="42" width="164" height="116" rx="12" fill="var(--bg-elevated)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="474" y="76" text-anchor="middle" fill="var(--accent)" font-family="var(--font-mono)" font-size="11" font-weight="700">STAGE 03</text>
  <text x="474" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">Pydantic Gate</text>
  <text x="474" y="122" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="11">Fail-Closed LLM</text>
  <text x="474" y="140" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">Fin/Legal block</text>

  <line x1="556" y1="100" x2="588" y2="100" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr-sky)"/>

  <rect x="592" y="42" width="156" height="116" rx="12" fill="var(--bg-elevated)" stroke="var(--amber)" stroke-width="1.5"/>
  <text x="670" y="76" text-anchor="middle" fill="var(--amber)" font-family="var(--font-mono)" font-size="11" font-weight="700">STAGE 04</text>
  <text x="670" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">State &amp; Limit</text>
  <text x="670" y="122" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="11">Message-ID Dedup</text>
  <text x="670" y="140" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="11">120s Cooldown</text>

  <line x1="748" y1="100" x2="778" y2="100" stroke="var(--emerald)" stroke-width="2" marker-end="url(#arr-em)"/>

  <rect x="782" y="42" width="126" height="116" rx="12" fill="var(--bg-elevated)" stroke="var(--emerald)" stroke-width="1.5"/>
  <text x="845" y="76" text-anchor="middle" fill="var(--emerald)" font-family="var(--font-mono)" font-size="11" font-weight="700">DISPATCH</text>
  <text x="845" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">SMTP Reply</text>
  <text x="845" y="122" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">Verified safe</text>
  <text x="845" y="140" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">or halt closed</text>

  <text x="460" y="198" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="11">Any schema error, loop header, or financial/legal flag halts reply without mutating mailbox Seen flags.</text>
</svg>"""

    if diagram_type == "svg-docudigest":
        return """
<svg class="svg-diagram" viewBox="0 0 920 220" role="img" aria-label="DocuDigest pipeline: PDF Input to Layout Extraction to Sliding-Window Chunker to Adaptive Gemini Summarizer to Markdown and JSON Export">
  <defs>
    <marker id="arr-dd" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)"/>
    </marker>
    <marker id="arr-dd-em" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--emerald)"/>
    </marker>
  </defs>
  <rect x="12" y="42" width="144" height="114" rx="12" fill="var(--bg-elevated)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="84" y="76" text-anchor="middle" fill="var(--accent)" font-family="var(--font-mono)" font-size="11" font-weight="700">INGEST</text>
  <text x="84" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">PDF Input</text>
  <text x="84" y="124" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="11">CLI Arguments</text>

  <line x1="156" y1="99" x2="188" y2="99" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr-dd)"/>

  <rect x="192" y="42" width="160" height="114" rx="12" fill="var(--bg-elevated)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="272" y="76" text-anchor="middle" fill="var(--accent)" font-family="var(--font-mono)" font-size="11" font-weight="700">EXTRACT</text>
  <text x="272" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">Layout Parser</text>
  <text x="272" y="124" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">Reading-order blocks</text>

  <line x1="352" y1="99" x2="384" y2="99" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr-dd)"/>

  <rect x="388" y="42" width="164" height="114" rx="12" fill="var(--bg-elevated)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="470" y="76" text-anchor="middle" fill="var(--accent)" font-family="var(--font-mono)" font-size="11" font-weight="700">SEGMENT</text>
  <text x="470" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">Sliding Window</text>
  <text x="470" y="124" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">Bounded overlap</text>

  <line x1="552" y1="99" x2="584" y2="99" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr-dd)"/>

  <rect x="588" y="42" width="156" height="114" rx="12" fill="var(--bg-elevated)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="666" y="76" text-anchor="middle" fill="var(--accent)" font-family="var(--font-mono)" font-size="11" font-weight="700">SYNTHESIZE</text>
  <text x="666" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">Adaptive Gemini</text>
  <text x="666" y="124" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">Single / Multi-pass</text>

  <line x1="744" y1="99" x2="774" y2="99" stroke="var(--emerald)" stroke-width="2" marker-end="url(#arr-dd-em)"/>

  <rect x="778" y="42" width="130" height="114" rx="12" fill="var(--bg-elevated)" stroke="var(--emerald)" stroke-width="1.5"/>
  <text x="843" y="76" text-anchor="middle" fill="var(--emerald)" font-family="var(--font-mono)" font-size="11" font-weight="700">EXPORT</text>
  <text x="843" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">MD + JSON</text>
  <text x="843" y="124" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">Dual structured</text>

  <text x="460" y="192" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="11">Modular stage boundaries keep extraction, chunk sizing, and export schemas decoupled.</text>
</svg>"""

    return """
<svg class="svg-diagram" viewBox="0 0 920 220" role="img" aria-label="AI Telegram Bot flow: User to Cloudflare Worker DPI Relay to Async Python Bot to Per-User Sliding Window and ADMIN_USER_ID RBAC to Gemini API">
  <defs>
    <marker id="arr-tg" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)"/>
    </marker>
    <marker id="arr-tg-em" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--emerald)"/>
    </marker>
  </defs>
  <rect x="12" y="42" width="136" height="114" rx="12" fill="var(--bg-elevated)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="80" y="76" text-anchor="middle" fill="var(--accent)" font-family="var(--font-mono)" font-size="11" font-weight="700">CLIENT</text>
  <text x="80" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">Telegram User</text>
  <text x="80" y="124" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="11">5 Bot Commands</text>

  <line x1="148" y1="99" x2="180" y2="99" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr-tg)"/>

  <rect x="184" y="42" width="174" height="114" rx="12" fill="var(--bg-elevated)" stroke="var(--amber)" stroke-width="1.5"/>
  <text x="271" y="76" text-anchor="middle" fill="var(--amber)" font-family="var(--font-mono)" font-size="11" font-weight="700">EDGE BRIDGE</text>
  <text x="271" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">Cloudflare Worker</text>
  <text x="271" y="124" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">Reverse proxy / DPI</text>

  <line x1="358" y1="99" x2="390" y2="99" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr-tg)"/>

  <rect x="394" y="42" width="166" height="114" rx="12" fill="var(--bg-elevated)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="477" y="76" text-anchor="middle" fill="var(--accent)" font-family="var(--font-mono)" font-size="11" font-weight="700">RUNTIME</text>
  <text x="477" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">Async Python Bot</text>
  <text x="477" y="124" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="11">ADMIN_USER_ID</text>

  <line x1="560" y1="99" x2="592" y2="99" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr-tg)"/>

  <rect x="596" y="42" width="156" height="114" rx="12" fill="var(--bg-elevated)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="674" y="76" text-anchor="middle" fill="var(--accent)" font-family="var(--font-mono)" font-size="11" font-weight="700">CONTEXT</text>
  <text x="674" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">Sliding Memory</text>
  <text x="674" y="124" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">Isolated per user</text>

  <line x1="752" y1="99" x2="782" y2="99" stroke="var(--emerald)" stroke-width="2" marker-end="url(#arr-tg-em)"/>

  <rect x="786" y="42" width="122" height="114" rx="12" fill="var(--bg-elevated)" stroke="var(--emerald)" stroke-width="1.5"/>
  <text x="847" y="76" text-anchor="middle" fill="var(--emerald)" font-family="var(--font-mono)" font-size="11" font-weight="700">INFERENCE</text>
  <text x="847" y="100" text-anchor="middle" fill="var(--text)" font-family="var(--font-sans)" font-size="14" font-weight="700">Gemini API</text>
  <text x="847" y="124" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-sans)" font-size="11">Async response</text>

  <text x="460" y="192" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="11">Edge proxy bridges restricted networks while RBAC guards /stop and operational controls.</text>
</svg>"""


def render_email_buttons(data: dict, compact: bool = False) -> str:
    ep = data["profile"]["links"]["emailParts"]
    u = esc(ep["user"])
    d = esc(ep["domain"])
    if compact:
        return (
            f'<li><button type="button" class="contact-pill" data-email-open data-u="{u}" data-d="{d}" '
            f'aria-label="Compose email">{icon("mail", "icon-sm")}<span>Email</span></button></li>\n'
            f'          <li><button type="button" class="contact-pill" data-email-copy data-u="{u}" data-d="{d}" '
            f'aria-label="Copy email address to clipboard">{icon("copy", "icon-sm")}'
            f'<span data-copy-label>Copy Email</span></button></li>'
        )
    return (
        f'<div class="cta-row">'
        f'<button type="button" class="btn btn-primary btn-sm" data-email-open data-u="{u}" data-d="{d}">'
        f'{icon("mail", "icon-sm")}<span>Open in Gmail / Mail</span></button>'
        f'<button type="button" class="btn btn-secondary btn-sm" data-email-copy data-u="{u}" data-d="{d}">'
        f'{icon("copy", "icon-sm")}<span data-copy-label>Copy Email</span></button>'
        f"</div>"
    )


def render_page(
    data: dict,
    *,
    title: str,
    description: str,
    canonical_path: str,
    active_nav: str,
    main_html: str,
    extra_scripts: list[str] | None = None,
    og_image: str | None = None,
    og_image_alt: str | None = None,
    noindex: bool = False,
    json_ld: dict | None = None,
) -> str:
    site = data["site"]
    profile = data["profile"]
    links = profile["links"]
    canonical_url = site["baseUrl"].rstrip("/") + canonical_path
    og_img_url = site["baseUrl"].rstrip("/") + (og_image or site["defaultOgImage"])
    og_alt = og_image_alt or f"{profile['name']} — {profile['positioning']} social card"

    canonical_or_robots_html = (
        '<meta name="robots" content="noindex, follow" />'
        if noindex
        else f'<link rel="canonical" href="{esc(canonical_url)}" />'
    )

    json_ld_html = ""
    if json_ld:
        ld_str = json.dumps(json_ld, ensure_ascii=False, indent=2).replace("</", "<\\/")
        json_ld_html = (
            '\n  <!-- Structured Data (JSON-LD) -->\n'
            '  <script type="application/ld+json">\n'
            f"{ld_str}\n"
            "  </script>"
        )

    nav_items = [
        ("home", "Home", "/"),
        ("projects", "Projects", "/projects/"),
        ("about", "About", "/about/"),
        ("contact", "Contact", "/contact/"),
    ]

    def nav_list() -> str:
        items = []
        for key, label, href in nav_items:
            current = ' aria-current="page"' if key == active_nav else ""
            items.append(f'<li><a href="{href}"{current}>{esc(label)}</a></li>')
        return "\n          ".join(items)

    scripts = ["/js/theme.js", "/js/nav.js", "/js/contact.js", "/js/motion.js"]
    if extra_scripts:
        for s in extra_scripts:
            if s not in scripts:
                scripts.append(s)
    scripts_html = "\n  ".join(f'<script defer src="{s}"></script>' for s in scripts)

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />
  <meta name="author" content="{esc(profile['name'])}" />
  <meta name="color-scheme" content="dark light" />
  <meta name="theme-color" content="{esc(site['themeColorDark'])}" />
  {canonical_or_robots_html}

  <!-- OpenGraph Metadata -->
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{esc(canonical_url)}" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:image" content="{esc(og_img_url)}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="{esc(og_alt)}" />

  <!-- Twitter Card Metadata -->
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(description)}" />
  <meta name="twitter:image" content="{esc(og_img_url)}" />
  <meta name="twitter:image:alt" content="{esc(og_alt)}" />{json_ld_html}

  <!-- Inline SVG Favicon -->
  <link rel="icon" type="image/svg+xml" href="{FAVICON_URI}" />

  <!-- Editorial Typography (Inter + JetBrains Mono with swap fallback) -->
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" />

  <!-- Prevent dark/light theme flash before paint -->
  <script>
    (function () {{
      try {{
        var saved = localStorage.getItem("su-theme");
        if (saved === "light" || saved === "dark") {{
          document.documentElement.setAttribute("data-theme", saved);
          if (saved === "light") {{
            var m = document.querySelector('meta[name="theme-color"]');
            if (m) m.setAttribute("content", "#FAF9F7");
          }}
        }}
      }} catch (_e) {{}}
    }})();
  </script>

  <link rel="stylesheet" href="/css/tokens.css" />
  <link rel="stylesheet" href="/css/base.css" />
  <link rel="stylesheet" href="/css/layout.css" />
  <link rel="stylesheet" href="/css/components.css" />
  <link rel="stylesheet" href="/css/motion.css" />
  {scripts_html}
</head>
<body>
  <div class="bg-ambient" aria-hidden="true">
    <div class="bg-grid"></div>
    <div class="bg-aurora"></div>
  </div>

  <a class="skip-link" href="#main-content">Skip to content</a>

  <header class="site-header">
    <div class="container nav-inner">
      <a class="brand" href="/" aria-label="{esc(profile['name'])} — Home">
        <span class="brand-badge" aria-hidden="true">{esc(profile['monogram'])}</span>
        <span>{esc(profile['name'])}</span>
      </a>

      <nav aria-label="Primary navigation">
        <ul class="nav-links">
          {nav_list()}
        </ul>
      </nav>

      <div class="nav-actions">
        <button
          id="theme-toggle"
          class="icon-btn"
          type="button"
          aria-pressed="false"
          aria-label="Switch to light theme"
        >
          {icon("sun", "icon-sun")}
          {icon("moon", "icon-moon")}
          <span data-theme-label>Light</span>
        </button>

        <button
          id="mobile-menu-btn"
          class="icon-btn"
          type="button"
          aria-expanded="false"
          aria-controls="mobile-menu-panel"
          aria-label="Open navigation menu"
        >
          {icon("menu", "icon-menu")}
          {icon("x", "icon-close")}
        </button>
      </div>
    </div>

    <div id="mobile-menu-panel" class="mobile-menu-panel">
      <ul>
        {nav_list()}
      </ul>
    </div>
  </header>

  <main id="main-content">
{main_html}
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-top">
        <div class="footer-brand">
          <span class="brand-badge" aria-hidden="true">{esc(profile['monogram'])}</span>
          <div>
            <strong style="font-size:1.05rem;">{esc(profile['name'])}</strong>
            <p class="section-desc" style="margin-top:0.2rem;font-size:0.88rem;">{esc(profile['positioning'])}</p>
          </div>
        </div>

        <ul class="footer-links" aria-label="Footer contact and social links">
          <li>
            <a class="contact-pill" href="{esc(links['github'])}" target="_blank" rel="noopener noreferrer">
              {icon("github", "icon-sm")}<span>GitHub</span>
            </a>
          </li>
          <li>
            <a class="contact-pill" href="{esc(links['linkedin'])}" target="_blank" rel="noopener noreferrer">
              {icon("linkedin", "icon-sm")}<span>LinkedIn</span>
            </a>
          </li>
          {render_email_buttons(data, compact=True)}
          <li class="footer-location">
            <span class="contact-meta-pill">
              {icon("map-pin", "icon-sm")}<span>{esc(profile['location'])}</span>
            </span>
          </li>
        </ul>
      </div>

      <div class="footer-bottom">
        <span>{esc(profile['name'])}</span>
        <span>Pre-rendered Static HTML5 / Modular CSS3 / Vanilla JS · GitHub Pages</span>
      </div>
    </div>
  </footer>

  <div id="contact-toast" class="toast" role="status" aria-live="polite" aria-atomic="true">
    {icon("check", "icon-sm")}
    <span data-toast-message>Email address copied to clipboard</span>
  </div>
</body>
</html>
"""


def render_project_card(project: dict, include_filter_attr: bool = False) -> str:
    filter_attr = (
        f' data-project-category="{esc(project["filterCategory"])}"'
        if include_filter_attr
        else ""
    )
    metrics_li = "".join(
        f"<li>{esc(m)}</li>" for m in project.get("cardMetrics", [])
    )
    tags_li = "".join(f"<li>{esc(t)}</li>" for t in project.get("tags", []))

    demo_btn = ""
    if project.get("liveDemoUrl"):
        demo_btn = (
            f'<a class="inline-link" href="{esc(project["liveDemoUrl"])}" '
            f'target="_blank" rel="noopener noreferrer">'
            f'{icon("external-link", "icon-sm")}<span>Live Demo</span></a>'
        )

    return f"""
        <article class="project-card" data-reveal{filter_attr}>
          <div>
            <div class="project-category">{esc(project["category"])}</div>
            <h3 class="project-title">{esc(project["title"])}</h3>
            <p class="project-summary">{render_inline(project["shortSummary"])}</p>
            <ul class="metric-pills" aria-label="Verified highlights">{metrics_li}</ul>
            <ul class="tag-list" aria-label="Technologies">{tags_li}</ul>
          </div>
          <div class="card-footer">
            <a class="btn btn-secondary btn-sm" href="/projects/{esc(project['slug'])}/">
              {icon("layers", "icon-sm")}<span>Read Case Study</span>{icon("arrow-right", "icon-sm")}
            </a>
            <div style="display:flex;gap:0.75rem;align-items:center;">
              {demo_btn}
              <a class="inline-link" href="{esc(project['repoUrl'])}" target="_blank" rel="noopener noreferrer">
                {icon("github", "icon-sm")}<span>GitHub</span>
              </a>
            </div>
          </div>
        </article>"""


def build_home(data: dict, profile_media: dict) -> str:
    profile = data["profile"]
    links = profile["links"]
    flagship = next(p for p in data["projects"] if p.get("featured"))
    systems = [p for p in data["projects"] if not p.get("featured")]

    summary_items = "\n".join(
        f"""          <div class="signal-item" data-reveal>
            <span class="signal-value">{esc(m['value'])}</span>
            <span class="signal-label">{esc(m['label'])}</span>
          </div>"""
        for m in data["homeSummaryMetrics"]
    )

    flagship_pills = "".join(
        f"<li>{esc(m)}</li>" for m in flagship["cardMetrics"]
    )
    systems_cards = "\n".join(render_project_card(p) for p in systems)
    portrait_html = render_portrait(
        profile_media, profile, loading="eager", fetchpriority="high"
    )

    main_html = f"""    <section class="hero-section">
      <div class="container">
        <div class="hero-grid">
          <div class="hero-copy">
            <div class="hero-meta">
              <span class="status-dot" aria-hidden="true"></span>
              <span>Open to AI/ML Roles · Sargodha, PK</span>
            </div>

            <h1 class="hero-title" data-type-once>{esc(profile['name'])}</h1>
            <p class="hero-role">{esc(profile['positioning'])}</p>
            <p class="hero-thesis">
              {esc(profile['thesis'])}
            </p>

            <div class="cta-row hero-ctas">
              <a class="btn btn-primary" href="/projects/{esc(flagship['slug'])}/">
                <span>Explore Flagship Case Study</span>{icon("arrow-right", "icon-sm")}
              </a>
              <a class="btn btn-secondary" href="{esc(links['liveDemo'])}" target="_blank" rel="noopener noreferrer">
                {icon("external-link", "icon-sm")}<span>View Live ML Demo</span>
              </a>
              <a class="hero-sublink" href="{esc(links['github'])}" target="_blank" rel="noopener noreferrer">
                {icon("github", "icon-sm")}<span>GitHub</span>{icon("external-link", "icon-sm")}
              </a>
            </div>
          </div>

          <div class="portrait-stage">
            {portrait_html}
            <div class="portrait-badges" aria-label="Verified flagship highlights">
              <span class="float-badge float-badge-top">
                <span class="float-badge-dot is-cobalt" aria-hidden="true"></span>
                <span>~121 ms CPU Inference</span>
              </span>
              <span class="float-badge float-badge-bottom">
                <span class="float-badge-dot" aria-hidden="true"></span>
                <span>0.9011 PR-AUC · Live ML</span>
              </span>
            </div>
          </div>
        </div>

        <div class="signal-strip">
          <div class="grid-4" data-reveal-group aria-label="Cross-portfolio engineering summary">
{summary_items}
          </div>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="spotlight-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">01 // Flagship Production System</span>
          <h2 id="spotlight-heading" class="section-title">Featured ML Case Study &amp; Audit</h2>
          <p class="section-desc">
            A 2-layer fraud detection pipeline audited for unseen-company decay (<code>62.57%</code> F1 under <code>StratifiedGroupKFold</code>), calibration, and 2012–2014 EMSCAD OOV drift.
          </p>
        </div>

        <article class="spotlight-card" data-reveal>
          <div class="spotlight-header">
            <div>
              <h3 class="project-title" style="font-size:1.55rem;">{esc(flagship['title'])}</h3>
              <p class="project-subtitle">{esc(flagship['subtitle'])}</p>
              <p class="project-summary" style="max-width:66ch;">{render_inline(flagship['shortSummary'])}</p>
              <ul class="metric-pills" aria-label="Flagship verified metrics">{flagship_pills}</ul>
            </div>
            <div class="cta-row">
              <a class="btn btn-primary btn-sm" href="/projects/{esc(flagship['slug'])}/">
                <span>Read Full Audit</span>{icon("arrow-right", "icon-sm")}
              </a>
              <a class="btn btn-secondary btn-sm" href="{esc(flagship['liveDemoUrl'])}" target="_blank" rel="noopener noreferrer">
                {icon("external-link", "icon-sm")}<span>Live Demo</span>
              </a>
              <a class="btn btn-ghost btn-sm" href="{esc(flagship['repoUrl'])}" target="_blank" rel="noopener noreferrer">
                {icon("github", "icon-sm")}<span>GitHub ({esc(flagship['releaseTag'])})</span>
              </a>
            </div>
          </div>
        </article>
      </div>
    </section>

    <section class="section" aria-labelledby="systems-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">02 // Production Automation &amp; Pipelines</span>
          <h2 id="systems-heading" class="section-title">Systems &amp; AI Engineering</h2>
          <p class="section-desc">
            Each system has its own shareable case-study route with architecture flow diagrams, guardrails, and engineering tradeoffs.
          </p>
        </div>

        <div class="grid-3" data-reveal-group>
{systems_cards}
        </div>
      </div>
    </section>

    <section class="section-tight" aria-labelledby="home-cta-heading">
      <div class="container">
        <div class="card" data-reveal style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:1.25rem;">
          <div>
            <span class="eyebrow">03 // Next Step</span>
            <h2 id="home-cta-heading" class="section-title" style="font-size:1.45rem;">Hiring for Applied AI/ML or Python Systems?</h2>
            <p class="section-desc">{esc(profile['availability'])}</p>
          </div>
          <div class="cta-row">
            <a class="btn btn-primary" href="/contact/">
              {icon("mail", "icon-sm")}<span>Contact Hub</span>{icon("arrow-right", "icon-sm")}
            </a>
            <a class="btn btn-secondary" href="/about/">
              <span>Engineering Standards</span>
            </a>
          </div>
        </div>
      </div>
    </section>"""

    base_url = data["site"]["baseUrl"].rstrip("/")
    home_json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Person",
                "@id": f"{base_url}/#person",
                "name": profile["name"],
                "jobTitle": profile["positioning"],
                "description": profile["thesis"],
                "url": f"{base_url}/",
                "sameAs": [links["github"], links["linkedin"]],
                "alumniOf": {
                    "@type": "CollegeOrUniversity",
                    "name": "University of Sargodha",
                },
                "address": {
                    "@type": "PostalAddress",
                    "addressLocality": "Sargodha",
                    "addressCountry": "PK",
                },
                "knowsAbout": [
                    "Applied Machine Learning",
                    "PyTorch",
                    "scikit-learn",
                    "Python Systems Engineering",
                    "Probability Calibration",
                    "IMAP/SMTP Automation",
                ],
            },
            {
                "@type": "WebSite",
                "@id": f"{base_url}/#website",
                "url": f"{base_url}/",
                "name": f"{profile['name']} — {profile['positioning']}",
                "description": profile["thesis"],
                "author": {"@id": f"{base_url}/#person"},
            },
        ],
    }

    return render_page(
        data,
        title=f"{profile['name']} — {profile['positioning']}",
        description=profile["thesis"],
        canonical_path="/",
        active_nav="home",
        main_html=main_html,
        json_ld=home_json_ld,
    )


def build_projects_index(data: dict) -> str:
    profile = data["profile"]
    all_cards = "\n".join(
        render_project_card(p, include_filter_attr=True) for p in data["projects"]
    )
    upcoming_cards = "\n".join(
        f"""        <article class="upcoming-card" data-reveal>
          <div class="upcoming-top">
            <h3 class="project-title" style="margin:0;font-size:1.08rem;">{esc(u['name'])}</h3>
            <span class="upcoming-badge">{esc(u['status'])}</span>
          </div>
          <p class="section-desc" style="font-size:0.9rem;">{render_inline(u['description'])}</p>
        </article>"""
        for u in data["upcoming"]
    )

    main_html = f"""    <section class="page-header">
      <div class="container">
        <span class="eyebrow">{icon("layers", "icon-sm")}<span>Engineering Catalog</span></span>
        <h1 class="page-title">Production Systems &amp; ML Case Studies</h1>
        <p class="page-lead">
          Filter by discipline or open any project's dedicated URL to inspect architecture diagrams, failure-mode audits, and protocol guardrails.
        </p>
      </div>
    </section>

    <section class="section-tight" aria-labelledby="catalog-heading">
      <div class="container">
        <h2 id="catalog-heading" class="sr-only">Filterable project list</h2>
        <div class="filter-bar" role="group" aria-label="Filter projects by category">
          <button type="button" class="filter-pill" data-filter="all" aria-pressed="true">
            {icon("layers", "icon-sm")}<span>All (4)</span>
          </button>
          <button type="button" class="filter-pill" data-filter="ml-systems" aria-pressed="false">
            {icon("cpu", "icon-sm")}<span>ML Systems</span>
          </button>
          <button type="button" class="filter-pill" data-filter="automation-daemons" aria-pressed="false">
            {icon("shield", "icon-sm")}<span>Automation Daemons</span>
          </button>
          <button type="button" class="filter-pill" data-filter="pipelines-edge" aria-pressed="false">
            {icon("terminal", "icon-sm")}<span>Pipelines &amp; Edge</span>
          </button>
          <span id="filter-status" class="contact-meta-pill" aria-live="polite">Showing 4 projects</span>
        </div>

        <div class="grid-2" data-reveal-group>
{all_cards}
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="roadmap-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">Currently Engineering</span>
          <h2 id="roadmap-heading" class="section-title">Upcoming Economic-Driven AI Systems</h2>
          <p class="section-desc">
            Active architecture designs in progress — repositories will be published once benchmarked and audited.
          </p>
        </div>

        <div class="grid-2" data-reveal-group>
{upcoming_cards}
        </div>
      </div>
    </section>"""

    return render_page(
        data,
        title=f"Projects — {profile['name']}",
        description="Production ML systems, autonomous Python IMAP/SMTP daemons, PDF ingestion pipelines, and Cloudflare edge bots built and audited by Sibghat Ullah.",
        canonical_path="/projects/",
        active_nav="projects",
        main_html=main_html,
        extra_scripts=["/js/projects-filter.js"],
    )


def build_case_study(data: dict, project: dict, prev_proj: dict, next_proj: dict) -> str:
    profile = data["profile"]
    tags_li = "".join(f"<li>{esc(t)}</li>" for t in project.get("tags", []))

    action_btns = []
    if project.get("liveDemoUrl"):
        action_btns.append(
            f'<a class="btn btn-primary btn-sm" href="{esc(project["liveDemoUrl"])}" target="_blank" rel="noopener noreferrer">'
            f'{icon("external-link", "icon-sm")}<span>Open Live Streamlit Demo</span></a>'
        )
    action_btns.append(
        f'<a class="btn btn-secondary btn-sm" href="{esc(project["repoUrl"])}" target="_blank" rel="noopener noreferrer">'
        f'{icon("github", "icon-sm")}<span>GitHub Repository</span></a>'
    )
    if project.get("releaseUrl"):
        action_btns.append(
            f'<a class="btn btn-ghost btn-sm" href="{esc(project["releaseUrl"])}" target="_blank" rel="noopener noreferrer">'
            f'{icon("tag", "icon-sm")}<span>Release {esc(project["releaseTag"])} (SHA-256)</span></a>'
        )
    actions_html = "\n          ".join(action_btns)

    extra_scripts: list[str] = []
    lightbox_html = ""
    if project["diagramType"] == "image":
        d = project["diagram"]
        extra_scripts.append("/js/lightbox.js")
        diagram_block = f"""        <figure class="diagram-figure" data-reveal>
          <div class="diagram-toolbar">
            <span>{esc(d['title'])}</span>
            <button type="button" class="icon-btn" data-open-lightbox aria-label="Expand architecture diagram fullscreen">
              {icon("maximize", "icon-sm")}<span>Zoom Fullscreen</span>
            </button>
          </div>
          <div class="diagram-canvas">
            <picture>
              <source
                type="image/webp"
                srcset="{esc(d['webp800'])} 800w, {esc(d['webp1400'])} 1400w"
                sizes="(max-width: 767px) 92vw, 1040px"
              />
              <img
                src="{esc(d['pngSrc'])}"
                alt="{esc(d['alt'])}"
                width="{d['width']}"
                height="{d['height']}"
                loading="lazy"
                decoding="async"
              />
            </picture>
          </div>
          <figcaption class="diagram-caption">{esc(d['caption'])}</figcaption>
        </figure>"""

        lightbox_html = f"""
    <dialog id="diagram-lightbox" class="lightbox-dialog" aria-label="{esc(d['title'])} fullscreen preview">
      <div class="lightbox-header">
        <span>{esc(d['title'])} (3030 x 1590)</span>
        <button id="lightbox-close-btn" class="icon-btn" type="button" aria-label="Close diagram preview">
          {icon("x", "icon-sm")}<span>Close</span>
        </button>
      </div>
      <div class="lightbox-hint">Scroll horizontally or vertically to inspect fine diagram labels on mobile screens. Press Esc to close.</div>
      <div class="lightbox-body">
        <img data-src="{esc(d['pngSrc'])}" alt="{esc(d['alt'])}" width="{d['width']}" height="{d['height']}" decoding="async" />
      </div>
    </dialog>"""
    else:
        d = project["diagram"]
        diagram_block = f"""        <figure class="diagram-figure" data-reveal>
          <div class="diagram-toolbar">
            <span>{esc(d['title'])}</span>
            <span class="mono" style="font-size:0.74rem;color:var(--text-muted);">Theme-adaptive SVG</span>
          </div>
          <div class="svg-diagram-wrap">
            {render_svg_diagram(project['diagramType'])}
          </div>
          <figcaption class="diagram-caption">{esc(d['caption'])}</figcaption>
        </figure>"""

    deep_sections: list[str] = []

    if project.get("metrics"):
        metrics_cards = "\n".join(
            f"""          <div class="metric-box{' is-highlight' if m.get('highlight') else ''}" data-reveal>
            <div class="metric-label">{esc(m['label'])}</div>
            <div class="metric-value">{esc(m['value'])}</div>
            <div class="metric-detail">{esc(m['detail'])}</div>
          </div>"""
            for m in project["metrics"]
        )
        deep_sections.append(f"""    <section class="section-tight" aria-labelledby="metrics-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">Verified Production Metrics</span>
          <h2 id="metrics-heading" class="section-title">Measured Performance vs. Baseline</h2>
        </div>
        <div class="metrics-grid" data-reveal-group>
{metrics_cards}
        </div>
      </div>
    </section>""")

    if project.get("auditFindings"):
        audit_cards = []
        for fnd in project["auditFindings"]:
            tone = fnd.get("tone", "verified")
            ic_name = "alert-triangle" if tone == "caution" else ("shield" if tone == "accent" else "check-circle")
            audit_cards.append(f"""          <article class="audit-item" data-tone="{esc(tone)}" data-reveal>
            <div class="audit-item-top">
              <div class="audit-title-group">
                <span class="audit-icon">{icon(ic_name, "icon-sm")}</span>
                <h3 class="audit-item-title">{esc(fnd['id'])}. {render_inline(fnd['title'])}</h3>
              </div>
              <span class="audit-pill">{esc(fnd['metric'])}</span>
            </div>
            <p class="audit-item-detail">{render_inline(fnd['detail'])}</p>
          </article>""")
        deep_sections.append(f"""    <section id="audit" class="section" aria-labelledby="audit-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">Generalization &amp; Calibration Audit</span>
          <h2 id="audit-heading" class="section-title">6-Issue Honest Robustness Audit</h2>
          <p class="section-desc">{esc(project['auditIntro'])}</p>
        </div>
        <div class="grid-2" data-reveal-group>
{"".join(audit_cards)}
        </div>
      </div>
    </section>""")

    if project.get("engineeringDecisions"):
        dec_cards = "\n".join(
            f"""          <article class="card" data-reveal>
            <h3 class="project-title" style="font-size:1.05rem;">{render_inline(dec['title'])}</h3>
            <p class="project-summary" style="margin:0;">{render_inline(dec['detail'])}</p>
          </article>"""
            for dec in project["engineeringDecisions"]
        )
        deep_sections.append(f"""    <section class="section" aria-labelledby="decisions-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">System Design</span>
          <h2 id="decisions-heading" class="section-title">Key Engineering Decisions</h2>
        </div>
        <div class="grid-2" data-reveal-group>
{dec_cards}
        </div>
      </div>
    </section>""")

    if project.get("threatControls"):
        tc_cards = "\n".join(
            f"""          <article class="audit-item" data-tone="accent" data-reveal>
            <div class="audit-item-top">
              <div class="audit-title-group">
                <span class="audit-icon">{icon("shield", "icon-sm")}</span>
                <h3 class="audit-item-title">{esc(tc['threat'])}</h3>
              </div>
            </div>
            <p class="audit-item-detail">{render_inline(tc['control'])}</p>
          </article>"""
            for tc in project["threatControls"]
        )
        deep_sections.append(f"""    <section class="section-tight" aria-labelledby="threats-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">Failure-Mode Matrix</span>
          <h2 id="threats-heading" class="section-title">Threat &amp; Failure Controls</h2>
        </div>
        <div class="grid-2" data-reveal-group>
{tc_cards}
        </div>
      </div>
    </section>""")

    if project.get("sampleOutput"):
        deep_sections.append(f"""    <section class="section-tight" aria-labelledby="sample-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">Structured Output Contract</span>
          <h2 id="sample-heading" class="section-title">Sample JSON Export Schema</h2>
        </div>
        <pre data-reveal><code>{esc(project['sampleOutput'])}</code></pre>
      </div>
    </section>""")

    if project.get("commands"):
        cmd_cards = "\n".join(
            f"""          <article class="audit-item" data-tone="{'caution' if 'Admin' in c['scope'] else 'verified'}" data-reveal>
            <div class="audit-item-top">
              <h3 class="audit-item-title"><code>{esc(c['cmd'])}</code></h3>
              <span class="audit-pill">{render_inline(c['scope'])}</span>
            </div>
            <p class="audit-item-detail">{render_inline(c['desc'])}</p>
          </article>"""
            for c in project["commands"]
        )
        deep_sections.append(f"""    <section class="section-tight" aria-labelledby="commands-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">RBAC &amp; Command Controls</span>
          <h2 id="commands-heading" class="section-title">Operational Command Surface</h2>
        </div>
        <div class="grid-2" data-reveal-group>
{cmd_cards}
        </div>
      </div>
    </section>""")

    second_narrative_title = "Architecture &amp; Hardware Tradeoffs" if project.get("tradeoffs") else "System Architecture Summary"
    second_narrative_body = project.get("tradeoffs") or project.get("architectureSummary", "")

    emblem_tile_html, emblem_card_html = render_case_emblem(project["slug"])

    main_html = f"""    <section class="page-header">
      <div class="container">
        <a class="breadcrumb" href="/projects/">
          {icon("arrow-left", "icon-sm")}<span>Back to Projects</span>
        </a>
        <div class="case-hero-grid">
          <div class="case-hero-copy">
            <div>
              <span class="eyebrow case-hero-eyebrow">{esc(project['badge'])}</span>
            </div>
            <div class="case-title-row">
              {emblem_tile_html}
              <h1 class="page-title">{esc(project['title'])}</h1>
            </div>
            <p class="project-subtitle" style="margin-top:0.45rem;font-size:0.95rem;">{esc(project['subtitle'])}</p>
            <p class="page-lead">{render_inline(project['shortSummary'])}</p>

            <ul class="tag-list" style="margin-top:1.25rem;" aria-label="Project stack">{tags_li}</ul>

            <div class="cta-row">
              {actions_html}
            </div>
          </div>

{emblem_card_html}
        </div>
      </div>
    </section>

    <section class="section-tight" aria-labelledby="overview-heading">
      <div class="container">
        <h2 id="overview-heading" class="sr-only">Problem and Architecture Overview</h2>
        <div class="case-narrative" data-reveal-group>
          <article class="card" data-reveal>
            <span class="eyebrow">Problem Context</span>
            <h3 class="project-title" style="font-size:1.1rem;">Real-World Constraints</h3>
            <p class="project-summary" style="margin:0;">{render_inline(project['problem'])}</p>
          </article>
          <article class="card" data-reveal>
            <span class="eyebrow">Design Approach</span>
            <h3 class="project-title" style="font-size:1.1rem;">{second_narrative_title}</h3>
            <p class="project-summary" style="margin:0;">{render_inline(second_narrative_body)}</p>
          </article>
        </div>
      </div>
    </section>

    <section class="section-tight" aria-labelledby="arch-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">System Architecture</span>
          <h2 id="arch-heading" class="section-title">{esc(project['diagram']['title'])}</h2>
        </div>
{diagram_block}
      </div>
    </section>

{chr(10).join(deep_sections)}

    <section class="section-tight" aria-label="Project navigation">
      <div class="container">
        <div class="case-pager">
          <a class="btn btn-secondary btn-sm" href="/projects/{esc(prev_proj['slug'])}/">
            {icon("arrow-left", "icon-sm")}<span>Previous: {esc(prev_proj['title'])}</span>
          </a>
          <a class="btn btn-secondary btn-sm" href="/projects/{esc(next_proj['slug'])}/">
            <span>Next: {esc(next_proj['title'])}</span>{icon("arrow-right", "icon-sm")}
          </a>
        </div>
      </div>
    </section>{lightbox_html}"""

    base_url = data["site"]["baseUrl"].rstrip("/")
    meta_desc = (project.get("metaDescription") or project["shortSummary"]).replace("`", "")
    project_json_ld: dict = {
        "@context": "https://schema.org",
        "@type": "SoftwareSourceCode",
        "name": project["title"],
        "description": meta_desc,
        "url": f"{base_url}/projects/{project['slug']}/",
        "codeRepository": project["repoUrl"],
        "programmingLanguage": "Python",
        "keywords": project.get("tags", []),
        "author": {
            "@type": "Person",
            "name": profile["name"],
            "url": f"{base_url}/",
        },
    }
    if project.get("releaseTag"):
        project_json_ld["softwareVersion"] = project["releaseTag"]

    return render_page(
        data,
        title=f"{project['title']} — Case Study | {profile['name']}",
        description=meta_desc,
        canonical_path=f"/projects/{project['slug']}/",
        active_nav="projects",
        main_html=main_html,
        extra_scripts=extra_scripts,
        json_ld=project_json_ld,
    )


def build_about(data: dict, profile_media: dict) -> str:
    profile = data["profile"]
    about = data["about"]

    portrait_html = render_portrait(profile_media, profile, loading="eager")
    bio_html = "\n".join(f"<p>{render_inline(p)}</p>" for p in about["bioParagraphs"])

    process_cards = "\n".join(
        f"""        <article class="process-card" data-reveal>
          <div class="process-top">
            <span class="process-step">{esc(step['step'])}</span>
            <span class="stack-icon-box">{icon(step['icon'])}</span>
          </div>
          <h3 class="project-title" style="font-size:1.08rem;">{esc(step['step'])} · {esc(step['title'])}</h3>
          <p class="project-summary" style="margin:0;">{render_inline(step['detail'])}</p>
        </article>"""
        for step in about["processSteps"]
    )

    timeline_items = "\n".join(
        f"""        <article class="timeline-item" data-reveal>
          <div class="timeline-meta">
            {icon("calendar", "icon-sm")}
            <span>{esc(item['period'])}</span>
            <span class="upcoming-badge">{esc(item['badge'])}</span>
          </div>
          <h3 class="project-title" style="margin:0;font-size:1.12rem;">{esc(item['title'])}</h3>
          <p class="timeline-org">{esc(item['org'])}</p>
          <p class="project-summary" style="margin:0;">{render_inline(item['detail'])}</p>
        </article>"""
        for item in about["timeline"]
    )

    stack_cards = []
    for g in data["stackGroups"]:
        items_li = "".join(f"<li>{render_inline(i)}</li>" for i in g["items"])
        stack_cards.append(f"""        <article class="stack-card" data-reveal>
          <div class="stack-head">
            <span class="stack-icon-box">{icon(g['icon'])}</span>
            <h3 style="font-size:1.12rem;">{esc(g['title'])}</h3>
          </div>
          <p class="stack-subtitle">{esc(g['subtitle'])}</p>
          <ul class="stack-list">{items_li}</ul>
        </article>""")

    main_html = f"""    <section class="page-header">
      <div class="container">
        <div class="about-split">
          <div class="portrait-stage about-portrait">
            {portrait_html}
          </div>
          <div class="about-bio">
            <span class="eyebrow">Engineer Profile · {esc(profile['location'])}</span>
            <h1 class="page-title" style="margin-bottom:0.85rem;">About {esc(profile['name'])}</h1>
            {bio_html}
            <div class="cta-row" style="margin-top:1.5rem;">
              <a class="btn btn-primary btn-sm" href="/projects/fake-job-posting/">
                <span>Inspect Flagship Audit</span>{icon("arrow-right", "icon-sm")}
              </a>
              <a class="btn btn-secondary btn-sm" href="/contact/">
                {icon("mail", "icon-sm")}<span>Contact Hub</span>
              </a>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="process-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">01 // How I Engineer</span>
          <h2 id="process-heading" class="section-title">Four-Stage Engineering Workflow</h2>
          <p class="section-desc">
            From catching silent distribution shift before trusting metrics to shipping verified artifacts that run smoothly on everyday hardware.
          </p>
        </div>

        <div class="grid-2" data-reveal-group>
{process_cards}
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="timeline-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">02 // Education &amp; Build Track</span>
          <h2 id="timeline-heading" class="section-title">Academic Foundation &amp; Current Focus</h2>
        </div>

        <div class="timeline-list" data-reveal-group>
{timeline_items}
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="stack-heading">
      <div class="container">
        <div class="section-header" data-reveal>
          <span class="eyebrow">03 // Capabilities</span>
          <h2 id="stack-heading" class="section-title">Stack &amp; Engineering Standards</h2>
          <p class="section-desc">
            Grouped by systems discipline — verifiable tools and engineering practices with zero fake skill-percentage bars.
          </p>
        </div>

        <div class="grid-3" data-reveal-group>
{chr(10).join(stack_cards)}
        </div>
      </div>
    </section>"""

    return render_page(
        data,
        title=f"About — {profile['name']}",
        description="Engineering workflow, forensic ML auditing mindset, BSIT education (2024–2028), and technical stack of Sibghat Ullah.",
        canonical_path="/about/",
        active_nav="about",
        main_html=main_html,
    )


def build_contact(data: dict) -> str:
    profile = data["profile"]
    links = profile["links"]

    main_html = f"""    <section class="page-header">
      <div class="container">
        <span class="eyebrow">Contact &amp; Hiring Hub</span>
        <h1 class="page-title">Let's Talk Engineering</h1>
        <p class="page-lead">{esc(profile['availability'])}</p>
      </div>
    </section>

    <section class="section" aria-labelledby="channels-heading">
      <div class="container">
        <h2 id="channels-heading" class="sr-only">Direct contact channels</h2>
        <div class="grid-2" data-reveal-group>
          <article class="contact-card" data-reveal>
            <div>
              <div class="contact-card-head">
                <span class="stack-icon-box">{icon("mail")}</span>
                <div>
                  <h3 class="project-title" style="margin:0;font-size:1.1rem;">Gmail / Direct Email</h3>
                  <p class="section-desc" style="font-size:0.86rem;">Fastest channel for interviews, internships, and engineering reviews.</p>
                </div>
              </div>
            </div>
            {render_email_buttons(data, compact=False)}
          </article>

          <article class="contact-card" data-reveal>
            <div>
              <div class="contact-card-head">
                <span class="stack-icon-box">{icon("github")}</span>
                <div>
                  <h3 class="project-title" style="margin:0;font-size:1.1rem;">GitHub</h3>
                  <p class="section-desc" style="font-size:0.86rem;">Inspect commit history, release artifacts, and full source code.</p>
                </div>
              </div>
            </div>
            <div>
              <a class="btn btn-secondary btn-sm" href="{esc(links['github'])}" target="_blank" rel="noopener noreferrer">
                {icon("github", "icon-sm")}<span>github.com/{esc(links['githubHandle'])}</span>{icon("external-link", "icon-sm")}
              </a>
            </div>
          </article>

          <article class="contact-card" data-reveal>
            <div>
              <div class="contact-card-head">
                <span class="stack-icon-box">{icon("linkedin")}</span>
                <div>
                  <h3 class="project-title" style="margin:0;font-size:1.1rem;">LinkedIn</h3>
                  <p class="section-desc" style="font-size:0.86rem;">Professional background, education, and direct recruiter messaging.</p>
                </div>
              </div>
            </div>
            <div>
              <a class="btn btn-secondary btn-sm" href="{esc(links['linkedin'])}" target="_blank" rel="noopener noreferrer">
                {icon("linkedin", "icon-sm")}<span>View LinkedIn Profile</span>{icon("external-link", "icon-sm")}
              </a>
            </div>
          </article>

          <article class="contact-card" data-reveal>
            <div>
              <div class="contact-card-head">
                <span class="stack-icon-box">{icon("map-pin")}</span>
                <div>
                  <h3 class="project-title" style="margin:0;font-size:1.1rem;">Location &amp; Timezone</h3>
                  <p class="section-desc" style="font-size:0.86rem;">Available for remote engineering collaborations worldwide.</p>
                </div>
              </div>
            </div>
            <div class="contact-meta-pill" style="padding-left:0;">
              {icon("map-pin", "icon-sm")}<span>{esc(profile['location'])} · {esc(profile['timezone'])}</span>
            </div>
          </article>
        </div>
      </div>
    </section>"""

    return render_page(
        data,
        title=f"Contact — {profile['name']}",
        description="Reach Sibghat Ullah via GitHub, LinkedIn, or Gmail for applied AI/ML engineering internships, Python systems roles, and collaborations.",
        canonical_path="/contact/",
        active_nav="contact",
        main_html=main_html,
    )


def build_404(data: dict) -> str:
    profile = data["profile"]
    main_html = f"""    <section class="hero-section">
      <div class="container">
        <span class="eyebrow">HTTP 404 · Route Not Found</span>
        <h1 class="hero-title">Page Not Found</h1>
        <p class="hero-thesis">
          The URL you requested does not exist on this portfolio. Jump back to the homepage or browse the full engineering catalog.
        </p>
        <div class="cta-row">
          <a class="btn btn-primary" href="/">
            {icon("arrow-left", "icon-sm")}<span>Return Home</span>
          </a>
          <a class="btn btn-secondary" href="/projects/">
            {icon("layers", "icon-sm")}<span>Browse Projects</span>
          </a>
        </div>
      </div>
    </section>"""

    return render_page(
        data,
        title=f"404 — Page Not Found | {profile['name']}",
        description="Requested page was not found on Sibghat Ullah's engineering portfolio.",
        canonical_path="/404.html",
        active_nav="",
        main_html=main_html,
        noindex=True,
    )


def build_sitemap(data: dict) -> str:
    base_url = data["site"]["baseUrl"].rstrip("/")
    routes = [
        ("/", "1.0"),
        ("/projects/", "0.9"),
        *[(f"/projects/{p['slug']}/", "0.85") for p in data["projects"]],
        ("/about/", "0.8"),
        ("/contact/", "0.8"),
    ]
    entries = "\n".join(
        f"  <url>\n    <loc>{esc(base_url + path)}</loc>\n    <priority>{prio}</priority>\n  </url>"
        for path, prio in routes
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n"
        "</urlset>\n"
    )


def build_robots(data: dict) -> str:
    base_url = data["site"]["baseUrl"].rstrip("/")
    return f"User-agent: *\nAllow: /\n\nSitemap: {base_url}/sitemap.xml\n"


def write_output(rel_path: str, content: str) -> None:
    target = ROOT / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8", newline="\n")
    print(f"GENERATED: {rel_path} ({len(content.encode('utf-8'))} bytes)")


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    profile_media = prepare_profile_media()
    projects = data["projects"]

    write_output("index.html", build_home(data, profile_media))
    write_output("projects/index.html", build_projects_index(data))

    for idx, project in enumerate(projects):
        prev_p = projects[(idx - 1) % len(projects)]
        next_p = projects[(idx + 1) % len(projects)]
        write_output(
            f"projects/{project['slug']}/index.html",
            build_case_study(data, project, prev_p, next_p),
        )

    write_output("about/index.html", build_about(data, profile_media))
    write_output("contact/index.html", build_contact(data))
    write_output("404.html", build_404(data))
    write_output("sitemap.xml", build_sitemap(data))
    write_output("robots.txt", build_robots(data))
    print(f"BUILD COMPLETE: {5 + len(projects)} static HTML pages + sitemap.xml + robots.txt generated.")


if __name__ == "__main__":
    main()
