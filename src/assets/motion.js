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
  var ring = document.querySelector(".hero-photo .ring");
  var photo = document.querySelector(".hero-photo");
  var cursor = null;
  var mouseX = -100, mouseY = -100, curX = -100, curY = -100;

  if (finePointer) {
    cursor = document.createElement("div");
    cursor.className = "cursor";
    cursor.setAttribute("aria-hidden", "true");
    document.body.appendChild(cursor);
    window.addEventListener("pointermove", function (e) {
      if (e.pointerType !== "mouse") return; // touch and pen: no follower
      mouseX = e.clientX; mouseY = e.clientY;
      if (curX < -50) { curX = mouseX; curY = mouseY; }
      cursor.classList.add("is-on");
    }, { passive: true });
    document.addEventListener("pointerleave", function () { cursor.classList.remove("is-on"); });
    document.addEventListener("pointerover", function (e) {
      if (e.pointerType && e.pointerType !== "mouse") return;
      var hit = e.target.closest && e.target.closest("a, button");
      cursor.classList.toggle("is-big", !!hit);
    });
  }

  /* magnetic buttons: pulled a little toward the pointer, spring back */
  var magnets = [];
  if (finePointer) {
    Array.prototype.forEach.call(document.querySelectorAll(".magnetic, .lang-switch a, .menu-toggle"), function (el) {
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

  /* ---------- the loop ---------- */
  var last = performance.now();
  var lastY = window.scrollY;
  var velocity = 0;      // px per frame at 60 fps, smoothed
  var mqX = 0;           // running line offset in px
  var mqDir = -1;        // -1 = to the left
  var ringAngle = 0;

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

    if (track) {
      if (velocity > 0.5) mqDir = -1; else if (velocity < -0.5) mqDir = 1;
      var speed = 1.1 + Math.min(14, Math.abs(velocity) * 0.6);
      mqX += mqDir * speed * dt;
      var half = track.scrollWidth / 2;
      if (half > 0) { mqX = ((mqX % half) - half) % half; }
      var skew = clamp(-velocity * 0.35, -10, 10);
      var squash = 1 - Math.min(0.12, Math.abs(velocity) * 0.004);
      track.style.transform = "translate3d(" + mqX.toFixed(2) + "px,0,0) skewX(" + skew.toFixed(2) + "deg) scaleY(" + squash.toFixed(3) + ")";
    }

    if (ring) {
      ringAngle += (0.12 + Math.abs(velocity) * 0.06) * dt;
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
