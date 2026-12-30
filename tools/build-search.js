// Build assets/search.json, the index behind the site search box.
// Run from the repository root after changing any page:  node tools/build-search.js
// Needs Node and Playwright (npm i -D playwright, or a global install). It opens every page
// in a headless browser, in English and in Spanish, and records each section's heading and text,
// so the index matches exactly what visitors read, including text drawn by scripts.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');

// pages to index; the portal's private content is encrypted and is never indexed
const PAGES = ['index.html', 'medicinas-ancestrales.html', 'ninos-santos.html', 'ayahuasca.html',
  'rape.html', 'kambo.html', 'recursos.html', 'dieta-del-perdon.html', 'portal.html', 'accesibilidad.html', 'practicas.html', 'preparacion-psilocibina.html', 'juegos.html', 'bano-de-limpieza.html', 'banos-de-plantas.html'];
const PORT = 8000 + Math.floor(Math.random() * 900);

function extract() {
  const main = document.querySelector('main') || document.body;
  document.querySelectorAll('.tl-on .dz-day[hidden]').forEach(d => d.hidden = false);
  const isOverview = /medicinas-ancestrales/.test(location.pathname);
  // the "other medicines" cards on each medicine page repeat the overview, so they are left out there
  const skip = el => el.closest('script,style,svg,template,noscript,[aria-hidden="true"],[hidden],.optlabel,form,dialog') || (!isOverview && el.closest('.mcards'));
  const clean = s => s.replace(/\s+/g, ' ').trim();
  const units = [];
  let cur = null;
  const anchorOf = el => {
    if (el.id && el.id !== 'main') return el.id;
    const a = el.parentElement && el.parentElement.closest('[id]');
    return a && a !== main && main.contains(a) ? a.id : '';
  };
  const title = clean((document.querySelector('h1') || {}).textContent || document.title);
  const walker = document.createTreeWalker(main, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
  for (let n = walker.currentNode; n; n = walker.nextNode()) {
    if (n.nodeType === 1) {
      if (/^H[1-4]$/.test(n.tagName) && !skip(n)) {
        cur = { h: clean(n.textContent), a: anchorOf(n), x: [] };
        units.push(cur);
      }
      continue;
    }
    if (!cur || skip(n.parentElement)) continue;
    if (n.parentElement.closest('h1,h2,h3,h4')) continue;
    const t = clean(n.textContent);
    if (t && n.parentElement.checkVisibility && !n.parentElement.checkVisibility()) continue;
    if (t) cur.x.push(t);
  }
  return { title, units: units.map(u => ({ h: u.h, a: u.a, x: u.x.join(' ').slice(0, 1600) })).filter(u => u.h && u.x) };
}

(async () => {
  const server = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 800));
  const browser = await chromium.launch();
  const out = { en: [], es: [] };
  try {
    for (const lang of ['en', 'es']) {
      const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
      await ctx.addInitScript(l => { try { localStorage.setItem('rv-lang', l); } catch (e) {} }, lang);
      const page = await ctx.newPage();
      for (const p of PAGES) {
        await page.goto(`http://127.0.0.1:${PORT}/${p}`, { waitUntil: 'load' });
        await page.waitForTimeout(250);
        const { title, units } = await page.evaluate(extract);
        for (const u of units) out[lang].push({ p, t: title, h: u.h, a: u.a, x: u.x });
      }
      await ctx.close();
    }
  } finally {
    await browser.close();
    server.kill();
  }
  out.en.push({ p: 'index.html', t: 'Conscientia', h: 'Weave the Network: a hidden game', a: 'teje-la-red', x: 'A hidden game about reciprocity (ayni): join seeds of light into one network. Play, game, secret, easter egg, weave, seeds.' });
  out.es.push({ p: 'index.html', t: 'Conscientia', h: 'Teje la Red: un juego escondido', a: 'teje-la-red', x: 'Un juego escondido sobre la reciprocidad (ayni): une semillas de luz en una sola red. Jugar, juego, secreto, sorpresa, tejer, semillas.' });
  out.en.push({ p: 'index.html', t: 'Conscientia', h: 'Breathe with the Moon: a breathing game', a: 'respira-con-la-luna', x: 'A guided breathing exercise: breathe in as the moon grows and out as it rests, eight breaths from new moon to full moon. Calm, box and relaxing rhythms. Breath, breathwork, meditation, calm, relax.' });
  out.es.push({ p: 'index.html', t: 'Conscientia', h: 'Respira con la Luna: un juego de respiración', a: 'respira-con-la-luna', x: 'Un ejercicio guiado de respiración: inhala mientras la luna crece y exhala mientras descansa, ocho respiraciones de luna nueva a luna llena. Ritmos calma, cuadrada y relajante. Respirar, respiración, meditación, calma, relajación.' });
  fs.writeFileSync('assets/search.json', JSON.stringify(out));
  console.log('assets/search.json:', out.en.length, 'EN sections,', out.es.length, 'ES sections');
})();
