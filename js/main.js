(function () {
  "use strict";

  const THEME_STORAGE_KEY = "su-theme";
  const data = window.PORTFOLIO_DATA;

  if (!data) {
    return;
  }

  /* ------------------------------------------------------------------
     Tiny safe DOM builder (avoids innerHTML string interpolation)
     ------------------------------------------------------------------ */
  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (key) {
        const val = attrs[key];
        if (val === undefined || val === null || val === false) return;
        if (key === "className") {
          node.className = val;
        } else if (key === "text") {
          node.textContent = val;
        } else if (key.startsWith("on") && typeof val === "function") {
          node.addEventListener(key.slice(2).toLowerCase(), val);
        } else {
          node.setAttribute(key, String(val));
        }
      });
    }
    if (children) {
      const list = Array.isArray(children) ? children : [children];
      list.forEach(function (child) {
        if (child === null || child === undefined || child === false) return;
        if (typeof child === "string") {
          node.appendChild(document.createTextNode(child));
        } else {
          node.appendChild(child);
        }
      });
    }
    return node;
  }

  /* ------------------------------------------------------------------
     Theme Management (Dark-first + localStorage persistence)
     ------------------------------------------------------------------ */
  function getActiveTheme() {
    return document.documentElement.getAttribute("data-theme") === "light"
      ? "light"
      : "dark";
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      localStorage.setItem(THEME_STORAGE_KEY, theme);
    } catch (_err) {
      // Storage unavailable (private browsing / restricted mode)
    }
    updateThemeButton(theme);
  }

  function updateThemeButton(theme) {
    const btn = document.getElementById("theme-toggle");
    if (!btn) return;
    const isLight = theme === "light";
    btn.setAttribute("aria-pressed", String(isLight));
    btn.setAttribute(
      "aria-label",
      isLight ? "Switch to dark theme" : "Switch to light theme"
    );
    const labelEl = btn.querySelector("[data-theme-label]");
    if (labelEl) {
      labelEl.textContent = isLight ? "Dark" : "Light";
    }
  }

  function initThemeToggle() {
    updateThemeButton(getActiveTheme());
    const btn = document.getElementById("theme-toggle");
    if (!btn) return;
    btn.addEventListener("click", function () {
      applyTheme(getActiveTheme() === "dark" ? "light" : "dark");
    });
  }

  /* ------------------------------------------------------------------
     Mobile Navigation Toggle
     ------------------------------------------------------------------ */
  function initMobileNav() {
    const btn = document.getElementById("mobile-menu-btn");
    const panel = document.getElementById("mobile-menu-panel");
    if (!btn || !panel) return;

    function setOpen(open) {
      panel.classList.toggle("is-open", open);
      btn.setAttribute("aria-expanded", String(open));
    }

    btn.addEventListener("click", function () {
      setOpen(!panel.classList.contains("is-open"));
    });

    panel.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        setOpen(false);
      });
    });
  }

  /* ------------------------------------------------------------------
     Render Flagship Case Study Section
     ------------------------------------------------------------------ */
  function renderFlagships() {
    const mount = document.getElementById("flagship-mount");
    if (!mount) return;

    data.flagships.forEach(function (item) {
      const topLeft = el("div", null, [
        el("span", { className: "eyebrow", text: item.badge }),
        el("h2", { className: "flagship-title", text: item.title }),
        el("p", { className: "flagship-subtitle", text: item.subtitle }),
        el("p", { className: "flagship-summary", text: item.summary })
      ]);

      const topLinks = el("div", { className: "flagship-links" }, [
        el("a", {
          className: "btn btn-primary btn-sm",
          href: item.liveDemoUrl,
          target: "_blank",
          rel: "noopener noreferrer",
          text: "Open Live Demo"
        }),
        el("a", {
          className: "btn btn-secondary btn-sm",
          href: item.repoUrl,
          target: "_blank",
          rel: "noopener noreferrer",
          text: "GitHub (" + item.releaseTag + ")"
        })
      ]);

      const metricsGrid = el(
        "div",
        { className: "metrics-grid", "aria-label": "Verified system metrics" },
        item.metrics.map(function (m) {
          return el(
            "div",
            { className: m.highlight ? "metric-box is-highlight" : "metric-box" },
            [
              el("div", { className: "metric-label", text: m.label }),
              el("div", { className: "metric-value", text: m.value }),
              el("div", { className: "metric-detail", text: m.detail })
            ]
          );
        })
      );

      const diagramFigure = el("figure", { className: "diagram-figure" }, [
        el("div", { className: "diagram-toolbar" }, [
          el("span", { text: "System Architecture · " + item.diagram.src }),
          el("button", {
            type: "button",
            className: "icon-btn",
            text: "Expand Diagram",
            onClick: function () {
              openLightbox(item.diagram);
            }
          })
        ]),
        el("div", { className: "diagram-canvas" }, [
          el("img", {
            src: item.diagram.src,
            alt: item.diagram.alt,
            width: item.diagram.width,
            height: item.diagram.height,
            loading: "eager",
            decoding: "async"
          })
        ]),
        el("figcaption", {
          className: "diagram-caption",
          text: item.diagram.caption
        })
      ]);

      const auditGrid = el(
        "div",
        { className: "audit-grid" },
        item.auditFindings.map(function (finding) {
          return el(
            "article",
            { className: "audit-item", "data-tone": finding.tone || "verified" },
            [
              el("div", { className: "audit-item-top" }, [
                el("h4", {
                  className: "audit-item-title",
                  text: finding.id + ". " + finding.title
                }),
                el("span", { className: "audit-pill", text: finding.metric })
              ]),
              el("p", {
                className: "audit-item-detail",
                text: finding.detail
              })
            ]
          );
        })
      );

      const auditPanel = el("div", { className: "audit-panel", id: "audit" }, [
        el("div", { className: "audit-header" }, [
          el("h3", {
            className: "audit-title",
            text: "6-Issue Generalization, Calibration & Robustness Audit"
          }),
          el("p", { className: "audit-intro", text: item.auditIntro })
        ]),
        auditGrid
      ]);

      const card = el("article", { className: "flagship-card" }, [
        el("div", { className: "flagship-top" }, [topLeft, topLinks]),
        metricsGrid,
        diagramFigure,
        auditPanel
      ]);

      mount.appendChild(card);
    });
  }

  /* ------------------------------------------------------------------
     Render Systems & AI Engineering Cards
     ------------------------------------------------------------------ */
  function renderSystems() {
    const mount = document.getElementById("systems-mount");
    if (!mount) return;

    data.systems.forEach(function (project) {
      const tags = el(
        "ul",
        { className: "tag-list", "aria-label": "Technologies" },
        project.tags.map(function (tag) {
          return el("li", { text: tag });
        })
      );

      const card = el("article", { className: "project-card" }, [
        el("div", null, [
          el("div", { className: "project-category", text: project.category }),
          el("h3", { className: "project-title", text: project.title }),
          el("p", { className: "project-summary", text: project.shortSummary }),
          tags
        ]),
        el("div", { className: "card-actions" }, [
          el("button", {
            type: "button",
            className: "btn btn-secondary btn-sm",
            text: "Engineering Decisions",
            "aria-haspopup": "dialog",
            onClick: function (evt) {
              openDrawer(project, evt.currentTarget);
            }
          }),
          el("a", {
            className: "card-link",
            href: project.repoUrl,
            target: "_blank",
            rel: "noopener noreferrer",
            text: "GitHub ->"
          })
        ])
      ]);

      mount.appendChild(card);
    });
  }

  /* ------------------------------------------------------------------
     Render Stack & Engineering Principles
     ------------------------------------------------------------------ */
  function renderStack() {
    const mount = document.getElementById("stack-mount");
    if (!mount) return;

    data.stackGroups.forEach(function (group) {
      const card = el("article", { className: "stack-card" }, [
        el("h3", { text: group.title }),
        el("p", { className: "stack-subtitle", text: group.subtitle }),
        el(
          "ul",
          { className: "stack-list" },
          group.items.map(function (entry) {
            return el("li", { text: entry });
          })
        )
      ]);
      mount.appendChild(card);
    });
  }

  /* ------------------------------------------------------------------
     Render Upcoming Builds ("In Progress" Strip — No Fake Links)
     ------------------------------------------------------------------ */
  function renderUpcoming() {
    const mount = document.getElementById("upcoming-mount");
    if (!mount) return;

    data.upcoming.forEach(function (item) {
      const card = el("article", { className: "upcoming-card" }, [
        el("div", { className: "upcoming-top" }, [
          el("h3", { className: "upcoming-name", text: item.name }),
          el("span", { className: "upcoming-badge", text: item.status })
        ]),
        el("p", { className: "upcoming-desc", text: item.description })
      ]);
      mount.appendChild(card);
    });
  }

  /* ------------------------------------------------------------------
     Render Contact Links (Respects Clearly Marked Placeholders)
     ------------------------------------------------------------------ */
  function renderContacts() {
    const mount = document.getElementById("contact-mount");
    if (!mount) return;
    const links = data.profile.links;

    mount.appendChild(
      el("li", null, [
        el("a", {
          className: "contact-pill",
          href: links.github,
          target: "_blank",
          rel: "noopener noreferrer",
          text: "GitHub · Sibghat-Ullah016"
        })
      ])
    );

    if (links.linkedin && links.linkedin.url) {
      mount.appendChild(
        el("li", null, [
          el("a", {
            className: "contact-pill",
            href: links.linkedin.url,
            target: "_blank",
            rel: "noopener noreferrer",
            text: "LinkedIn"
          })
        ])
      );
    } else {
      mount.appendChild(
        el("li", null, [
          el("span", {
            className: "contact-pill is-placeholder",
            text: links.linkedin.placeholderLabel
          })
        ])
      );
    }

    if (links.email && links.email.address) {
      mount.appendChild(
        el("li", null, [
          el("a", {
            className: "contact-pill",
            href: "mailto:" + links.email.address,
            text: links.email.address
          })
        ])
      );
    } else {
      mount.appendChild(
        el("li", null, [
          el("span", {
            className: "contact-pill is-placeholder",
            text: links.email.placeholderLabel
          })
        ])
      );
    }

    mount.appendChild(
      el("li", null, [
        el("span", {
          className: "contact-pill",
          text: data.profile.location
        })
      ])
    );
  }

  /* ------------------------------------------------------------------
     Accessible Case-Study Drawer
     ------------------------------------------------------------------ */
  let lastFocusedTrigger = null;

  function openDrawer(project, triggerEl) {
    const backdrop = document.getElementById("spec-drawer");
    const categoryEl = document.getElementById("drawer-category");
    const titleEl = document.getElementById("drawer-title");
    const bodyEl = document.getElementById("drawer-body");
    const repoLink = document.getElementById("drawer-repo-link");
    const closeBtn = document.getElementById("drawer-close-btn");

    if (!backdrop || !bodyEl) return;

    lastFocusedTrigger = triggerEl || document.activeElement;
    categoryEl.textContent = project.category;
    titleEl.textContent = project.title;
    repoLink.href = project.repoUrl;

    bodyEl.textContent = "";
    bodyEl.appendChild(
      el("p", { className: "drawer-arch", text: project.specs.architecture })
    );
    bodyEl.appendChild(
      el("ul", { className: "decision-list" }, project.specs.engineeringDecisions.map(function (d) {
        return el("li", { className: "decision-item" }, [
          el("h4", { text: d.title }),
          el("p", { text: d.detail })
        ]);
      }))
    );

    backdrop.classList.add("is-open");
    backdrop.setAttribute("aria-hidden", "false");
    document.body.classList.add("scroll-locked");
    if (closeBtn) closeBtn.focus();
  }

  function closeDrawer() {
    const backdrop = document.getElementById("spec-drawer");
    if (!backdrop || !backdrop.classList.contains("is-open")) return;
    backdrop.classList.remove("is-open");
    backdrop.setAttribute("aria-hidden", "true");
    document.body.classList.remove("scroll-locked");
    if (lastFocusedTrigger && typeof lastFocusedTrigger.focus === "function") {
      lastFocusedTrigger.focus();
    }
  }

  /* ------------------------------------------------------------------
     Fullscreen Diagram Lightbox
     ------------------------------------------------------------------ */
  function openLightbox(diagram) {
    const box = document.getElementById("diagram-lightbox");
    const img = document.getElementById("lightbox-img");
    const closeBtn = document.getElementById("lightbox-close-btn");
    if (!box || !img) return;

    lastFocusedTrigger = document.activeElement;
    img.src = diagram.src;
    img.alt = diagram.alt;
    box.classList.add("is-open");
    box.setAttribute("aria-hidden", "false");
    document.body.classList.add("scroll-locked");
    if (closeBtn) closeBtn.focus();
  }

  function closeLightbox() {
    const box = document.getElementById("diagram-lightbox");
    if (!box || !box.classList.contains("is-open")) return;
    box.classList.remove("is-open");
    box.setAttribute("aria-hidden", "true");
    document.body.classList.remove("scroll-locked");
    if (lastFocusedTrigger && typeof lastFocusedTrigger.focus === "function") {
      lastFocusedTrigger.focus();
    }
  }

  function initModals() {
    const drawer = document.getElementById("spec-drawer");
    const drawerClose = document.getElementById("drawer-close-btn");
    const drawerDone = document.getElementById("drawer-done-btn");
    const lightbox = document.getElementById("diagram-lightbox");
    const lightboxClose = document.getElementById("lightbox-close-btn");

    if (drawerClose) drawerClose.addEventListener("click", closeDrawer);
    if (drawerDone) drawerDone.addEventListener("click", closeDrawer);
    if (drawer) {
      drawer.addEventListener("click", function (evt) {
        if (evt.target === drawer) closeDrawer();
      });
    }

    if (lightboxClose) lightboxClose.addEventListener("click", closeLightbox);
    if (lightbox) {
      lightbox.addEventListener("click", function (evt) {
        if (evt.target === lightbox) closeLightbox();
      });
    }

    document.addEventListener("keydown", function (evt) {
      if (evt.key === "Escape") {
        closeLightbox();
        closeDrawer();
      }
    });
  }

  /* ------------------------------------------------------------------
     Boot
     ------------------------------------------------------------------ */
  initThemeToggle();
  initMobileNav();
  renderFlagships();
  renderSystems();
  renderStack();
  renderUpcoming();
  renderContacts();
  initModals();
})();
