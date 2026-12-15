"""Build hero-options.html (two hero concepts for review) from recursos.html as the page shell."""
import re, json, sys
root = sys.argv[1] if len(sys.argv) > 1 else "."
t = open(root + '/recursos.html', encoding='utf-8').read()
head_end = t.index('</head>')
m0 = t.index('<main id="main" tabindex="-1">') + len('<main id="main" tabindex="-1">')
m1 = t.index('</main>')

CSS = r'''<style>
/* ---- review chrome ---- */
.optlabel{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;padding:22px max(5vw,16px) 14px;background:var(--card);border-bottom:1px solid var(--line)}
.optlabel b{font:600 13px "DM Sans",sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--ink)}
.optlabel span{font-size:15px;color:var(--soft);max-width:70ch}
.optsep{height:56px;background:var(--bg)}

/* ---- shared ---- */
.hx-btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
.hx-pause{position:absolute;z-index:3;display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 16px;border:0;border-radius:999px;font:600 14px "DM Sans",sans-serif;cursor:pointer;box-shadow:var(--shadow-sm)}
.hx-pause svg{width:16px;height:16px}
.hx-pause .i-play,.hx-pause.paused .i-pause{display:none}
.hx-pause.paused .i-play{display:inline}
.hx-pause:focus-visible{outline:3px solid #FAF8F3;outline-offset:3px;box-shadow:0 0 0 6px #393D35}
.hx-eyebrow{display:inline-flex;align-items:center;gap:10px;font:600 13px "DM Sans",sans-serif;letter-spacing:.16em;text-transform:uppercase}
.hx-eyebrow svg{width:20px;height:20px}

/* ================= OPTION A — Bosque inmersivo ================= */
.hxa{position:relative;isolation:isolate;min-height:min(88vh,820px);display:flex;align-items:flex-end;overflow:hidden;background:#2B2E27 url(assets/video/forest.jpg) center/cover;color:#FAF8F3}
.hxa video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2}
.hxa::before{content:"";position:absolute;inset:0;z-index:-1;
  background:linear-gradient(180deg,rgb(38 41 34 / .55) 0%,rgb(38 41 34 / .62) 35%,rgb(38 41 34 / .82) 70%,rgb(33 36 30 / .95) 100%),
             linear-gradient(90deg,rgb(38 41 34 / .55) 0%,rgb(38 41 34 / .15) 60%,transparent 100%)}
.hxa .emb{position:absolute;right:max(5vw,16px);top:50%;width:min(36vw,440px);aspect-ratio:1;translate:0 -58%;color:#FAF8F3;opacity:.16;z-index:-1;animation:hxspin 160s linear infinite}
@keyframes hxspin{to{rotate:360deg}}
.hxa .in{width:100%;max-width:1200px;margin:0 auto;padding:120px max(5vw,16px) 40px}
.hxa .hx-eyebrow{color:#E6E2D9}
.hxa h1{font-size:clamp(40px,6.6vw,88px);font-weight:500;color:#FAF8F3;max-width:14ch;margin:18px 0 20px;text-shadow:0 2px 24px rgb(0 0 0 / .25)}
.hxa h1 em{font-style:normal;color:#E6E2D9;font-weight:400}
.hxa p.lede{font-size:clamp(17px,1.6vw,20px);line-height:1.6;max-width:56ch;color:#F1EEE7;margin:0}
.hxa .btn{background:#FAF8F3;color:#393D35}
.hxa .btn:hover{background:#fff}
.hxa .btn.ghost{background:transparent;color:#FAF8F3;box-shadow:inset 0 0 0 2px rgb(250 248 243 / .85)}
.hxa .btn.ghost:hover{background:rgb(250 248 243 / .12)}
.hxa .btn:focus-visible{outline:3px solid #FAF8F3;outline-offset:3px}
.hxa .strip{display:flex;flex-wrap:wrap;gap:10px 28px;margin-top:44px;padding-top:22px;border-top:1px solid rgb(250 248 243 / .28);font-size:15px;color:#E6E2D9}
.hxa .strip span{display:inline-flex;align-items:center;gap:10px}
.hxa .strip i{width:8px;height:8px;border-radius:50%;background:#A5AA8C;box-shadow:0 0 0 4px rgb(165 170 140 / .25)}
.hxa .hx-pause{right:max(5vw,16px);top:22px;background:rgb(250 248 243 / .92);color:#393D35}

/* ================= OPTION B — Tierra y raíz (editorial) ================= */
.hxb{position:relative;overflow:hidden;background:#FAF8F3;color:var(--ink)}
.hxb::before{content:"";position:absolute;left:-12vw;bottom:-28vw;width:58vw;height:58vw;border-radius:50%;background:#E6E2D9;z-index:0}
.hxb .in{position:relative;z-index:1;max-width:1200px;margin:0 auto;padding:clamp(48px,7vw,96px) max(5vw,16px);display:grid;grid-template-columns:1.05fr .95fr;gap:clamp(32px,5vw,72px);align-items:center}
.hxb .hx-eyebrow{color:#55594C}
.hxb .hx-eyebrow svg{color:#393D35}
.hxb h1{font-size:clamp(40px,5.4vw,76px);font-weight:500;max-width:13ch;margin:18px 0 22px;color:#393D35}
.hxb h1 .u{position:relative;white-space:nowrap}
.hxb h1 .u svg{position:absolute;left:-2%;bottom:-.14em;width:104%;height:.32em;color:#A5AA8C;z-index:-1;overflow:visible}
.hxb p.lede{font-size:clamp(17px,1.5vw,19px);line-height:1.65;max-width:50ch;color:#4F5347;margin:0}
.hxb .facts{display:grid;grid-template-columns:repeat(3,auto);justify-content:start;gap:0;margin:40px 0 0;padding:0;list-style:none}
.hxb .facts li{padding:0 26px;border-left:1px solid #C2BEB3;font-size:14px;line-height:1.4;color:#4F5347}
.hxb .facts li:first-child{padding-left:0;border-left:0}
.hxb .facts b{display:block;font:500 22px Outfit,sans-serif;color:#393D35;margin-bottom:4px}
.hxb .art{position:relative;justify-self:center;width:min(100%,480px)}
.hxb .arch{position:relative;aspect-ratio:4/5;border-radius:999px 999px 28px 28px;overflow:hidden;background:#777B68 url(assets/video/forest.jpg) center/cover;box-shadow:var(--shadow-lg)}
.hxb .arch video{width:100%;height:100%;object-fit:cover;display:block}
.hxb .ring{position:absolute;inset:-18px -18px auto auto;width:calc(100% + 36px);aspect-ratio:4/5;border:1.5px solid #AAA99A;border-radius:999px 999px 36px 36px;translate:22px -22px;z-index:-1}
.hxb .blob{position:absolute;left:-14%;bottom:8%;width:46%;aspect-ratio:1;background:#A5AA8C;border-radius:62% 38% 54% 46% / 48% 56% 44% 52%;z-index:-1}
.hxb .seal{position:absolute;left:-30px;top:16%;width:112px;height:112px;border-radius:50%;background:#393D35;color:#FAF8F3;display:grid;place-items:center;box-shadow:var(--shadow-md)}
.hxb .seal svg.e{width:46px;height:46px}
.hxb .seal svg.t{position:absolute;inset:0;width:100%;height:100%;animation:hxspin 60s linear infinite}
.hxb .seal text{font:600 9.5px "DM Sans",sans-serif;letter-spacing:.26em;fill:#E6E2D9;text-transform:uppercase}
.hxb .note{position:absolute;right:-18px;bottom:28px;max-width:230px;padding:14px 16px;border-radius:18px;background:#FAF8F3;box-shadow:var(--shadow-md);font-size:14px;line-height:1.45;color:#393D35}
.hxb .note b{display:flex;align-items:center;gap:8px;font:600 12px "DM Sans",sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#55594C;margin-bottom:4px}
.hxb .note b i{width:10px;height:10px;border-radius:50%;background:#393D35;box-shadow:inset -3px 0 0 #D9D5CB}
.hxb .hx-pause{left:16px;bottom:16px;background:rgb(57 61 53 / .86);color:#FAF8F3}
.hxb .roots{position:absolute;left:0;right:0;bottom:0;height:90px;z-index:0;color:#C2BEB3;pointer-events:none}

@media (max-width:900px){
  .hxb .in{grid-template-columns:1fr}
  .hxb .art{width:min(86%,420px);margin-top:8px}
  .hxb .seal{left:-18px;width:92px;height:92px}
  .hxb .note{right:-8px}
  .hxa .emb{top:22%;width:70vw;opacity:.12}
}
@media (max-width:560px){
  .hxb .facts{grid-template-columns:1fr;gap:14px}
  .hxb .facts li{padding:0;border:0}
  .hxa{min-height:auto}
  .hxa .in{padding-top:110px}
  .hxb h1 .u{white-space:normal}
}
@media (prefers-reduced-motion:reduce){.hxa .emb,.hxb .seal svg.t{animation:none}}
</style>
'''

