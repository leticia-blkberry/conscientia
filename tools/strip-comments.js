const fs = require('fs');
const path = require('path');
const { minify } = require('terser');

const ROOT = process.argv[2] || '.';
const SKIP_DIRS = new Set(['.git', 'node_modules', 'tools', 'portal-content', 'content']);

function walk(dir, out) {
  for (const name of fs.readdirSync(dir)) {
    const p = path.join(dir, name);
    const st = fs.statSync(p);
    if (st.isDirectory()) { if (!SKIP_DIRS.has(name)) walk(p, out); }
    else if (/\.(html|css|js)$/.test(name)) out.push(p);
  }
  return out;
}

function stripCss(css) {
  let out = '', i = 0, q = null;
  while (i < css.length) {
    const c = css[i];
    if (q) { out += c; if (c === '\\') { out += css[i + 1] || ''; i += 2; continue; } if (c === q) q = null; i++; continue; }
    if (c === '"' || c === "'") { q = c; out += c; i++; continue; }
    if (c === '/' && css[i + 1] === '*') { const e = css.indexOf('*/', i + 2); i = e < 0 ? css.length : e + 2; continue; }
    out += c; i++;
  }
  return out.replace(/\n[ \t]*\n+/g, '\n');
}

async function stripJs(js) {
  const r = await minify(js, { compress: false, mangle: false, module: false, format: { comments: false, beautify: true, indent_level: 2, quote_style: 3 } });
  return r.code;
}

async function stripHtml(html) {
  html = html.replace(/<!--(?!\[if)[\s\S]*?-->/g, '');
  const parts = [];
  const re = /(<script\b[^>]*>)([\s\S]*?)(<\/script>)|(<style\b[^>]*>)([\s\S]*?)(<\/style>)/gi;
  let last = 0, m;
  while ((m = re.exec(html))) {
    parts.push(html.slice(last, m.index));
    if (m[1]) {
      const isJson = /type="application\/(ld\+)?json"/i.test(m[1]);
      const body = m[2].trim() && !isJson ? await stripJs(m[2]) : m[2];
      parts.push(m[1] + (m[2].trim() && !isJson ? body : m[2]) + m[3]);
    } else parts.push(m[4] + stripCss(m[5]) + m[6]);
    last = re.lastIndex;
  }
  parts.push(html.slice(last));
  return parts.join('');
}

(async () => {
  let changed = 0;
  for (const f of walk(ROOT, [])) {
    const src = fs.readFileSync(f, 'utf8');
    let out;
    if (f.endsWith('.css')) out = stripCss(src);
    else if (f.endsWith('.js')) out = await stripJs(src);
    else out = await stripHtml(src);
    if (out !== src) { fs.writeFileSync(f, out); changed++; }
  }
  console.log('comments removed; files changed:', changed);
})().catch(e => { console.error(e); process.exit(1); });
