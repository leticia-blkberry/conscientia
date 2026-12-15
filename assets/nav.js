/* Shared header behaviour for every page: hamburger menu, dropdown menus,
   the current page or section, and old #medicinas links. */
{
  const $ = id => document.getElementById(id);
  const nav = document.querySelector('nav'), mb = $('menuBtn');
  const dds = [...document.querySelectorAll('nav .dd')];
  const btnOf = dd => dd.querySelector('.ddbtn');

  const setDd = (dd, o) => { dd.classList.toggle('open', o); btnOf(dd).setAttribute('aria-expanded', String(o)); };
  const closeDds = except => dds.forEach(dd => dd !== except && setDd(dd, false));
  const setMenu = o => { nav.classList.toggle('open', o); mb.setAttribute('aria-expanded', String(o)); if (!o) closeDds(); };

  mb.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
  $('navlinks').addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
  for (const dd of dds) btnOf(dd).addEventListener('click', e => {
    e.stopPropagation(); closeDds(dd); setDd(dd, !dd.classList.contains('open'));
  });

  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    const open = dds.find(dd => dd.classList.contains('open'));
    if (open) { setDd(open, false); btnOf(open).focus(); }
    else if (nav.classList.contains('open')) { setMenu(false); mb.focus(); }
  });
  document.addEventListener('click', e => {
    for (const dd of dds) if (dd.classList.contains('open') && !dd.contains(e.target)) setDd(dd, false);
    if (nav.classList.contains('open') && !nav.contains(e.target)) setMenu(false);
  });
  const mq = matchMedia('(min-width:1131px)');
  if (mq.addEventListener) mq.addEventListener('change', () => setMenu(false));

  /* mark the current page */
  const here = location.pathname.split('/').pop() || 'index.html';
  for (const a of document.querySelectorAll('#navlinks a, .topbar a[href]')) {
    if (a.getAttribute('href') !== here) continue;
    a.setAttribute('aria-current', 'page');
    const dd = a.closest('.dd'); if (dd) btnOf(dd).classList.add('current');
  }

  /* on the home page, mark the section being read */
  const spy = [...document.querySelectorAll('#navlinks a[href^="#"]')]
    .map(a => ({ a, s: document.getElementById(a.getAttribute('href').slice(1)) })).filter(x => x.s);
  if (spy.length && 'IntersectionObserver' in window) {
    const mark = id => {
      for (const { a, s } of spy) {
        const on = s.id === id;
        a.classList.toggle('here', on);
        if (on) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
      }
      for (const dd of dds) btnOf(dd).classList.toggle('here', !!dd.querySelector('a.here'));
    };
    const io = new IntersectionObserver(es => {
      const vis = es.filter(e => e.isIntersecting).sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
      if (vis) mark(vis.target.id);
    }, { rootMargin: '-35% 0px -55% 0px', threshold: [0, .25, .5, 1] });
    for (const { s } of spy) io.observe(s);
    const top = document.getElementById('top');
    if (top) new IntersectionObserver(es => { if (es[0].isIntersecting) mark(''); }, { rootMargin: '-35% 0px -55% 0px' }).observe(top);
  }

  /* links shared before the medicines had their own pages */
  const OLD = { 'medicinas': 'medicinas-ancestrales.html', 'medicinas-ninos-santos': 'ninos-santos.html', 'medicinas-ayahuasca': 'ayahuasca.html', 'medicinas-rape': 'rape.html', 'medicinas-kambo': 'kambo.html' };
  const h = location.hash.slice(1);
  if (h in OLD) location.replace(OLD[h]);
}
