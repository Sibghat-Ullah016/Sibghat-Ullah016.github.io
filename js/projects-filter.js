(function () {
  "use strict";

  const buttons = Array.prototype.slice.call(
    document.querySelectorAll("[data-filter]")
  );
  const cards = Array.prototype.slice.call(
    document.querySelectorAll("[data-project-category]")
  );
  const statusEl = document.getElementById("filter-status");

  if (!buttons.length || !cards.length) return;

  function applyFilter(category) {
    let visibleCount = 0;

    buttons.forEach(function (btn) {
      const active = btn.getAttribute("data-filter") === category;
      btn.setAttribute("aria-pressed", String(active));
    });

    cards.forEach(function (card) {
      const matches =
        category === "all" ||
        card.getAttribute("data-project-category") === category;
      card.hidden = !matches;
      if (matches) visibleCount += 1;
    });

    if (statusEl) {
      statusEl.textContent =
        "Showing " +
        visibleCount +
        (visibleCount === 1 ? " project" : " projects");
    }
  }

  buttons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyFilter(btn.getAttribute("data-filter") || "all");
    });
  });
})();
