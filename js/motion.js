// Two jobs for the drawings of the page. Both use IntersectionObserver: the browser tells us when
// an element comes on screen.
//
// 1. BUILDING (once). While the reader scrolls down, the page builds itself: each road piece
//    draws itself to its stop, the stop sign settles, the seal climbs out of the water, the flag
//    is hoisted, and so on. Such elements start "unbuilt"; when one comes on screen it gets the
//    class "built" once and is then left alone (scrolling back up does not play it again).
//    style.css hides or shifts the unbuilt state only when <html> has the class "js-build"
//    (set in index.html), only on screen media and only without reduced motion. So without
//    JavaScript, when printing or with reduced motion, everything is simply there.
//
// 2. MOVING (while on screen). Moving drawings (class "alive": the cover, some side pictures,
//    the roadside pictures) run their slow animations only while they are on screen, and at
//    most two of them at a time (the two highest on the screen). They get the class "playing".
(function () {
  var root = document.documentElement;

  // on screen = the browser says it intersects AND some of it is really visible
  // (a hidden element, display: none, has a 0 x 0 box that the browser counts as "intersecting")
  function seen(e) { return e.isIntersecting && e.intersectionRect.width > 0; }

  // ---------------------------------------------------------------- 1. building, once
  var BUILD = ".stop, .side-art, .italies, .cover";  // what builds itself (+ roadside pictures, from path.js)

  function build(el) {
    el.classList.add("built");
    if (el.classList.contains("stop")) {                // a stop also draws the road piece that leads to it
      document.querySelectorAll('#path .seg[data-stop="' + el.dataset.n + '"]').forEach(function (seg) {
        seg.classList.add("built");
      });
    }
  }

  var builder = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (seen(e)) {
        build(e.target);
        builder.unobserve(e.target);                    // once only
      }
    });
  }, { rootMargin: "0px 0px -10% 0px" });                // a little inside the screen, so it is seen

  window.buildWatch = function (el) { if (!el.classList.contains("built")) builder.observe(el); };
  document.querySelectorAll(BUILD).forEach(window.buildWatch);

  // jumping to a scene (road map link, or a page opened at #s5): that scene and everything
  // above it is finished at once, without the build animations
  function buildUpTo(id) {
    var target = id && document.getElementById(id);
    if (!target) return;
    var bottom = target.getBoundingClientRect().bottom;
    root.classList.add("build-now");                    // style.css: no transitions for this
    document.querySelectorAll(BUILD + ", #path .alive").forEach(function (el) {
      if (el.getBoundingClientRect().top < bottom) {
        build(el);
        builder.unobserve(el);
      }
    });
    // let the browser draw the finished state, then allow transitions again
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { root.classList.remove("build-now"); });
    });
  }
  window.addEventListener("hashchange", function () { buildUpTo(location.hash.slice(1)); });
  window.addEventListener("load", function () { buildUpTo(location.hash.slice(1)); });

  // ---------------------------------------------------------------- 2. moving, while on screen
  var MAX = 2;
  var onScreen = [];                                    // moving drawings that are visible now

  function refresh() {
    // sort the visible drawings from top to bottom of the screen
    onScreen.sort(function (a, b) {
      return a.getBoundingClientRect().top - b.getBoundingClientRect().top;
    });
    document.querySelectorAll(".alive").forEach(function (el) {
      var i = onScreen.indexOf(el);
      el.classList.toggle("playing", i >= 0 && i < MAX);
    });
  }

  var watcher = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      var i = onScreen.indexOf(e.target);
      if (seen(e) && i < 0) onScreen.push(e.target);
      if (!seen(e) && i >= 0) onScreen.splice(i, 1);
    });
    refresh();
  }, { threshold: 0.05 });                              // "on screen" = at least 5% of it is visible

  // path.js adds the roadside pictures, so it uses this too
  window.aliveWatch = function (el) { watcher.observe(el); };
  document.querySelectorAll(".alive").forEach(window.aliveWatch);
})();