PAUSE = ('<button type="button" class="hx-pause" data-vid="{v}">'
  '<svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14M16 5v14" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>'
  '<svg class="i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>'
  '<span data-i18n="vidPause">Pause video</span></button>')
VID = '<video id="{v}" muted loop playsinline preload="metadata" poster="assets/video/forest.jpg" aria-hidden="true" tabindex="-1"><source src="assets/video/forest.mp4" type="video/mp4"></video>'
EMB = '<svg class="{c}" aria-hidden="true" focusable="false"><use href="#cs"/></svg>'

BODY = f'''
<div class="optlabel"><b data-i18n="hoA">Option A · Immersive forest</b><span data-i18n="hoAd">Full-width video with a deep moss gradient, the emblem turning slowly in the canopy, and a quiet info strip. Cinematic and contemplative.</span></div>
<section class="hxa" aria-labelledby="hxaH">
  {VID.format(v="vA")}
  {EMB.format(c="emb")}
  {PAUSE.format(v="vA")}
  <div class="in">
    <span class="hx-eyebrow"><svg aria-hidden="true"><use href="#cs"/></svg><span data-i18n="hEye">International network · since the roots</span></span>
    <h1 id="hxaH"><span data-i18n="hA1">Remember</span> <em data-i18n="hA2">what the forest knows</em></h1>
    <p class="lede" data-i18n="lede">Conscientia connects keepers, learners and communities across the world to share the wisdom of our ancestors, with respect, reciprocity and care for each other's spiritual path.</p>
    <div class="hx-btns"><a class="btn" href="index.html#join" data-i18n="ctaJoin">Join the network</a><a class="btn ghost" href="index.html#library" data-i18n="ctaExplore">Explore knowledge</a></div>
    <div class="strip"><span><i></i><span data-i18n="s1">Online circles every new and full moon</span></span><span><i></i><span data-i18n="s2">In Spanish and English</span></span><span><i></i><span data-i18n="s3">Free membership, guided by elders</span></span></div>
  </div>
</section>

<div class="optsep" aria-hidden="true"></div>

<div class="optlabel"><b data-i18n="hoB">Option B · Earth and root</b><span data-i18n="hoBd">Editorial split on off-white: the video framed in an organic arch, a sage stone shape, a turning seal and a moon note. Warm, crafted and calm.</span></div>
<section class="hxb" aria-labelledby="hxbH">
  <div class="in">
    <div>
      <span class="hx-eyebrow"><svg aria-hidden="true"><use href="#cs"/></svg><span data-i18n="hEye">International network · since the roots</span></span>
      <h1 id="hxbH"><span data-i18n="hB1">Ancestral knowledge,</span> <span class="u"><span data-i18n="hB2">shared with care</span><svg viewBox="0 0 300 20" preserveAspectRatio="none" aria-hidden="true"><path d="M3 14C60 4 120 18 180 9s90-2 117 3" fill="none" stroke="currentColor" stroke-width="7" stroke-linecap="round"/></svg></span></h1>
      <p class="lede" data-i18n="lede">Conscientia connects keepers, learners and communities across the world to share the wisdom of our ancestors, with respect, reciprocity and care for each other's spiritual path.</p>
      <div class="hx-btns"><a class="btn" href="index.html#join" data-i18n="ctaJoin">Join the network</a><a class="btn ghost" href="index.html#library" data-i18n="ctaExplore">Explore knowledge</a></div>
      <ul class="facts">
        <li><b data-i18n="f1b">Circles</b><span data-i18n="f1">each new and full moon</span></li>
        <li><b data-i18n="f2b">ES · EN</b><span data-i18n="f2">two languages, one path</span></li>
        <li><b data-i18n="f3b">Free</b><span data-i18n="f3">guided by elders</span></li>
      </ul>
    </div>
    <div class="art">
      <span class="blob" aria-hidden="true"></span>
      <span class="ring" aria-hidden="true"></span>
      <div class="arch">{VID.format(v="vB")}{PAUSE.format(v="vB")}</div>
      <div class="seal" aria-hidden="true">
        <svg class="t" viewBox="0 0 112 112"><defs><path id="sealp" d="M56 56m-43 0a43 43 0 1 1 86 0a43 43 0 1 1-86 0"/></defs><text><textPath href="#sealp" data-i18n="seal">conscientia · ancestral knowledge ·</textPath></text></svg>
        <svg class="e"><use href="#cs"/></svg>
      </div>
      <p class="note"><b><i></i><span data-i18n="nH">Next circle</span></b><span data-i18n="nP">We gather online at every new and full moon.</span></p>
    </div>
  </div>
  <svg class="roots" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70C180 40 260 88 420 60s240-50 360-18 220 40 340 10 230-30 320-2" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M0 84c220-20 380 6 560-10s300-34 480-8 280 18 400-6" fill="none" stroke="currentColor" stroke-width="1"/></svg>
</section>
<div class="optsep" aria-hidden="true"></div>
'''

