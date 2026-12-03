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
    mac: "This looks like a Mac: choose Apple Silicon (M1 and later) or Intel. About This Mac shows which you have.",
    "mac-arm": "This looks like a Mac with Apple Silicon, so that download is highlighted.",
    "mac-x86": "This looks like a Mac with an Intel processor, so that download is highlighted.",
    win: "This looks like a Windows PC, so the Windows download is highlighted.",
    mobile: "Crossfade is desktop software: download it on a Mac or a Windows PC.",
    other: "Available for macOS (Apple Silicon and Intel) and for 64-bit Windows."
  };
  var picked = {
    mac: "Showing the macOS downloads: Apple Silicon or Intel, macOS 11 or later.",
    win: "Showing the Windows download (64-bit)."
  };
  var detectedText = doc.getElementById("detected-text");

  // The Mac's chip, when the browser says (Chrome and Edge do; Safari and
  // Firefox don't, and then both Mac downloads are lit).
  var arch = "";

  function setPlatform(p, chosen) {
    each("[data-platform]", function (el) {
      var a = el.getAttribute("data-arch");
      el.classList.toggle("is-lit", el.getAttribute("data-platform") === p &&
        (!a || !arch || chosen || a === arch));
    });
    each("[data-pick]", function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-pick") === p));
    });
    each(".dl-rec", function (el) {
      el.textContent = chosen ? "Selected" : "Your system";
    });
    var key = !chosen && p === "mac" && arch ? "mac-" + arch : p;
    if (detectedText) detectedText.textContent = (chosen ? picked : messages)[key] || messages.other;
  }

  var detected = detect();
  setPlatform(detected, false);
  if (detected === "mac" && navigator.userAgentData && navigator.userAgentData.getHighEntropyValues) {
    navigator.userAgentData.getHighEntropyValues(["architecture"]).then(function (v) {
      if (v.architecture === "arm" || v.architecture === "x86") {
        arch = v.architecture;
        setPlatform(detected, false);
      }
    }, function () {});
  }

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
  /* 6. Bug report: open the pre-filled issue form on GitHub. Without
   * JavaScript the form still submits the same fields as a GET. */
  var form = doc.getElementById("report-form");
  if (form) {
    form.noValidate = true;
    var status = doc.getElementById("bug-status");
    var osVersion = doc.getElementById("bug-os-version");
    var radios = Array.prototype.slice.call(form.querySelectorAll('input[name="os"]'));
    var syncRadios = function () {
      radios.forEach(function (r) { r.parentNode.classList.toggle("is-checked", r.checked); });
    };
    radios.forEach(function (r) { r.addEventListener("change", syncRadios); });
    if (detect() === "win" && radios[1]) radios[1].checked = true;
    syncRadios();

    var value = function (id) { return doc.getElementById(id).value.trim(); };
    var required = [
      ["bug-title", "bug-title-error"],
      ["bug-controller", "bug-controller-error"],
      ["bug-what", "bug-what-error"]
    ];
    var mark = function (pair, ok) {
      doc.getElementById(pair[0]).setAttribute("aria-invalid", ok ? "false" : "true");
      doc.getElementById(pair[1]).hidden = ok;
    };
    required.forEach(function (pair) {
      doc.getElementById(pair[0]).addEventListener("input", function () {
        if (this.getAttribute("aria-invalid") === "true" && this.value.trim()) mark(pair, true);
      });
    });
    var say = function (text, isError, link) {
      status.className = "report-status" + (isError ? " is-error" : "");
      status.textContent = text;
      if (link) {
        status.appendChild(doc.createTextNode(" "));
        var a = doc.createElement("a");
        a.href = link;
        a.target = "_blank";
        a.rel = "noopener";
        a.textContent = "Open it here.";
        status.appendChild(a);
      }
    };

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      say("", false);
      var first = null;
      required.forEach(function (pair) {
        var ok = value(pair[0]) !== "";
        mark(pair, ok);
        if (!ok && !first) first = doc.getElementById(pair[0]);
      });
      if (first) {
        first.focus();
        return;
      }
      var checked = radios.filter(function (r) { return r.checked; })[0];
      var os = checked ? checked.value : "";
      var osv = osVersion ? osVersion.value.trim() : "";
      var params = [
        ["template", "bug_report.yml"],
        ["title", "[Bug] " + value("bug-title")],
        ["controller", value("bug-controller")],
        ["os", osv ? os + " " + osv : os],
        ["version", form.getAttribute("data-version") || ""],
        ["what-happened", value("bug-what")],
        ["steps", value("bug-steps")]
      ];
      var query = params
        .filter(function (p) { return p[1] !== ""; })
        .map(function (p) { return encodeURIComponent(p[0]) + "=" + encodeURIComponent(p[1]); })
        .join("&");
      var url = form.getAttribute("action") + "?" + query;
      // GitHub answers "414 URI Too Long" past its limit; stay well under it.
      if (url.length > 7000) {
        say("This report is too long to send as a link. Shorten the description here and add the rest on GitHub.", true);
        return;
      }
      var a = doc.createElement("a");
      a.href = url;
      a.target = "_blank";
      a.rel = "noopener";
      doc.body.appendChild(a);
      a.click();
      doc.body.removeChild(a);
      say("Your report opened on GitHub in a new tab. Check it there and create the issue to send it. Nothing opened?", false, url);
    });
  }
})();
