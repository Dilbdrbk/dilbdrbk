/* Game 3: Triple Builder. Turn a sentence into subject, predicate and object. */
(function () {
  "use strict";
  var S = window.SSG, h = S.h;
  var stage = document.getElementById("game");
  if (!stage) { return; }

  var PER_GAME = 8;
  var SLOTS = [
    { key: "s", label: "Subject", hint: "the entity" },
    { key: "p", label: "Predicate", hint: "the attribute" },
    { key: "o", label: "Object", hint: "the value" }
  ];
  var deck, i, score, filled, checked;

  function start() {
    deck = S.shuffle(window.SSG_DATA.triples).slice(0, PER_GAME);
    i = 0;
    score = 0;
    show();
  }

  function show() {
    var t = deck[i];
    filled = { s: null, p: null, o: null };
    checked = false;
    stage.innerHTML = "";
    stage.appendChild(h("div", { class: "hud" }, [
      h("span", null, ["Fact " + (i + 1) + " of " + deck.length]),
      h("span", null, ["Score " + score])
    ]));
    stage.appendChild(h("div", { class: "meter", "aria-hidden": "true" }, [h("i")]));
    S.meter(stage, i, deck.length);
    stage.appendChild(h("p", { class: "prompt" }, ["Build the triple for this fact. The subject is the entity the fact is about."]));
    stage.appendChild(h("p", { class: "sentence" }, [t.sentence]));

    var slots = h("div", { class: "slots" });
    SLOTS.forEach(function (sl) {
      var b = h("button", { class: "slot", type: "button", "data-slot": sl.key, "aria-label": sl.label + " (" + sl.hint + "): empty" }, [
        h("span", { class: "slot-label" }, [sl.label + " · " + sl.hint]),
        h("span", { class: "slot-val" }, [""])
      ]);
      b.addEventListener("click", function () { unfill(sl.key); });
      slots.appendChild(b);
    });
    stage.appendChild(slots);

    var chips = h("div", { class: "chips", role: "group", "aria-label": "Word chips" });
    S.shuffle([t.s, t.p, t.o].concat(t.x)).forEach(function (word, n) {
      var c = h("button", { class: "chip", type: "button", "data-chip": String(n) }, [word]);
      c.addEventListener("click", function () { fill(c, word); });
      chips.appendChild(c);
    });
    stage.appendChild(chips);

    var check = h("button", { class: "btn", type: "button", disabled: true, id: "tb-check" }, ["Check my triple"]);
    check.addEventListener("click", verify);
    stage.appendChild(h("div", { class: "actions" }, [check]));
    stage.appendChild(h("div", { class: "feedback", hidden: true, "aria-live": "polite" }));
    chips.querySelector("button").focus();
  }

  function slotEl(key) { return stage.querySelector('[data-slot="' + key + '"]'); }

  function render() {
    SLOTS.forEach(function (sl) {
      var el = slotEl(sl.key);
      var f = filled[sl.key];
      el.querySelector(".slot-val").textContent = f ? f.word : "";
      el.classList.toggle("is-filled", !!f);
      el.setAttribute("aria-label", sl.label + " (" + sl.hint + "): " + (f ? f.word : "empty"));
    });
    document.getElementById("tb-check").disabled = !(filled.s && filled.p && filled.o);
  }

  function fill(chip, word) {
    if (checked || chip.classList.contains("is-used")) { return; }
    var free = SLOTS.filter(function (sl) { return !filled[sl.key]; })[0];
    if (!free) { return; }
    filled[free.key] = { word: word, chip: chip };
    chip.classList.add("is-used");
    chip.setAttribute("aria-hidden", "true");
    chip.tabIndex = -1;
    render();
    var nextChip = stage.querySelector(".chip:not(.is-used)");
    if (filled.s && filled.p && filled.o) { document.getElementById("tb-check").focus(); }
    else if (nextChip) { nextChip.focus(); }
  }

  function unfill(key) {
    if (checked || !filled[key]) { return; }
    var chip = filled[key].chip;
    chip.classList.remove("is-used");
    chip.removeAttribute("aria-hidden");
    chip.tabIndex = 0;
    filled[key] = null;
    render();
  }

  function verify() {
    if (checked) { return; }
    checked = true;
    var t = deck[i];
    var allRight = true;
    SLOTS.forEach(function (sl) {
      var ok = filled[sl.key].word === t[sl.key];
      if (!ok) { allRight = false; }
      slotEl(sl.key).classList.add(ok ? "is-right" : "is-wrong");
      slotEl(sl.key).disabled = true;
    });
    if (allRight) { score += 1; }
    stage.querySelector(".hud span:last-child").textContent = "Score " + score;
    document.getElementById("tb-check").disabled = true;
    Array.prototype.forEach.call(stage.querySelectorAll(".chip"), function (c) { c.disabled = true; });

    var last = i === deck.length - 1;
    var next = h("button", { class: "btn", type: "button" }, [last ? "See my score" : "Next fact"]);
    next.addEventListener("click", function () {
      if (last) {
        S.results(stage, {
          id: "triple-builder", score: score, total: deck.length, onRetry: start,
          passText: "You can write facts the way a knowledge graph stores them."
        });
      } else { i += 1; show(); }
    });

    var fb = stage.querySelector(".feedback");
    fb.innerHTML = "";
    fb.appendChild(h("p", { class: "verdict " + (allRight ? "ok" : "no") }, [allRight ? "Right: that is the triple." : "Not quite. Here is the triple:"]));
    fb.appendChild(h("div", { class: "mini-graph", "aria-label": t.s + ", " + t.p + ", " + t.o }, [
      h("span", { class: "mg-node center" }, [t.s]),
      h("span", { class: "mg-edge" }, ["— " + t.p + " →"]),
      h("span", { class: "mg-node" }, [t.o])
    ]));
    fb.appendChild(h("p", null, ["The fact is about " + t.s + ", so it is the subject. “" + t.p + "” is the attribute, and " + t.o + " is its value."]));
    fb.appendChild(h("p", { class: "src", html:
      'Source: <a href="https://www.wikidata.org/wiki/' + t.id + "#" + t.prop + '" target="_blank" rel="noopener">Wikidata ' + t.id + ", property " + t.prop + "</a>" }));
    fb.appendChild(h("div", { class: "actions" }, [next]));
    fb.hidden = false;
    next.focus();
  }

  start();
})();
