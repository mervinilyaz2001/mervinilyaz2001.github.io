/* ==========================================================================
   FLYNN'S HEATING SERVICES: behaviour
   Everything about the business comes from js/config.js (window.SITE).
   ========================================================================== */
(function () {
  "use strict";

  var S = window.SITE || {};
  var doc = document;
  var root = doc.documentElement;
  root.classList.remove("no-js");
  root.classList.add("js");

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (sel, ctx) { return (ctx || doc).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || doc).querySelectorAll(sel)); };
  var on = function (el, ev, fn, opts) { if (el) el.addEventListener(ev, fn, opts || false); };

  /* ------------------------------------------------------------------------
     1. Config bindings
     ------------------------------------------------------------------------ */
  function has(key) {
    var v = S[key];
    if (Array.isArray(v)) return v.length > 0;
    return v !== undefined && v !== null && v !== "" && v !== false;
  }

  $$("[data-phone-link]").forEach(function (a) { if (S.phoneIntl) a.setAttribute("href", "tel:" + S.phoneIntl); });
  $$("[data-phone-text]").forEach(function (el) { if (S.phoneDisplay) el.textContent = S.phoneDisplay; });
  var waBase = S.whatsapp ? "https://wa.me/" + S.whatsapp : "";
  $$("[data-wa-link]").forEach(function (a) {
    if (!waBase) { a.hidden = true; var li = a.closest("li"); if (li) li.hidden = true; return; }
    a.setAttribute("href", waBase + "?text=" + encodeURIComponent("Hi John, I found you on your website. "));
  });
  $$("[data-if]").forEach(function (el) { el.hidden = !has(el.getAttribute("data-if")); });
  $$("[data-bind]").forEach(function (el) { var k = el.getAttribute("data-bind"); if (has(k)) el.textContent = S[k]; });
  $$("[data-href]").forEach(function (el) { var k = el.getAttribute("data-href"); if (has(k)) el.setAttribute("href", S[k]); });
  $$("[data-landline-link]").forEach(function (a) { if (S.landlineIntl) a.setAttribute("href", "tel:" + S.landlineIntl); });
  $$("[data-email-link]").forEach(function (a) { if (S.email) a.setAttribute("href", "mailto:" + S.email); });
  $$("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
  if (has("servicePrice")) { var fp = $("[data-faq-price]"); if (fp) fp.textContent = "An oil boiler service is " + S.servicePrice + ". Ring John for gas or solid fuel, or if anything needs replacing."; }
  if (has("photo")) {
    var ph = $("[data-about-photo]");
    if (ph) { var img = new Image(); img.src = S.photo; img.alt = S.owner || "John Flynn"; img.loading = "lazy"; img.onload = function () { var m = $(".monogram", ph); if (m) m.remove(); }; ph.insertBefore(img, ph.firstChild); }
  }

  /* Hours list */
  var hoursEl = $("[data-hours-list]");
  if (hoursEl && Array.isArray(S.hoursText)) {
    var today = dublinNow().day;
    var todayLabel = today === 0 ? "Sunday" : today === 6 ? "Saturday" : "Monday to Friday";
    hoursEl.innerHTML = S.hoursText.map(function (r) {
      return '<span class="hours-row' + (r[0] === todayLabel ? " is-today" : "") + '"><span>' + esc(r[0]) + "</span><span>" + esc(r[1]) + "</span></span>";
    }).join("");
  }

  /* Concept bar */
  var bar = $("[data-concept-bar]");
  if (bar && S.conceptBanner) {
    var dismissed = false;
    try { dismissed = sessionStorage.getItem("fhs-bar") === "1"; } catch (e) {}
    if (!dismissed) bar.hidden = false;
    on($("[data-concept-close]"), "click", function () { bar.hidden = true; try { sessionStorage.setItem("fhs-bar", "1"); } catch (e) {} });
  }

  /* Reviews */
  if (has("reviews")) {
    var rs = $("[data-reviews]"), rl = $("[data-review-list]");
    rl.innerHTML = S.reviews.map(function (r) {
      return '<figure class="review heatable"><blockquote>“' + esc(r.text) + '”</blockquote><cite><b>' + esc(r.name || "") + "</b>" + (r.place ? ", " + esc(r.place) : "") + (r.source ? " · " + esc(r.source) : "") + "</cite></figure>";
    }).join("");
    rs.hidden = false;
  }

  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  /* ------------------------------------------------------------------------
     2. Open now (Irish time)
     ------------------------------------------------------------------------ */
  function dublinNow() {
    var d = new Date();
    try {
      var parts = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Dublin", weekday: "short", hour: "2-digit", minute: "2-digit", hour12: false }).formatToParts(d);
      var o = {}; parts.forEach(function (p) { o[p.type] = p.value; });
      var days = { Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6 };
      return { day: days[o.weekday], mins: (parseInt(o.hour, 10) % 24) * 60 + parseInt(o.minute, 10) };
    } catch (e) { return { day: d.getDay(), mins: d.getHours() * 60 + d.getMinutes() }; }
  }
  function toMins(t) { var p = t.split(":"); return +p[0] * 60 + +p[1]; }
  function fmtTime(t) {
    var p = t.split(":"), h = +p[0], m = +p[1], ap = h >= 12 ? "pm" : "am";
    h = h % 12 || 12;
    return h + (m ? ":" + (m < 10 ? "0" : "") + m : "") + ap;
  }
  function openStatus() {
    var H = S.hours || {}, now = dublinNow(), today = H[now.day];
    var names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
    if (today && now.mins >= toMins(today[0]) && now.mins < toMins(today[1])) {
      return { open: true, text: "Open now · until " + fmtTime(today[1]) };
    }
    if (today && now.mins < toMins(today[0])) return { open: false, text: "Opens " + fmtTime(today[0]) + " today · message any time" };
    for (var i = 1; i <= 7; i++) {
      var d = (now.day + i) % 7;
      if (H[d]) return { open: false, text: "Opens " + fmtTime(H[d][0]) + (i === 1 ? " tomorrow" : " " + names[d]) + " · message any time" };
    }
    return { open: false, text: "Message any time" };
  }
  function paintStatus() {
    var st = openStatus();
    $$("[data-open-status]").forEach(function (el) {
      el.classList.toggle("is-open", st.open);
      var t = $("[data-open-text]", el); if (t) t.textContent = st.text;
    });
  }
  paintStatus();
  setInterval(paintStatus, 60000);

  /* ------------------------------------------------------------------------
     3. Header: mobile menu, current section
     ------------------------------------------------------------------------ */
  var menuBtn = $("[data-menu-btn]"), menu = $("[data-mobile-menu]");
  on(menuBtn, "click", function () {
    var open = menuBtn.getAttribute("aria-expanded") === "true";
    menuBtn.setAttribute("aria-expanded", String(!open));
    menuBtn.setAttribute("aria-label", open ? "Open menu" : "Close menu");
    menu.hidden = open;
  });
  $$("a", menu).forEach(function (a) { on(a, "click", function () { menu.hidden = true; menuBtn.setAttribute("aria-expanded", "false"); menuBtn.setAttribute("aria-label", "Open menu"); }); });

  var navLinks = $$(".nav a");
  if ("IntersectionObserver" in window && navLinks.length) {
    var map = {};
    navLinks.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var navIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting && map[e.target.id]) {
          navLinks.forEach(function (a) { a.classList.remove("is-current"); });
          map[e.target.id].classList.add("is-current");
        }
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    Object.keys(map).forEach(function (id) { var s = doc.getElementById(id); if (s) navIO.observe(s); });
  }

  /* ------------------------------------------------------------------------
     4. Thermal camera
     Each scene: what the camera "sees", two spot readings, and a function
     giving a believable temperature anywhere in the 480 x 360 frame.
     ------------------------------------------------------------------------ */
  function lerpStops(stops, t) {
    if (t <= stops[0][0]) return stops[0][1];
    for (var i = 1; i < stops.length; i++) {
      if (t <= stops[i][0]) { var a = stops[i - 1], b = stops[i]; return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]); }
    }
    return stops[stops.length - 1][1];
  }
  function inRect(x, y, x1, y1, x2, y2) { return x >= x1 && x <= x2 && y >= y1 && y <= y2; }

  var SCENES = [
    {
      see: "Warm at the top, cold at the bottom.", means: "Sludge in the radiators", fix: "Power flush", href: "#flushing",
      pts: [[200, 128], [236, 262]], max: 68.2, min: 8.9,
      temp: function (x, y) {
        if (inRect(x, y, 150, 6, 330, 76)) return 9.2;
        if (inRect(x, y, 104, 104, 369, 276)) {
          var t = lerpStops([[0, 68], [.35, 60], [.62, 43], [1, 22]], (y - 104) / 172);
          var d = Math.pow((x - 236) / 120, 2) + Math.pow((y - 262) / 30, 2);
          if (d < 1) t -= (1 - d) * 7;
          return t;
        }
        if (inRect(x, y, 104, 276, 120, 360)) return 63.5;
        if (inRect(x, y, 356, 276, 372, 360)) return 31.2;
        if (y > 300) return 13.6;
        return 19.4 - y / 180;
      }
    },
    {
      see: "A warm patch on a cold floor.", means: "A leak on a pipe under the floor", fix: "Leak detection", href: "#svc-leaks",
      pts: [[240, 250], [92, 318]], max: 41.6, min: 7.8,
      temp: function (x, y) {
        if (inRect(x, y, 360, 40, 456, 128)) return 7.9;
        var floorTop = 170 - x * 20 / 480;
        if (y < floorTop) return 17.2 - y / 200;
        var d = Math.pow((x - 238) / 118, 2) + Math.pow((y - 252) / 56, 2);
        var t = 13.1;
        if (d < 1) t += Math.pow(1 - d, 1.2) * 26;
        return t;
      }
    },
    {
      see: "Only the top of the cylinder is warm.", means: "The immersion or a stuck valve", fix: "Cylinder repair", href: "#svc-plumbing",
      pts: [[240, 94], [240, 250]], max: 61.3, min: 16.9,
      temp: function (x, y) {
        if (inRect(x, y, 186, 74, 294, 326)) return lerpStops([[0, 60.4], [.12, 50], [.24, 25.5], [1, 19.6]], (y - 74) / 252);
        if (inRect(x, y, 228, 36, 246, 80)) return 54.8;
        if (inRect(x, y, 196, 44, 212, 82)) return 43.1;
        return 18.2;
      }
    },
    {
      see: "Boiler stone cold, red light on.", means: "Air in the oil line after the tank ran dry", fix: "Ran out of oil?", href: "#problems", chk: "oil",
      pts: [[240, 205], [240, 40]], max: 19.2, min: 11.8,
      temp: function (x, y) {
        if (inRect(x, y, 168, 92, 312, 298)) return 18.4;
        if (inRect(x, y, 226, 0, 254, 96)) return 15.6;
        if (y > 292) return 12.3;
        return 16.9;
      }
    }
  ];

  var cam = $("[data-cam]");
  if (cam) {
    var screen = $("[data-cam-screen]", cam), cross = $("[data-cam-cross]", cam), read = $("[data-cam-read]", cam);
    var tempEl = $("[data-cam-temp]", cam), maxEl = $("[data-cam-max]", cam), minEl = $("[data-cam-min]", cam);
    var countEl = $("[data-cam-count]", cam), cap = $("[data-cam-cap]", cam);
    var scenes = $$(".scene", cam), tabs = $$("[data-cam-tab]", cam);
    var idx = 0, timer = null, ptTimer = null, playing = false, inView = false, hovering = false, resumeT = null;
    var DUR = 6500;
    cam.style.setProperty("--cam-dur", DUR + "ms");

    var shownTemp = 0, tempAnim = null;
    function setTemp(t) {
      cancelAnimationFrame(tempAnim);
      var from = shownTemp || t, start = performance.now(), dur = reduceMotion ? 0 : 500;
      (function step(now) {
        var k = dur ? Math.min(1, (now - start) / dur) : 1;
        shownTemp = from + (t - from) * (1 - Math.pow(1 - k, 3));
        tempEl.textContent = shownTemp.toFixed(1);
        if (k < 1) tempAnim = requestAnimationFrame(step);
      })(start);
    }
    function moveTo(x, y, live) {
      var r = screen.getBoundingClientRect();
      var px = x / 480 * r.width, py = y / 360 * r.height;
      cross.classList.toggle("is-live", !!live);
      cross.style.setProperty("--cx", px + "px"); cross.style.setProperty("--cy", py + "px");
      read.style.setProperty("--cx", px + "px"); read.style.setProperty("--cy", py + "px");
      var flipX = px > r.width - 150, flipY = py < 50;
      read.style.transform = "translate(" + (flipX ? px - 120 : px + 30) + "px," + (flipY ? py + 30 : py - 34) + "px)";
      var t = SCENES[idx].temp(x, y) + (live ? (Math.random() - .5) * .3 : 0);
      if (live) { shownTemp = t; tempEl.textContent = t.toFixed(1); } else setTemp(t);
    }
    function show(i, fromUser) {
      idx = (i + SCENES.length) % SCENES.length;
      var sc = SCENES[idx];
      scenes.forEach(function (g, n) { g.classList.toggle("is-on", n === idx); });
      tabs.forEach(function (b, n) { b.setAttribute("aria-selected", String(n === idx)); b.tabIndex = n === idx ? 0 : -1; });
      countEl.textContent = "SCAN 0" + (idx + 1) + "/0" + SCENES.length;
      maxEl.textContent = sc.max.toFixed(1); minEl.textContent = sc.min.toFixed(1);
      $("[data-cap-see]", cap).textContent = sc.see;
      $("[data-cap-means]", cap).textContent = sc.means;
      $("[data-cap-fix]", cap).textContent = sc.fix;
      var link = $("[data-cap-link]", cap);
      link.setAttribute("href", sc.href);
      if (sc.chk) link.setAttribute("data-chk-open", sc.chk); else link.removeAttribute("data-chk-open");
      cap.classList.remove("is-swapping"); void cap.offsetWidth; cap.classList.add("is-swapping");
      moveTo(sc.pts[0][0], sc.pts[0][1]);
      clearTimeout(ptTimer);
      if (!reduceMotion) ptTimer = setTimeout(function () { if (!hovering) moveTo(sc.pts[1][0], sc.pts[1][1]); }, DUR * .48);
      if (fromUser) restartBar();
    }
    function restartBar() {
      // restart the progress underline on the active tab
      cam.classList.remove("is-playing"); void cam.offsetWidth; if (playing) cam.classList.add("is-playing");
    }
    function play() {
      if (reduceMotion || playing) return;
      playing = true; cam.classList.add("is-playing");
      clearInterval(timer);
      timer = setInterval(function () { show(idx + 1); restartBar(); }, DUR);
    }
    function pause() { playing = false; cam.classList.remove("is-playing"); clearInterval(timer); }

    tabs.forEach(function (b, n) {
      on(b, "click", function () { pause(); show(n, true); scheduleResume(4000); });
      on(b, "keydown", function (e) {
        if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
          e.preventDefault(); var k = n + (e.key === "ArrowRight" ? 1 : -1); k = (k + tabs.length) % tabs.length;
          tabs[k].focus(); tabs[k].click();
        }
      });
    });
    function scheduleResume(ms) { clearTimeout(resumeT); resumeT = setTimeout(function () { if (inView && !hovering) play(); }, ms); }

    on(screen, "pointermove", function (e) {
      var r = screen.getBoundingClientRect();
      var x = (e.clientX - r.left) / r.width * 480, y = (e.clientY - r.top) / r.height * 360;
      hovering = true; pause(); clearTimeout(ptTimer); clearTimeout(resumeT);
      moveTo(Math.max(0, Math.min(480, x)), Math.max(0, Math.min(360, y)), true);
    });
    on(screen, "pointerleave", function () {
      hovering = false;
      var sc = SCENES[idx]; moveTo(sc.pts[0][0], sc.pts[0][1]);
      scheduleResume(1800);
    });
    on(cam, "focusin", function () { pause(); });
    on(cam, "focusout", function () { scheduleResume(2500); });
    on(window, "resize", function () { var sc = SCENES[idx]; moveTo(sc.pts[0][0], sc.pts[0][1]); });

    show(0);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) {
        es.forEach(function (e) { inView = e.isIntersecting; if (inView && !hovering) play(); else pause(); });
      }, { threshold: .35 }).observe(cam);
    } else { inView = true; play(); }
    on(doc, "visibilitychange", function () { if (doc.hidden) pause(); else if (inView) play(); });
  }

  /* ------------------------------------------------------------------------
     5. Problem checker
     ------------------------------------------------------------------------ */
  var chk = $("[data-checker]");
  var chkSelect = function () {};
  if (chk) {
    var chkBtns = $$("[data-chk-list] [data-key]", chk), panels = $$(".chk-panel", chk);
    chkBtns.forEach(function (b) { b.setAttribute("aria-controls", "p-" + b.getAttribute("data-key")); b.id = "t-" + b.getAttribute("data-key"); });
    panels.forEach(function (p) { p.setAttribute("aria-labelledby", "t-" + p.getAttribute("data-key")); p.tabIndex = 0; });
    var chkList = $("[data-chk-list]", chk);
    chkSelect = function (key, focusPanel, slideTab) {
      chkBtns.forEach(function (b) {
        var s = b.getAttribute("data-key") === key; b.setAttribute("aria-selected", String(s)); b.tabIndex = s ? 0 : -1;
        // On phones the tabs are a sideways strip: slide the chosen one into the middle without moving the page.
        if (s && slideTab && chkList && chkList.scrollWidth > chkList.clientWidth && chkList.scrollTo) chkList.scrollTo({ left: chkList.scrollLeft + b.getBoundingClientRect().left - chkList.getBoundingClientRect().left - (chkList.clientWidth - b.offsetWidth) / 2, behavior: reduceMotion ? "auto" : "smooth" });
      });
      panels.forEach(function (p) { p.classList.toggle("is-on", p.getAttribute("data-key") === key); });
      if (focusPanel) { var p = $("#p-" + key); if (p && window.innerWidth < 1040) p.scrollIntoView({ block: "start", behavior: reduceMotion ? "auto" : "smooth" }); }
    };
    chkBtns.forEach(function (b, n) {
      on(b, "click", function () { chkSelect(b.getAttribute("data-key"), false, true); });
      on(b, "keydown", function (e) {
        var k = null;
        if (e.key === "ArrowDown" || e.key === "ArrowRight") k = n + 1;
        if (e.key === "ArrowUp" || e.key === "ArrowLeft") k = n - 1;
        if (k === null) return;
        e.preventDefault(); k = (k + chkBtns.length) % chkBtns.length; chkBtns[k].focus(); chkBtns[k].click();
      });
    });
    chkSelect("noheat");
  }
  /* Links elsewhere that open a specific problem (e.g. the camera's "Ran out of oil?") */
  on(doc, "click", function (e) {
    var a = e.target.closest && e.target.closest("[data-chk-open]");
    if (!a) return;
    chkSelect(a.getAttribute("data-chk-open"), false, true);
  });

  /* ------------------------------------------------------------------------
     6. Services: house + list
     ------------------------------------------------------------------------ */
  var svcWrap = $("[data-svc-wrap]");
  if (svcWrap) {
    var rows = $$(".svc-row", svcWrap), parts = $$(".part", svcWrap), spots = $$(".hs", svcWrap);
    var partFor = { newboiler: "service" };
    function light(key) {
      var pk = partFor[key] || key;
      parts.forEach(function (p) { p.classList.toggle("is-hot", !!key && p.getAttribute("data-part") === pk); });
      spots.forEach(function (s) { s.classList.toggle("is-active", !!key && s.getAttribute("data-svc") === (partFor[key] ? pk : key)); });
      rows.forEach(function (r) { r.classList.toggle("is-lit", r.getAttribute("data-svc") === key); });
    }
    function openRow(key, scroll) {
      rows.forEach(function (r) {
        var o = r.getAttribute("data-svc") === key;
        r.classList.toggle("is-open", o);
        $(".svc-head", r).setAttribute("aria-expanded", String(o));
      });
      light(key);
      if (scroll) { var r = $("#svc-" + key); if (r && window.innerWidth < 1040) r.scrollIntoView({ block: "center", behavior: reduceMotion ? "auto" : "smooth" }); }
    }
    var openKey = "service";
    rows.forEach(function (r) {
      var key = r.getAttribute("data-svc"), head = $(".svc-head", r);
      head.setAttribute("aria-controls", "svc-b-" + key);
      $(".svc-body", r).id = "svc-b-" + key;
      on(head, "click", function () {
        if (r.classList.contains("is-open")) { r.classList.remove("is-open"); head.setAttribute("aria-expanded", "false"); openKey = null; light(null); }
        else { openKey = key; openRow(key); }
      });
      on(r, "mouseenter", function () { light(key); });
      on(r, "mouseleave", function () { light(openKey); });
    });
    spots.forEach(function (s) {
      on(s, "click", function (e) { e.preventDefault(); openKey = s.getAttribute("data-svc"); openRow(openKey, true); });
      on(s, "mouseenter", function () { light(s.getAttribute("data-svc")); });
      on(s, "mouseleave", function () { light(openKey); });
      on(s, "keydown", function (e) { if (e.key === " ") { e.preventDefault(); s.click(); } });
    });
    $$(".part", svcWrap).forEach(function (p) {
      p.style.cursor = "pointer";
      on(p, "click", function () { var k = p.getAttribute("data-part"); openKey = k; openRow(k, true); });
    });
    openRow("service");
    /* Footer and other links straight to a service row */
    $$('a[href^="#svc-"]').forEach(function (a) {
      if (a.closest(".house")) return;
      on(a, "click", function () { var k = a.getAttribute("href").slice(5); openKey = k; openRow(k); });
    });
  }

  /* ------------------------------------------------------------------------
     7. Power flush before / after
     ------------------------------------------------------------------------ */
  var cmp = $("[data-compare-stage]");
  if (cmp) {
    var range = $("[data-compare-range]", cmp);
    var setPos = function () { cmp.style.setProperty("--pos", range.value + "%"); };
    on(range, "input", setPos); setPos();
    // A gentle hint the first time it scrolls into view
    if (!reduceMotion && "IntersectionObserver" in window) {
      var hinted = false;
      new IntersectionObserver(function (es, o) {
        es.forEach(function (e) {
          if (!e.isIntersecting || hinted) return;
          hinted = true; o.disconnect();
          var seq = [55, 72, 30, 55], i = 0;
          (function next() {
            if (i >= seq.length) return;
            animateRange(+range.value, seq[i++], 700, next);
          })();
        });
      }, { threshold: .6 }).observe(cmp);
    }
    function animateRange(from, to, dur, done) {
      var t0 = performance.now(), touched = false;
      var stop = function () { touched = true; };
      range.addEventListener("pointerdown", stop, { once: true });
      (function step(now) {
        if (touched) return;
        var k = Math.min(1, (now - t0) / dur), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        range.value = from + (to - from) * e; setPos();
        if (k < 1) requestAnimationFrame(step); else if (done) done();
      })(t0);
    }
  }

  /* ------------------------------------------------------------------------
     8. Service reminder (.ics)
     ------------------------------------------------------------------------ */
  var rem = $("[data-remind]");
  if (rem) {
    var monthBtns = $$("[data-month]", rem), month = typeof S.reminderMonth === "number" ? S.reminderMonth : 8;
    var paintMonths = function () { monthBtns.forEach(function (b) { b.setAttribute("aria-checked", String(+b.getAttribute("data-month") === month)); }); };
    monthBtns.forEach(function (b) { on(b, "click", function () { month = +b.getAttribute("data-month"); paintMonths(); }); });
    paintMonths();
    on($("[data-remind-go]", rem), "click", function () {
      var now = new Date(), y = now.getFullYear();
      var d = new Date(y, month, 1);
      if (d <= now) d = new Date(y + 1, month, 1);
      while (d.getDay() === 0 || d.getDay() === 6) d.setDate(d.getDate() + 1); // first weekday
      var pad = function (n) { return (n < 10 ? "0" : "") + n; };
      var ymd = function (dt) { return dt.getFullYear() + pad(dt.getMonth() + 1) + pad(dt.getDate()); };
      var end = new Date(d); end.setDate(end.getDate() + 1);
      var stamp = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d+Z$/, "Z");
      var who = S.owner || "John Flynn", phone = S.phoneDisplay || "";
      var ics = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Flynn's Heating Services//Service reminder//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
        "BEGIN:VEVENT",
        "UID:boiler-service-" + ymd(d) + "-" + Math.random().toString(36).slice(2, 9) + "@flynns-heating",
        "DTSTAMP:" + stamp,
        "DTSTART;VALUE=DATE:" + ymd(d),
        "DTEND;VALUE=DATE:" + ymd(end),
        "RRULE:FREQ=YEARLY",
        "SUMMARY:Book the boiler service with " + who,
        "DESCRIPTION:Time to book this year's boiler service before the cold sets in.\\nRing " + who + " on " + phone + ".",
        "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:Book the boiler service", "TRIGGER;RELATED=START:PT9H", "END:VALARM",
        "END:VEVENT", "END:VCALENDAR"
      ].join("\r\n");
      var blob = new Blob([ics], { type: "text/calendar;charset=utf-8" });
      var url = URL.createObjectURL(blob), a = doc.createElement("a");
      a.href = url; a.download = "boiler-service-reminder.ics"; doc.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
      var done = $("[data-remind-done]", rem);
      $("span", done).textContent = "Reminder saved for " + d.toLocaleDateString("en-IE", { weekday: "long", day: "numeric", month: "long", year: "numeric" }) + ", and every year after. Open the file to add it to your calendar.";
      done.hidden = false;
    });
  }

  /* ------------------------------------------------------------------------
     9. Areas: map and checker
     ------------------------------------------------------------------------ */
  var TOWNS = [
    // name, lat, lng, county, show label on map, major, label side (r, l, t, b, tr, br)
    ["Athlone", 53.4239, -7.9407, "Westmeath", 1, 1, "r"],
    ["Ballinasloe", 53.3275, -8.2197, "Galway", 1, 1, "l"],
    ["Roscommon", 53.6316, -8.1897, "Roscommon", 1, 1, "l"],
    ["Taughmaconnell", 53.3694, -8.1308, "Roscommon", 0, 0, "l"],
    ["Brideswell", 53.4406, -8.0744, "Roscommon", 1, 0, "l"],
    ["Monksland", 53.4231, -7.9883, "Roscommon", 0, 0, "b"],
    ["Kiltoom", 53.4675, -8.0247, "Roscommon", 0, 0, "r"],
    ["Curraghboy", 53.4744, -8.1222, "Roscommon", 0, 0, "l"],
    ["Knockcroghery", 53.5742, -8.0886, "Roscommon", 1, 0, "r"],
    ["Lecarrow", 53.5528, -8.0461, "Roscommon", 0, 0, "r"],
    ["Athleague", 53.5683, -8.2547, "Roscommon", 0, 0, "l"],
    ["Ballyforan", 53.4719, -8.2708, "Roscommon", 0, 0, "l"],
    ["Moate", 53.3964, -7.7186, "Westmeath", 1, 0, "r"],
    ["Glasson", 53.4697, -7.8636, "Westmeath", 1, 0, "r"],
    ["Ballykeeran", 53.4442, -7.8961, "Westmeath", 0, 0, "r"],
    ["Kilbeggan", 53.3692, -7.5031, "Westmeath", 1, 0, "r"],
    ["Mullingar", 53.5259, -7.3381, "Westmeath", 1, 0, "tl"],
    ["Ahascragh", 53.3975, -8.3378, "Galway", 1, 0, "l"],
    ["Kilconnell", 53.3328, -8.4031, "Galway", 0, 0, "l"],
    ["Aughrim", 53.3011, -8.3253, "Galway", 0, 0, "l"],
    ["Kiltormer", 53.2372, -8.2753, "Galway", 0, 0, "l"],
    ["Laurencetown", 53.2378, -8.1939, "Galway", 0, 0, "b"],
    ["Eyrecourt", 53.1983, -8.1314, "Galway", 0, 0, "b"],
    ["Ballygar", 53.5236, -8.3283, "Galway", 1, 0, "l"],
    ["Caltra", 53.4342, -8.4308, "Galway", 0, 0, "l"],
    ["Mountbellew", 53.4714, -8.5028, "Galway", 1, 0, "l"],
    ["Loughrea", 53.1969, -8.5672, "Galway", 1, 0, "l"],
    ["Shannonbridge", 53.2786, -8.0503, "Offaly", 1, 0, "bl"],
    ["Clonmacnoise", 53.3260, -7.9871, "Offaly", 0, 0, "r"],
    ["Ferbane", 53.2706, -7.8275, "Offaly", 0, 0, "tr"],
    ["Banagher", 53.1886, -7.9864, "Offaly", 0, 0, "r"]
  ];
  var EIRCODES = { N37: "Athlone", H53: "Ballinasloe", F42: "Roscommon" };
  var EIR_NEAR = { N39: "Longford", N91: "Mullingar", R35: "Tullamore", R42: "Birr", H62: "Loughrea", H54: "Tuam", F45: "Castlerea" };
  var LAT0 = S.lat || 53.3461, LNG0 = S.lng || -8.0897, PXKM = 4.8, CX = 280, CY = 262;
  function proj(lat, lng) { return [CX + (lng - LNG0) * 111.32 * Math.cos(LAT0 * Math.PI / 180) * PXKM, CY - (lat - LAT0) * 110.6 * PXKM]; }
  function km(lat, lng) {
    var R = 6371, dLat = (lat - LAT0) * Math.PI / 180, dLng = (lng - LNG0) * Math.PI / 180;
    var a = Math.sin(dLat / 2) * Math.sin(dLat / 2) + Math.cos(LAT0 * Math.PI / 180) * Math.cos(lat * Math.PI / 180) * Math.sin(dLng / 2) * Math.sin(dLng / 2);
    return 2 * R * Math.asin(Math.sqrt(a));
  }
  function smoothPath(pts) {
    var p = pts.map(function (q) { return proj(q[0], q[1]); });
    var d = "M" + p[0][0].toFixed(1) + " " + p[0][1].toFixed(1);
    for (var i = 0; i < p.length - 1; i++) {
      var p0 = p[i - 1] || p[i], p1 = p[i], p2 = p[i + 1], p3 = p[i + 2] || p2;
      var c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6], c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
      d += " C" + c1[0].toFixed(1) + " " + c1[1].toFixed(1) + " " + c2[0].toFixed(1) + " " + c2[1].toFixed(1) + " " + p2[0].toFixed(1) + " " + p2[1].toFixed(1);
    }
    return d;
  }
  var mapSvg = $("[data-map]");
  var townEls = {};
  if (mapSvg) {
    var NS = "http://www.w3.org/2000/svg", out = [];
    out.push('<defs><radialGradient id="map-heat"><stop offset="0" stop-color="#FFF4C2" stop-opacity=".9"/><stop offset=".25" stop-color="#FFAE3D" stop-opacity=".7"/><stop offset=".55" stop-color="#EC5B2B" stop-opacity=".35"/><stop offset="1" stop-color="#B8246F" stop-opacity="0"/></radialGradient>' +
      '<radialGradient id="map-bg" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#241C3F"/><stop offset="1" stop-color="#140F26"/></radialGradient></defs>');
    out.push('<rect width="560" height="520" fill="url(#map-bg)"/>');
    [["Roscommon", 53.70, -8.47], ["Westmeath", 53.50, -7.66], ["Galway", 53.26, -8.52], ["Offaly", 53.2, -7.74]].forEach(function (c) {
      var p = proj(c[1], c[2]); out.push('<text class="county-label" x="' + p[0].toFixed(0) + '" y="' + p[1].toFixed(0) + '" text-anchor="middle">' + c[0] + "</text>");
    });
    [15, 30, 45].forEach(function (r) {
      out.push('<circle class="ring" cx="' + CX + '" cy="' + CY + '" r="' + (r * PXKM) + '"/>');
      var a = 50 * Math.PI / 180; out.push('<text class="ring-label" x="' + (CX + r * PXKM * Math.cos(a) + 4).toFixed(0) + '" y="' + (CY + r * PXKM * Math.sin(a) + 12).toFixed(0) + '">' + r + " km</text>");
    });
    var lake = [[53.445, -7.945], [53.47, -7.905], [53.505, -7.875], [53.55, -7.885], [53.60, -7.925], [53.635, -7.975], [53.605, -8.02], [53.555, -8.04], [53.505, -8.03], [53.47, -7.995], [53.45, -7.965]];
    out.push('<path class="lake" d="' + smoothPath(lake.concat([lake[0]])) + 'Z"/>');
    var lr = proj(53.625, -7.93); out.push('<text class="water-label" x="' + (lr[0] + 4).toFixed(0) + '" y="' + lr[1].toFixed(0) + '">Lough Ree</text>');
    out.push('<path class="river" d="' + smoothPath([[53.72, -7.95], [53.635, -7.975]]) + '"/>');
    out.push('<path class="river" d="' + smoothPath([[53.445, -7.945], [53.423, -7.944], [53.39, -7.966], [53.326, -7.988], [53.30, -8.03], [53.279, -8.052], [53.235, -8.025], [53.19, -7.99], [53.12, -8.01]]) + '"/>');
    out.push('<path class="river" d="' + smoothPath([[53.70, -8.31], [53.568, -8.255], [53.52, -8.29], [53.472, -8.268], [53.40, -8.25], [53.33, -8.222], [53.30, -8.15], [53.279, -8.06]]) + '" style="stroke-width:2.5"/>');
    var sh = proj(53.37, -7.975); out.push('<text class="water-label" x="' + (sh[0] + 8).toFixed(0) + '" y="' + sh[1].toFixed(0) + '">Shannon</text>');
    var su = proj(53.40, -8.25); out.push('<text class="water-label" x="' + (su[0] + 8).toFixed(0) + '" y="' + su[1].toFixed(0) + '">Suck</text>');
    out.push('<path class="route" data-route d="" fill="none"/>');
    var LBL = { r: [9, 4, "start"], l: [-9, 4, "end"], t: [0, -10, "middle"], b: [0, 17, "middle"], tr: [6, -8, "start"], br: [6, 16, "start"], bl: [-6, 16, "end"], tl: [8, -10, "end"] };
    TOWNS.slice().sort(function (a, b) { return (a[4] || 0) - (b[4] || 0); }).forEach(function (t) {
      var p = proj(t[1], t[2]), L = LBL[t[6]] || LBL.r;
      out.push('<g class="town' + (t[5] ? " major" : "") + (t[4] ? "" : " minor") + (t[0] === "Moate" ? " sm-hide" : "") + '" data-town="' + t[0] + '"><circle cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="' + (t[5] ? 5 : t[4] ? 3.5 : 2.6) + '"/>' +
        '<text x="' + (p[0] + L[0]).toFixed(1) + '" y="' + (p[1] + L[1]).toFixed(1) + '" text-anchor="' + L[2] + '"' + (t[4] ? "" : ' style="display:none"') + ">" + t[0] + "</text></g>");
    });
    out.push('<circle class="home-glow" cx="' + CX + '" cy="' + CY + '" r="70"/>');
    out.push('<g class="home"><circle cx="' + CX + '" cy="' + CY + '" r="8"/><text x="' + CX + '" y="' + (CY + 28) + '" text-anchor="middle">Ballydangan</text></g>');
    mapSvg.innerHTML = out.join("");
    $$(".town", mapSvg).forEach(function (g) { townEls[g.getAttribute("data-town")] = g; });
  }

  var areaForm = $("[data-area-form]"), areaInput = $("[data-area-input]"), areaRes = $("[data-area-result]"), areaList = $("[data-area-list]"), chipsWrap = $("[data-area-chips]");
  if (areaList) areaList.innerHTML = TOWNS.map(function (t) { return '<option value="' + t[0] + '">'; }).join("");
  if (chipsWrap) {
    var byCounty = {};
    TOWNS.forEach(function (t) { if (t[3] === "Offaly") return; (byCounty[t[3]] = byCounty[t[3]] || []).push(t); });
    chipsWrap.innerHTML = ["Roscommon", "Westmeath", "Galway"].map(function (c) {
      return '<div class="area-county"><p>' + c + "</p><div>" + byCounty[c].slice().sort(function (a, b) { return km(a[1], a[2]) - km(b[1], b[2]); }).map(function (t) {
        return '<button type="button" class="area-chip" data-town-chip="' + t[0] + '">' + t[0] + "</button>";
      }).join("") + "</div></div>";
    }).join("");
    $$("[data-town-chip]", chipsWrap).forEach(function (b) { on(b, "click", function () { areaInput.value = b.getAttribute("data-town-chip"); check(); }); });
  }
  function norm(s) { return s.toLowerCase().normalize ? s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9 ]/g, "").trim() : s.toLowerCase().trim(); }
  function highlight(name) {
    Object.keys(townEls).forEach(function (k) {
      var g = townEls[k], hit = k === name;
      g.classList.toggle("is-hit", hit);
      var tx = $("text", g); if (tx && !TOWNS.filter(function (t) { return t[0] === k; })[0][4]) tx.style.display = hit ? "" : "none";
    });
    $$("[data-town-chip]").forEach(function (b) { b.classList.toggle("is-active", b.getAttribute("data-town-chip") === name); });
    var route = $("[data-route]");
    if (route) {
      var t = TOWNS.filter(function (x) { return x[0] === name; })[0];
      if (t) { var p = proj(t[1], t[2]); route.setAttribute("d", "M" + CX + " " + CY + " L" + p[0].toFixed(1) + " " + p[1].toFixed(1)); }
      else route.setAttribute("d", "");
    }
  }
  function check() {
    var q = norm(areaInput.value || "");
    areaRes.className = "area-result";
    if (!q) { areaRes.textContent = ""; highlight(null); return; }
    var code = q.replace(/\s/g, "").slice(0, 3).toUpperCase();
    if (/^[A-Z]\d{2}$/.test(code) && (EIRCODES[code] || EIR_NEAR[code])) {
      if (EIRCODES[code]) { areaRes.classList.add("yes"); areaRes.textContent = "Yes. " + code + " is the " + EIRCODES[code] + " area, which John covers."; highlight(EIRCODES[code]); }
      else { areaRes.classList.add("maybe"); areaRes.textContent = code + " is the " + EIR_NEAR[code] + " area. Ring John to check he can get to you."; highlight(EIR_NEAR[code] === "Mullingar" || EIR_NEAR[code] === "Loughrea" ? EIR_NEAR[code] : null); }
      return;
    }
    var t = TOWNS.filter(function (x) { return norm(x[0]) === q; })[0] || TOWNS.filter(function (x) { return norm(x[0]).indexOf(q) === 0; })[0];
    if (!t) { areaRes.classList.add("maybe"); areaRes.textContent = "Not on the list, but that doesn't mean no. Ring John and ask."; highlight(null); return; }
    var dist = Math.round(km(t[1], t[2]));
    highlight(t[0]);
    if (t[3] === "Offaly") { areaRes.classList.add("maybe"); areaRes.textContent = t[0] + " is just over the Shannon, about " + dist + " km from Ballydangan. Ring John to check."; return; }
    if (dist > 46) { areaRes.classList.add("maybe"); areaRes.textContent = t[0] + " is about " + dist + " km from Ballydangan. Ring John to check he can get to you."; return; }
    areaRes.classList.add("yes");
    areaRes.textContent = "Yes, " + t[0] + " is covered. About " + dist + " km from Ballydangan.";
  }
  on(areaForm, "submit", function (e) { e.preventDefault(); check(); });
  on(areaInput, "change", check);

  /* ------------------------------------------------------------------------
     10. Dock, reveal, hover heat, counters
     ------------------------------------------------------------------------ */
  var dock = $("[data-dock]"), hero = $(".hero");
  if (dock && hero && "IntersectionObserver" in window) {
    new IntersectionObserver(function (es) { es.forEach(function (e) { dock.classList.toggle("is-shown", !e.isIntersecting); }); }, { threshold: 0, rootMargin: "-40% 0px 0px 0px" }).observe(hero);
  } else if (dock) dock.classList.add("is-shown");

  var revealSel = [".section-head", ".familiar-copy > *", ".phone", ".chk", ".local-stats .stat", ".local-copy", ".house-wrap", ".svc-list", ".flush-copy", ".compare", ".servicing-copy > *", ".docket", ".help-family", ".grant", ".step", ".about-photo", ".about-copy", ".areas-copy", ".map-wrap", ".faq-side", ".faq-list", ".contact-copy", ".contact-card"];
  if (!reduceMotion && "IntersectionObserver" in window) {
    var rio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("is-in"); rio.unobserve(e.target); } });
    }, { threshold: .12, rootMargin: "0px 0px -6% 0px" });
    $$(revealSel.join(",")).forEach(function (el, i) {
      el.setAttribute("data-reveal", "");
      var sib = el.parentElement ? Array.prototype.indexOf.call(el.parentElement.children, el) : 0;
      el.style.transitionDelay = Math.min(sib, 5) * 70 + "ms";
      rio.observe(el);
    });
    var docket = $(".docket");
    if (docket) new IntersectionObserver(function (es, o) { es.forEach(function (e) { if (e.isIntersecting) { docket.classList.add("is-in"); o.disconnect(); } }); }, { threshold: .4 }).observe(docket);
  } else { var dk = $(".docket"); if (dk) dk.classList.add("is-in"); }

  $$(".chk-panel, .grant, .remind, .contact-card, .house-wrap, .review").forEach(function (el) { el.classList.add("heatable"); });
  on(doc, "pointermove", function (e) {
    var el = e.target.closest && e.target.closest(".heatable");
    if (!el) return;
    var r = el.getBoundingClientRect();
    el.style.setProperty("--mx", (e.clientX - r.left) + "px");
    el.style.setProperty("--my", (e.clientY - r.top) + "px");
  }, { passive: true });

  /* ------------------------------------------------------------------------
     11. Fault report
     ------------------------------------------------------------------------ */
  var dlg = $("[data-report]");
  if (!dlg) return;
  var form = $("[data-report-form]", dlg), step = 1, lastOpener = null;
  var stepsEls = $$("[data-rstep]", dlg), bar = $("[data-report-bar]", dlg), stepLabel = $("[data-report-step-label]", dlg);
  var btnBack = $("[data-report-back]", dlg), btnNext = $("[data-report-next]", dlg), sendBtns = $("[data-send-btns]", dlg), doneBtns = $("[data-done-btns]", dlg);
  var problemChips = $("[data-chips=problem]", dlg), forBox = $("[data-forother-box]", dlg), forFields = $("[data-forother-fields]", dlg);
  var smsBtn = $('[data-send="sms"]', dlg), waBtn = $('[data-send="wa"]', dlg);
  if (!S.whatsapp && waBtn) waBtn.hidden = true;
  if (!S.sms && smsBtn) smsBtn.hidden = true;
  if (S.formEndpoint) {
    var em = doc.createElement("button");
    em.type = "button"; em.className = "btn btn-quiet"; em.setAttribute("data-send", "email"); em.textContent = "Send as email";
    sendBtns.insertBefore(em, sendBtns.firstChild);
  }

  function chipToggle(b) { b.setAttribute("aria-pressed", String(b.getAttribute("aria-pressed") !== "true")); }
  $$(".chip", problemChips).forEach(function (b) { on(b, "click", function () { chipToggle(b); hideErr(1); }); });
  $$("[data-radio]", dlg).forEach(function (g) {
    var bs = $$('[role="radio"]', g);
    bs.forEach(function (b, n) {
      on(b, "click", function () {
        var was = b.getAttribute("aria-checked") === "true";
        bs.forEach(function (x) { x.setAttribute("aria-checked", "false"); x.tabIndex = -1; });
        if (!was || g.getAttribute("data-radio") === "reply") b.setAttribute("aria-checked", "true");
        b.tabIndex = 0;
      });
      on(b, "keydown", function (e) {
        var k = null;
        if (e.key === "ArrowRight" || e.key === "ArrowDown") k = n + 1;
        if (e.key === "ArrowLeft" || e.key === "ArrowUp") k = n - 1;
        if (k === null) return;
        e.preventDefault(); k = (k + bs.length) % bs.length; bs[k].focus(); bs[k].click();
      });
      b.tabIndex = b.getAttribute("aria-checked") === "true" || (n === 0 && !$('[aria-checked="true"]', g)) ? 0 : -1;
    });
  });
  function radioVal(name) { var b = $('[data-radio="' + name + '"] [aria-checked="true"]', dlg); return b ? b.textContent.trim() : ""; }
  function setRadio(name, label) { $$('[data-radio="' + name + '"] [role="radio"]', dlg).forEach(function (b) { b.setAttribute("aria-checked", String(b.textContent.trim() === label)); }); }
  on(forBox, "change", function () { forFields.hidden = !forBox.checked; });

  function hideErr(n) { var e = $('[data-rerror="' + n + '"]', dlg); if (e) e.hidden = true; }
  function showErr(n) { var e = $('[data-rerror="' + n + '"]', dlg); if (e) e.hidden = false; }

  function go(n) {
    step = n;
    stepsEls.forEach(function (s) { s.hidden = +s.getAttribute("data-rstep") !== n; });
    bar.style.width = (n >= 4 ? 100 : n * 33.4) + "%";
    stepLabel.textContent = n >= 4 ? "· Ready" : "· Step " + n + " of 3";
    btnBack.hidden = n === 1 || n === 4;
    btnNext.hidden = n >= 3;
    sendBtns.hidden = n !== 3;
    doneBtns.hidden = n !== 4;
    $(".report-body", dlg).scrollTop = 0;
    var target = n === 4 ? $("[data-rmsg]", dlg) : $('[data-rstep="' + n + '"] legend', dlg);
    if (target) { target.tabIndex = -1; target.focus({ preventScroll: true }); }
  }
  function valid(n) {
    if (n === 1) {
      if (!$('[aria-pressed="true"]', problemChips)) { showErr(1); var c = $(".chip", problemChips); if (c) c.focus(); return false; }
      hideErr(1); return true;
    }
    if (n === 3) {
      var ok = true;
      ["r-name", "r-phone", "r-where"].forEach(function (id) {
        var f = $("#" + id, dlg), v = (f.value || "").trim();
        var bad = !v || (id === "r-phone" && v.replace(/\D/g, "").length < 7);
        f.classList.toggle("is-bad", bad);
        markBad(f, bad);
        if (bad) ok = false;
      });
      if (!ok) { showErr(3); var first = $(".is-bad", dlg); if (first) first.focus(); } else hideErr(3);
      return ok;
    }
    return true;
  }
  function markBad(f, bad) {
    if (bad) { f.setAttribute("aria-invalid", "true"); f.setAttribute("aria-describedby", "rerror-3"); }
    else { f.removeAttribute("aria-invalid"); f.removeAttribute("aria-describedby"); }
  }
  $$("#r-name, #r-phone, #r-where", dlg).forEach(function (f) { on(f, "input", function () { f.classList.remove("is-bad"); markBad(f, false); }); });
  on(btnNext, "click", function () { if (valid(step)) go(step + 1); });
  on(btnBack, "click", function () { go(Math.max(1, step - 1)); });

  function buildMessage(channel) {
    var v = function (id) { return ($("#" + id, dlg).value || "").trim(); };
    var probs = $$('[aria-pressed="true"]', problemChips).map(function (b) { return b.textContent.trim(); });
    var heating = [radioVal("fuel"), v("r-make"), v("r-age") ? v("r-age") + " old" : ""].filter(Boolean).join(" · ");
    var lines = [
      "Hi John, I found you on your website.",
      "",
      "What's wrong: " + probs.join(", "),
      radioVal("urgency") ? "How urgent: " + radioVal("urgency") : null,
      "Heating: " + (heating || "Not sure"),
      v("r-light") ? "Light, code or noise: " + v("r-light") : null,
      v("r-notes") ? "Notes: " + v("r-notes") : null,
      "",
      "Name: " + v("r-name"),
      "Mobile: " + v("r-phone"),
      "House: " + v("r-where"),
      forBox.checked && (v("r-oname") || v("r-ophone")) ? "Booking for: " + [v("r-oname"), v("r-ophone")].filter(Boolean).join(", ") + " (they live at the house)" : null,
      "Best way to reach me: " + (radioVal("reply") || "Ring me"),
      channel === "wa" ? "\nI'll send a photo of the boiler next." : null
    ];
    return lines.filter(function (l) { return l !== null; }).join("\n");
  }

  $$("[data-send]", dlg).forEach(function (b) {
    on(b, "click", function () { send(b.getAttribute("data-send")); });
  });
  on(sendBtns, "click", function (e) { var b = e.target.closest && e.target.closest('[data-send="email"]'); if (b) send("email"); });

  function send(channel) {
    if (!valid(3)) return;
    var msg = buildMessage(channel);
    $("[data-rmsg]", dlg).textContent = msg;
    var label = $("[data-rdone-label]", dlg), note = $("[data-rdone-note]", dlg);
    if (S.previewMode) {
      label.textContent = "Concept preview: this is the message John would get";
      note.textContent = channel === "wa"
        ? "On the live site, WhatsApp opens with this message ready to send, and you add a photo of the boiler before sending."
        : channel === "sms" ? "On the live site, your phone's messages app opens with this ready to send." : "On the live site, this is emailed to John.";
      go(4); return;
    }
    if (channel === "wa") {
      window.open("https://wa.me/" + S.whatsapp + "?text=" + encodeURIComponent(msg), "_blank", "noopener");
      label.textContent = "WhatsApp should have opened with your message";
      note.textContent = "Add a photo of the boiler and any lights, then press send. If WhatsApp didn't open, copy the message and send it to " + S.phoneDisplay + ".";
    } else if (channel === "sms") {
      window.location.href = "sms:" + S.phoneIntl + "?&body=" + encodeURIComponent(msg);
      label.textContent = "Your messages app should have opened";
      note.textContent = "Press send there. If it didn't open, copy the message and text it to " + S.phoneDisplay + ".";
    } else if (channel === "email" && S.formEndpoint) {
      label.textContent = "Sending…"; note.textContent = "";
      fetch(S.formEndpoint, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({ access_key: S.formAccessKey || undefined, subject: "Fault report from the website", message: msg, from_name: ($("#r-name", dlg).value || "").trim() }) })
        .then(function (r) { if (!r.ok) throw 0; label.textContent = "Sent to John"; note.textContent = "He'll come back to you the way you asked."; })
        .catch(function () { label.textContent = "That didn't send"; note.textContent = "Please ring " + S.phoneDisplay + " or copy the message and text it."; });
    }
    go(4);
  }

  on($("[data-copy-msg]", dlg), "click", function (e) {
    var btn = e.currentTarget, txt = $("[data-rmsg]", dlg).textContent;
    var done = function () { var o = btn.lastChild.textContent; btn.lastChild.textContent = "Copied"; setTimeout(function () { btn.lastChild.textContent = o; }, 1600); };
    if (navigator.clipboard) navigator.clipboard.writeText(txt).then(done, function () {});
    else { var ta = doc.createElement("textarea"); ta.value = txt; doc.body.appendChild(ta); ta.select(); try { doc.execCommand("copy"); done(); } catch (err) {} ta.remove(); }
  });

  function openReport(opener) {
    lastOpener = opener || null;
    var problem = opener && opener.getAttribute("data-problem");
    var fuel = opener && opener.getAttribute("data-fuel");
    if (problem) {
      var chip = $$(".chip", problemChips).filter(function (c) { return c.textContent.trim().toLowerCase() === problem.toLowerCase(); })[0];
      if (!chip) {
        chip = doc.createElement("button"); chip.type = "button"; chip.className = "chip"; chip.textContent = problem;
        on(chip, "click", function () { chipToggle(chip); hideErr(1); });
        var other = $$(".chip", problemChips).filter(function (c) { return c.textContent.trim() === "Something else"; })[0];
        problemChips.insertBefore(chip, other || null);
      }
      chip.setAttribute("aria-pressed", "true");
    }
    if (fuel) setRadio("fuel", fuel);
    if (opener && opener.hasAttribute("data-forother")) { forBox.checked = true; forFields.hidden = false; }
    go(1);
    if (typeof dlg.showModal === "function") dlg.showModal(); else dlg.setAttribute("open", "");
    root.style.overflow = "hidden";
    var first = problem ? btnNext : $(".chip", problemChips);
    setTimeout(function () { if (first) first.focus(); }, 30);
  }
  function closeReport() {
    if (dlg.open && typeof dlg.close === "function") dlg.close(); else dlg.removeAttribute("open");
  }
  on(dlg, "close", function () { root.style.overflow = ""; if (step === 4) resetForm(); if (lastOpener && lastOpener.focus) lastOpener.focus(); });
  function resetForm() {
    form.reset();
    $$('[aria-pressed="true"]', problemChips).forEach(function (c) { c.setAttribute("aria-pressed", "false"); });
    setRadio("urgency", ""); setRadio("fuel", ""); setRadio("reply", "Ring me");
    forFields.hidden = true; go(1);
  }
  $$("[data-report-close]", dlg).forEach(function (b) { on(b, "click", closeReport); });
  on(dlg, "click", function (e) { if (e.target === dlg) closeReport(); });
  on(doc, "click", function (e) {
    var b = e.target.closest && e.target.closest("[data-open-report]");
    if (!b) return;
    e.preventDefault(); openReport(b);
  });
})();
