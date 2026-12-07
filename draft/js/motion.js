// Moving drawings (class "alive": the cover, some side pictures, the roadside pictures).
// Their animations are written in style.css but stay paused; they run only while the drawing
// has the class "playing". This script gives "playing" to drawings that are on the screen,
// and to at most two of them at a time (the two highest on the screen).
(function () {
  var MAX = 2;
  var onScreen = [];                       // drawings that are visible now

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

  // the browser tells us when a drawing comes on screen or leaves it
  var watcher = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      var i = onScreen.indexOf(e.target);
      if (e.isIntersecting && i < 0) onScreen.push(e.target);
      if (!e.isIntersecting && i >= 0) onScreen.splice(i, 1);
    });
    refresh();
  }, { threshold: 0.05 });                 // "on screen" = at least 5% of it is visible

  // path.js adds and removes roadside pictures, so it uses these two
  window.aliveWatch = function (el) { watcher.observe(el); };
  window.aliveForget = function (el) {
    watcher.unobserve(el);
    var i = onScreen.indexOf(el);
    if (i >= 0) onScreen.splice(i, 1);
  };

  document.querySelectorAll(".alive").forEach(window.aliveWatch);
})();
