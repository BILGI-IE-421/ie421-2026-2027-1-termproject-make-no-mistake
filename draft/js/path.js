// The road: one wide band with a dashed centre line, drawn through every stop marker.
// Wide screens (1200 px and up): the stops sit in the side margins, left and right in turn.
//   At each stop the road crosses the page behind the scene title, then runs down the
//   margin to the next stop (right angles with rounded corners).
// Narrower screens: the stops sit on one lane at the left edge and the road runs straight down.
(function () {
  var story = document.getElementById("story");
  var svg = document.getElementById("path");
  var NS = "http://www.w3.org/2000/svg";
  var RADIUS = 70; // corner radius in px
  // pictures beside the road (wide screens only), one halfway down each margin run,
  // between the road and the page edge; as big as the room allows, up to PIC_MAX.
  // They are drawn in index.html (<template id="roadside">, 72 x 72 units) and copied here.
  var ROADSIDE = ["#rs-floe", "#rs-seal", "#rs-mast"];
  var PIC_MAX = 210, GAP = 32; // largest picture; distance from the road centre line to the picture

  // point at distance len from p, walking towards q
  function toward(p, q, len) {
    var d = Math.hypot(q.x - p.x, q.y - p.y);
    return { x: p.x + (q.x - p.x) * len / d, y: p.y + (q.y - p.y) * len / d };
  }

  // straight segments between the points; every inner corner is rounded with a curve (Q)
  function roundedPath(pts) {
    var d = "M" + pts[0].x + " " + pts[0].y;
    for (var i = 1; i < pts.length - 1; i++) {
      var a = pts[i - 1], p = pts[i], b = pts[i + 1];
      var r = Math.min(RADIUS, Math.hypot(p.x - a.x, p.y - a.y) / 2, Math.hypot(b.x - p.x, b.y - p.y) / 2);
      var p1 = toward(p, a, r), p2 = toward(p, b, r);
      d += " L" + p1.x + " " + p1.y + " Q" + p.x + " " + p.y + " " + p2.x + " " + p2.y;
    }
    var last = pts[pts.length - 1];
    return d + " L" + last.x + " " + last.y;
  }

  function draw() {
    var box = story.getBoundingClientRect();
    svg.setAttribute("width", box.width);
    svg.setAttribute("height", box.height);
    svg.setAttribute("viewBox", "0 0 " + box.width + " " + box.height);
    svg.querySelectorAll(".alive").forEach(window.aliveForget); // old roadside pictures (js/motion.js)
    svg.innerHTML = "";

    // centre of every stop marker, relative to #story
    var stops = Array.prototype.map.call(story.querySelectorAll(".stop"), function (el) {
      var r = el.getBoundingClientRect();
      return { x: r.left - box.left + r.width / 2, y: r.top - box.top + r.height / 2 };
    });
    if (stops.length < 2) return;
    var first = stops[0], last = stops[stops.length - 1];
    var pts = [{ x: first.x, y: first.y - 140 }]; // the road comes in from above the first stop

    if (window.innerWidth >= 1200) {
      stops.forEach(function (s) {
        pts.push(s);                              // the stop
        pts.push({ x: box.width - s.x, y: s.y }); // across the page to the other margin
      });
      pts.push({ x: box.width - last.x, y: box.height - 90 }); // down to the end of the page
    } else {
      pts.push({ x: first.x, y: box.height - 90 }); // one straight lane
    }

    var d = roundedPath(pts);
    ["road", "road-line"].forEach(function (cls) { // wide band first, dashes on top
      var p = document.createElementNS(NS, "path");
      p.setAttribute("d", d);
      p.setAttribute("class", cls);
      svg.appendChild(p);
    });

    if (window.innerWidth >= 1200) {
      var drawings = document.getElementById("roadside").content;
      for (var i = 0; i + 1 < stops.length; i++) {
        var roadX = box.width - stops[i].x;                 // the margin this run goes down
        var onLeft = roadX < box.width / 2;
        var room = (onLeft ? roadX : box.width - roadX) - GAP - 10; // road to page edge, minus gaps
        var size = Math.min(PIC_MAX, room);
        if (size < 60) continue;                            // too little room: no picture
        var pic = drawings.querySelector(ROADSIDE[i % ROADSIDE.length]).cloneNode(true);
        pic.removeAttribute("id");                          // ids must stay unique
        pic.setAttribute("class", "alive");
        var x = onLeft ? roadX - GAP - size : roadX + GAP;
        var y = (stops[i].y + stops[i + 1].y) / 2 - size / 2;
        pic.setAttribute("transform", "translate(" + x + " " + y + ") scale(" + size / 72 + ")");
        svg.appendChild(pic);
        window.aliveWatch(pic);                             // moves only while on screen
      }
    }
  }

  // redraw whenever the page changes size (images loading, fonts, themes, hidden notes)
  if (window.ResizeObserver) new ResizeObserver(draw).observe(story);
  window.addEventListener("resize", draw);
  window.addEventListener("load", draw);
  draw();
})();
