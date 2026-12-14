/* Shared header behaviour for every page: hamburger menu, the
   Medicinas Ancestrales dropdown, and old #medicinas links. */
{
  const $ = id => document.getElementById(id);
  const nav = document.querySelector('nav'), mb = $('menuBtn');
  const dd = $('medDd'), mbtn = $('medBtn');

  const setDd = o => { if (!dd) return; dd.classList.toggle('open', o); mbtn.setAttribute('aria-expanded', String(o)); };
  const setMenu = o => { nav.classList.toggle('open', o); mb.setAttribute('aria-expanded', String(o)); if (!o) setDd(false); };

  mb.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
  $('navlinks').addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
  if (mbtn) mbtn.addEventListener('click', e => { e.stopPropagation(); setDd(!dd.classList.contains('open')); });

  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    if (dd && dd.classList.contains('open')) { setDd(false); mbtn.focus(); }
    else if (nav.classList.contains('open')) { setMenu(false); mb.focus(); }
  });
  document.addEventListener('click', e => {
    if (dd && dd.classList.contains('open') && !dd.contains(e.target)) setDd(false);
    if (nav.classList.contains('open') && !nav.contains(e.target)) setMenu(false);
  });
  const mq = matchMedia('(min-width:1181px)');
  if (mq.addEventListener) mq.addEventListener('change', () => setMenu(false));

  /* mark the current page in the dropdown */
  const here = location.pathname.split('/').pop() || 'index.html';
  for (const a of document.querySelectorAll('#medMenu a')) {
    if (a.getAttribute('href') === here) { a.setAttribute('aria-current', 'page'); mbtn && mbtn.classList.add('current'); }
  }

  /* links shared before the medicines had their own pages */
  const OLD = { 'medicinas': 'medicinas-ancestrales.html', 'medicinas-ninos-santos': 'ninos-santos.html', 'medicinas-ayahuasca': 'ayahuasca.html', 'medicinas-rape': 'rape.html', 'medicinas-kambo': 'kambo.html' };
  const h = location.hash.slice(1);
  if (h in OLD) location.replace(OLD[h]);
}
