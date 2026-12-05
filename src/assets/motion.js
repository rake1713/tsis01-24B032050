/* motion.js: the "smooth" layer of the site. Everything here is decoration:
   with JS disabled, blocked, or with prefers-reduced-motion the site works and
   shows all content (CSS keeps simple fallbacks).

   One requestAnimationFrame loop drives:
   - smooth wheel scrolling (only mouse/trackpad on a fine pointer)
   - the reading progress line
   - the running line on Home: speed and slant follow the scroll velocity
     ("squeeze" effect) and it turns around when you scroll up
   - the text ring around the photo (rotates with time and scroll)
   - a cursor follower and "magnetic" buttons
   - the hover layer (mouse only): letter roll on links and buttons, a cursor
     that changes shape, buttons filled from the entry point, the home index
     filled from the entry side, 3D tilt with a light on cards and the photo
   Only transform/opacity are changed, so the browser never re-calculates layout. */
(function () {
  "use strict";
  var root = document.documentElement;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var finePointer = window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches;

  function lerp(a, b, t) { return a + (b - a) * t; }
  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }
  function maxScroll() { return Math.max(0, root.scrollHeight - window.innerHeight); }

  var progress = document.querySelector(".scroll-progress");

  if (reduce) {
    // Only the progress line, it does not move anything on the page.
    var updateProgress = function () {
      if (progress) progress.style.transform = "scaleX(" + (maxScroll() ? window.scrollY / maxScroll() : 0) + ")";
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    updateProgress();
    return;
  }

  root.classList.add("motion");

  /* ---------- smooth wheel scroll ---------- */
  var current = window.scrollY;
  var target = current;
  var smoothing = false;
  var useSmooth = finePointer && "requestAnimationFrame" in window;

  function scrollableParent(el) {
    while (el && el !== document.body && el !== root) {
      var st = window.getComputedStyle(el);
      if (/(auto|scroll)/.test(st.overflowY) && el.scrollHeight > el.clientHeight) return el;
      el = el.parentElement;
    }
    return null;
  }

  if (useSmooth) {
    root.classList.add("smooth-scroll");
    window.addEventListener("wheel", function (e) {
      if (e.ctrlKey || e.defaultPrevented || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
      if (scrollableParent(e.target)) return;
      e.preventDefault();
      var delta = e.deltaY * (e.deltaMode === 1 ? 32 : e.deltaMode === 2 ? window.innerHeight : 1);
      if (!smoothing) { current = window.scrollY; target = current; }
      target = clamp(target + delta, 0, maxScroll());
      smoothing = true;
    }, { passive: false });
  }
  // Keyboard, scrollbar, anchors, focus: the browser scrolls itself; follow it.
  window.addEventListener("scroll", function () {
    if (!smoothing) { current = window.scrollY; target = current; }
  }, { passive: true });

  /* ---------- elements ---------- */
  var track = document.querySelector(".mq-track");
  var marquee = document.querySelector(".marquee");
  var ring = document.querySelector(".hero-photo .ring");
  var photo = document.querySelector(".hero-photo");
  var cursor = null, stretch = null;
  var mouseX = -100, mouseY = -100, curX = -100, curY = -100;
  var hoverSpin = 0, mqSlow = 1;

  /* ---------- hover layer (mouse only) ---------- */
  function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }

  // Letter roll: wrap every letter of the direct text in <span class="ch">.
  // The copy that rolls in is CSS generated content with empty alt text,
  // so innerText still gets the word once; the name is kept in aria-label.
  function splitLetters(el, host) {
    if (!el || el.getAttribute("data-split")) return;
    el.setAttribute("data-split", "1");
    host = host || el;
    // Chrome joins inline-block letters with spaces in the accessible name,
    // so the link keeps its exact old name (aria-hidden parts excluded).
    if (!host.hasAttribute("aria-label")) {
      var clone = host.cloneNode(true);
      Array.prototype.forEach.call(clone.querySelectorAll("[aria-hidden='true']"), function (x) { x.remove(); });
      var parts = [], walk = document.createTreeWalker(clone, 4);
      while (walk.nextNode()) parts.push(walk.currentNode.nodeValue);
      host.setAttribute("aria-label", parts.join(" ").replace(/\s+/g, " ").replace(/ ([.,:;)])/g, "$1").trim());
    }
    var n = 0;
    Array.prototype.slice.call(el.childNodes).forEach(function (node) {
      if (node.nodeType !== 3 || !node.textContent.trim()) return;
      var frag = document.createElement("span"); // one box, so flex gaps stay between text and icon only
      frag.className = "rolltext";
      node.textContent.split(/(\s+)/).forEach(function (part) {
        if (!part) return;
        if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
        var word = document.createElement("span");
        word.className = "word";
        Array.prototype.forEach.call(part, function (c) {
          var ch = document.createElement("span");
          var inner = document.createElement("span");
          ch.className = "ch";
          ch.setAttribute("data-ch", c);
          ch.style.setProperty("--i", n++);
          inner.textContent = c;
          ch.appendChild(inner);
          word.appendChild(ch);
        });
        frag.appendChild(word);
      });
      el.replaceChild(frag, node);
    });
    host.classList.add("roll-host");
  }

  if (finePointer) {
    each(".site-nav a, .lang-switch a, .button, .footer-inner a, .menu-toggle span", function (el) {
      splitLetters(el, el.classList.contains("button") || el.closest(".site-nav, .lang-switch, .footer-inner") ? el : el.parentElement);
    });
    each(".brand-text", function (el) { splitLetters(el, el.parentElement); });
    each(".index-list a", function (a) { splitLetters(a.querySelector(".ix-title"), a); });

    // Cursor: a dot that turns into a ring over links and a big orange disc
    // with an arrow over the home index rows. It stretches with its speed.
    cursor = document.createElement("div");
    cursor.className = "cursor";
    cursor.setAttribute("aria-hidden", "true");
    cursor.innerHTML = '<span class="cursor-stretch"><span class="cursor-ring"></span></span>' +
      '<svg class="cursor-arrow" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="24" height="24"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    document.body.appendChild(cursor);
    stretch = cursor.firstChild;
    window.addEventListener("pointermove", function (e) {
      if (e.pointerType !== "mouse") return; // touch and pen: no follower
      mouseX = e.clientX; mouseY = e.clientY;
      if (curX < -50) { curX = mouseX; curY = mouseY; }
      cursor.classList.add("is-on");
    }, { passive: true });
    document.addEventListener("pointerleave", function () { cursor.classList.remove("is-on"); });
    window.addEventListener("pointerdown", function () { cursor.classList.add("is-down"); });
    window.addEventListener("pointerup", function () { cursor.classList.remove("is-down"); });
    document.addEventListener("pointerover", function (e) {
      if (e.pointerType && e.pointerType !== "mouse") return;
      var t = e.target.closest ? e.target : null;
      var view = t && t.closest(".index-list a");
      var link = t && t.closest("a, button");
      cursor.classList.toggle("is-view", !!view);
      cursor.classList.toggle("is-link", !view && !!link);
    });

    // Buttons: the orange disc grows from the entry point.
    each(".button", function (b) {
      b.addEventListener("pointerenter", function (e) {
        var r = b.getBoundingClientRect();
        b.style.setProperty("--x", (e.clientX - r.left) + "px");
        b.style.setProperty("--y", (e.clientY - r.top) + "px");
      });
      b.addEventListener("pointerleave", function (e) {
        var r = b.getBoundingClientRect();
        b.style.setProperty("--x", (e.clientX - r.left) + "px");
        b.style.setProperty("--y", (e.clientY - r.top) + "px");
      });
    });

    // Home index: fill comes in from the side the mouse entered, leaves to the exit side.
    each(".index-list li", function (li) {
      function side(e) {
        var r = li.getBoundingClientRect();
        li.setAttribute("data-from", e.clientY < r.top + r.height / 2 ? "top" : "bottom");
      }
      li.addEventListener("pointerenter", side);
      li.addEventListener("pointerleave", side);
    });

    if (marquee) {
      marquee.addEventListener("pointerenter", function () { mqSlow = 0.15; });
      marquee.addEventListener("pointerleave", function () { mqSlow = 1; });
    }
    if (photo) {
      photo.addEventListener("pointerenter", function () { hoverSpin = 1; });
      photo.addEventListener("pointerleave", function () { hoverSpin = 0; });
    }
  }

  /* magnetic buttons: pulled a little toward the pointer, spring back */
  var magnets = [];
  if (finePointer) {
    each(".magnetic, .lang-switch a, .menu-toggle", function (el) {
      var m = { el: el, x: 0, y: 0, tx: 0, ty: 0 };
      el.addEventListener("pointermove", function (e) {
        if (e.pointerType !== "mouse") return;
        var r = el.getBoundingClientRect();
        m.tx = (e.clientX - r.left - r.width / 2) * 0.28;
        m.ty = (e.clientY - r.top - r.height / 2) * 0.38;
      });
      el.addEventListener("pointerleave", function () { m.tx = 0; m.ty = 0; });
      magnets.push(m);
    });
  }

  /* 3D tilt toward the mouse (CSS "rotate" property with an axis, so it
     does not fight the reveal transform) and a light that follows it */
  var tilts = [];
  if (finePointer) {
    each(".project, .contact-cards .card, .hero-photo", function (el) {
      var t = { el: el, a: 0, ax: 0, ay: 0, ta: 0, tx: 0, ty: 0, max: el.classList.contains("hero-photo") ? 14 : 7, glow: null };
      if (!t.el.classList.contains("hero-photo")) {
        var g = document.createElement("span");
        g.className = "glow";
        g.setAttribute("aria-hidden", "true");
        g.appendChild(document.createElement("i"));
        el.insertBefore(g, el.firstChild);
        t.glow = g.firstChild;
      }
      el.addEventListener("pointermove", function (e) {
        if (e.pointerType !== "mouse") return;
        var r = el.getBoundingClientRect();
        var dx = (e.clientX - r.left) / r.width * 2 - 1;  // -1 .. 1
        var dy = (e.clientY - r.top) / r.height * 2 - 1;
        t.tx = -dy; t.ty = dx;                             // rotation axis
        t.ta = Math.min(1, Math.sqrt(dx * dx + dy * dy)) * t.max;
        if (t.glow) t.glow.style.transform = "translate3d(" + (e.clientX - r.left) + "px," + (e.clientY - r.top) + "px,0)";
      });
      el.addEventListener("pointerleave", function () { t.ta = 0; });
      tilts.push(t);
    });
  }

  /* ---------- the loop ---------- */
  var last = performance.now();
  var lastY = window.scrollY;
  var velocity = 0;      // px per frame at 60 fps, smoothed
  var mqX = 0;           // running line offset in px
  var mqDir = -1;        // -1 = to the left
  var ringAngle = 0;
  var mqSlowNow = 1, spinNow = 0;
  var lastCX = -100, lastCY = -100;

  function frame(now) {
    var dt = Math.min(64, now - last) / 16.667; // 1.0 at 60 fps
    last = now;

    if (smoothing) {
      // exponential easing: frame-rate independent and very soft at the end
      current = lerp(current, target, 1 - Math.pow(1 - 0.11, dt));
      if (Math.abs(target - current) < 0.4) { current = target; smoothing = false; }
      window.scrollTo(0, current);
    }

    var y = window.scrollY;
    var rawV = (y - lastY) / dt;
    lastY = y;
    velocity = lerp(velocity, rawV, 1 - Math.pow(1 - 0.18, dt));
    if (Math.abs(velocity) < 0.01) velocity = 0;

    if (progress) progress.style.transform = "scaleX(" + (maxScroll() ? y / maxScroll() : 0) + ")";

    mqSlowNow = lerp(mqSlowNow, mqSlow, 1 - Math.pow(1 - 0.06, dt));
    spinNow = lerp(spinNow, hoverSpin, 1 - Math.pow(1 - 0.05, dt));

    if (track) {
      if (velocity > 0.5) mqDir = -1; else if (velocity < -0.5) mqDir = 1;
      var speed = (1.1 + Math.min(14, Math.abs(velocity) * 0.6)) * mqSlowNow;
      mqX += mqDir * speed * dt;
      var half = track.scrollWidth / 2;
      if (half > 0) { mqX = ((mqX % half) - half) % half; }
      var skew = clamp(-velocity * 0.35, -10, 10);
      var squash = 1 - Math.min(0.12, Math.abs(velocity) * 0.004);
      track.style.transform = "translate3d(" + mqX.toFixed(2) + "px,0,0) skewX(" + skew.toFixed(2) + "deg) scaleY(" + squash.toFixed(3) + ")";
    }

    if (ring) {
      ringAngle += (0.12 + Math.abs(velocity) * 0.06 + spinNow * 1.4) * dt;
      ring.style.transform = "rotate(" + ringAngle.toFixed(2) + "deg)";
    }
    if (photo && y < window.innerHeight * 1.5) {
      photo.style.translate = "0 " + (y * -0.08).toFixed(1) + "px"; // own property, CSS animations use transform
    }

    if (cursor && mouseX > -50) {
      var k = 1 - Math.pow(1 - 0.2, dt);
      curX = lerp(curX, mouseX, k);
      curY = lerp(curY, mouseY, k);
      cursor.style.transform = "translate3d(" + curX.toFixed(1) + "px," + curY.toFixed(1) + "px,0)";
      // squeeze: stretch along the direction of movement
      var vx = (curX - lastCX) / dt, vy = (curY - lastCY) / dt;
      lastCX = curX; lastCY = curY;
      var sp = Math.min(Math.sqrt(vx * vx + vy * vy), 60);
      if (lastCX > -50) {
        stretch.style.transform = "rotate(" + (Math.atan2(vy, vx) * 57.2958).toFixed(1) + "deg) scale(" +
          (1 + sp * 0.012).toFixed(3) + "," + (1 - sp * 0.006).toFixed(3) + ")";
      }
    }

    for (var j = 0; j < tilts.length; j++) {
      var tl = tilts[j];
      var tk = 1 - Math.pow(1 - 0.1, dt);
      tl.a = lerp(tl.a, tl.ta, tk);
      tl.ax = lerp(tl.ax, tl.tx, tk);
      tl.ay = lerp(tl.ay, tl.ty, tk);
      if (Math.abs(tl.a) < 0.02 && !tl.ta) {
        if (tl.el.style.rotate) tl.el.style.rotate = "";
      } else {
        tl.el.style.rotate = tl.ax.toFixed(3) + " " + tl.ay.toFixed(3) + " 0 " + tl.a.toFixed(2) + "deg";
      }
    }

    for (var i = 0; i < magnets.length; i++) {
      var m = magnets[i];
      var mk = 1 - Math.pow(1 - 0.16, dt);
      m.x = lerp(m.x, m.tx, mk);
      m.y = lerp(m.y, m.ty, mk);
      if (Math.abs(m.x) < 0.05 && Math.abs(m.y) < 0.05 && !m.tx && !m.ty) {
        if (m.el.style.transform) m.el.style.transform = "";
      } else {
        m.el.style.transform = "translate3d(" + m.x.toFixed(2) + "px," + m.y.toFixed(2) + "px,0)";
      }
    }

    window.requestAnimationFrame(frame);
  }
  window.requestAnimationFrame(frame);
})();
