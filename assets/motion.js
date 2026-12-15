(function() {
  var root = document.documentElement;
  window.csMotion = true;
  if (!root.classList.contains('mo') || !('IntersectionObserver' in window)) {
    root.classList.remove('mo');
    return;
  }
  var GRIDS = '.pillars,.mcards,.cards,.rgrid,.res-list,.bars,.row';
  var targets = [];
  document.querySelectorAll('main .band:not(.hero) > .wrap > *, main .band:not(.hero) > .wrap > .two > *').forEach(function(el) {
    if (el.matches('.two')) return;
    if (el.matches(GRIDS)) {
      [].forEach.call(el.children, function(c) {
        targets.push(c);
      });
    } else targets.push(el);
  });
  document.querySelectorAll('.res').forEach(function(el) {
    if (targets.indexOf(el) < 0) targets.push(el);
  });
  var io = new IntersectionObserver(function(entries) {
    var batch = entries.filter(function(e) {
      return e.isIntersecting;
    }).map(function(e) {
      return e.target;
    });
    batch.sort(function(a, b) {
      var ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
      return ra.top - rb.top || ra.left - rb.left;
    });
    batch.forEach(function(el, i) {
      el.style.setProperty('--rv-d', Math.min(i, 6) * 110 + 'ms');
      el.classList.add('in');
      io.unobserve(el);
    });
  }, {
    rootMargin: '0px 0px -8% 0px',
    threshold: .08
  });
  targets.forEach(function(el) {
    if (el.getBoundingClientRect().bottom < 0) return;
    el.classList.add('rv');
    io.observe(el);
  });
  document.addEventListener('transitionend', function(e) {
    var el = e.target;
    if (e.propertyName === 'opacity' && el.classList && el.classList.contains('rv') && el.classList.contains('in')) {
      el.classList.remove('rv', 'in');
      el.style.removeProperty('--rv-d');
    }
  });
  document.addEventListener('focusin', function(e) {
    var el = e.target.closest && e.target.closest('.rv:not(.in)');
    if (el) {
      el.style.setProperty('--rv-d', '0ms');
      el.classList.add('in');
      io.unobserve(el);
    }
  });
  window.addEventListener('beforeprint', function() {
    targets.forEach(function(el) {
      el.classList.add('in');
    });
  });
})();