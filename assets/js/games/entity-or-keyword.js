/* Game 1: Entity or Keyword? Sort each card into entity, attribute or search phrase. */
(function () {
  "use strict";
  var S = window.SSG, h = S.h;
  var stage = document.getElementById("game");
  if (!stage) { return; }

  var PER_TYPE = 4;
  var TYPES = [
    { key: "entity", label: "Entity", hint: "one identifiable thing", name: "an entity" },
    { key: "attribute", label: "Attribute", hint: "a property of a thing", name: "an attribute" },
    { key: "phrase", label: "Search phrase", hint: "words people search", name: "a search phrase" }
  ];
  var deck, i, score, answered;

  function buildDeck() {
    var all = window.SSG_DATA.cards;
    var picked = [];
    TYPES.forEach(function (t) {
      picked = picked.concat(S.shuffle(all.filter(function (c) { return c.type === t.key; })).slice(0, PER_TYPE));
    });
    return S.shuffle(picked);
  }

  function idLinks(ids) {
    return ids.map(function (id) { return '<span class="idtag">' + S.wikidataLink(id) + "</span>"; }).join(" ");
  }

  function start() {
    deck = buildDeck();
    i = 0;
    score = 0;
    show();
  }

  function show() {
    answered = false;
    var card = deck[i];
    stage.innerHTML = "";
    stage.appendChild(h("div", { class: "hud" }, [
      h("span", null, ["Card " + (i + 1) + " of " + deck.length]),
      h("span", null, ["Score " + score])
    ]));
    stage.appendChild(h("div", { class: "meter", "aria-hidden": "true" }, [h("i")]));
    S.meter(stage, i, deck.length);
    stage.appendChild(h("p", { class: "prompt", id: "ek-q" }, ["What is this?"]));
    stage.appendChild(h("p", { class: "big-card", "aria-describedby": "ek-q" }, [card.text]));

    var choices = h("div", { class: "choices", role: "group", "aria-label": "Choose a type" });
    TYPES.forEach(function (t, n) {
      var b = h("button", { class: "choice", type: "button", "data-key": t.key }, [
        t.label, h("small", null, [(n + 1) + " · " + t.hint])
      ]);
      b.addEventListener("click", function () { answer(t.key); });
      choices.appendChild(b);
    });
    stage.appendChild(choices);
    stage.appendChild(h("div", { class: "feedback", hidden: true, "aria-live": "polite" }));
    choices.querySelector("button").focus();
  }

  function answer(key) {
    if (answered) { return; }
    answered = true;
    var card = deck[i];
    var right = key === card.type;
    if (right) { score += 1; }
    var truth = TYPES.filter(function (t) { return t.key === card.type; })[0];

    Array.prototype.forEach.call(stage.querySelectorAll(".choice"), function (b) {
      b.disabled = true;
      var k = b.getAttribute("data-key");
      if (k === card.type) { b.classList.add("is-right"); }
      else if (k === key) { b.classList.add("is-wrong"); }
    });
    stage.querySelector(".hud span:last-child").textContent = "Score " + score;

    var fb = stage.querySelector(".feedback");
    var last = i === deck.length - 1;
    var next = h("button", { class: "btn", type: "button" }, [last ? "See my score" : "Next card"]);
    next.addEventListener("click", function () {
      if (last) {
        S.results(stage, {
          id: "entity-or-keyword", score: score, total: deck.length, onRetry: start,
          passText: "You can tell things from strings. Next, learn the words that describe them."
        });
      } else { i += 1; show(); }
    });
    fb.innerHTML = "";
    fb.appendChild(h("p", { class: "verdict " + (right ? "ok" : "no") }, [
      (right ? "Right: " : "Not quite: ") + "“" + card.text + "” is " + truth.name + "."
    ]));
    fb.appendChild(h("p", null, [card.why]));
    fb.appendChild(h("p", { class: "src", html: "Wikidata: " + idLinks(card.ids) }));
    fb.appendChild(h("div", { class: "actions" }, [next]));
    fb.hidden = false;
    next.focus();
  }

  document.addEventListener("keydown", function (e) {
    if (answered || e.altKey || e.ctrlKey || e.metaKey) { return; }
    var n = parseInt(e.key, 10);
    if (n >= 1 && n <= 3 && stage.querySelector(".choice")) { answer(TYPES[n - 1].key); }
  });

  start();
})();
