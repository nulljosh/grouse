// The grouse Handbook: a reading-progress bar and an active-chapter highlight in the contents.
(function () {
  var bar = document.getElementById("progress");
  var links = Array.prototype.slice.call(document.querySelectorAll(".toc a"));
  var ids = links.map(function (a) { return a.getAttribute("href").slice(1); });
  var sections = ids.map(function (id) { return document.getElementById(id); });

  function onScroll() {
    var h = document.documentElement;
    var max = h.scrollHeight - h.clientHeight;
    if (bar) bar.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0) + "%";

    var active = 0, mid = h.scrollTop + h.clientHeight * 0.3;
    for (var i = 0; i < sections.length; i++) {
      if (sections[i] && sections[i].offsetTop <= mid) active = i;
    }
    links.forEach(function (a, i) { a.classList.toggle("active", i === active); });
  }

  var ticking = false;
  window.addEventListener("scroll", function () {
    if (!ticking) { requestAnimationFrame(function () { onScroll(); ticking = false; }); ticking = true; }
  }, { passive: true });
  onScroll();
})();