ES = {
 'hoA':'Opción A · Bosque inmersivo',
 'hoAd':'Video a todo lo ancho con un degradado musgo profundo, el emblema girando lento entre las copas y una franja de información discreta. Cinematográfica y contemplativa.',
 'hoB':'Opción B · Tierra y raíz',
 'hoBd':'Composición editorial sobre blanco hueso: el video enmarcado en un arco orgánico, una forma de piedra salvia, un sello que gira y una nota lunar. Cálida, artesanal y serena.',
 'hEye':'Red internacional · desde las raíces',
 'hA1':'Recuerda','hA2':'lo que el bosque sabe',
 'hB1':'Conocimiento ancestral,','hB2':'compartido con cuidado',
 's1':'Círculos en línea cada luna nueva y llena','s2':'En español e inglés','s3':'Membresía gratuita, guiada por los mayores',
 'f1b':'Círculos','f1':'cada luna nueva y llena','f2b':'ES · EN','f2':'dos idiomas, un camino','f3b':'Gratis','f3':'guiada por los mayores',
 'seal':'conscientia · conocimiento ancestral ·',
 'nH':'Próximo círculo','nP':'Nos reunimos en línea cada luna nueva y llena.',
 'vidPause':'Pausar video','vidPlay':'Reproducir video',
 'lede':'Conscientia conecta a guardianes, aprendices y comunidades de todo el mundo para compartir la sabiduría de nuestros ancestros, con respeto, reciprocidad y cuidado por el camino espiritual de cada quien.',
 'ctaJoin':'Únete a la red','ctaExplore':'Explora el conocimiento',
}
# reuse the real home-page translations for the shared strings when present
idx = open(root + '/index.html', encoding='utf-8').read()
for k in ('lede','ctaJoin','ctaExplore','vidPause','vidPlay'):
    mm = re.search(r'\b' + k + r':"((?:[^"\\]|\\.)*)"', idx) or re.search(r'\b' + k + r":'((?:[^'\\]|\\.)*)'", idx)
    if mm: ES[k] = mm.group(1)

