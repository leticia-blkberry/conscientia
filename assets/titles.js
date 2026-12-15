(function() {
  var SMALL = {
    en: 'a an the and but or nor for of on in at to by up as from with into per vs via'.split(' '),
    es: 'el la los las lo un una unos unas y e o u ni de del a al en con por para sin sobre entre que se'.split(' ')
  };
  var SEL = 'main h1, main h2, main h3, main h4, footer h3, .srch h2';
  var SKIP = '.n, .dname, .sr, svg, .srch-x';
  var PLAIN = '.dz-wn, .dz-nl, .dz-jump a';
  function langOf(el) {
    var l = (el.closest('[lang]') || document.documentElement).getAttribute('lang') || 'en';
    return l.slice(0, 2) === 'es' ? 'es' : 'en';
  }
  function isAllCaps(s) {
    var letters = s.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ]/g, '');
    return letters.length > 2 && letters === letters.toUpperCase() && letters !== letters.toLowerCase();
  }
  function titleCase(text, lang, state) {
    var small = SMALL.en.concat(SMALL.es);
    var total = (text.match(/[^\s]+/g) || []).length, idx = 0;
    var caps = isAllCaps(text);
    return text.replace(/[^\s]+/g, function(word) {
      idx++;
      var m = word.match(/^([^A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]*)(.*)$/);
      var lead = m[1], core = m[2];
      if (!core) return word;
      var w = caps ? core.toLowerCase() : core;
      var bare = w.toLowerCase().replace(/[^a-záéíóúüñ]/g, '');
      var first = state.first;
      state.first = /[.:?!|]$/.test(word);
      if (!first && idx < total && small.indexOf(bare) >= 0 && !/^[¿¡]/.test(lead)) return lead + w.toLowerCase();
      if (/^[a-z]+[A-Z]/.test(w)) return lead + w;
      return lead + w.charAt(0).toUpperCase() + w.slice(1);
    });
  }
  function textNodes(el) {
    var out = [], walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (var n = walker.nextNode(); n; n = walker.nextNode()) {
      if (n.parentElement.closest(SKIP) && n.parentElement.closest(SKIP) !== el) {
        var sk = n.parentElement.closest(SKIP);
        if (sk.matches('.dname')) out.push({
          node: n,
          nameOnly: true
        });
        continue;
      }
      if (n.parentElement.closest('.t2')) continue;
      if (n.nodeValue.trim()) out.push({
        node: n
      });
    }
    return out;
  }
  function twoTone(el) {
    var target = el.querySelector('.dtitle') || el;
    if (target.children.length && target !== el) return;
    if (target === el && el.querySelector('*:not(.t2)')) {
      var nodes = textNodes(el).filter(function(t) {
        return !t.nameOnly;
      });
      if (nodes.length !== 1) return;
      split(nodes[0].node);
      return;
    }
    var tn = textNodes(target).filter(function(t) {
      return !t.nameOnly;
    });
    if (tn.length === 1) split(tn[0].node);
  }
  function split(node) {
    var s = node.nodeValue, lead = s.match(/^\s*/)[0], trail = s.match(/\s*$/)[0];
    var words = s.trim().split(/\s+/);
    if (words.length < 2) return;
    var small = SMALL.en.concat(SMALL.es);
    var cut = Math.floor(words.length / 2);
    while (cut < words.length - 1 && small.indexOf(words[cut].toLowerCase()) >= 0) cut++;
    var head = words.slice(0, cut).join(' '), tail = words.slice(cut).join(' ');
    var span = document.createElement('span');
    span.className = 't2';
    span.textContent = tail;
    var parent = node.parentNode;
    parent.insertBefore(document.createTextNode(lead + head + ' '), node);
    parent.insertBefore(span, node);
    if (trail) parent.insertBefore(document.createTextNode(trail), node);
    parent.removeChild(node);
  }
  function unwrap(el) {
    el.querySelectorAll('.t2').forEach(function(s) {
      s.replaceWith(document.createTextNode(s.textContent));
    });
    el.normalize();
  }
  function apply(el, plain) {
    var done = el.getAttribute('data-tc');
    if (done !== null && done === el.textContent) return;
    unwrap(el);
    var lang = langOf(el), state = {
      first: true
    };
    textNodes(el).forEach(function(t) {
      var st = t.nameOnly ? {
        first: true
      } : state;
      var v = titleCase(t.node.nodeValue, lang, st);
      if (v !== t.node.nodeValue) t.node.nodeValue = v;
    });
    if (!plain) twoTone(el);
    el.setAttribute('data-tc', el.textContent);
  }
  function run() {
    document.querySelectorAll(SEL).forEach(function(el) {
      apply(el, false);
    });
    document.querySelectorAll(PLAIN).forEach(function(el) {
      apply(el, true);
    });
  }
  var queued = false;
  function schedule() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(function() {
      queued = false;
      run();
    });
  }
  run();
  new MutationObserver(schedule).observe(document.body, {
    childList: true,
    subtree: true,
    characterData: true
  });
  window.csTitles = run;
})();