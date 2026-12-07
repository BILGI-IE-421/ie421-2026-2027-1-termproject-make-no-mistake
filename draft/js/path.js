// The road: one wide band with a dashed centre line, drawn through every stop marker.
// Wide screens (1200 px and up): the stops sit in the side margins, left and right in turn.
//   At each stop the road crosses the page behind the scene title, then runs down the
//   margin to the next stop (right angles with rounded corners).
// Narrower screens: the stops sit on one lane at the left edge and the road runs straight down.
// The road is drawn as one piece per stop (the piece that leads to that stop), so that each
// piece can draw itself when its stop comes on screen (js/motion.js, style.css "building").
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

  // two layers: the road is redrawn every time; the roadside pictures are made once and then
  // only moved, so they keep their state (built, moving)
  var roadLayer = document.createElementNS(NS, "g");
  var picLayer = document.createElementNS(NS, "g");
  svg.appendChild(roadLayer);
  svg.appendChild(picLayer);
  var pics = [];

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

  // one road piece: a group with the wide band and the dashes; it belongs to stop number n
  function addPiece(pts, n, stopEl) {
    var g = document.createElementNS(NS, "g");
    g.setAttribute("class", "seg");
    g.setAttribute("data-stop", n);
    var d = roundedPath(pts);
    ["road", "road-line"].forEach(function (cls) { // wide band first, dashes on top
      var p = document.createElementNS(NS, "path");
      p.setAttribute("d", d);
      p.setAttribute("class", cls);
      g.appendChild(p);
    });
    roadLayer.appendChild(g);
    // the length of the piece, used by style.css to draw it (+2 so no dot is left at the end)
    g.style.setProperty("--len", g.firstChild.getTotalLength() + 2);
    if (stopEl.classList.contains("built")) g.classList.add("built"); // already drawn before
  }

  function draw() {
    // measure everything first, then change the page: resizing the drawing can make the browser
    // scroll (when the page got shorter), and measurements taken after that would not match
    var box = story.getBoundingClientRect();
    // centre of every stop marker, relative to #story
    var stopEls = story.querySelectorAll(".stop");
    var stops = Array.prototype.map.call(stopEls, function (el) {
      var r = el.getBoundingClientRect();
      return { x: r.left - box.left + r.width / 2, y: r.top - box.top + r.height / 2 };
    });

    svg.setAttribute("width", box.width);
    svg.setAttribute("height", box.height);
    svg.setAttribute("viewBox", "0 0 " + box.width + " " + box.height);
    roadLayer.innerHTML = "";
    if (stops.length < 2) return;
    var wide = window.innerWidth >= 1200;
    var last = stops.length - 1;
    var end = wide ? { x: box.width - stops[last].x, y: box.height - 90 } : { x: stops[last].x, y: box.height - 90 };

    // piece 0 comes in from above the first stop; piece k runs from stop k-1 to stop k
    // (on wide screens across the page first); the last stop also gets the tail to the page end
    addPiece([{ x: stops[0].x, y: stops[0].y - 140 }, stops[0]], 0, stopEls[0]);
    for (var k = 1; k <= last; k++) {
      var a = stops[k - 1], b = stops[k];
      var pts = wide ? [a, { x: box.width - a.x, y: a.y }, b] : [a, b];
      addPiece(pts, k, stopEls[k]);
    }
    addPiece(wide ? [stops[last], { x: box.width - stops[last].x, y: stops[last].y }, end] : [stops[last], end],
             last, stopEls[last]);

    // roadside pictures
    var drawings = document.getElementById("roadside").content;
    for (var i = 0; i + 1 < stops.length; i++) {
      var roadX = box.width - stops[i].x;                 // the margin this run goes down
      var onLeft = roadX < box.width / 2;
      var room = (onLeft ? roadX : box.width - roadX) - GAP - 10; // road to page edge, minus gaps
      var size = Math.min(PIC_MAX, room);
      var show = wide && size >= 60;                      // narrow screen or too little room: no picture
      if (!show && !pics[i]) continue;                    // (made only when it is first needed)
      if (!pics[i]) {                                     // first time: copy the drawing
        var pic = drawings.querySelector(ROADSIDE[i % ROADSIDE.length]).cloneNode(true);
        pic.removeAttribute("id");                        // ids must stay unique...
        pic.querySelectorAll("clipPath").forEach(function (c) { c.id = "roadside-clip-" + i; });
        pic.querySelectorAll("[clip-path]").forEach(function (el) {
          el.setAttribute("clip-path", "url(#roadside-clip-" + i + ")"); // ...also the seal's clip
        });
        pic.setAttribute("class", "alive");
        picLayer.appendChild(pic);
        pics[i] = pic;
        window.aliveWatch(pic);                           // moves only while on screen
        window.buildWatch(pic);                           // comes in once (the seal climbs out)
      }
      pics[i].style.display = show ? "" : "none";         // made earlier, not needed now: hidden
      if (show) {
        var x = onLeft ? roadX - GAP - size : roadX + GAP;
        var y = (stops[i].y + stops[i + 1].y) / 2 - size / 2;
        pics[i].setAttribute("transform", "translate(" + x + " " + y + ") scale(" + size / 72 + ")");
      }
    }
  }

  // redraw whenever the page changes size (images loading, fonts, themes)
  if (window.ResizeObserver) new ResizeObserver(draw).observe(story);
  window.addEventListener("resize", draw);
  window.addEventListener("load", draw);
  draw();
})();
