(() => {
  const lang = () => window.csI18n && csI18n.lang() === 'es' ? 'es' : 'en';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const NS = 'http://www.w3.org/2000/svg';
  let ac = null, noise = null;
  const soundOn = () => localStorage.getItem('cs-egg-sound') === '1';
  const shakeSound = () => {
    if (!soundOn()) return;
    try {
      ac = ac || new (window.AudioContext || window.webkitAudioContext);
      if (ac.state === 'suspended') ac.resume();
      if (!noise) {
        noise = ac.createBuffer(1, Math.floor(ac.sampleRate * .18), ac.sampleRate);
        const d = noise.getChannelData(0);
        for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length);
      }
      const src = ac.createBufferSource();
      src.buffer = noise;
      const bp = ac.createBiquadFilter();
      bp.type = 'bandpass';
      bp.frequency.value = 2600 + Math.random() * 1400;
      bp.Q.value = 1.4;
      const g = ac.createGain();
      const t = ac.currentTime;
      g.gain.setValueAtTime(1e-4, t);
      g.gain.exponentialRampToValueAtTime(.5, t + .012);
      g.gain.exponentialRampToValueAtTime(1e-4, t + .17);
      src.connect(bp).connect(g).connect(ac.destination);
      src.start(t);
    } catch (e) {}
  };
  const el = (tag, cls, txt) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (txt != null) n.textContent = txt;
    return n;
  };
  const svgEl = (tag, attrs) => {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    return n;
  };
  const W = {
    n: 'M100 100 L34.95 34.95 A92 92 0 0 1 165.05 34.95 Z',
    e: 'M100 100 L165.05 34.95 A92 92 0 0 1 165.05 165.05 Z',
    s: 'M100 100 L165.05 165.05 A92 92 0 0 1 34.95 165.05 Z',
    w: 'M100 100 L34.95 165.05 A92 92 0 0 1 34.95 34.95 Z'
  };
  const STONE = {
    c: [ 100, 100 ],
    n: [ 100, 56 ],
    e: [ 144, 100 ],
    s: [ 100, 144 ],
    w: [ 56, 100 ]
  };
  const wheelSvg = data => {
    const s = svgEl('svg', {
      viewBox: '0 0 200 200',
      class: 'rw-svg',
      'aria-hidden': 'true',
      focusable: 'false'
    });
    const around = svgEl('circle', {
      cx: 100,
      cy: 100,
      r: 98,
      class: 'rw-around'
    });
    s.appendChild(around);
    const stars = svgEl('g', {
      class: 'rw-up'
    });
    [ [ 22, 18 ], [ 178, 22 ], [ 12, 70 ], [ 188, 64 ], [ 40, 6 ], [ 160, 8 ], [ 100, 3 ] ].forEach(([x, y]) => stars.appendChild(svgEl('circle', {
      cx: x,
      cy: y,
      r: 2.2
    })));
    s.appendChild(stars);
    [ 'n', 'e', 's', 'w' ].forEach(k => s.appendChild(svgEl('path', {
      d: W[k],
      class: 'rw-wedge rw-w-' + k,
      fill: data.dirs[k].sw
    })));
    s.appendChild(svgEl('circle', {
      cx: 100,
      cy: 100,
      r: 92,
      class: 'rw-ring'
    }));
    s.appendChild(svgEl('path', {
      d: 'M100 8V192M8 100H192',
      class: 'rw-cross'
    }));
    const roots = svgEl('g', {
      class: 'rw-roots'
    });
    [ 'M100 128 C96 150 84 162 70 176', 'M100 128 C104 152 118 164 132 178', 'M100 128 V190', 'M100 150 C92 160 90 172 86 186', 'M100 150 C108 160 112 172 116 186' ].forEach(d => roots.appendChild(svgEl('path', {
      d: d
    })));
    s.appendChild(roots);
    s.appendChild(svgEl('circle', {
      cx: 100,
      cy: 100,
      r: 34,
      class: 'rw-core'
    }));
    s.appendChild(svgEl('path', {
      d: 'M100 84c6 6 8 10 8 14a8 8 0 0 1-16 0c0-4 2-8 8-14z',
      class: 'rw-flame'
    }));
    const st = svgEl('g', {
      class: 'rw-stone'
    });
    st.appendChild(svgEl('ellipse', {
      cx: 0,
      cy: 0,
      rx: 9,
      ry: 7
    }));
    s.appendChild(st);
    return s;
  };
  const fill = (str, map) => str.replace(/\{(\w+)\}/g, (m, k) => map[k] != null ? map[k] : m);
  const init = root => {
    if (root.dataset.ready) return;
    const src = root.querySelector('.rw-data');
    if (!src) return;
    let data;
    try {
      data = JSON.parse(src.textContent);
    } catch (e) {
      return;
    }
    root.dataset.ready = '1';
    const wait = root.querySelector('.rw-wait');
    if (wait) wait.remove();
    let mode = 'explore', sel = null, idx = 0, shakes = 0;
    const head = el('h6', 'rw-h');
    const top = el('div', 'rw-top');
    const tabs = el('div', 'rw-tabs');
    tabs.setAttribute('role', 'group');
    const tabBtns = {};
    [ 'explore', 'open', 'close', 'stone' ].forEach(m => {
      const b = el('button', 'rw-tab');
      b.type = 'button';
      b.dataset.m = m;
      b.addEventListener('click', () => setMode(m, true));
      tabBtns[m] = b;
      tabs.appendChild(b);
    });
    const snd = el('button', 'rw-snd');
    snd.type = 'button';
    snd.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 9h4l5-4v14l-5-4H4z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path class="rw-snd-on" d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path class="rw-snd-off" d="M17 9l5 6M22 9l-5 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><span></span>';
    snd.addEventListener('click', () => {
      localStorage.setItem('cs-egg-sound', soundOn() ? '0' : '1');
      render();
      if (soundOn()) shakeSound();
    });
    top.append(tabs, snd);
    const body = el('div', 'rw-body');
    const stage = el('div', 'rw-stage');
    const svg = wheelSvg(data);
    stage.appendChild(svg);
    const dBtns = {};
    [ 'n', 'e', 's', 'w', 'c' ].forEach(k => {
      const b = el('button', 'rw-d rw-d-' + k);
      b.type = 'button';
      b.dataset.d = k;
      b.append(el('span', 'rw-dn'), el('span', 'rw-de'));
      b.addEventListener('click', () => {
        if (mode !== 'explore') setMode('explore', false);
        sel = k;
        render();
        focusTitle();
      });
      dBtns[k] = b;
      stage.appendChild(b);
    });
    const panel = el('div', 'rw-panel');
    const kick = el('p', 'rw-k');
    const title = el('h6', 'rw-t');
    title.tabIndex = -1;
    const text = el('div', 'rw-x');
    const rattle = el('div', 'rw-rattle');
    const nav = el('div', 'rw-nav');
    const prev = el('button', 'rw-prev');
    prev.type = 'button';
    const dots = el('ol', 'rw-dots');
    const next = el('button', 'rw-next');
    next.type = 'button';
    nav.append(prev, dots, next);
    const status = el('p', 'sr');
    status.setAttribute('role', 'status');
    panel.append(kick, title, text, rattle, nav, status);
    body.append(stage, panel);
    root.append(head, top, body);
    const steps = () => data[mode] || [];
    const focusTitle = () => title.focus({
      preventScroll: true
    });
    const announce = msg => {
      status.textContent = '';
      setTimeout(() => {
        status.textContent = msg;
      }, 30);
    };
    const setMode = (m, focus) => {
      mode = m;
      idx = 0;
      shakes = 0;
      if (m !== 'explore') sel = null;
      render();
      if (focus) focusTitle();
    };
    root._mode = m => setMode(m, true);
    const go = d => {
      const n = steps().length;
      const cur = steps()[idx];
      if (d > 0 && cur && cur.goto) {
        setMode(cur.goto, true);
        return;
      }
      if (d > 0 && cur && cur.end) idx = 0; else idx = Math.max(0, Math.min(n - 1, idx + d));
      shakes = 0;
      render();
      focusTitle();
    };
    prev.addEventListener('click', () => go(-1));
    next.addEventListener('click', () => go(1));
    const row = (label, value, swatch) => {
      const d = el('div', 'rw-row');
      d.append(el('dt', null, label));
      const dd = el('dd', null, value);
      if (swatch) {
        const sw = el('span', 'rw-sw');
        sw.style.background = swatch;
        sw.setAttribute('aria-hidden', 'true');
        dd.prepend(sw);
      }
      d.appendChild(dd);
      return d;
    };
    const renderRattle = (ui, x) => {
      rattle.replaceChildren();
      const mk = (label, from) => {
        const r = el('div', 'rw-shk');
        r.appendChild(el('span', 'rw-shl', label));
        const ds = el('span', 'rw-sd');
        for (let i = 0; i < 4; i++) ds.appendChild(el('span', 'rw-s' + (shakes > from + i ? ' on' : '')));
        r.appendChild(ds);
        return r;
      };
      const ask = el('div', 'rw-ask');
      ask.append(el('span', 'rw-askl', ui.ask), el('p', null, x));
      const btn = el('button', 'rw-mar');
      btn.type = 'button';
      btn.innerHTML = '<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false"><circle cx="19" cy="19" r="11" fill="none" stroke="currentColor" stroke-width="2.6"/><path d="M27 27l13 13" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/><path d="M15 16h.01M21 14h.01M18 22h.01M23 20h.01" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>';
      btn.appendChild(el('span', null, ui.rattle));
      const phase = shakes < 4 ? 'open' : 'close';
      const n = shakes < 4 ? shakes : shakes - 4;
      btn.appendChild(el('span', 'rw-marc', fill(ui.shook, {
        n: Math.min(n, 4)
      })));
      btn.setAttribute('aria-label', ui.rattle + ', ' + (phase === 'open' ? ui.opening : ui.closing) + ', ' + fill(ui.shook, {
        n: Math.min(n, 4)
      }));
      btn.addEventListener('click', () => {
        if (shakes >= 8) shakes = 0;
        shakes++;
        shakeSound();
        if (navigator.vibrate) navigator.vibrate(18);
        btn.classList.remove('hit');
        void btn.offsetWidth;
        btn.classList.add('hit');
        renderRattle(ui, x);
        const nb = rattle.querySelector('.rw-mar');
        nb.focus();
        if (shakes === 4 || shakes === 8) announce(shakes === 4 ? ui.closing : '✓');
      });
      rattle.append(mk(ui.opening, 0), ask, mk(ui.closing, 4), btn);
      rattle.classList.toggle('done', shakes >= 8);
      rattle.classList.toggle('mid', shakes >= 4 && shakes < 8);
    };
    const render = () => {
      const L = lang();
      const ui = data.ui[L];
      head.textContent = ui.title;
      tabs.setAttribute('aria-label', ui.modes);
      for (const m in tabBtns) {
        tabBtns[m].textContent = ui[m];
        tabBtns[m].setAttribute('aria-pressed', String(m === mode));
      }
      snd.setAttribute('aria-pressed', String(soundOn()));
      snd.querySelector('span').textContent = ui.sound;
      snd.classList.toggle('on', soundOn());
      stage.setAttribute('aria-label', ui.wheel);
      stage.setAttribute('role', 'group');
      for (const k in dBtns) {
        const d = data.dirs[k][L];
        dBtns[k].querySelector('.rw-dn').textContent = d.name;
        dBtns[k].querySelector('.rw-de').textContent = d.el;
        dBtns[k].setAttribute('aria-pressed', String(mode === 'explore' && sel === k));
      }
      root.dataset.mode = mode;
      text.replaceChildren();
      rattle.replaceChildren();
      rattle.hidden = true;
      if (mode === 'explore') {
        nav.hidden = true;
        stage.dataset.hl = sel || 'all';
        stage.dataset.stone = '';
        if (!sel) {
          kick.textContent = ui.explore;
          title.textContent = ui.title;
          text.appendChild(el('p', 'rw-lead', ui.tap));
        } else {
          const d = data.dirs[sel][L];
          kick.textContent = d.el;
          title.textContent = d.name;
          if (sel === 'c') {
            text.appendChild(el('p', 'rw-lead', d.body));
            text.appendChild(el('p', 'rw-q', d.q));
          } else {
            const dl = el('dl', 'rw-dl');
            dl.append(row(ui.animal, d.animal), row(ui.body, d.body), row(ui.teach, d.teach), row(ui.altar, d.altar), row(ui.colour, d.colour, data.dirs[sel].sw), row(ui.pray, d.pray));
            text.appendChild(dl);
            const q = el('p', 'rw-q', d.q);
            q.prepend(el('span', 'rw-ql', ui.reflect));
            text.appendChild(q);
          }
        }
      } else {
        const list = steps();
        const st = list[idx];
        const t = st[L];
        nav.hidden = false;
        stage.dataset.hl = st.hl;
        stage.dataset.stone = mode === 'stone' ? st.stone : '';
        if (mode === 'stone') {
          const p = STONE[st.stone] || STONE.c;
          svg.querySelector('.rw-stone').style.transform = 'translate(' + p[0] + 'px,' + p[1] + 'px)';
        }
        kick.textContent = fill(ui.step, {
          a: idx + 1,
          b: list.length
        });
        title.textContent = t.t;
        if (st.shake) {
          rattle.hidden = false;
          renderRattle(ui, t.x);
        } else {
          text.appendChild(el('p', 'rw-lead', t.x));
        }
        prev.textContent = ui.prev;
        prev.disabled = idx === 0;
        next.textContent = st.goto ? ui.toClose : st.end ? ui.again : idx === 0 ? ui.start : ui.next;
        dots.replaceChildren();
        dots.setAttribute('aria-label', ui.progress);
        list.forEach((s, i) => {
          const li = el('li', i < idx ? 'past' : i === idx ? 'now' : '');
          if (i === idx) li.setAttribute('aria-current', 'step');
          li.appendChild(el('span', 'sr', String(i + 1)));
          dots.appendChild(li);
        });
      }
    };
    render();
    root.addEventListener('keydown', e => {
      if (mode === 'explore' || e.target.closest('input,textarea')) return;
      if (!e.target.closest('.rw-panel')) return;
      if (e.key === 'ArrowRight') {
        e.preventDefault();
        go(1);
      }
      if (e.key === 'ArrowLeft') {
        e.preventDefault();
        go(-1);
      }
    });
    new MutationObserver(render).observe(document.documentElement, {
      attributes: true,
      attributeFilter: [ 'lang' ]
    });
  };
  const boot = () => document.querySelectorAll('.rw').forEach(init);
  document.addEventListener('cs:unlocked', boot);
  boot();
  document.addEventListener('click', e => {
    const a = e.target.closest('.rw-go');
    if (!a) return;
    const root = document.getElementById('rueda-interactiva');
    if (!root || !root._mode) return;
    e.preventDefault();
    root.scrollIntoView({
      behavior: reduce.matches ? 'auto' : 'smooth',
      block: 'start'
    });
    root._mode(a.dataset.rw);
  });
})();