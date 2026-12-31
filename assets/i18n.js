(function() {
  var ES = Object.assign({
    menu: 'Abrir menú',
    navAbout: 'Nosotros',
    navLib: 'Conocimiento',
    navMed: 'Medicinas Ancestrales',
    allMedNav: 'Presentación',
    navPrac: 'Prácticas',
    navHub: 'Portal',
    allPracNav: 'Presentación',
    pracHol: 'Holísticas y Energéticas',
    pracCon: 'Espiritualidad y Conciencia',
    navCircles: 'Eventos',
    srch: 'Buscar',
    navEthics: 'Ética',
    navShare: 'Compartir',
    navJoin: 'Únete',
    navRes: 'Recursos',
    skip: 'Saltar al contenido',
    fA11y: 'Accesibilidad',
    fStaff: 'Portal del equipo',
    navPortal: 'La Maloka',
    navGames: 'Centro de Juegos',
    navMeaning: 'El significado de Conscientia',
    eggOpen: 'Un juego escondido: teje la red',
    fTag: 'Una exploración de la conciencia, la sabiduría ancestral y la naturaleza interconectada de la existencia.',
    aboutWho: 'Quiénes somos',
    topShort: 'Círculos cada luna',
    libH: 'Biblioteca de conocimiento',
    fP: 'Una red internacional de conocimiento ancestral, para la conexión, el compartir y la evolución espiritual.',
    fExplore: 'Explorar',
    fEthics: 'Nuestra ética',
    fContact: 'Contacto',
    fMoon: 'Círculos en línea cada luna nueva y llena'
  }, window.PAGE_ES || {});
  var root = document.documentElement, lang;
  var guess = function() {
    return (navigator.language || '').toLowerCase().indexOf('es') === 0 ? 'es' : 'en';
  };
  try {
    var saved = localStorage.getItem('rv-lang');
    lang = saved === 'es' || saved === 'en' ? saved : guess();
  } catch (e) {
    lang = guess();
  }
  var all = function(sel) {
    return document.querySelectorAll(sel);
  };
  var remember = function() {
    all('[data-i18n]').forEach(function(el) {
      if (el.dataset.en == null) el.dataset.en = el.textContent;
    });
    all('[data-i18n-aria]').forEach(function(el) {
      if (el.dataset.enAria == null) el.dataset.enAria = el.getAttribute('aria-label');
    });
    all('[data-i18n-ph]').forEach(function(el) {
      if (el.dataset.enPh == null) el.dataset.enPh = el.placeholder;
    });
  };
  var pick = function(key, en) {
    return lang === 'es' && ES[key] != null ? ES[key] : en;
  };
  var listeners = [];
  var apply = function() {
    remember();
    root.lang = lang;
    document.title = lang === 'es' ? root.dataset.titleEs : root.dataset.titleEn;
    all('[data-i18n]').forEach(function(el) {
      el.textContent = pick(el.dataset.i18n, el.dataset.en);
    });
    all('[data-i18n-aria]').forEach(function(el) {
      el.setAttribute('aria-label', pick(el.dataset.i18nAria, el.dataset.enAria));
    });
    all('[data-i18n-ph]').forEach(function(el) {
      el.placeholder = pick(el.dataset.i18nPh, el.dataset.enPh);
    });
    listeners.forEach(function(f) {
      f(lang);
    });
    var sw = document.getElementById('lang');
    if (sw) Array.prototype.forEach.call(sw.children, function(b) {
      b.setAttribute('aria-pressed', b.dataset.l === lang);
    });
  };
  var sw = document.getElementById('lang');
  if (sw) sw.addEventListener('click', function(e) {
    var b = e.target.closest('button');
    if (!b || b.dataset.l === lang) return;
    lang = b.dataset.l;
    try {
      localStorage.setItem('rv-lang', lang);
    } catch (err) {}
    apply();
  });
  window.csI18n = {
    extend: function(dict) {
      Object.assign(ES, dict || {});
      apply();
    },
    lang: function() {
      return lang;
    },
    onChange: function(f) {
      listeners.push(f);
    }
  };
  apply();
})();