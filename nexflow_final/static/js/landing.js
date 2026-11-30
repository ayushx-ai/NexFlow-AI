document.addEventListener('DOMContentLoaded', function () {
  var nav = document.getElementById('navbar'), burger = document.getElementById('burger'), menu = document.getElementById('nav-menu');
  window.addEventListener('scroll', function () { nav.classList.toggle('scrolled', window.scrollY > 8); }, { passive: true });
  burger.addEventListener('click', function () { var o = menu.classList.toggle('open'); burger.setAttribute('aria-expanded', o); });
  menu.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { menu.classList.remove('open'); burger.setAttribute('aria-expanded', 'false'); }); });
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); NF.animate(e.target); io.unobserve(e.target); } });
  }, { threshold: .15 }) : null;
  document.querySelectorAll('.reveal').forEach(function (el) { io ? io.observe(el) : (el.classList.add('in'), NF.animate(el)); });
  var links = document.querySelectorAll('.nav-links a[href^="#"]');
  if ('IntersectionObserver' in window) {
    var so = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) links.forEach(function (l) { l.classList.toggle('active', l.getAttribute('href') === '#' + e.target.id); }); }); }, { rootMargin: '-45% 0px -50% 0px' });
    ['home', 'how-it-works', 'features', 'about'].forEach(function (id) { var s = document.getElementById(id); s && so.observe(s); });
  }
});
