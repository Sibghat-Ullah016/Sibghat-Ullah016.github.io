(function () {
  "use strict";

  let toastTimer = null;

  function assembleEmail(el) {
    const user = el.getAttribute("data-u") || "";
    const domain = el.getAttribute("data-d") || "";
    if (!user || !domain) return "";
    return user + "@" + domain;
  }

  function showToast(message) {
    const toast = document.getElementById("contact-toast");
    if (!toast) return;
    const msgEl = toast.querySelector("[data-toast-message]");
    if (msgEl) msgEl.textContent = message;
    toast.classList.add("is-visible");
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      toast.classList.remove("is-visible");
    }, 2600);
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      try {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
        resolve();
      } catch (err) {
        reject(err);
      }
    });
  }

  document.querySelectorAll("[data-email-open]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      const addr = assembleEmail(btn);
      if (!addr) return;
      window.location.href = "mailto:" + addr;
    });
  });

  document.querySelectorAll("[data-email-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      const addr = assembleEmail(btn);
      if (!addr) return;
      copyText(addr)
        .then(function () {
          showToast("Email address copied to clipboard");
          const label = btn.querySelector("[data-copy-label]");
          if (label) {
            const orig = label.textContent;
            label.textContent = "Copied";
            setTimeout(function () {
              label.textContent = orig;
            }, 2200);
          }
        })
        .catch(function () {
          showToast("Use the Gmail button to compose directly");
        });
    });
  });
})();
