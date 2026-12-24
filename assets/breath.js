(function() {
  var T = {
    en: {
      title: 'Breathe with the Moon',
      hint: 'Follow the moon: breathe in as it grows, breathe out as it rests. Each full breath carries it to its next phase, from new moon to full moon.',
      pick: 'Choose a rhythm',
      pats: [ [ 'Calm', 'In 4 · out 6' ], [ 'Box', 'In 4 · hold 4 · out 4 · hold 4' ], [ 'Relaxing', 'In 4 · hold 7 · out 8' ] ],
      start: 'Begin',
      pause: 'Pause',
      resume: 'Resume',
      stop: 'End',
      close: 'Close',
      sound: 'Sound',
      care: 'Breathe gently, at your own pace. If you feel dizzy, return to your natural breath.',
      ph: {
        in: 'Breathe in',
        hold: 'Hold',
        out: 'Breathe out',
        rest: 'Rest'
      },
      count: function(n) {
        return 'Breath ' + n + ' of 8';
      },
      paused: 'Paused.',
      moons: 'Phases of the moon',
      done: 'The moon is full.',
      doneP: 'So is your breath. Carry this calm with you.',
      again: 'Breathe again',
      ended: 'Practice ended.'
    },
    es: {
      title: 'Respira con la Luna',
      hint: 'Sigue a la luna: inhala mientras crece, exhala mientras descansa. Cada respiración completa la lleva a su siguiente fase, de luna nueva a luna llena.',
      pick: 'Elige un ritmo',
      pats: [ [ 'Calma', 'Inhala 4 · exhala 6' ], [ 'Cuadrada', 'Inhala 4 · sostén 4 · exhala 4 · sostén 4' ], [ 'Relajante', 'Inhala 4 · sostén 7 · exhala 8' ] ],
      start: 'Comenzar',
      pause: 'Pausar',
      resume: 'Continuar',
      stop: 'Terminar',
      close: 'Cerrar',
      sound: 'Sonido',
      care: 'Respira suavemente y a tu ritmo. Si te mareas, vuelve a tu respiración natural.',
      ph: {
        in: 'Inhala',
        hold: 'Sostén',
        out: 'Exhala',
        rest: 'Descansa'
      },
      count: function(n) {
        return 'Respiración ' + n + ' de 8';
      },
      paused: 'En pausa.',
      moons: 'Fases de la luna',
      done: 'La luna está llena.',
      doneP: 'Tu respiración también. Lleva esta calma contigo.',
      again: 'Respirar de nuevo',
      ended: 'Práctica terminada.'
    }
  };
  var PATS = [ [ [ 'in', 4 ], [ 'out', 6 ] ], [ [ 'in', 4 ], [ 'hold', 4 ], [ 'out', 4 ], [ 'rest', 4 ] ], [ [ 'in', 4 ], [ 'hold', 7 ], [ 'out', 8 ] ] ];
  var ROUNDS = 8;
  var HASH = /^#(respira-con-la-luna|breathe-with-the-moon)$/;
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var dlg, orb, moonLit, phaseEl, numEl, countEl, status, ring, pauseBtn, pat = 0, step = 0, round = 0, timer = null, tick = null, endAt = 0, left = 0, running = false, paused = false;
  var ac = null, master = null, soundOn = false;
  try {
    soundOn = localStorage.getItem('cs-egg-sound') === '1';
  } catch (e) {}
  function L() {
    return (document.documentElement.lang || 'en').slice(0, 2) === 'es' ? T.es : T.en;
  }
  function $(s) {
    return dlg.querySelector(s);
  }
  function say(t) {
    status.textContent = '';
    setTimeout(function() {
      status.textContent = t;
    }, 30);
  }
  function phasePath(p, r) {
    if (p <= 0) return '';
    if (p >= 1) return 'M0,' + -r + 'A' + r + ',' + r + ' 0 1 1 0,' + r + 'A' + r + ',' + r + ' 0 1 1 0,' + -r + 'Z';
    var rx = Math.abs(1 - 2 * p) * r;
    return 'M0,' + -r + 'A' + r + ',' + r + ' 0 0 1 0,' + r + 'A' + rx.toFixed(2) + ',' + r + ' 0 0 ' + (p < .5 ? 0 : 1) + ' 0,' + -r + 'Z';
  }
  function ctx() {
    var A = window.AudioContext || window.webkitAudioContext;
    if (!A) return null;
    if (!ac) {
      ac = new A;
      master = ac.createGain();
      master.gain.value = .5;
      master.connect(ac.destination);
    }
    if (ac.state === 'suspended') ac.resume();
    return ac;
  }
  function tone(f1, f2, len, vol) {
    if (!soundOn || !ctx()) return;
    var t = ac.currentTime + .02, o = ac.createOscillator(), o2 = ac.createOscillator(), g = ac.createGain();
    o.type = 'sine';
    o2.type = 'sine';
    o.frequency.setValueAtTime(f1, t);
    o.frequency.linearRampToValueAtTime(f2, t + len);
    o2.frequency.setValueAtTime(f1 * 1.5, t);
    o2.frequency.linearRampToValueAtTime(f2 * 1.5, t + len);
    var g2 = ac.createGain();
    g2.gain.value = .25;
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(vol, t + Math.min(1, len / 3));
    g.gain.setValueAtTime(vol, t + Math.max(.1, len - .8));
    g.gain.linearRampToValueAtTime(1e-4, t + len);
    o.connect(g);
    o2.connect(g2);
    g2.connect(g);
    g.connect(master);
    o.start(t);
    o2.start(t);
    o.stop(t + len + .1);
    o2.stop(t + len + .1);
  }
  function bell(f, at, len, vol) {
    if (!soundOn || !ctx()) return;
    var t = ac.currentTime + .02 + at;
    [ [ 1, 1 ], [ 2.76, .12 ], [ 5.4, .04 ] ].forEach(function(h) {
      var o = ac.createOscillator(), g = ac.createGain();
      o.type = 'sine';
      o.frequency.value = f * h[0];
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(vol * h[1], t + .01);
      g.gain.exponentialRampToValueAtTime(1e-4, t + len / h[0]);
      o.connect(g);
      g.connect(master);
      o.start(t);
      o.stop(t + len + .1);
    });
  }
  function build() {
    dlg = document.createElement('dialog');
    dlg.className = 'egg br';
    dlg.setAttribute('aria-labelledby', 'brH');
    var moons = '';
    for (var k = 1; k <= ROUNDS; k++) {
      var a = (k - 1) / ROUNDS * Math.PI * 2 - Math.PI / 2, x = 50 + 44 * Math.cos(a), y = 50 + 44 * Math.sin(a);
      moons += '<g class="br-m" transform="translate(' + x.toFixed(2) + ' ' + y.toFixed(2) + ')"><circle r="4.2"/><path d="' + phasePath(k / ROUNDS, 4.2) + '"/></g>';
    }
    dlg.innerHTML = '<div class="egg-top"><h2 id="brH"></h2><div class="egg-tools"><button type="button" class="egg-snd br-snd" aria-pressed="false"><svg class="i-on" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="currentColor"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><svg class="i-off" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="currentColor"/><path d="M16 9.5l5 5M21 9.5l-5 5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><span class="sr"></span></button><button type="button" class="egg-x"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg><span class="sr"></span></button></div></div>' + '<div class="br-intro"><p class="egg-hint br-hint"></p><fieldset class="br-pats"><legend></legend></fieldset><p class="br-care"></p><button type="button" class="btn br-start"></button></div>' + '<div class="br-stage" hidden><div class="br-sky"><svg class="br-ring" viewBox="0 0 100 100" role="img"></svg><div class="br-orb"><svg viewBox="-12 -12 24 24" aria-hidden="true" focusable="false"><circle class="br-dark" r="10"/><path class="br-lit" d=""/></svg></div><div class="br-cue" aria-hidden="true"><span class="br-phase"></span><span class="br-num"></span></div></div>' + '<p class="br-count"></p><div class="br-ctrl"><button type="button" class="btn ghost br-pause"></button><button type="button" class="btn ghost br-stop"></button></div></div>' + '<div class="br-end" hidden><p class="egg-done br-done"></p><p class="egg-doneP br-doneP"></p><button type="button" class="btn br-again"></button></div>' + '<p class="sr br-status" role="status" aria-live="polite"></p>';
    document.body.appendChild(dlg);
    ring = $('.br-ring');
    ring.innerHTML = moons;
    orb = $('.br-orb');
    moonLit = $('.br-lit');
    phaseEl = $('.br-phase');
    numEl = $('.br-num');
    countEl = $('.br-count');
    status = $('.br-status');
    pauseBtn = $('.br-pause');
    var fs = $('.br-pats');
    PATS.forEach(function(p, i) {
      var l = document.createElement('label');
      l.className = 'br-pat';
      l.innerHTML = '<input type="radio" name="brPat" value="' + i + '"' + (i === 0 ? ' checked' : '') + '><span class="br-pn"></span><span class="br-pd"></span>';
      fs.appendChild(l);
    });
    fs.addEventListener('change', function(e) {
      pat = +e.target.value;
    });
    $('.egg-x').addEventListener('click', function() {
      dlg.close();
    });
    $('.br-start').addEventListener('click', begin);
    $('.br-again').addEventListener('click', intro);
    $('.br-stop').addEventListener('click', function() {
      halt();
      intro();
      say(L().ended);
    });
    pauseBtn.addEventListener('click', function() {
      paused ? resume() : pause();
    });
    $('.br-snd').addEventListener('click', function() {
      soundOn = !soundOn;
      try {
        localStorage.setItem('cs-egg-sound', soundOn ? '1' : '0');
      } catch (e) {}
      text();
      if (soundOn) bell(587.33, 0, 2, .3);
    });
    dlg.addEventListener('close', function() {
      halt();
      if (HASH.test(location.hash)) history.replaceState(null, '', location.pathname + location.search);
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
    $('#brH').textContent = t.title;
    $('.egg-x .sr').textContent = t.close;
    $('.br-snd .sr').textContent = t.sound;
    $('.br-snd').setAttribute('aria-pressed', soundOn ? 'true' : 'false');
    $('.br-hint').textContent = t.hint;
    $('.br-pats legend').textContent = t.pick;
    dlg.querySelectorAll('.br-pat').forEach(function(l, i) {
      l.querySelector('.br-pn').textContent = t.pats[i][0];
      l.querySelector('.br-pd').textContent = t.pats[i][1];
    });
    $('.br-care').textContent = t.care;
    $('.br-start').textContent = t.start;
    $('.br-stop').textContent = t.stop;
    pauseBtn.textContent = paused ? t.resume : t.pause;
    $('.br-done').textContent = t.done;
    $('.br-doneP').textContent = t.doneP;
    $('.br-again').textContent = t.again;
    ring.setAttribute('aria-label', t.moons + ': ' + Math.min(round, ROUNDS) + '/' + ROUNDS);
    if (running) {
      countEl.textContent = t.count(Math.min(round + 1, ROUNDS));
      phaseEl.textContent = t.ph[PATS[pat][step][0]];
    }
  }
  function moon(p) {
    moonLit.setAttribute('d', phasePath(p, 10));
  }
  function lightRing() {
    ring.querySelectorAll('.br-m').forEach(function(m, k) {
      m.classList.toggle('on', k < round);
    });
  }
  function show(which) {
    $('.br-intro').hidden = which !== 'intro';
    $('.br-stage').hidden = which !== 'stage';
    $('.br-end').hidden = which !== 'end';
    dlg.classList.toggle('br-full', which === 'end');
  }
  function intro() {
    halt();
    round = 0;
    step = 0;
    moon(0);
    lightRing();
    show('intro');
    text();
    var r = dlg.querySelector('.br-pat input:checked');
    if (dlg.open && r) r.focus();
  }
  function begin() {
    var r = dlg.querySelector('.br-pat input:checked');
    pat = r ? +r.value : 0;
    round = 0;
    step = 0;
    running = true;
    paused = false;
    moon(0);
    lightRing();
    show('stage');
    orb.style.transition = 'none';
    orb.style.transform = 'scale(1)';
    text();
    pauseBtn.focus();
    phase(PATS[pat][0][1] * 1e3);
  }
  function setOrb(kind, ms) {
    var big = kind === 'in' || kind === 'hold';
    if (calm) {
      orb.style.transition = 'opacity ' + ms + 'ms ease-in-out';
      orb.style.opacity = big ? '1' : '.72';
      return;
    }
    orb.style.transition = 'transform ' + ms + 'ms ease-in-out';
    orb.style.transform = big ? 'scale(1.5)' : 'scale(1)';
  }
  function phase(ms) {
    var t = L(), kind = PATS[pat][step][0];
    phaseEl.textContent = t.ph[kind];
    countEl.textContent = t.count(round + 1);
    dlg.dataset.phase = kind;
    say(t.ph[kind]);
    setOrb(kind, ms);
    if (kind === 'in') tone(196, 293.66, ms / 1e3, .09);
    if (kind === 'out') tone(293.66, 174.61, ms / 1e3, .08);
    endAt = performance.now() + ms;
    clearInterval(tick);
    var draw = function() {
      numEl.textContent = Math.max(1, Math.ceil((endAt - performance.now()) / 1e3));
    };
    draw();
    tick = setInterval(draw, 200);
    clearTimeout(timer);
    timer = setTimeout(next, ms);
  }
  function next() {
    step++;
    if (step >= PATS[pat].length) {
      step = 0;
      round++;
      moon(round / ROUNDS);
      lightRing();
      text();
      bell([ 293.66, 329.63, 369.99, 440, 493.88, 587.33, 659.25, 739.99 ][round - 1], 0, 2.4, .22);
      if (round >= ROUNDS) return finish();
    }
    phase(PATS[pat][step][1] * 1e3);
  }
  function pause() {
    if (!running || paused) return;
    paused = true;
    left = Math.max(0, endAt - performance.now());
    clearTimeout(timer);
    clearInterval(tick);
    var cs = getComputedStyle(orb);
    orb.style.transition = 'none';
    orb.style.transform = cs.transform === 'none' ? '' : cs.transform;
    orb.style.opacity = cs.opacity;
    dlg.classList.add('br-paused');
    text();
    say(L().paused);
  }
  function resume() {
    if (!paused) return;
    paused = false;
    dlg.classList.remove('br-paused');
    text();
    var kind = PATS[pat][step][0];
    setOrb(kind, left);
    endAt = performance.now() + left;
    say(L().ph[kind]);
    tick = setInterval(function() {
      numEl.textContent = Math.max(1, Math.ceil((endAt - performance.now()) / 1e3));
    }, 200);
    timer = setTimeout(next, left);
  }
  function halt() {
    running = false;
    paused = false;
    clearTimeout(timer);
    clearInterval(tick);
    if (dlg) {
      dlg.classList.remove('br-paused');
      delete dlg.dataset.phase;
    }
  }
  function finish() {
    halt();
    moon(1);
    show('end');
    [ 293.66, 440, 587.33, 739.99 ].forEach(function(f, k) {
      bell(f, k * .25, 4, .2);
    });
    var t = L();
    say(t.done + ' ' + t.doneP);
    $('.br-again').focus();
  }
  function open() {
    if (!dlg) build();
    document.querySelectorAll('dialog[open]').forEach(function(d) {
      if (d !== dlg) d.close();
    });
    intro();
    if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
    var r = dlg.querySelector('.br-pat input:checked');
    if (r) r.focus();
  }
  function fromHash() {
    if (HASH.test(location.hash) && !(dlg && dlg.open)) open();
  }
  window.addEventListener('hashchange', fromHash);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fromHash); else setTimeout(fromHash, 0);
  document.addEventListener('click', function(e) {
    if (e.target.closest && e.target.closest('.breath-open')) open();
  });
})();