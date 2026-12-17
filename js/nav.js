(function () {
  "use strict";

  const btn = document.getElementById("mobile-menu-btn");
  const panel = document.getElementById("mobile-menu-panel");
  if (!btn || !panel) return;

  function setOpen(open) {
    panel.classList.toggle("is-open", open);
    btn.setAttribute("aria-expanded", String(open));
    btn.setAttribute(
      "aria-label",
      open ? "Close navigation menu" : "Open navigation menu"
    );
  }

  btn.addEventListener("click", function (evt) {
    evt.stopPropagation();
    setOpen(!panel.classList.contains("is-open"));
  });

  panel.querySelectorAll("a").forEach(function (link) {
    link.addEventListener("click", function () {
      setOpen(false);
    });
  });

  document.addEventListener("click", function (evt) {
    if (
      panel.classList.contains("is-open") &&
      !panel.contains(evt.target) &&
      !btn.contains(evt.target)
    ) {
      setOpen(false);
    }
  });

  document.addEventListener("keydown", function (evt) {
    if (evt.key === "Escape" && panel.classList.contains("is-open")) {
      setOpen(false);
      btn.focus();
    }
  });
})();