JS = r'''<script>
(function(){
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  window.csI18n&&csI18n.extend(%s);
  function label(b,v){var s=b.querySelector('span');var en=v.paused?'Play video':'Pause video';var k=v.paused?'vidPlay':'vidPause';s.setAttribute('data-i18n',k);s.textContent=(window.csI18n&&csI18n.lang()==='es')?(%s[k]):en;b.classList.toggle('paused',v.paused)}
  document.querySelectorAll('.hx-pause').forEach(function(b){
    var v=document.getElementById(b.dataset.vid);
    if(!reduce){var p=v.play();p&&p.catch(function(){label(b,v)})}
    label(b,v);
    v.addEventListener('play',function(){label(b,v)});v.addEventListener('pause',function(){label(b,v)});
    b.addEventListener('click',function(){v.paused?v.play():v.pause()});
    window.csI18n&&csI18n.onChange&&csI18n.onChange(function(){label(b,v)});
  });
})();
</script>
''' % (json.dumps(ES, ensure_ascii=False), json.dumps({'vidPlay':ES['vidPlay'],'vidPause':ES['vidPause']}, ensure_ascii=False))

out = t[:head_end] + CSS + t[head_end:m0] + BODY + t[m1:]
out = re.sub(r'<title>[^<]*</title>', '<title>Hero options · Conscientia</title>', out, 1)
out = re.sub(r'data-title-en="[^"]*" data-title-es="[^"]*"', 'data-title-en="Hero options · Conscientia" data-title-es="Opciones de portada · Conscientia"', out, 1)
out = out.replace('<head>', '<head>\n<meta name="robots" content="noindex">', 1)
out = out.replace('<script src="assets/nav.js"></script>', '<script src="assets/nav.js"></script>\n' + JS, 1)
open(root + '/hero-options.html', 'w', encoding='utf-8').write(out)
print('ok', len(out))
