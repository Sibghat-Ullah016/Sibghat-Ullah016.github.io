(function () {
  "use strict";

  const prefersReducedMotion =
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ------------------------------------------------------------------
     1. Single-Pass SEO-Safe Name Typing Animation
        Keeps literal <h1> text in HTML; types smoothly ONCE on load.
     ------------------------------------------------------------------ */
  function initHeroTyping() {
    const heading = document.querySelector("[data-type-once]");
    if (!heading || prefersReducedMotion) return;

    try {
      if (window.sessionStorage && sessionStorage.getItem("su-hero-typed")) {
        return;
      }
      if (window.sessionStorage) {
        sessionStorage.setItem("su-hero-typed", "1");
      }
    } catch (_e) {
      // Ignore storage errors in restricted browsing modes
    }

    const fullText = (heading.textContent || "").trim();
    if (!fullText) return;

    // Screen readers always hear the full name immediately
    heading.setAttribute("aria-label", fullText);

    const textSpan = document.createElement("span");
    textSpan.setAttribute("aria-hidden", "true");
    const cursorSpan = document.createElement("span");
    cursorSpan.className = "typing-cursor";
    cursorSpan.setAttribute("aria-hidden", "true");
    cursorSpan.textContent = "|";

    heading.textContent = "";
    heading.appendChild(textSpan);
    heading.appendChild(cursorSpan);

    let index = 0;
    function step() {
      index += 1;
      textSpan.textContent = fullText.slice(0, index);
      if (index < fullText.length) {
        const ch = fullText.charAt(index - 1);
        const delay = ch === " " ? 95 : 64;
        window.setTimeout(step, delay);
      } else {
        cursorSpan.classList.add("is-settled");
      }
    }

    window.setTimeout(step, 140);
  }

  /* ------------------------------------------------------------------
     2. Fail-Safe Progressive Scroll Reveal (IntersectionObserver)
     ------------------------------------------------------------------ */
  function initScrollReveals() {
    const items = Array.prototype.slice.call(
      document.querySelectorAll("[data-reveal]")
    );
    if (!items.length || prefersReducedMotion) return;
    if (typeof window.IntersectionObserver !== "function") return;

    // Assign crisp 60ms stagger delays within card grids
    document.querySelectorAll("[data-reveal-group]").forEach(function (group) {
      const children = group.querySelectorAll("[data-reveal]");
      children.forEach(function (child, idx) {
        child.style.setProperty(
          "--reveal-delay",
          Math.min(idx * 60, 300) + "ms"
        );
      });
    });

    document.documentElement.classList.add("js-motion");

    const observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-revealed");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08, rootMargin: "0px 0px -24px 0px" }
    );

    const vh = window.innerHeight || 800;
    items.forEach(function (el) {
      const rect = el.getBoundingClientRect();
      if (rect.top < vh * 0.94) {
        el.classList.add("is-revealed");
      } else {
        observer.observe(el);
      }
    });
  }

  /* ------------------------------------------------------------------
     3. Desktop Pointer-Tracking Card Spotlight (Active card only, rAF)
        Disabled on touch/coarse pointers; caches rect on pointerenter.
     ------------------------------------------------------------------ */
  function initCardSpotlight() {
    if (prefersReducedMotion) return;
    if (
      !window.matchMedia ||
      !window.matchMedia("(hover: hover) and (pointer: fine)").matches
    ) {
      return;
    }

    const selector =
      ".card, .project-card, .spotlight-card, .metric-box, .contact-card, .stack-card, .process-card, .signal-item";
    const surfaces = document.querySelectorAll(selector);
    if (!surfaces.length) return;

    surfaces.forEach(function (surface) {
      let rafId = 0;
      let cachedRect = null;
      let latestX = 0;
      let latestY = 0;

      surface.addEventListener("pointerenter", function () {
        cachedRect = surface.getBoundingClientRect();
      });

      surface.addEventListener("pointermove", function (evt) {
        if (!cachedRect) {
          cachedRect = surface.getBoundingClientRect();
        }
        latestX = evt.clientX - cachedRect.left;
        latestY = evt.clientY - cachedRect.top;
        if (!rafId) {
          rafId = window.requestAnimationFrame(function () {
            surface.style.setProperty("--mx", latestX.toFixed(1) + "px");
            surface.style.setProperty("--my", latestY.toFixed(1) + "px");
            rafId = 0;
          });
        }
      });

      surface.addEventListener("pointerleave", function () {
        cachedRect = null;
        if (rafId) {
          window.cancelAnimationFrame(rafId);
          rafId = 0;
        }
      });
    });
  }

  initHeroTyping();
  initScrollReveals();
  initCardSpotlight();
})();
