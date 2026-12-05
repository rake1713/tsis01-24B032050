/* lang.js: remembers the chosen language and redirects the root page.
   Only one value is stored: localStorage "lang" ("kk", "ru" or "en").
   Without JS the language links still work, because they are normal links. */
(function () {
  "use strict";
  var LANGS = ["kk", "ru", "en"];
  var KEY = "lang";

  function load() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function save(lang) {
    try { localStorage.setItem(KEY, lang); } catch (e) { /* storage blocked */ }
  }
  // Mapping from docs/03_design.md: ru* -> ru, en* -> en, anything else -> kk.
  function browserLang() {
    var code = String(navigator.language || "").toLowerCase();
    if (code.indexOf("ru") === 0) return "ru";
    if (code.indexOf("en") === 0) return "en";
    return "kk";
  }

  // Root page "/": go to the saved language, else the browser language, else Kazakh.
  if (document.documentElement.hasAttribute("data-root")) {
    var saved = load();
    var target = LANGS.indexOf(saved) !== -1 ? saved : browserLang();
    window.location.replace("/" + target + "/");
    return;
  }

  // Language pages: remember the language when the visitor clicks a switcher link.
  document.addEventListener("click", function (event) {
    var link = event.target.closest ? event.target.closest("a[data-lang]") : null;
    if (link && LANGS.indexOf(link.getAttribute("data-lang")) !== -1) {
      save(link.getAttribute("data-lang"));
    }
  });
})();
