/* Theme manager: saved choice > OS preference. No page reload, persists across pages. */
(function () {
  var KEY = 'nexflow-theme', root = document.documentElement, mq = window.matchMedia('(prefers-color-scheme: dark)');
  function saved() { try { var t = localStorage.getItem(KEY); return t === 'light' || t === 'dark' ? t : null; } catch (e) { return null; } }
  function current() { return root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light'; }
  function paint(t) {
    root.setAttribute('data-theme', t);
    var meta = document.querySelector('meta[name="theme-color"]'); if (meta) meta.content = t === 'dark' ? '#0B0B0B' : '#FFF1E6';
    document.querySelectorAll('[data-theme-toggle]').forEach(function (b) {
      var next = t === 'dark' ? 'light' : 'dark';
      b.setAttribute('aria-label', 'Switch to ' + next + ' mode'); b.setAttribute('data-tip', 'Switch to ' + next + ' mode'); b.setAttribute('title', 'Switch to ' + next + ' mode');
    });
    document.querySelectorAll('[data-set-theme]').forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-set-theme') === t); });
    document.dispatchEvent(new CustomEvent('themechange', { detail: t }));
  }
  function set(t) { try { localStorage.setItem(KEY, t); } catch (e) {} paint(t); }
  document.addEventListener('click', function (e) {
    var tog = e.target.closest('[data-theme-toggle]'); if (tog) { set(current() === 'dark' ? 'light' : 'dark'); return; }
    var pick = e.target.closest('[data-set-theme]'); if (pick) set(pick.getAttribute('data-set-theme'));
  });
  mq.addEventListener && mq.addEventListener('change', function (e) { if (!saved()) paint(e.matches ? 'dark' : 'light'); });
  paint(saved() || (mq.matches ? 'dark' : 'light'));
  window.NFTheme = { set: set, current: current };
})();
