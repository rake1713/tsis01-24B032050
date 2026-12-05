/* reveal.js: the small fade-in of .reveal items when they scroll into view.
   CSS hides .reveal items only under html.reveal-ready (set below) and only when
   prefers-reduced-motion allows motion. This script adds "is-visible":
   at once for every item if motion is reduced or IntersectionObserver is
   missing, otherwise when the item enters the viewport.
   Without JS nothing is hidden, so all content stays visible. */
(function () {
  "use strict";
  // Only this file hides .reveal items (CSS: html.reveal-ready .reveal), so if
  // reveal.js fails to load, nothing is hidden (review F2).
  document.documentElement.classList.add("reveal-ready");

  function setupReveal() {
    var items = document.querySelectorAll(".reveal");
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce || !("IntersectionObserver" in window)) {
      for (var i = 0; i < items.length; i++) items[i].classList.add("is-visible");
      return;
    }
    var observer = new IntersectionObserver(function (entries) {
      // Items that enter together appear one after another (small stagger).
      var batch = 0;
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.style.transitionDelay = Math.min(batch, 6) * 70 + "ms";
          batch++;
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px", threshold: 0 }); // AI walk-through: show a block as soon as any part of it is on screen
    for (var j = 0; j < items.length; j++) observer.observe(items[j]);
  }

  document.addEventListener("DOMContentLoaded", setupReveal);
})();
