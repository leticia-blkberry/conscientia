(function() {
  var T = {
    en: {
      title: 'Weave the Network',
      hint: 'Tap a seed, then another, to join them with a thread of light. Join every seed into one network.',
      close: 'Close',
      sound: 'Sound',
      again: 'Weave again',
      board: 'Seeds of the network',
      seed: function(w, on, sel) {
        return w + ' seed' + (sel ? ', selected' : '') + (on ? ', joined' : '');
      },
      pick: function(w) {
        return w + ' selected. Now choose another seed.';
      },
      join: function(a, b, n) {
        return a + ' and ' + b + ' are joined by a thread. ' + n + ' of 7 seeds in the network.';
      },
      same: 'Those seeds are already joined.',
      apart: 'Some threads are still apart. Join them into one network.',
      done: 'The network is woven.',
      doneP: 'Conscientia: knowing together.',
      start: 'Choose a seed to begin.',
      words: [ 'Awareness', 'Ayni', 'Gratitude', 'Respect', 'Memory', 'Listening', 'Earth' ],
      ayni: 'reciprocity'
    },
    es: {
      title: 'Teje la Red',
      hint: 'Toca una semilla y luego otra para unirlas con un hilo de luz. Une todas las semillas en una sola red.',
      close: 'Cerrar',
      sound: 'Sonido',
      again: 'Tejer de nuevo',
      board: 'Semillas de la red',
      seed: function(w, on, sel) {
        return 'Semilla ' + w + (sel ? ', seleccionada' : '') + (on ? ', unida' : '');
      },
      pick: function(w) {
        return w + ' seleccionada. Ahora elige otra semilla.';
      },
      join: function(a, b, n) {
        return a + ' y ' + b + ' quedaron unidas por un hilo. ' + n + ' de 7 semillas en la red.';
      },
      same: 'Esas semillas ya están unidas.',
      apart: 'Aún hay hilos separados. Únelos en una sola red.',
      done: 'La red está tejida.',
      doneP: 'Conscientia: conocer juntos.',
      start: 'Elige una semilla para comenzar.',
      words: [ 'Conciencia', 'Ayni', 'Gratitud', 'Respeto', 'Memoria', 'Escucha', 'Tierra' ],
      ayni: 'reciprocidad'
    }
  };
  var SPOTS = [ [ 20, 14 ], [ 50, 14 ], [ 80, 14 ], [ 35, 44 ], [ 65, 44 ], [ 20, 74 ], [ 50, 74 ], [ 80, 74 ] ];
  var HOME = [ [ 50, 50 ] ];
  for (var k = 0; k < 6; k++) {
    var a = (k * 60 - 90) * Math.PI / 180;
    HOME.push([ 50 + 26 * Math.cos(a), 50 + 26 * Math.sin(a) ]);
  }
  var NS = 'http://www.w3.org/2000/svg';
  var dlg, board, lines, bloom, status, chips, seeds, edges, parent, sel, pos, done, again;
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var NOTES = [ 293.66, 369.99, 440, 493.88, 587.33, 659.25, 739.99 ];
  var ac = null, master = null, wet = null, hum = null, soundOn = false;
  try {
    soundOn = localStorage.getItem('cs-egg-sound') === '1';
  } catch (e) {}
  function ctx() {
    var A = window.AudioContext || window.webkitAudioContext;
    if (!A) return null;
    if (!ac) {
      ac = new A;
      master = ac.createGain();
      master.gain.value = .6;
      master.connect(ac.destination);
      var d = ac.createDelay(1), fb = ac.createGain(), lp = ac.createBiquadFilter();
      d.delayTime.value = .32;
      fb.gain.value = .32;
      lp.type = 'lowpass';
      lp.frequency.value = 2200;
      wet = ac.createGain();
      wet.gain.value = .35;
      wet.connect(d);
      d.connect(lp);
      lp.connect(fb);
      fb.connect(d);
      lp.connect(master);
    }
    if (ac.state === 'suspended') ac.resume();
    return ac;
  }
  function chime(f, at, len, vol) {
    if (!soundOn || !ctx()) return;
    var t = ac.currentTime + .02 + at;
    [ [ 1, 'sine', 1 ], [ 2.01, 'sine', .18 ], [ 3, 'triangle', .05 ] ].forEach(function(h) {
      var o = ac.createOscillator(), g = ac.createGain();
      o.type = h[1];
      o.frequency.value = f * h[0];
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(vol * h[2] * .5, t + .012);
      g.gain.exponentialRampToValueAtTime(1e-4, t + len / h[0]);
      o.connect(g);
      g.connect(master);
      g.connect(wet);
      o.start(t);
      o.stop(t + len + .1);
    });
  }
  function drone() {
    if (!soundOn || hum || !ctx()) return;
    var g = ac.createGain(), t = ac.currentTime;
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(.05, t + 3);
    g.connect(master);
    var oscs = [ 73.42, 110, 146.83 ].map(function(f, k) {
      var o = ac.createOscillator(), lfo = ac.createOscillator(), lg = ac.createGain(), og = ac.createGain();
      o.type = 'sine';
      o.frequency.value = f;
      og.gain.value = k === 2 ? .35 : .7;
      lfo.frequency.value = .07 + k * .05;
      lg.gain.value = .25;
      lfo.connect(lg);
      lg.connect(og.gain);
      o.connect(og);
      og.connect(g);
      o.start();
      lfo.start();
      return [ o, lfo ];
    });
    hum = {
      g: g,
      oscs: oscs
    };
  }
  function hush() {
    if (!hum || !ac) return;
    var h = hum, t = ac.currentTime;
    hum = null;
    h.g.gain.cancelScheduledValues(t);
    h.g.gain.setValueAtTime(h.g.gain.value, t);
    h.g.gain.linearRampToValueAtTime(0, t + .6);
    setTimeout(function() {
      h.oscs.forEach(function(p) {
        p[0].stop();
        p[1].stop();
      });
    }, 800);
  }
  function setSound(on) {
    soundOn = on;
    try {
      localStorage.setItem('cs-egg-sound', on ? '1' : '0');
    } catch (e) {}
    dlg.querySelector('.egg-snd').setAttribute('aria-pressed', on ? 'true' : 'false');
    if (on) {
      drone();
      chime(587.33, 0, 1.8, .4);
    } else hush();
  }
  function L() {
    return (document.documentElement.lang || 'en').slice(0, 2) === 'es' ? T.es : T.en;
  }
  function find(i) {
    while (parent[i] !== i) {
      parent[i] = parent[parent[i]];
      i = parent[i];
    }
    return i;
  }
  function joined(i) {
    return edges.some(function(e) {
      return e[0] === i || e[1] === i;
    });
  }
  function count() {
    var n = 0;
    for (var i = 0; i < 7; i++) if (joined(i)) n++;
    return n;
  }
  function oneNet() {
    var r = find(0);
    for (var i = 1; i < 7; i++) if (find(i) !== r) return false;
    return true;
  }
  function say(t) {
    status.textContent = '';
    setTimeout(function() {
      status.textContent = t;
    }, 30);
  }
  function build() {
    dlg = document.createElement('dialog');
    dlg.className = 'egg';
    dlg.setAttribute('aria-labelledby', 'eggH');
    dlg.innerHTML = '<div class="egg-top"><h2 id="eggH"></h2><div class="egg-tools"><button type="button" class="egg-snd" aria-pressed="false"><svg class="i-on" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="currentColor"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><svg class="i-off" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="currentColor"/><path d="M16 9.5l5 5M21 9.5l-5 5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><span class="sr"></span></button><button type="button" class="egg-x"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg><span class="sr"></span></button></div></div>' + '<p class="egg-hint"></p>' + '<div class="egg-board" role="group"><svg class="egg-svg" viewBox="0 0 100 100" aria-hidden="true" focusable="false"><g class="egg-bloom"></g><g class="egg-lines"></g></svg></div>' + '<p class="egg-status" role="status" aria-live="polite"></p>' + '<ul class="egg-chips" aria-hidden="true"></ul>' + '<div class="egg-end" hidden><p class="egg-done"></p><p class="egg-doneP"></p><button type="button" class="btn egg-again"></button></div>';
    document.body.appendChild(dlg);
    board = dlg.querySelector('.egg-board');
    lines = dlg.querySelector('.egg-lines');
    bloom = dlg.querySelector('.egg-bloom');
    status = dlg.querySelector('.egg-status');
    chips = dlg.querySelector('.egg-chips');
    again = dlg.querySelector('.egg-again');
    dlg.addEventListener('close', function() {
      hush();
      if (HASH.test(location.hash)) history.replaceState(null, '', location.pathname + location.search);
    });
    dlg.querySelector('.egg-x').addEventListener('click', function() {
      dlg.close();
    });
    again.addEventListener('click', reset);
    dlg.querySelector('.egg-snd').addEventListener('click', function() {
      setSound(!soundOn);
    });
    dlg.addEventListener('click', function(e) {
      if (e.target === dlg) dlg.close();
    });
    new MutationObserver(text).observe(document.documentElement, {
      attributes: true,
      attributeFilter: [ 'lang' ]
    });
  }
  function text() {
    if (!dlg) return;
    var t = L();
    dlg.querySelector('#eggH').textContent = t.title;
    dlg.querySelector('.egg-x .sr').textContent = t.close;
    dlg.querySelector('.egg-snd .sr').textContent = t.sound;
    dlg.querySelector('.egg-snd').setAttribute('aria-pressed', soundOn ? 'true' : 'false');
    dlg.querySelector('.egg-hint').textContent = t.hint;
    dlg.querySelector('.egg-done').textContent = t.done;
    dlg.querySelector('.egg-doneP').textContent = t.doneP;
    board.setAttribute('aria-label', t.board);
    again.textContent = t.again;
    seeds.forEach(function(b, i) {
      b.querySelector('.egg-w').textContent = t.words[i];
      b.setAttribute('aria-label', t.seed(t.words[i], joined(i), false));
    });
    chips.innerHTML = '';
    seeds.forEach(function(b, i) {
      if (!joined(i)) return;
      var li = document.createElement('li');
      li.textContent = i === 1 ? t.words[1] + ' · ' + t.ayni : t.words[i];
      chips.appendChild(li);
    });
  }
  function place() {
    seeds.forEach(function(b, i) {
      b.style.left = pos[i][0] + '%';
      b.style.top = pos[i][1] + '%';
    });
    lines.innerHTML = '';
    edges.forEach(function(e) {
      var l = document.createElementNS(NS, 'line');
      l.setAttribute('x1', pos[e[0]][0]);
      l.setAttribute('y1', pos[e[0]][1]);
      l.setAttribute('x2', pos[e[1]][0]);
      l.setAttribute('y2', pos[e[1]][1]);
      lines.appendChild(l);
    });
  }
  function reset() {
    board.querySelectorAll('.egg-seed').forEach(function(b) {
      b.remove();
    });
    bloom.innerHTML = '';
    dlg.classList.remove('woven');
    dlg.querySelector('.egg-end').hidden = true;
    var spots = SPOTS.slice().sort(function() {
      return Math.random() - .5;
    });
    pos = [];
    seeds = [];
    edges = [];
    parent = [];
    sel = null;
    done = false;
    for (var i = 0; i < 7; i++) {
      pos.push(spots[i].slice());
      parent.push(i);
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'egg-seed' + (i === 0 ? ' egg-core' : '');
      b.setAttribute('aria-pressed', 'false');
      b.innerHTML = '<span class="egg-dot" aria-hidden="true"></span><span class="egg-w" aria-hidden="true"></span>';
      b.addEventListener('click', tap.bind(null, i));
      board.appendChild(b);
      seeds.push(b);
    }
    place();
    text();
    say(L().start);
    if (dlg.open) seeds[0].focus();
  }
  function tap(i) {
    if (done) return;
    var t = L();
    if (sel === null) {
      sel = i;
      seeds[i].setAttribute('aria-pressed', 'true');
      chime(NOTES[i], 0, 1.6, .5);
      text();
      say(t.pick(t.words[i]));
      return;
    }
    var a = sel;
    seeds[a].setAttribute('aria-pressed', 'false');
    sel = null;
    if (a === i) {
      chime(220, 0, .9, .25);
      text();
      say(t.start);
      return;
    }
    var has = edges.some(function(e) {
      return e[0] === a && e[1] === i || e[0] === i && e[1] === a;
    });
    if (has) {
      chime(220, 0, .9, .25);
      text();
      say(t.same);
      return;
    }
    edges.push([ a, i ]);
    chime(NOTES[a], 0, 2.2, .45);
    chime(NOTES[i], .14, 2.6, .55);
    parent[find(a)] = find(i);
    place();
    text();
    if (oneNet()) return finish();
    var n = count();
    say(t.join(t.words[a], t.words[i], n) + (n === 7 ? ' ' + t.apart : ''));
  }
  function finish() {
    done = true;
    NOTES.slice().sort(function(x, y) {
      return x - y;
    }).forEach(function(f, k) {
      chime(f, .12 + k * .19, 2.6, .45);
    });
    var from = pos.map(function(p) {
      return p.slice();
    });
    var t0 = performance.now(), dur = calm ? 0 : 1400;
    function step(now) {
      var k = dur ? Math.min(1, (now - t0) / dur) : 1;
      var e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      for (var i = 0; i < 7; i++) {
        pos[i][0] = from[i][0] + (HOME[i][0] - from[i][0]) * e;
        pos[i][1] = from[i][1] + (HOME[i][1] - from[i][1]) * e;
      }
      place();
      if (k < 1) requestAnimationFrame(step); else bloomOut();
    }
    requestAnimationFrame(step);
  }
  function bloomOut() {
    HOME.forEach(function(p) {
      var c = document.createElementNS(NS, 'circle');
      c.setAttribute('cx', p[0]);
      c.setAttribute('cy', p[1]);
      c.setAttribute('r', 26);
      bloom.appendChild(c);
    });
    var o = document.createElementNS(NS, 'circle');
    o.setAttribute('cx', 50);
    o.setAttribute('cy', 50);
    o.setAttribute('r', 48);
    bloom.appendChild(o);
    dlg.classList.add('woven');
    [ 293.66, 440, 587.33, 739.99, 1174.66 ].forEach(function(f, k) {
      chime(f, k * .03, 5, k === 4 ? .18 : .4);
    });
    var t = L();
    dlg.querySelector('.egg-end').hidden = false;
    say(t.done + ' ' + t.doneP);
    again.focus();
  }
  function open() {
    if (!dlg) build();
    reset();
    if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
    if (soundOn) drone();
    seeds[0].focus();
  }
  var HASH = /^#(teje-la-red|weave-the-network)$/;
  function fromHash() {
    if (!HASH.test(location.hash)) return;
    document.querySelectorAll('dialog[open]').forEach(function(d) {
      if (d !== dlg) d.close();
    });
    if (!(dlg && dlg.open)) open();
  }
  window.addEventListener('hashchange', fromHash);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fromHash); else setTimeout(fromHash, 0);
  document.addEventListener('click', function(e) {
    if (e.target.closest && e.target.closest('.egg-open')) open();
  });
  var typed = '';
  document.addEventListener('keydown', function(e) {
    var el = e.target;
    if (el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName))) return;
    if (!e.key || e.key.length !== 1) return;
    typed = (typed + e.key.toLowerCase()).slice(-4);
    if (typed === 'ayni' && !(dlg && dlg.open)) {
      typed = '';
      open();
    }
  });
})();