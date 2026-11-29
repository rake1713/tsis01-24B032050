/* menu.js: mobile menu button.
   Loaded in <head> without defer so the "js" class is set before the first paint:
   CSS hides the menu (and, in reveal.js, the fade-in items) only when this class
   exists, so without JS the menu and all content stay visible. */
(function () {
  "use strict";
  var root = document.documentElement;
  root.classList.add("js");

  function setupMenu() {
    var button = document.querySelector(".menu-toggle");
    var nav = document.getElementById("site-nav");
    if (!button || !nav) return;
    button.hidden = false;

    function setOpen(open) {
      button.setAttribute("aria-expanded", open ? "true" : "false");
      root.classList.toggle("menu-open", open);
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

  document.addEventListener("DOMContentLoaded", setupMenu);
})();
