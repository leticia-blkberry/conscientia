const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const SRC = path.join(root, 'portal-content/dieta/dieta-del-perdon.txt');
if (!fs.existsSync(SRC)) { console.log('template skipped: portal-content/dieta/ is not here'); process.exit(0); }
const lines = fs.readFileSync(SRC, 'utf8').split('\n').map(s => s.trim());
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const SMALL = new Set(['a', 'y', 'e', 'o', 'u', 'de', 'del', 'la', 'las', 'el', 'los', 'un', 'una', 'en', 'para', 'por', 'con']);
const tc = s => s.toLowerCase().split(' ').map((w, i) => i && SMALL.has(w) ? w : w.charAt(0).toUpperCase() + w.slice(1)).join(' ');

const daysStart = lines.findIndex(l => l === 'TU RECORRIDO DE 7 DÍAS');
const prepStart = lines.findIndex(l => l === 'PREPARACIÓN PARA TU CEREMONIA');
const days = [];
for (let i = daysStart; i < prepStart; i++) {
  const m = lines[i].match(/^(\S+) \| (.+)$/);
  if (m) days.push({ name: m[1], title: m[2], aff: lines[i + 2] });
}
if (days.length !== 7 || days.some(d => !d.aff || lines[lines.indexOf(d.aff) - 1] !== 'Afirmación:')) throw new Error('could not read the 7 days');
const steps = lines.slice(0, daysStart).filter(l => /^\d\. /.test(l));
const write21 = lines.find(l => l.startsWith('Escríbela 21 veces'));
const observe = lines.find(l => l.startsWith('Mientras escribes, observa'));
const safety = lines.find(l => l.startsWith('Importante:'));
const prepIntro = lines[prepStart + 1];
const ready = lines.slice(prepStart).filter(l => l.startsWith('* ')).map(l => l.slice(2));

const ICON = {
  leaf: '<path d="M10 38C10 20 22 9 40 8c0 18-11 30-29 30z"/><path d="M10 38l18-18"/>',
};
const svg = k => `<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">${ICON[k]}</svg>`;
const entry = n => `<div class="entry"><span class="num">${n}</span><div class="rl"></div><div class="rl"></div></div>`;
const foot = (p) => `<div class="foot"><span>La Dieta del Perdón · Plantilla para escribir</span><span>Conscientia</span></div>`;

let pages = '';
pages += `<section class="page cover">
  <div class="mark">${svg('leaf')}</div>
  <p class="kicker">Plantilla para escribir</p>
  <h1>La Dieta <span>del Perdón</span></h1>
  <p class="sub">${esc(lines[1])}</p>
  <div class="fields"><label>Nombre<span></span></label><label>Fecha de inicio<span></span></label><label>Fecha de tu ceremonia<span></span></label></div>
  <ol class="steps">${steps.map(s => `<li><b>${esc(s.slice(0, 1))}</b>${esc(s.slice(3))}</li>`).join('')}</ol>
  <div class="week">${days.map((d, i) => `<div><b>${i + 1}</b><span>${esc(tc(d.name))}</span><i class="box"></i></div>`).join('')}</div>
  <p class="safe">${esc(safety)}</p>
  ${foot()}
</section>`;

days.forEach((d, i) => {
  pages += `<section class="page">
  <header class="dh"><span class="pill">Día ${i + 1} de 7</span><span class="dname">${esc(tc(d.name))}</span><span class="date">Fecha <i></i></span></header>
  <h2>${esc(tc(d.title))}</h2>
  <div class="aff"><p class="lbl">Afirmación:</p><blockquote>${esc(d.aff)}</blockquote></div>
  <p class="how">${esc(write21)}</p>
  <div class="entries">${Array.from({ length: 11 }, (_, k) => entry(k + 1)).join('')}</div>
  ${foot()}
</section>
<section class="page">
  <header class="dh small"><span class="pill">Día ${i + 1} de 7</span><span class="dname">${esc(tc(d.name))} · ${esc(tc(d.title))}</span></header>
  <div class="entries">${Array.from({ length: 10 }, (_, k) => entry(k + 12)).join('')}</div>
  <div class="notes"><p class="nh">Lo que observé hoy</p><p class="np">${esc(observe)}</p>${'<div class="rl"></div>'.repeat(6)}</div>
  ${foot()}
</section>`;
});

pages += `<section class="page">
  <header class="dh"><span class="pill">Antes de tu ceremonia</span></header>
  <h2>${esc(tc(lines[prepStart]))}</h2>
  <p class="how">${esc(prepIntro)}</p>
  <div class="ready">${ready.map(r => `<div class="ri"><p>${esc(r)}</p><div class="rl"></div><div class="rl"></div></div>`).join('')}</div>
  ${foot()}
</section>`;

