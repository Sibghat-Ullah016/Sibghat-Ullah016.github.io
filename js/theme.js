(function () {
  "use strict";

  const STORAGE_KEY = "su-theme";
  const DARK_META = "#0B1120";
  const LIGHT_META = "#F8FAFC";

  function getTheme() {
    return document.documentElement.getAttribute("data-theme") === "light"
      ? "light"
      : "dark";
  }

  function syncThemeUI(theme) {
    const isLight = theme === "light";
    const metaTheme = document.querySelector('meta[name="theme-color"]');
    if (metaTheme) {
      metaTheme.setAttribute("content", isLight ? LIGHT_META : DARK_META);
    }

    const btn = document.getElementById("theme-toggle");
    if (!btn) return;
    btn.setAttribute("aria-pressed", String(isLight));
    btn.setAttribute(
      "aria-label",
      isLight ? "Switch to dark theme" : "Switch to light theme"
    );
    const label = btn.querySelector("[data-theme-label]");
    if (label) {
      label.textContent = isLight ? "Dark" : "Light";
    }
  }

  function setTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      localStorage.setItem(STORAGE_KEY, theme);
    } catch (_err) {
      // Ignore storage errors in restricted browsing modes
    }
    syncThemeUI(theme);
  }

  syncThemeUI(getTheme());

  const toggleBtn = document.getElementById("theme-toggle");
  if (toggleBtn) {
    toggleBtn.addEventListener("click", function () {
      setTheme(getTheme() === "dark" ? "light" : "dark");
    });
  }
})();
