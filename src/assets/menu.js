/* menu.js: mobile menu button.
   Loaded in <head> without defer so the "js" class is set before the first paint:
   CSS hides the menu only when this class exists, so without JS the menu stays
   visible. Fade-in items use their own class from reveal.js. */
(function () {
  "use strict";
  var root = document.documentElement;
  root.classList.add("js");

  function setupMenu() {
    var button = document.querySelector(".menu-toggle");
    var nav = document.getElementById("site-nav");
    if (!button || !nav) return;
    button.hidden = false;

    var label = button.querySelector("span[data-close]");
    function setOpen(open) {
      button.setAttribute("aria-expanded", open ? "true" : "false");
      root.classList.toggle("menu-open", open);
      // AI emulator walk-through: the button now says "Close" and shows a cross while open
      if (label) label.textContent = label.getAttribute(open ? "data-close" : "data-open");
      if (open) root.classList.remove("header-hidden");
    }
    button.addEventListener("click", function () {
      setOpen(button.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && button.getAttribute("aria-expanded") === "true") {
        setOpen(false);
        button.focus();
      }
    });
  }

  // AI emulator walk-through: the sticky header took too much of a phone screen.
  // It slides away while you scroll down and comes back when you scroll up
  // (never while the menu is open or something in it has keyboard focus).
  function setupHeader() {
    var header = document.querySelector(".site-header");
    if (!header) return;
    var lastY = window.scrollY, ticking = false;
    window.addEventListener("scroll", function () {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(function () {
        var y = window.scrollY;
        var hide = y > lastY && y > 160 && !root.classList.contains("menu-open") && !header.contains(document.activeElement);
        if (Math.abs(y - lastY) > 4 || y < 160) root.classList.toggle("header-hidden", hide);
        lastY = y;
        ticking = false;
      });
    }, { passive: true });
    header.addEventListener("focusin", function () { root.classList.remove("header-hidden"); });
  }

  document.addEventListener("DOMContentLoaded", setupMenu);
  document.addEventListener("DOMContentLoaded", setupHeader);
})();
