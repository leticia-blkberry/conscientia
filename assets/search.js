/* Site search: the "Search" button in the top bar opens a dialog that searches assets/search.json
   (built by tools/build-search.js) in the current language. Matching ignores case and accents,
   so "perdon" finds "perdón". Every word typed must appear in a section for it to be listed. */
(function () {
  var btn = document.getElementById('searchBtn');
  if (!btn) return;
  var T = {
    en: { title: 'Search the site', label: 'Search for', ph: 'e.g. ayahuasca, forgiveness, books', close: 'Close search',
      none: 'Nothing found for “{q}”. Try a different or shorter word.', one: '1 result', many: '{n} results',
      hint: 'Type at least 2 letters.', err: 'The search could not load. Please try again.' },
    es: { title: 'Buscar en el sitio', label: 'Buscar', ph: 'p. ej. ayahuasca, perdón, libros', close: 'Cerrar búsqueda',
      none: 'No encontramos nada para «{q}». Prueba otra palabra o una más corta.', one: '1 resultado', many: '{n} resultados',
      hint: 'Escribe al menos 2 letras.', err: 'No se pudo cargar la búsqueda. Inténtalo de nuevo.' }
  };
  var data = null, loading = null, dlg, input, list, status, lastQ = '';
  var lang = function () { return (document.documentElement.lang || 'en').slice(0, 2) === 'es' ? 'es' : 'en'; };
  var fold = function (s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); };
  var esc = function (s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };

  function load() {
    if (data) return Promise.resolve(data);
    if (!loading) loading = fetch('assets/search.json').then(function (r) { if (!r.ok) throw r; return r.json(); })
      .then(function (d) {
        ['en', 'es'].forEach(function (l) { d[l].forEach(function (e) { e.fh = fold(e.h); e.fx = fold(e.x); e.ft = fold(e.t); }); });
        return (data = d);
      }).catch(function (e) { loading = null; throw e; });
    return loading;
  }

  function build() {
    dlg = document.createElement('dialog');
    dlg.className = 'srch';
    dlg.setAttribute('aria-labelledby', 'srchTitle');
    dlg.innerHTML =
      '<div class="srch-head"><h2 id="srchTitle"></h2><button type="button" class="srch-x"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg><span class="sr"></span></button></div>' +
      '<form class="srch-form" role="search"><label for="srchQ"></label><div class="srch-box"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="m16 16 4.5 4.5" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>' +
      '<input id="srchQ" type="search" autocomplete="off" spellcheck="false" enterkeyhint="search"></div></form>' +
      '<p class="srch-status" role="status" aria-live="polite"></p><ul class="srch-list"></ul>';
    document.body.appendChild(dlg);
    input = dlg.querySelector('input'); list = dlg.querySelector('.srch-list'); status = dlg.querySelector('.srch-status');
    dlg.querySelector('.srch-x').addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });   // click on the backdrop
    dlg.addEventListener('close', function () { btn.setAttribute('aria-expanded', 'false'); btn.focus(); });
    var timer;
    input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 120); });
    dlg.querySelector('form').addEventListener('submit', function (e) {
      e.preventDefault();
      var first = list.querySelector('a');
      if (first) first.click(); else run();
    });
    list.addEventListener('click', function (e) { if (e.target.closest('a')) dlg.close(); });
    // arrow keys move between the search box and the results
    dlg.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
      var items = [input].concat([].slice.call(list.querySelectorAll('a')));
      var i = items.indexOf(document.activeElement);
      if (i < 0) return;
      e.preventDefault();
      items[Math.max(0, Math.min(items.length - 1, i + (e.key === 'ArrowDown' ? 1 : -1)))].focus();
    });
  }

  function texts() {
    var t = T[lang()];
    dlg.querySelector('#srchTitle').textContent = t.title;
    dlg.querySelector('.srch-x .sr').textContent = t.close;
    dlg.querySelector('label').textContent = t.label;
    input.placeholder = t.ph;
  }

  function href(e) {
    if (e.a && e.a !== 'top') return e.p + '#' + e.a;
    if (e.a === 'top' || e.h === e.t) return e.p;
    return e.p + '#:~:text=' + encodeURIComponent(e.h);   // scroll to the heading where browsers support it
  }

  function snippet(text, words) {
    var f = fold(text), at = -1;
    words.forEach(function (w) { var i = f.indexOf(w); if (i >= 0 && (at < 0 || i < at)) at = i; });
    var start = at < 0 ? 0 : Math.max(0, at - 50);
    if (start > 0) { var sp = text.indexOf(' ', start); if (sp > 0 && sp < at) start = sp + 1; }
    var end = Math.min(text.length, start + 170);
    if (end < text.length) { var sp2 = text.lastIndexOf(' ', end); if (sp2 > start + 80) end = sp2; }
    return (start > 0 ? '… ' : '') + mark(text.slice(start, end), words) + (end < text.length ? ' …' : '');
  }

  // wrap matches in <mark>; matching is done on the folded text, which keeps the same length
  // for the Spanish and English letters used here
  function mark(s, words) {
    var f = fold(s), hits = [];
    words.forEach(function (w) { for (var i = f.indexOf(w); i >= 0; i = f.indexOf(w, i + w.length)) hits.push([i, i + w.length]); });
    if (!hits.length || f.length !== s.length) return esc(s);
    hits.sort(function (a, b) { return a[0] - b[0]; });
    var out = '', pos = 0;
    hits.forEach(function (h) { if (h[0] < pos) return; out += esc(s.slice(pos, h[0])) + '<mark>' + esc(s.slice(h[0], h[1])) + '</mark>'; pos = h[1]; });
    return out + esc(s.slice(pos));
  }

  function run() {
    var t = T[lang()], q = input.value.trim(), words = fold(q).split(/\s+/).filter(Boolean);
    lastQ = q;
    list.innerHTML = '';
    if (q.length < 2) { status.textContent = q ? t.hint : ''; return; }
    load().then(function (d) {
      if (q !== lastQ) return;
      var res = [];
      d[lang()].forEach(function (e) {
        var score = 0;
        for (var i = 0; i < words.length; i++) {
          var w = words[i], s = 0;
          if (e.fh.indexOf(w) >= 0) s += 6;
          if (e.ft.indexOf(w) >= 0) s += 2;
          if (e.fx.indexOf(w) >= 0) s += 1 + Math.min(3, e.fx.split(w).length - 2) * 0.5;
          if (!s) return;
          score += s;
        }
        res.push({ e: e, s: score });
      });
      res.sort(function (a, b) { return b.s - a.s; });
      res = res.slice(0, 30);
      status.textContent = res.length ? (res.length === 1 ? t.one : t.many.replace('{n}', res.length)) : t.none.replace('{q}', q);
      list.innerHTML = res.map(function (r) {
        var e = r.e, where = e.h === e.t ? '' : '<span class="srch-page">' + esc(e.t) + '</span>';
        return '<li><a href="' + esc(href(e)) + '">' + where + '<span class="srch-h">' + mark(e.h, words) + '</span>' +
          (e.x ? '<span class="srch-x2">' + snippet(e.x, words) + '</span>' : '') + '</a></li>';
      }).join('');
    }).catch(function () { status.textContent = t.err; });
  }

  btn.setAttribute('aria-haspopup', 'dialog');
  btn.setAttribute('aria-expanded', 'false');
  btn.addEventListener('click', function () {
    if (!dlg) build();
    texts();
    dlg.showModal();
    btn.setAttribute('aria-expanded', 'true');
    input.focus();
    input.select();
    if (input.value) run();
    load().catch(function () {});
  });
  // "/" opens the search from anywhere except while typing in a field
  document.addEventListener('keydown', function (e) {
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey) return;
    var a = document.activeElement;
    if (a && (a.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))) return;
    if (dlg && dlg.open) return;
    e.preventDefault();
    btn.click();
  });
})();
