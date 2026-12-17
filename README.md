# Sibghat-Ullah016.github.io

Minimal, zero-build engineering portfolio for **Sibghat Ullah** — Applied AI/ML & Python Systems Engineer.

Built with pure semantic HTML5, modern CSS3 (custom properties, Grid/Flexbox, dark-mode-first + light theme toggle), and lightweight vanilla JavaScript. No frameworks, no bundlers, no `node_modules`.

## Folder Structure

```text
Sibghat-Ullah016.github.io/
├── index.html                  # Semantic HTML5 shell, SEO/OpenGraph tags, inline SVG favicon
├── css/
│   └── styles.css              # Design tokens, dark/light themes, responsive breakpoints, drawer/lightbox
├── data/
│   └── projects.js             # Single source of truth for flagship audits, systems cards, stack, upcoming work
├── js/
│   └── main.js                 # Safe DOM renderer, localStorage theme toggle, accessible specs drawer & lightbox
├── assets/
│   └── hybrid_architecture.png # 2-Layer Hybrid Fake Job Posting Detection architecture diagram
├── .gitignore
└── README.md
```

## Before Pushing to GitHub Pages

1. Open `data/projects.js` and fill in your contact placeholders under `profile.links`:
   - `linkedin.url` (e.g., `"https://www.linkedin.com/in/your-handle"`)
   - `email.address` (e.g., `"your.professional.email@domain.com"`)
2. Preview locally:
   ```powershell
   python -m http.server 8080
   ```
   Then open `http://localhost:8080` in your browser (or open `index.html` directly).
3. Create the public repository `Sibghat-Ullah016/Sibghat-Ullah016.github.io` on GitHub and push `main`:
   ```powershell
   git remote add origin https://github.com/Sibghat-Ullah016/Sibghat-Ullah016.github.io.git
   git push -u origin main
   ```
4. In GitHub **Settings -> Pages**, confirm **Deploy from a branch** is set to `main` / `/ (root)`. Your site will publish at `https://sibghat-ullah016.github.io/`.

## Adding New Projects Later

You do not need to edit HTML to add a new project or promote a second flagship:
- **Add a new Flagship Case Study:** Append one object to `window.PORTFOLIO_DATA.flagships` in `data/projects.js`.
- **Add a new Systems Card:** Append one object to `window.PORTFOLIO_DATA.systems` in `data/projects.js`.
- **Promote `LeakGuard` or `ScopePrice`:** Move its entry from `upcoming` into `systems` or `flagships` once benchmarked and audited.
