# Sibghat-Ullah016.github.io

Pre-rendered, zero-dependency multi-page engineering portfolio for **Sibghat Ullah** — Applied AI/ML & Python Systems Engineer.

Built from a single JSON source of truth (`data/portfolio.json`) via a standard-library Python static site generator (`scripts/build.py`), shipping modular CSS3, tiny single-responsibility vanilla JS modules, inline SVG icons, and responsive WebP/PNG assets. No React, no npm, no `node_modules`, no client-side empty mount containers.

## Multi-Page Route Map

- `/` (`index.html`) — Executive overview, non-duplicated cross-portfolio metrics, Flagship #1 spotlight, and Systems previews
- `/projects/` (`projects/index.html`) — Interactive category-filterable project catalog + `Currently Engineering` roadmap (`LeakGuard`, `ScopePrice`)
- `/projects/fake-job-posting/` — Flagship #1 case study with responsive WebP/PNG diagram, `<dialog>` mobile-zoom lightbox, verified metrics, and 6-issue audit
- `/projects/ai-email-assistant/` — IMAP/SMTP triage daemon case study with inline SVG pipeline diagram and threat-control matrix
- `/projects/docudigest/` — Layout-aware PDF ingestion CLI case study with inline SVG pipeline and sample JSON contract
- `/projects/ai-telegram-bot/` — Async Gemini Telegram bot + Cloudflare Worker DPI relay case study with RBAC command surface
- `/about/` — Audit-first engineering philosophy, constrained CPU mindset, BSIT context, and 3-pillar Stack & Standards
- `/contact/` — Hiring hub with GitHub, canonical LinkedIn, Gmail + one-click Copy Email (with accessible toast), and `Sargodha, Pakistan`
- `/404.html` — Branded GitHub Pages fallback route

## Folder Structure

```text
Sibghat-Ullah016.github.io/
├── data/
│   └── portfolio.json              # Single source of truth for all routes and projects
├── scripts/
│   ├── build.py                    # Zero-dependency Python static site generator
│   └── verify_site.py              # Read-only HTML/link/heading/privacy verifier
├── css/
│   ├── tokens.css                  # Dark/light color tokens, Inter + JetBrains Mono
│   ├── base.css                    # Reset, typography scale, inline <code> pills, focus rings
│   ├── layout.css                  # Sticky navbar, 1->2->3 responsive grids, footer
│   ├── components.css              # Cards, SVG diagrams, <dialog> lightbox, filter pills, toast
│   └── motion.css                  # Ambient grid/aurora, 2-col portrait hero, @view-transition, spotlights
├── js/
│   ├── theme.js                    # Sun/Moon SVG + <meta name="theme-color"> + localStorage sync
│   ├── nav.js                      # 44x44 mobile nav toggle, Escape & outside-click close
│   ├── lightbox.js                 # Native <dialog>.showModal() controller with focus restore
│   ├── projects-filter.js          # Progressive client-side filtering on /projects/
│   ├── contact.js                  # On-click mailto + clipboard Copy Email with aria-live toast
│   └── motion.js                   # Single-pass typing, IntersectionObserver reveals, rAF spotlight
├── assets/
│   ├── profile.jpg                 # Natural portrait source (auto-converted to 400w/800w WebP)
│   ├── profile-400.webp
│   ├── profile-800.webp
│   ├── hybrid_architecture.png     # Full-resolution 3030x1590 fallback & lightbox asset
│   ├── hybrid_architecture-800.webp
│   ├── hybrid_architecture-1400.webp
│   └── og-card.png                 # Dedicated 1200x630 Obsidian Graphite OpenGraph social card
├── index.html, 404.html, projects/, about/, contact/
├── .gitignore
└── README.md
```

## Build, Verify & Preview Locally

1. **Rebuild all static HTML pages** after editing `data/portfolio.json`:
   ```powershell
   python scripts/build.py
   ```
2. **Run automated static verification** (links, assets, headings, JS/CSS syntax, privacy hygiene):
   ```powershell
   python scripts/verify_site.py
   ```
3. **Preview locally over HTTP** (required because pages use root-relative `/css/...`, `/js/...`, and `/projects/...` paths):
   ```powershell
   python -m http.server 8000
   ```
   Open `http://localhost:8000` in your browser and inspect desktop (`1440px`), tablet (`768px`), and mobile (`375px`) viewports.

## Adding Future Projects (`LeakGuard`, `ScopePrice`)

1. Append a new project object to `projects` inside `data/portfolio.json` (and remove it from `upcoming` once shipped).
2. Run `python scripts/build.py` — the generator automatically creates `/projects/<slug>/index.html`, updates `/projects/index.html`, links previous/next case-study navigation, and updates the homepage.
3. Run `python scripts/verify_site.py` before committing and pushing to `main`.
