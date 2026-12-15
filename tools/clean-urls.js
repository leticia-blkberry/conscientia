const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const pages = fs.readdirSync(root).filter(f => f.endsWith('.html'));
const names = new Set(pages.map(f => f.slice(0, -5)));
const clean = (file, frag) => (file === 'index' ? './' : file) + (frag || '');
const re = /(href|action)=(["'])([a-z0-9-]+)\.html(#[^"']*)?\2/g;
const reJs = /(["'])([a-z0-9-]+)\.html(#[^"']*)?\1/g;

let changed = 0;
for (const f of pages) {
  const p = path.join(root, f);
  const src = fs.readFileSync(p, 'utf8');
  let out = src.replace(re, (m, attr, q, file, frag) => names.has(file) ? `${attr}=${q}${clean(file, frag)}${q}` : m);
  out = out.replace(/<script\b[^>]*>[\s\S]*?<\/script>/g, s => s.replace(reJs, (m, q, file, frag) => names.has(file) ? q + clean(file, frag) + q : m));
  if (out !== src) { fs.writeFileSync(p, out); changed++; }
}
for (const f of ['assets/search.json', 'assets/nav.js', 'assets/search.js', 'assets/portal.js', 'assets/i18n.js']) {
  const p = path.join(root, f);
  if (!fs.existsSync(p)) continue;
  const src = fs.readFileSync(p, 'utf8');
  const out = src.replace(reJs, (m, q, file, frag) => names.has(file) ? q + clean(file, frag) + q : m);
  if (out !== src) { fs.writeFileSync(p, out); changed++; }
}
console.log('clean urls; files changed:', changed);
