/* Semantic SEO Games: shared engine.
   Progress lives only in this browser (localStorage). No cookies, no tracking.
   Plain ES2015, no modules, no regex lookbehind, so it runs from file:// and on older Safari. */
(function () {
  "use strict";

  var KEY = "ssg-progress-v1";
  var PASS = 0.7;

  var LEVELS = [
    {
      n: 1,
      name: "Speak Entity",
      badge: "Entity Speaker",
      games: [
        { id: "entity-or-keyword", title: "Entity or Keyword?", href: "entity-or-keyword/" },
        { id: "glossary-match", title: "Glossary Match", href: "glossary-match/" },
        { id: "triple-builder", title: "Triple Builder", href: "triple-builder/" }
      ]
    }
  ];

  function read() {
    try { return JSON.parse(window.localStorage.getItem(KEY)) || {}; }
    catch (e) { return {}; }
  }
  function write(data) {
    try { window.localStorage.setItem(KEY, JSON.stringify(data)); } catch (e) { /* private mode: play without saving */ }
  }

  function record(id, score, total) {
    var data = read();
    var g = data[id] || { best: 0, total: total, passed: false, plays: 0 };
    g.plays += 1;
    if (score / total >= g.best / (g.total || total)) { g.best = score; g.total = total; }
    if (score / total >= PASS) { g.passed = true; }
    data[id] = g;
    write(data);
    return g;
  }

  function levelOf(id) {
    for (var i = 0; i < LEVELS.length; i++) {
      for (var j = 0; j < LEVELS[i].games.length; j++) {
        if (LEVELS[i].games[j].id === id) { return LEVELS[i]; }
      }
    }
    return null;
  }
  function levelDone(level) {
    var data = read();
    return level.games.every(function (g) { return data[g.id] && data[g.id].passed; });
  }

  function shuffle(list) {
    var a = list.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  /* Tiny element builder: h("p", {class: "x"}, ["text", child]) */
  function h(tag, attrs, kids) {
    var el = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        var v = attrs[k];
        if (v === null || v === undefined || v === false) { return; }
        if (k === "class") { el.className = v; }
        else if (k === "html") { el.innerHTML = v; }
        else if (k.indexOf("on") === 0) { el.addEventListener(k.slice(2), v); }
        else { el.setAttribute(k, v === true ? "" : v); }
      });
    }
    (kids || []).forEach(function (c) {
      if (c === null || c === undefined) { return; }
      el.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
    });
    return el;
  }

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;" }[c];
    });
  }

  /* Paths come from data attributes, so the same engine runs on dilbdrbk.com.np/games/
     and in the standalone repo: data-ssg-home = the roadmap page, data-ssg-base = the folder
     that holds the game folders. */
  function attr(name, fallback) {
    var el = document.querySelector("[data-ssg-" + name + "]");
    return el ? el.getAttribute("data-ssg-" + name) : fallback;
  }
  function home() { return attr("home", "./"); }
  function base() { return attr("base", "./"); }
  function hubUrl() { return new URL(home(), window.location.href).href; }

  function badgeSvg(level) {
    var words = level.badge.toUpperCase();
    return '<svg viewBox="0 0 120 120" role="img" aria-label="' + esc(level.badge) + ' badge">' +
      '<polygon points="60,6 107,33 107,87 60,114 13,87 13,33" fill="#1f1f1f" stroke="#c9f25d" stroke-width="3"/>' +
      '<polygon points="60,16 98,38 98,82 60,104 22,82 22,38" fill="none" stroke="rgba(255,255,255,.2)" stroke-width="1"/>' +
      '<text x="60" y="50" text-anchor="middle" fill="#9a9898" font-family="Archivo, Arial Narrow, sans-serif" font-size="11" font-weight="700" letter-spacing="1.5">LEVEL ' + level.n + '</text>' +
      '<text x="60" y="76" text-anchor="middle" fill="#c9f25d" font-family="Archivo, Arial Narrow, sans-serif" font-size="11.5" font-weight="800">' + esc(words) + '</text>' +
      '</svg>';
  }

  function badgeCard(level) {
    var shareText = "I earned the " + level.badge + " badge (Level " + level.n + ": " + level.name + ") in Semantic SEO Games.";
    var btn = h("button", { class: "btn btn-ghost", type: "button" }, ["Share my badge"]);
    var note = h("span", { "aria-live": "polite" }, ["Level " + level.n + ": " + level.name + " complete"]);
    btn.addEventListener("click", function () {
      var url = hubUrl();
      if (navigator.share) {
        navigator.share({ title: "Semantic SEO Games", text: shareText, url: url }).catch(function () {});
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(shareText + " " + url).then(function () { note.textContent = "Copied. Paste it anywhere."; });
      }
    });
    return h("div", { class: "badge-card" }, [
      h("div", { html: badgeSvg(level) }),
      h("strong", null, [level.badge]),
      note,
      btn
    ]);
  }

  /* Results screen shared by every game. */
  function results(stage, opts) {
    var g = record(opts.id, opts.score, opts.total);
    var level = levelOf(opts.id);
    var passed = opts.score / opts.total >= PASS;
    var pct = Math.round((opts.score / opts.total) * 100);

    var next = null;
    if (level) {
      var data = read();
      next = level.games.filter(function (x) { return x.id !== opts.id && !(data[x.id] && data[x.id].passed); })[0] || null;
    }

    var kids = [
      h("p", { class: "prompt" }, ["Your score"]),
      h("p", { class: "score" + (passed ? " pass" : "") }, [opts.score + " / " + opts.total]),
      h("p", null, [passed
        ? "Passed with " + pct + "%. " + (opts.passText || "")
        : pct + "%. You need 70% to pass. " + (opts.failText || "Read the explanations and try again: the questions shuffle every round.")]),
      h("p", null, ["Best score: " + g.best + " / " + g.total + " · Rounds played: " + g.plays])
    ];

    var actions = h("div", { class: "actions" }, []);
    var again = h("button", { class: "btn" + (passed ? " btn-ghost" : ""), type: "button" }, ["Play again"]);
    again.addEventListener("click", opts.onRetry);
    actions.appendChild(again);
    if (next) {
      actions.appendChild(h("a", { class: "btn" + (passed ? "" : " btn-ghost"), href: base() + next.href }, ["Next: " + next.title]));
    }
    actions.appendChild(h("a", { class: "btn btn-ghost", href: home() }, ["Back to the roadmap"]));
    kids.push(actions);

    if (level && levelDone(level)) { kids.push(badgeCard(level)); }

    stage.innerHTML = "";
    stage.appendChild(h("div", { class: "results", tabindex: "-1" }, kids));
    stage.querySelector(".results").focus();
  }

  /* Hub: fill in progress on the static roadmap markup. */
  function hub() {
    var data = read();
    Array.prototype.forEach.call(document.querySelectorAll("[data-game-status]"), function (el) {
      var g = data[el.getAttribute("data-game-status")];
      if (!g) { el.textContent = "Not played"; return; }
      el.textContent = g.passed ? "Passed · best " + g.best + "/" + g.total : "Best " + g.best + "/" + g.total;
      if (g.passed) { el.className = "passed"; }
    });
    LEVELS.forEach(function (level) {
      var meta = document.querySelector('[data-level-status="' + level.n + '"]');
      var passed = level.games.filter(function (g) { return data[g.id] && data[g.id].passed; }).length;
      if (meta) {
        meta.innerHTML = passed === level.games.length
          ? '<span class="done">Complete</span>'
          : passed + " of " + level.games.length + " passed";
      }
      var slot = document.querySelector('[data-badge-slot="' + level.n + '"]');
      if (slot && passed === level.games.length) { slot.appendChild(badgeCard(level)); }
    });
  }

  /* Small helpers the games share. */
  function meter(stage, done, total) {
    var bar = stage.querySelector(".meter i");
    if (bar) { bar.style.width = Math.round((done / total) * 100) + "%"; }
  }
  function wikidataLink(id) {
    var isProp = id.charAt(0) === "P";
    return '<a href="https://www.wikidata.org/wiki/' + (isProp ? "Property:" : "") + id + '" target="_blank" rel="noopener">' + id + "</a>";
  }

  window.SSG = {
    PASS: PASS,
    LEVELS: LEVELS,
    h: h,
    esc: esc,
    shuffle: shuffle,
    results: results,
    meter: meter,
    wikidataLink: wikidataLink,
    hub: hub
  };

  if (!document.documentElement.classList.contains("js")) { document.documentElement.classList.add("js"); }
  if (document.querySelector("[data-ssg-hub]")) {
    hub();
  }
})();
