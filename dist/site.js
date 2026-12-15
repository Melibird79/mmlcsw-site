(function () {
  var btn = document.querySelector(".menu-btn");
  var nav = document.getElementById("nav");
  if (btn && nav) {
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }
  var yr = document.getElementById("yr");
  if (yr) yr.textContent = new Date().getFullYear();
})();

// Therapy-or-coaching quiz (home page). Questions and results live in the page itself.
(function () {
  var band = document.querySelector(".quizband");
  if (!band || document.body.classList.contains("editing")) return;
  var box = band.querySelector(".qz");
  var steps = [].slice.call(band.querySelectorAll(".qz-step"));
  var results = [].slice.call(band.querySelectorAll(".qz-result"));
  var count = band.querySelector(".qz-count");
  var back = band.querySelector(".qz-back");
  var answers = [];

  function show(i) {
    steps.forEach(function (s, n) { s.hidden = n !== i; });
    results.forEach(function (r) { r.hidden = true; });
    count.textContent = "Question " + (i + 1) + " of " + steps.length;
    back.hidden = i === 0;
    var first = steps[i].querySelector("button");
    if (first) first.focus({ preventScroll: true });
  }
  function finish() {
    var t = 0, c = 0, hold = false;
    answers.forEach(function (b) {
      t += +(b.dataset.t || 0); c += +(b.dataset.c || 0);
      if (b.dataset.hold) hold = true;
    });
    var key = t - c >= 2 ? "therapy" : (c - t >= 2 && !hold ? "coaching" : "both");
    steps.forEach(function (s) { s.hidden = true; });
    results.forEach(function (r) { r.hidden = r.dataset.result !== key; });
    count.textContent = "Your result";
    back.hidden = false;
  }
  band.querySelector(".qz-start").addEventListener("click", function () {
    band.classList.add("open"); box.hidden = false; answers = []; show(0);
  });
  steps.forEach(function (s, i) {
    s.querySelectorAll(".qz-opts button").forEach(function (b) {
      b.addEventListener("click", function () {
        answers[i] = b; answers.length = i + 1;
        if (i + 1 < steps.length) show(i + 1); else finish();
      });
    });
  });
  back.addEventListener("click", function () {
    var i = answers.length === steps.length && steps.every(function (s) { return s.hidden; }) ? steps.length - 1 : Math.max(0, answers.length - 1);
    answers.length = i; show(i);
  });
  band.querySelector(".qz-restart").addEventListener("click", function () { answers = []; show(0); });
})();
