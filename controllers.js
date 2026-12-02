/* Supported controllers: find-as-you-type and type / version filters.
 * Without JavaScript every model is listed and the filter bar stays hidden. */
(function () {
  "use strict";

  var doc = document;
  var bar = doc.querySelector(".filters");
  if (!bar) return;
  bar.hidden = false;

  var search = doc.getElementById("ctl-search");
  var count = doc.getElementById("ctl-count");
  var rows = Array.prototype.slice.call(doc.querySelectorAll("tr[data-search]"));
  var kind = "all";
  var avail = "all";

  function pick(attr, value) {
    Array.prototype.forEach.call(bar.querySelectorAll("[" + attr + "]"), function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute(attr) === value));
    });
  }

  function apply() {
    var words = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    var shown = 0;
    rows.forEach(function (tr) {
      var text = tr.getAttribute("data-search");
      var ok = (kind === "all" || tr.getAttribute("data-kind") === kind ||
                (kind === "controller" && tr.getAttribute("data-kind") === "addon")) &&
               (avail === "all" || tr.getAttribute("data-avail") === avail) &&
               words.every(function (w) { return text.indexOf(w) !== -1; });
      tr.hidden = !ok;
      if (ok) shown += 1;
    });
    // Hide group headings, and brands, with nothing left in them.
    Array.prototype.forEach.call(doc.querySelectorAll("tbody[data-group]"), function (tb) {
      var n = tb.querySelectorAll("tr[data-search]:not([hidden])").length;
      tb.hidden = n === 0;
      var c = tb.querySelector(".group .count");
      if (c) c.textContent = n;
    });
    Array.prototype.forEach.call(doc.querySelectorAll("section.brand"), function (s) {
      var n = s.querySelectorAll("tr[data-search]:not([hidden])").length;
      s.hidden = n === 0;
      var c = s.querySelector(".panel-cap .count");
      if (c) c.textContent = n;
    });
    count.textContent = shown === rows.length ? rows.length + " models" :
      shown + " of " + rows.length + " models";
  }

  bar.addEventListener("click", function (e) {
    var b = e.target.closest("button");
    if (!b) return;
    if (b.hasAttribute("data-kind")) { kind = b.getAttribute("data-kind"); pick("data-kind", kind); }
    if (b.hasAttribute("data-avail")) { avail = b.getAttribute("data-avail"); pick("data-avail", avail); }
    apply();
  });
  search.addEventListener("input", apply);
  // A search can come in the address: controllers.html?q=DDJ-FLX4
  var q = new URLSearchParams(location.search).get("q");
  if (q) search.value = q;
  apply();
})();
