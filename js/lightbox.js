(function () {
  "use strict";

  const dialog = document.getElementById("diagram-lightbox");
  if (!dialog || typeof dialog.showModal !== "function") return;

  const closeBtn = document.getElementById("lightbox-close-btn");
  let lastTrigger = null;

  document.querySelectorAll("[data-open-lightbox]").forEach(function (trigger) {
    trigger.addEventListener("click", function () {
      lastTrigger = trigger;
      const deferredImg = dialog.querySelector("img[data-src]");
      if (deferredImg && !deferredImg.getAttribute("src")) {
        deferredImg.setAttribute("src", deferredImg.getAttribute("data-src"));
      }
      dialog.showModal();
      if (closeBtn) closeBtn.focus();
    });
  });

  if (closeBtn) {
    closeBtn.addEventListener("click", function () {
      dialog.close();
    });
  }

  // Close when clicking the dialog backdrop outside the inner container
  dialog.addEventListener("click", function (evt) {
    const rect = dialog.getBoundingClientRect();
    const clickedOutside =
      evt.clientX < rect.left ||
      evt.clientX > rect.right ||
      evt.clientY < rect.top ||
      evt.clientY > rect.bottom;
    if (clickedOutside) {
      dialog.close();
    }
  });

  dialog.addEventListener("close", function () {
    if (lastTrigger && typeof lastTrigger.focus === "function") {
      lastTrigger.focus();
    }
  });
})();
