/* Crossfade download page. Plain JavaScript, no dependencies.
 * The download location is set on the <html> tag in index.html. */
(function () {
  "use strict";

  var doc = document;
  var root = doc.documentElement;

  function each(selector, fn) {
    Array.prototype.forEach.call(doc.querySelectorAll(selector), fn);
  }

  /* 1. Links from the config on <html>. */
  var base = (root.getAttribute("data-download-base") || "").trim();
  if (base && base.charAt(base.length - 1) !== "/") base += "/";
  each("a[data-file]", function (a) {
    a.href = base + encodeURIComponent(a.getAttribute("data-file"));
  });
  var repo = (root.getAttribute("data-repo-url") || "").trim();
  each("a[data-repo-link]", function (a) {
    if (repo) {
      a.href = repo;
      a.hidden = false;
    }
  });

  /* 2. Platform: light the download for this computer; both stay visible. */
  function detect() {
    var ua = navigator.userAgent || "";
    var hint = navigator.userAgentData && navigator.userAgentData.platform;
    var platform = hint || navigator.platform || "";
    // iPadOS reports itself as a Mac; a touch screen gives it away.
    if (/Android|iPhone|iPad|iPod/i.test(ua) ||
        (/Mac/i.test(platform) && navigator.maxTouchPoints > 1)) return "mobile";
    if (/Mac/i.test(platform) || /Mac OS X/i.test(ua)) return "mac";
    if (/^Win/i.test(platform) || /Windows/i.test(ua)) return "win";
    return "other";
  }

  var messages = {
    mac: "This looks like a Mac, so the macOS download is highlighted. It needs Apple Silicon (M1 or later).",
    win: "This looks like a Windows PC, so the Windows download is highlighted.",
    mobile: "Crossfade is desktop software: download it on a Mac or a Windows PC.",
    other: "Available for macOS on Apple Silicon and for 64-bit Windows."
  };
  var picked = {
    mac: "Showing the macOS download (Apple Silicon, macOS 11 or later).",
    win: "Showing the Windows download (64-bit)."
  };
  var detectedText = doc.getElementById("detected-text");

  function setPlatform(p, chosen) {
    each("[data-platform]", function (el) {
      el.classList.toggle("is-lit", el.getAttribute("data-platform") === p);
    });
    each("[data-pick]", function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-pick") === p));
    });
    each(".dl-rec", function (el) {
      el.textContent = chosen ? "Selected" : "Your system";
    });
    if (detectedText) detectedText.textContent = (chosen ? picked : messages)[p] || messages.other;
  }

  var detected = detect();
  setPlatform(detected, false);

  each("[data-pick]", function (b) {
    b.addEventListener("click", function () {
      var p = b.getAttribute("data-pick");
      setPlatform(p, p !== detected);
      var target = doc.getElementById(p === "mac" ? "dl-mac" : "dl-win");
      if (target) {
        var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        target.scrollIntoView({ behavior: still ? "auto" : "smooth", block: "center" });
      }
    });
  });

  /* 3. Screenshot tabs (without JS every screenshot is shown). */
  var tabs = Array.prototype.slice.call(doc.querySelectorAll('[role="tab"]'));

  function select(tab, focus) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      var panel = doc.getElementById(t.getAttribute("aria-controls"));
      if (panel) panel.hidden = !on;
    });
    if (focus) tab.focus();
  }

  tabs.forEach(function (tab, i) {
    // The figures only become tab panels when the tabs work.
    var panel = doc.getElementById(tab.getAttribute("aria-controls"));
    if (panel) {
      panel.setAttribute("role", "tabpanel");
      panel.setAttribute("aria-labelledby", tab.id);
      panel.tabIndex = 0;
    }
    tab.addEventListener("click", function () { select(tab, false); });
    tab.addEventListener("keydown", function (e) {
      var keys = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 };
      if (!(e.key in keys)) return;
      e.preventDefault();
      select(tabs[(keys[e.key] + tabs.length) % tabs.length], true);
    });
  });
  if (tabs.length) select(tabs[0], false);

  /* 4. Promo video: show it only once assets/promo.mp4 (or its poster) is
   *    found; hide it for good if the file is missing. */
  var promo = doc.getElementById("promo");
  var video = promo && promo.querySelector("video");
  if (video) {
    var failed = false;
    var show = function () { if (!failed) promo.classList.add("is-ready"); };
    var fail = function () {
      failed = true;
      promo.classList.remove("is-ready");
      promo.hidden = true;
    };
    video.addEventListener("loadedmetadata", show);
    if (video.readyState >= 1) show();
    var sources = video.querySelectorAll("source");
    var last = sources[sources.length - 1];
    if (last) last.addEventListener("error", fail);
    video.addEventListener("error", fail);
    // Some mobile browsers do not preload video metadata; the poster stands in.
    var posterUrl = video.getAttribute("poster");
    if (posterUrl) {
      var poster = new Image();
      poster.onload = show;
      poster.src = posterUrl;
    }
  }

  /* 5. Light the title-bar segment for the section in view. */
  if ("IntersectionObserver" in window) {
    var links = {};
    each('.topbar nav a[href^="#"]', function (a) {
      links[a.getAttribute("href").slice(1)] = a;
    });
    var light = function (id) {
      Object.keys(links).forEach(function (key) {
        var on = key === id;
        links[key].classList.toggle("is-lit", on);
        if (on) links[key].setAttribute("aria-current", "true");
        else links[key].removeAttribute("aria-current");
      });
    };
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) light(entry.target.id);
      });
    }, { rootMargin: "-35% 0px -60% 0px" });
    Object.keys(links).forEach(function (id) {
      var section = doc.getElementById(id);
      if (section) observer.observe(section);
    });
  }
})();
