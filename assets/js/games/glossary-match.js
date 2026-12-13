/* Game 2: Glossary Match. Pair each term with its meaning. 3 rounds of 4 pairs. */
(function () {
  "use strict";
  var S = window.SSG, h = S.h;
  var stage = document.getElementById("game");
  if (!stage) { return; }

  var PER_ROUND = 4;
  var rounds, r, score, total, picked, missed, matched;

  function start() {
    var all = S.shuffle(window.SSG_DATA.glossary);
    rounds = [];
    for (var k = 0; k + PER_ROUND <= all.length; k += PER_ROUND) { rounds.push(all.slice(k, k + PER_ROUND)); }
    total = rounds.length * PER_ROUND;
    r = 0;
    score = 0;
    show();
  }

  function host(url) {
    try { return new URL(url).hostname.replace("www.", ""); } catch (e) { return url; }
  }

  function show() {
    picked = null;
    missed = {};
    matched = 0;
    var set = rounds[r];
    stage.innerHTML = "";
    stage.appendChild(h("div", { class: "hud" }, [
      h("span", null, ["Round " + (r + 1) + " of " + rounds.length]),
      h("span", null, ["Score " + score])
    ]));
    stage.appendChild(h("div", { class: "meter", "aria-hidden": "true" }, [h("i")]));
    S.meter(stage, r * PER_ROUND, total);
    stage.appendChild(h("p", { class: "prompt" }, ["Pick a term, then pick its meaning."]));

    var terms = h("div", { class: "match-col", role: "group", "aria-label": "Terms" });
    var defs = h("div", { class: "match-col", role: "group", "aria-label": "Meanings" });
    S.shuffle(set).forEach(function (item) {
      terms.appendChild(tile("term", item.term, item.term));
    });
    S.shuffle(set).forEach(function (item) {
      defs.appendChild(tile("def", item.def, item.term));
    });
    stage.appendChild(h("div", { class: "match" }, [terms, defs]));
    stage.appendChild(h("p", { class: "sr-only", "aria-live": "polite", id: "gm-live" }));
    stage.appendChild(h("div", { class: "feedback", hidden: true, "aria-live": "polite" }));
  }

  function tile(kind, text, key) {
    var b = h("button", { class: "tile " + kind, type: "button", "data-kind": kind, "data-key": key, "aria-pressed": "false" }, [text]);
    b.addEventListener("click", function () { pick(b); });
    return b;
  }

  function say(msg) { var live = document.getElementById("gm-live"); if (live) { live.textContent = msg; } }

  function pick(b) {
    if (b.disabled) { return; }
    if (!picked || picked.getAttribute("data-kind") === b.getAttribute("data-kind")) {
      if (picked) { picked.classList.remove("is-picked"); picked.setAttribute("aria-pressed", "false"); }
      if (picked === b) { picked = null; return; }
      picked = b;
      b.classList.add("is-picked");
      b.setAttribute("aria-pressed", "true");
      say("Selected. Now pick the matching " + (b.getAttribute("data-kind") === "term" ? "meaning." : "term."));
      return;
    }
    var a = picked;
    picked = null;
    a.classList.remove("is-picked");
    a.setAttribute("aria-pressed", "false");
    var term = a.getAttribute("data-kind") === "term" ? a : b;
    var key = term.getAttribute("data-key");

    if (a.getAttribute("data-key") === b.getAttribute("data-key")) {
      matched += 1;
      if (!missed[key]) { score += 1; }
      [a, b].forEach(function (x) {
        x.disabled = true;
        x.classList.add("is-matched");
        x.insertBefore(h("span", { class: "pair-no", "aria-hidden": "true" }, [String(matched)]), x.firstChild);
      });
      stage.querySelector(".hud span:last-child").textContent = "Score " + score;
      say("Match: " + key + ".");
      if (matched === rounds[r].length) { roundDone(); }
    } else {
      missed[key] = true;
      [a, b].forEach(function (x) {
        x.classList.remove("is-wrong");
        void x.offsetWidth; /* restart the shake */
        x.classList.add("is-wrong");
      });
      say("Not a match. Try again.");
    }
  }

  function roundDone() {
    var set = rounds[r];
    var last = r === rounds.length - 1;
    var fb = stage.querySelector(".feedback");
    var firstTry = set.filter(function (x) { return !missed[x.term]; }).length;
    var next = h("button", { class: "btn", type: "button" }, [last ? "See my score" : "Next round"]);
    next.addEventListener("click", function () {
      if (last) {
        S.results(stage, {
          id: "glossary-match", score: score, total: total, onRetry: start,
          passText: "You know the words. Now put them together into facts."
        });
      } else { r += 1; show(); }
    });
    var list = h("ul", { class: "learn" });
    set.forEach(function (x) {
      list.appendChild(h("li", { html: "<strong>" + S.esc(x.term) + ".</strong> Source: <a href=\"" + S.esc(x.src) + "\" target=\"_blank\" rel=\"noopener\">" + S.esc(host(x.src)) + "</a>" }));
    });
    fb.innerHTML = "";
    fb.appendChild(h("p", { class: "verdict ok" }, ["Round complete: " + firstTry + " of " + set.length + " on the first try."]));
    fb.appendChild(list);
    fb.appendChild(h("div", { class: "actions" }, [next]));
    fb.hidden = false;
    S.meter(stage, (r + 1) * PER_ROUND, total);
    next.focus();
  }

  start();
})();
