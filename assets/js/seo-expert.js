/* SEO expert page: service tabs, a before and after slider and three small calculators. Nothing typed here is stored or sent. */
(function () {
  'use strict';
  var all = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  var tabset = function (list) {
    var tabs = all('[role="tab"]', list);
    var panels = tabs.map(function (t) { return document.getElementById(t.getAttribute('aria-controls')); });
    var select = function (i, focus) {
      tabs.forEach(function (t, k) {
        t.setAttribute('aria-selected', String(k === i));
        t.tabIndex = k === i ? 0 : -1;
        panels[k].hidden = k !== i;
      });
      if (focus) tabs[i].focus();
    };
    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () { select(i); });
      tab.addEventListener('keydown', function (e) {
        var n = tabs.length;
        var next = { ArrowRight: (i + 1) % n, ArrowLeft: (i - 1 + n) % n, Home: 0, End: n - 1 }[e.key];
        if (next !== undefined) { e.preventDefault(); select(next, true); }
      });
    });
    select(0);
  };
  all('[data-services] [role="tablist"]').forEach(tabset);

  // Before and after: the slider moves the edge of the "after" layer.
  all('[data-compare]').forEach(function (box) {
    var range = box.querySelector('input[type="range"]');
    var move = function () { box.style.setProperty('--p', range.value / 100); };
    range.addEventListener('input', move);
    move();
  });

  var npr = function (n) { return 'NPR ' + Math.round(n).toLocaleString('en-US'); };
  var num = function (input, low, high) {
    var v = parseFloat(input.value);
    return isFinite(v) ? Math.min(high, Math.max(low, v)) : low;
  };
  var show = function (form, label, value, note) {
    var out = form.querySelector('.calc-out');
    out.querySelector('span').textContent = label;
    out.querySelector('strong').textContent = value;
    out.querySelector('small').textContent = note;
  };
  var wire = function (id, run) {
    var form = document.getElementById(id);
    if (!form) return;
    form.addEventListener('submit', function (e) { e.preventDefault(); });
    form.addEventListener('input', function () { run(form); });
    form.addEventListener('change', function () { run(form); });
    run(form);
  };

  // The ranges are the typical Nepal prices in the cost section. Above this many main pages,
  // the work fits the advanced retainer.
  var LIMIT = { low: 20, medium: 12, high: 5 };
  wire('calc-budget', function (f) {
    var once = f.elements.kind.value === 'once';
    var pages = Math.round(num(f.elements.services, 1, 500)) * Math.round(num(f.elements.areas, 1, 100));
    var about = 'Your answers point to about ' + pages.toLocaleString('en-US') + ' main page' + (pages === 1 ? '.' : 's.');
    if (once) show(f, 'Typical one-time cost', 'NPR 15,000 to 50,000', 'Audit and strategy. ' + about);
    else if (pages > LIMIT[f.elements.competition.value]) show(f, 'Typical monthly cost', 'NPR 60,000 to 100,000+', 'Advanced retainer. ' + about);
    else show(f, 'Typical monthly cost', 'NPR 30,000 to 60,000', 'Mid-level retainer. ' + about);
  });

  wire('calc-value', function (f) {
    var sale = num(f.elements.sale, 0, 1e9), rate = num(f.elements.rate, 0, 100), leads = num(f.elements.leads, 1, 100);
    var buyers = Math.round(leads * rate / 10) / 10;
    f.querySelector('[data-leads]').textContent = leads;
    show(f, 'Possible extra sales a month', npr(sale * leads * rate / 100),
      leads + (leads === 1 ? ' lead' : ' leads') + ' at ' + rate + '% is about ' + buyers + ' new customer' + (buyers === 1 ? '' : 's') + '. This is an example, not a forecast.');
  });

  wire('calc-gbp', function (f) {
    var boxes = all('input[type="checkbox"]', f);
    var done = boxes.filter(function (b) { return b.checked; }).length;
    var open = boxes.filter(function (b) { return !b.checked; })[0];
    f.querySelector('.calc-bar i').style.width = (done / boxes.length * 100) + '%';
    show(f, 'Items complete', done + ' / ' + boxes.length,
      !done ? 'Tick the items you have. This is not an official Google score.'
        : open ? 'Next to fix: ' + open.parentNode.textContent.trim() + '.'
          : 'Your profile basics are complete. Keep the details and hours up to date.');
  });
})();