const html = `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>La Dieta del Perdón · Plantilla para escribir</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&display=swap">
<style>
@page{size:Letter;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:"DM Sans",sans-serif;color:#393D35;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{position:relative;width:8.5in;height:11in;padding:.6in .7in .75in;page-break-after:always;overflow:hidden;background:#FAF8F3}
.page:last-child{page-break-after:auto}
h1,h2{font-family:Outfit,sans-serif;font-weight:600;margin:0}
.foot{position:absolute;left:.7in;right:.7in;bottom:.4in;display:flex;justify-content:space-between;font-size:8.5pt;color:#777B68;border-top:1px solid #D9D5CB;padding-top:6px}
.cover{background:#FAF8F3}
.cover .mark{width:64px;height:64px;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#393D35;color:#FAF8F3;display:grid;place-items:center}
.cover .mark svg{width:30px;height:30px}
.kicker{margin:22px 0 4px;font:600 10pt "DM Sans";letter-spacing:.14em;text-transform:uppercase;color:#777B68}
.cover h1{font-size:40pt;line-height:1.05}
.cover h1 span{color:#6A6E5A}
.sub{font:500 14pt/1.4 Outfit;margin:10px 0 24px;color:#4F5347}
.fields{display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-bottom:26px}
.fields label{font-size:9pt;font-weight:700;color:#4F5347}
.fields span{display:block;height:30px;border-bottom:1.5px solid #AAA99A}
.steps{list-style:none;margin:0 0 24px;padding:0;display:grid;gap:9px}
.steps li{display:flex;align-items:center;gap:12px;background:#E6E2D9;border-radius:16px 16px 16px 6px;padding:10px 14px;font:500 12pt Outfit}
.steps b{display:grid;place-items:center;width:28px;height:28px;border-radius:50%;background:#393D35;color:#FAF8F3;font:600 11pt Outfit;flex:none}
.week{display:grid;grid-template-columns:repeat(7,1fr);gap:8px;margin-bottom:22px}
.week div{display:flex;flex-direction:column;align-items:center;gap:6px;border:1px solid #D9D5CB;border-radius:16px;padding:10px 4px;background:#fff}
.week b{font:600 15pt Outfit;color:#6A6E5A}
.week span{font-size:8.5pt;font-weight:700}
.week .box{width:18px;height:18px;border:1.5px solid #777B68;border-radius:5px}
.safe{font-size:9.5pt;line-height:1.5;color:#4F5347;background:#F1EEE7;border-left:4px solid #A5AA8C;border-radius:8px;padding:10px 14px;margin:0}
.dh{display:flex;align-items:center;gap:12px;margin-bottom:10px}
.dh.small{margin-bottom:18px}
.pill{background:#393D35;color:#FAF8F3;border-radius:999px;padding:5px 12px;font:600 9pt "DM Sans";letter-spacing:.06em}
.dname{font:600 12pt Outfit;color:#6A6E5A}
.date{margin-left:auto;font-size:9pt;font-weight:700;color:#4F5347;display:flex;align-items:flex-end;gap:6px}
.date i{display:block;width:1.6in;border-bottom:1.5px solid #AAA99A;height:16px}
h2{font-size:21pt;margin:2px 0 12px}
.aff{background:#E9EAE0;border-radius:18px;padding:12px 18px 14px;margin-bottom:10px}
.lbl{margin:0 0 3px;font:700 8.5pt "DM Sans";letter-spacing:.08em;color:#4F5347}
blockquote{margin:0;font:italic 13pt/1.45 Georgia,serif}
.how{font-size:10pt;color:#4F5347;margin:0 0 10px}
.entries{display:grid;gap:4px}
.entry{display:grid;grid-template-columns:26px 1fr;column-gap:8px}
.entry .num{grid-row:span 2;align-self:end;font:600 9pt Outfit;color:#A5AA8C;text-align:right;padding-bottom:3px}
.rl{height:.29in;border-bottom:1px solid #C9C5B9}
.notes{margin-top:18px;background:#F1EEE7;border-radius:18px;padding:14px 18px}
.nh{margin:0;font:600 13pt Outfit}
.np{margin:2px 0 4px;font-size:9.5pt;color:#4F5347}
.ready{display:grid;gap:10px}
.ri p{margin:0 0 0;font:italic 11.5pt Georgia,serif;color:#393D35}
.ri .rl{height:.28in}
</style></head><body>${pages}</body></html>`;

(async () => {
  const dir = path.join(root, 'portal-content/files');
  if (!fs.existsSync(path.join(root, 'portal-content'))) { console.log('template skipped: portal-content/ is not here'); return; }
  fs.mkdirSync(dir, { recursive: true });
  const out = path.join(dir, 'plantilla-es.pdf');
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.setContent(html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: out, format: 'Letter', printBackground: true, preferCSSPageSize: true });
  if (process.argv[2]) fs.writeFileSync(process.argv[2], html);
  await b.close();
  console.log('template written', out, fs.statSync(out).size);
})();
