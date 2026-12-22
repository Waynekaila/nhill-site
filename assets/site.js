(function () {
  var top = document.querySelector('.top');
  function onScroll() { top.classList.toggle('scrolled', window.scrollY > 8); }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Menu sur petit écran
  var btn = document.querySelector('.menu-btn');
  var nav = document.getElementById('nav-principale');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('ouvert');
      btn.setAttribute('aria-expanded', open);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('ouvert')) {
        nav.classList.remove('ouvert'); btn.setAttribute('aria-expanded', 'false'); btn.focus();
      }
    });
  }

  // Apparitions au défilement
  var items = document.querySelectorAll('.apparait');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('vu'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('vu'); });
  }

  // Vidéo : une affiche à cliquer, puis les commandes du navigateur
  var film = document.querySelector('.film video'), affiche = document.querySelector('.film .affiche');
  if (film && affiche) {
    fetch(film.querySelector('source').src, { method: 'HEAD' }).then(function (r) {
      if (r.ok) film.closest('.film').classList.add('prete');
    }).catch(function () {});
    affiche.hidden = false;
    affiche.addEventListener('click', function () {
      affiche.hidden = true; film.focus();
      var lecture = film.play();
      if (lecture) lecture.catch(function () {});
    });
  }

  // Tarifs : mensuel ou annuel
  var periode = document.querySelector('.periode');
  if (periode) {
    var zone = document.getElementById('formules');
    periode.querySelectorAll('button').forEach(function (b) {
      b.addEventListener('click', function () {
        periode.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
        zone.classList.toggle('annuel', b.dataset.periode === 'annuel');
      });
    });
  }
})();
