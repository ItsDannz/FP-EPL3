(function () {
  "use strict";

  var THEME_KEY = "flaskr-theme";

  function getActiveTheme() {
    var explicit = document.documentElement.getAttribute("data-theme");
    if (explicit === "dark" || explicit === "light") {
      return explicit;
    }
    return window.matchMedia &&
      window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";
  }

  function syncThemeUI() {
    var active = getActiveTheme();
    var isDark = active === "dark";
    var labels = document.querySelectorAll("[data-theme-label]");
    var toggles = document.querySelectorAll("[data-theme-toggle]");

    labels.forEach(function (el) {
      el.textContent = isDark ? "Light mode" : "Dark mode";
    });
    toggles.forEach(function (btn) {
      btn.setAttribute("aria-pressed", String(isDark));
    });
  }

  function initThemeToggle() {
    syncThemeUI();
    document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var next = getActiveTheme() === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", next);
        try {
          localStorage.setItem(THEME_KEY, next);
        } catch (e) {}
        syncThemeUI();
      });
    });
  }

  function initCharCounters() {
    document
      .querySelectorAll("[data-counter-target][data-maxlength]")
      .forEach(function (field) {
        var targetId = field.getAttribute("data-counter-target");
        var max = parseInt(field.getAttribute("data-maxlength"), 10);
        var counter = document.getElementById(targetId);
        if (!counter || isNaN(max)) {
          return;
        }

        function update() {
          var len = field.value.length;
          counter.textContent =
            len.toLocaleString() + " / " + max.toLocaleString();
          counter.classList.toggle("is-over", len > max);
          counter.classList.toggle("is-warn", len <= max && len >= max * 0.85);
        }

        field.addEventListener("input", update);
        update();
      });
  }

  function initConfirmations() {
    document.querySelectorAll("[data-confirm]").forEach(function (btn) {
      btn.addEventListener("click", function (event) {
        var msg = btn.getAttribute("data-confirm");
        if (msg && !window.confirm(msg)) {
          event.preventDefault();
        }
      });
    });
  }

  initThemeToggle();
  initCharCounters();
  initConfirmations();
})();
