// Winding dashed path through the scene stop markers.
// Measures each .stop, then draws one cubic curve between neighbours in #path.
(function () {
  var story = document.getElementById("story");
  var svg = document.getElementById("path");
  var NS = "http://www.w3.org/2000/svg";

  function draw() {
    var stops = story.querySelectorAll(".stop");
    var box = story.getBoundingClientRect();
    svg.setAttribute("width", box.width);
    svg.setAttribute("height", box.height);
    svg.setAttribute("viewBox", "0 0 " + box.width + " " + box.height);
    svg.innerHTML = "";
    var narrow = window.innerWidth <= 760;

    // centre of every marker, relative to #story
    var pts = Array.prototype.map.call(stops, function (el) {
      var r = el.getBoundingClientRect();
      return { x: r.left - box.left + r.width / 2, y: r.top - box.top + r.height / 2 };
    });
    if (pts.length < 2) return;

    var d = "M" + pts[0].x + " " + pts[0].y;
    for (var i = 1; i < pts.length; i++) {
      var a = pts[i - 1], b = pts[i];
      if (narrow) {
        // phones: run down the left edge, clear of the text, then step into the marker
        d += " L9 " + a.y + " L9 " + b.y + " L" + b.x + " " + b.y;
      } else {
        var dy = (b.y - a.y) / 2;                   // control points pull the curve sideways
        // bow into the left margin so the dashes stay out of the text column
        var bow = Math.max(20, Math.min(i % 2 ? 220 : 120, (Math.min(a.x, b.x) - 24) / 0.75));
        d += " C" + (a.x - bow) + " " + (a.y + dy) + " " +
                    (b.x - bow) + " " + (b.y - dy) + " " + b.x + " " + b.y;
      }
    }
    var p = document.createElementNS(NS, "path");
    p.setAttribute("d", d);
    p.setAttribute("class", "path-line");
    svg.appendChild(p);
  }

  window.addEventListener("load", draw);
  window.addEventListener("resize", draw);
  Array.prototype.forEach.call(document.images, function (img) {
    if (!img.complete) img.addEventListener("load", draw); // images change page height
  });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  draw();
})();
