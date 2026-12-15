const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const src = path.join(root, 'portal-content/psilocibina/psilocibina.txt');
const out = path.join(root, 'portal-content/files/psilocibina-es.pdf');
const lines = fs.readFileSync(src, 'utf8').split('\n').map(s => s.trim());
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const SMALL = new Set(['a', 'y', 'e', 'o', 'u', 'de', 'del', 'la', 'las', 'el', 'los', 'un', 'una', 'en', 'para', 'por', 'con', 'sobre']);
const tc = s => s.toLowerCase().split(' ').map((w, i) => i && SMALL.has(w) ? w : w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
const two = s => { const w = s.split(' '); if (w.length < 2) return esc(s); let c = Math.ceil(w.length / 2); while (c < w.length - 1 && SMALL.has(w[c - 1].toLowerCase())) c++; return esc(w.slice(0, c).join(' ')) + ' <span>' + esc(w.slice(c).join(' ')) + '</span>'; };

const S = 'fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"';
const I = {
  food: `<path d="M24 14c-6-5-16-2-16 9 0 9 7 17 16 17s16-8 16-17c0-11-10-14-16-9z" ${S}/><path d="M24 14c0-4 2-7 6-8" ${S}/>`,
  fast: `<circle cx="24" cy="26" r="15" ${S}/><path d="M24 17v9l6 4M19 6h10" ${S}/>`,
  sleep: `<path d="M38 30A16 16 0 1 1 22 9a13 13 0 0 0 16 21z" ${S}/>`,
  mind: `<path d="M24 39S8 30 8 19a8 8 0 0 1 16-3 8 8 0 0 1 16 3c0 11-16 20-16 20z" ${S}/>`,
  pill: `<rect x="8" y="17" width="32" height="14" rx="7" transform="rotate(-35 24 24)" ${S}/><path d="M19 17l10 14" ${S}/>`,
  heart2: `<circle cx="18" cy="24" r="9" ${S}/><circle cx="30" cy="24" r="9" ${S}/>`,
  move: `<path d="M10 38C10 20 22 9 40 8c0 18-11 30-29 30z" ${S}/><path d="M10 38l18-18" ${S}/>`,
  spirit: `<path d="M24 6l3.5 10.5L38 20l-10.5 3.5L24 34l-3.5-10.5L10 20l10.5-3.5z" ${S}/><path d="M36 34l1.5 4 4 1.5-4 1.5-1.5 4-1.5-4-4-1.5 4-1.5z" ${S}/>`,
  shield: `<path d="M24 5l15 6v11c0 10-6.5 17-15 21-8.5-4-15-11-15-21V11z" ${S}/><path d="M24 15v11M24 31v1" ${S}/>`,
  journal: `<path d="M12 36l3-10 17-17a3.5 3.5 0 0 1 5 5L20 31z" ${S}/><path d="M28 13l5 5M12 36h24" ${S}/>`,
  seed: `<path d="M24 42V22" ${S}/><path d="M24 26c-9 0-13-6-13-13 9 0 13 5 13 13zM24 22c0-8 5-13 14-13 0 8-5 13-14 13z" ${S}/>`,
  check: `<circle cx="24" cy="24" r="17" ${S}/><path d="M16 24.5l5.5 5.5L32.5 18" ${S}/>`,
  q: `<circle cx="24" cy="24" r="17" ${S}/><path d="M19 19a5 5 0 1 1 7 4.6c-1.3.6-2 1.6-2 3V28M24 33v.5" ${S}/>`,
  warn: `<path d="M24 7l18 32H6z" ${S}/><path d="M24 19v9M24 33v.5" ${S}/>`,
  scale: `<path d="M24 8v32M14 40h20M10 14h28" ${S}/><path d="M10 14l-5 11a5 5 0 0 0 10 0zM38 14l-5 11a5 5 0 0 0 10 0z" ${S}/>`,
  intro: `<path d="M8 38c0-12 7-22 16-30 9 8 16 18 16 30" ${S}/><path d="M24 8v34" ${S}/>`,
};
const SEC_ICONS = ['food', 'fast', 'sleep', 'mind', 'pill', 'heart2', 'move', 'spirit', 'shield', 'journal', 'seed'];
const svg = (k, c = '') => `<svg class="${c}" viewBox="0 0 48 48">${I[k]}</svg>`;

const title = lines[0], sub = lines[1];
const body = lines.slice(2);
const blocks = [];
let cur = null;
for (const l of body) {
  if (!l) continue;
  const num = l.match(/^(\d+)\. (.+)$/);
  if (l === 'Introducción') { cur = { kind: 'intro', h: l, items: [] }; blocks.push(cur); continue; }
  if (num) { cur = { kind: 'sec', n: +num[1], h: num[2], items: [] }; blocks.push(cur); continue; }
  if (l === 'AVISO MÉDICO, LEGAL Y DE RESPONSABILIDAD') { cur = { kind: 'legal', h: l, items: [] }; blocks.push(cur); continue; }
  if (l === 'Consideraciones de salud mental') { cur.items.push({ t: 'sub', s: l }); continue; }
  if (l.startsWith('* ')) { const last = cur.items[cur.items.length - 1]; if (last && last.t === 'ul') last.li.push(l.slice(2)); else cur.items.push({ t: 'ul', li: [l.slice(2)] }); continue; }
  if (/:$/.test(l)) { cur.items.push({ t: 'lbl', s: l }); continue; }
  if (l.startsWith('Importante:')) { cur.items.push({ t: 'imp', s: l }); continue; }
  cur.items.push({ t: 'p', s: l });
}

const render = (b) => {
  let h = '', inSub = false;
  for (const it of b.items) {
    if (it.t === 'p') h += `<p>${esc(it.s)}</p>`;
    else if (it.t === 'lbl') h += `<p class="lbl">${esc(it.s)}</p>`;
    else if (it.t === 'imp') h += `<div class="imp">${svg('warn')}<p><b>Importante:</b>${esc(it.s.slice(11))}</p></div>`;
    else if (it.t === 'sub') { h += `<div class="mh"><div class="mhh">${svg('mind')}<h3>${two(it.s)}</h3></div>`; inSub = true; }
    else if (it.t === 'ul') {
      const ic = b.n === 9 ? 'warn' : it.li.every(x => x.startsWith('¿')) ? 'q' : 'check';
      h += `<ul class="chips ${ic}${it.li.length > 5 || b.n === 9 ? '' : ''}">${it.li.map(x => `<li>${svg(ic)}<span>${esc(x)}</span></li>`).join('')}</ul>`;
    }
  }
  if (inSub) h += '</div>';
  return h;
};

let main = '';
for (const b of blocks) {
  if (b.kind === 'intro') {
    main += `<section class="intro">${svg('intro', 'iic')}<div><h2>${esc(b.h)}</h2>${render(b)}</div></section>`;
  } else if (b.kind === 'sec') {
    main += `<section class="sec${b.n === 9 ? ' safety' : ''}${b.n === 11 ? ' final' : ''}"><header><span class="med">${svg(SEC_ICONS[b.n - 1])}<b>${b.n}</b></span><h2>${two(b.h)}</h2></header>${render(b)}</section>`;
  } else {
    main += `<section class="legal"><header>${svg('scale', 'lic')}<h2>${two(tc(b.h))}</h2></header>${render(b)}</section>`;
  }
}

const toc = blocks.filter(b => b.kind === 'sec').map(b => `<li><span class="tn">${svg(SEC_ICONS[b.n - 1])}</span><b>${b.n}</b>${esc(b.h)}</li>`).join('');

const html = `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>${esc(tc(title))}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&display=swap">
<style>
@page{size:Letter;margin:16mm 16mm 18mm}
*{box-sizing:border-box}
body{margin:0;font:10.5pt/1.55 "DM Sans",sans-serif;color:#393D35;-webkit-print-color-adjust:exact;print-color-adjust:exact}
h1,h2,h3{font-family:Outfit,sans-serif;font-weight:600;margin:0;color:#393D35}
h2 span,h3 span,h1 span{color:#6A6E5A}
p{margin:0 0 6pt}
.cover{background:#393D35;color:#FAF8F3;border-radius:22pt 22pt 22pt 8pt;padding:26pt 28pt 24pt;margin-bottom:16pt;position:relative;overflow:hidden}
.cover .brand{font:9pt Georgia,serif;letter-spacing:.3em;color:#C9CDB0;margin-bottom:16pt}
.cover h1{color:#FAF8F3;font-size:27pt;line-height:1.1;max-width:78%}
.cover h1 span{color:#C9CDB0}
.cover .sub{font:500 13pt/1.4 Outfit,sans-serif;color:#E6E2D9;margin:10pt 0 0}
.cover svg.big{position:absolute;right:22pt;top:22pt;width:92pt;height:92pt;color:#6A6E5A}
.toc{list-style:none;margin:0 0 16pt;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:6pt 12pt}
.toc li{display:flex;align-items:center;gap:8pt;font:500 10pt Outfit,sans-serif;background:#F1EEE7;border-radius:12pt;padding:5pt 8pt}
.toc .tn{display:grid;place-items:center;width:22pt;height:22pt;border-radius:50%;background:#E6E2D9;color:#393D35;flex:none}
.toc .tn svg{width:13pt;height:13pt}
.toc b{color:#6A6E5A;width:12pt;text-align:right}
.intro{display:grid;grid-template-columns:auto 1fr;gap:14pt;background:#E6E2D9;border-radius:18pt 18pt 18pt 6pt;padding:16pt 18pt;margin-bottom:14pt;break-inside:avoid}
.intro .iic{width:40pt;height:40pt;padding:9pt;border-radius:50%;background:#FAF8F3}
.intro h2{font-size:15pt;margin-bottom:6pt}
.intro p:first-of-type{font:500 12pt/1.5 Outfit,sans-serif}
.sec{margin:0 0 14pt;padding:14pt 16pt 10pt;border:1pt solid #E6E2D9;border-radius:18pt 18pt 18pt 6pt;background:#FAF8F3}
.sec header{display:flex;align-items:center;gap:12pt;margin-bottom:9pt;break-after:avoid}
.med{position:relative;display:grid;place-items:center;width:42pt;height:42pt;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#393D35;color:#FAF8F3;flex:none}
.med svg{width:21pt;height:21pt}
.med b{position:absolute;top:-4pt;right:-5pt;display:grid;place-items:center;width:16pt;height:16pt;border-radius:50%;background:#FAF8F3;border:1pt solid #A5AA8C;color:#393D35;font:600 8.5pt Outfit,sans-serif}
.sec h2{font-size:15.5pt;line-height:1.2}
.sec > p:first-of-type{font:500 11.5pt/1.5 Outfit,sans-serif}
.lbl{font:700 9pt "DM Sans",sans-serif;letter-spacing:.06em;color:#4F5347;margin:8pt 0 5pt;text-transform:uppercase}
.chips{list-style:none;margin:0 0 8pt;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:5pt}
.chips li{display:flex;align-items:flex-start;gap:7pt;background:#F1EEE7;border-radius:10pt;padding:6pt 8pt;break-inside:avoid;font-size:10pt;line-height:1.4}
.chips svg{width:14pt;height:14pt;flex:none;margin-top:.5pt;color:#6A6E5A}
.chips.warn li{background:#F4EDE3}
.chips.warn svg{color:#7A5A3A}
.imp{display:flex;gap:9pt;align-items:flex-start;background:#E9EAE0;border-left:3pt solid #393D35;border-radius:6pt;padding:8pt 10pt;margin:6pt 0 6pt;break-inside:avoid}
.imp svg{width:16pt;height:16pt;flex:none;margin-top:1pt}
.imp p{margin:0}
.mh{margin:10pt 0 4pt;background:#393D35;color:#F1EEE7;border-radius:14pt;padding:12pt 14pt 8pt;break-inside:avoid}
.mhh{display:flex;align-items:center;gap:9pt;margin-bottom:6pt}
.mhh svg{width:20pt;height:20pt;color:#C9CDB0}
.mh h3{color:#FAF8F3;font-size:13pt}
.mh h3 span{color:#C9CDB0}
.safety{border-color:#D9C7AE;background:#FBF7F1}
.final{background:#E6E2D9;border:0}
.final > p:last-of-type{font:500 12pt/1.5 Outfit,sans-serif}
.legal{margin-top:6pt;background:#393D35;color:#E6E2D9;border-radius:18pt 18pt 18pt 6pt;padding:16pt 18pt 10pt;font-size:9.5pt;break-inside:avoid}
.legal header{display:flex;align-items:center;gap:10pt;margin-bottom:8pt}
.legal .lic{width:24pt;height:24pt;color:#C9CDB0}
.legal h2{color:#FAF8F3;font-size:13.5pt}
.legal h2 span{color:#C9CDB0}
</style></head><body>
<section class="cover"><div class="brand">CONSCIENTIA</div>${svg('seed', 'big')}<h1>${two(tc(title))}</h1><p class="sub">${esc(sub)}</p></section>
<ol class="toc">${toc}</ol>
${main}
</body></html>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.setContent(html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: out, format: 'Letter', printBackground: true, tagged: true, outline: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font:8pt Arial;color:#62665A;width:100%;padding:0 16mm;display:flex;justify-content:space-between"><span>Conscientia · Material para estudiantes</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
    margin: { top: '16mm', bottom: '18mm', left: '16mm', right: '16mm' } });
  if (process.argv[2]) fs.writeFileSync(process.argv[2], html);
  await b.close();
  console.log('written', out, fs.statSync(out).size);
})();
