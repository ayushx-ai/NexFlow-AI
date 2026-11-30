/* Shared helpers: API client (cookies + CSRF), toasts, charts, shell behaviour. */
window.NF = (function () {
  'use strict';
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function cookie(n) { var m = document.cookie.match('(?:^|; )' + n + '=([^;]*)'); return m ? decodeURIComponent(m[1]) : ''; }
  function ApiError(message, status, data) { this.message = message; this.status = status; this.data = data; }
  ApiError.prototype = Object.create(Error.prototype);

  async function api(method, url, body) {
    var opts = { method: method, headers: { Accept: 'application/json' }, credentials: 'same-origin' };
    if (body !== undefined) { opts.headers['Content-Type'] = 'application/json'; opts.body = JSON.stringify(body); }
    if (method !== 'GET') { var t = cookie('csrf_access_token'); if (t) opts.headers['X-CSRF-TOKEN'] = t; }
    var res; try { res = await fetch(url, opts); } catch (e) { throw new ApiError('Network problem. Please check your connection and try again.', 0); }
    var data = null; try { data = await res.json(); } catch (e) {}
    var publicPage = ['/', '/login', '/signup'].indexOf(location.pathname) !== -1;
    if (res.status === 401 && !publicPage) { location.href = '/login?next=' + encodeURIComponent(location.pathname); throw new ApiError('Please log in again.', 401); }
    if (!res.ok || !data || data.success === false) throw new ApiError((data && data.error) || 'Something went wrong. Please try again.', res.status, data);
    return data;
  }
  var get = function (u) { return api('GET', u); }, post = function (u, b) { return api('POST', u, b || {}); },
      put = function (u, b) { return api('PUT', u, b || {}); }, del = function (u, b) { return api('DELETE', u, b || {}); };

  function toast(msg, type) {
    var box = document.getElementById('toasts'); if (!box) return;
    var t = document.createElement('div'); t.className = 'toast ' + (type || ''); t.setAttribute('role', type === 'error' ? 'alert' : 'status'); t.textContent = msg; box.appendChild(t);
    setTimeout(function () { t.classList.add('out'); setTimeout(function () { t.remove(); }, 260); }, 3800);
  }
  function busy(btn, on) { if (!btn) return; btn.classList.toggle('loading', on); btn.disabled = on; }

  function ring(pct, size, stroke) {
    size = size || 84; stroke = stroke || 9; pct = Math.max(0, Math.min(100, Math.round(pct || 0)));
    var r = (size - stroke) / 2, c = 2 * Math.PI * r, off = c * (1 - pct / 100);
    return '<span class="ring" style="width:' + size + 'px;height:' + size + 'px"><svg width="' + size + '" height="' + size + '" viewBox="0 0 ' + size + ' ' + size + '" aria-hidden="true">' +
      '<circle class="track" cx="' + size / 2 + '" cy="' + size / 2 + '" r="' + r + '" fill="none" stroke-width="' + stroke + '"/>' +
      '<circle class="val" cx="' + size / 2 + '" cy="' + size / 2 + '" r="' + r + '" fill="none" stroke-width="' + stroke + '" stroke-dasharray="' + c + '" stroke-dashoffset="' + c + '" data-off="' + off + '"/></svg>' +
      '<span class="num" style="font-size:' + Math.round(size * 0.26) + 'px">' + pct + '</span></span>';
  }
  function bar(label, pct, suffix) { pct = Math.max(0, Math.min(100, Math.round(pct || 0))); return '<div class="bar-row"><span title="' + esc(label) + '">' + esc(label) + '</span><div class="bar"><i data-w="' + pct + '"></i></div><span>' + pct + (suffix === undefined ? '' : suffix) + '</span></div>'; }
  function animate(root) {
    requestAnimationFrame(function () { requestAnimationFrame(function () {
      (root || document).querySelectorAll('.bar > i[data-w]').forEach(function (e) { e.style.width = e.getAttribute('data-w') + '%'; });
      (root || document).querySelectorAll('.ring .val[data-off]').forEach(function (e) { e.style.strokeDashoffset = e.getAttribute('data-off'); });
    }); });
  }
  function chips(list, cls) { return (list || []).map(function (x) { return '<span class="chip ' + (cls || '') + '">' + esc(x) + '</span>'; }).join(''); }
  function empty(title, text, actionHtml) {
    return '<div class="empty card"><img src="/static/images/logo/nexflow-icon.png" alt="" width="92" height="92"><h3>' + esc(title) + '</h3><p>' + esc(text) + '</p>' + (actionHtml || '') + '</div>';
  }
  function errorBox(msg) { return '<div class="alert alert-error" role="alert">' + esc(msg) + '</div>'; }
  function qs(name) { return new URLSearchParams(location.search).get(name); }
  function safeNext(n, fallback) { return n && n.charAt(0) === '/' && n.charAt(1) !== '/' ? n : fallback; }

  document.addEventListener('DOMContentLoaded', function () {
    var logout = document.querySelectorAll('[data-logout]');
    logout.forEach(function (b) { b.addEventListener('click', async function () { try { await post('/api/auth/logout'); } catch (e) {} location.href = '/login'; }); });
    var sb = document.getElementById('sidebar'), sc = document.getElementById('scrim'), mb = document.getElementById('menu-btn');
    function side(open) { if (!sb) return; sb.classList.toggle('open', open); sc.classList.toggle('open', open); mb && mb.setAttribute('aria-expanded', open); }
    if (mb) mb.addEventListener('click', function () { side(!sb.classList.contains('open')); });
    if (sc) sc.addEventListener('click', function () { side(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { side(false); document.querySelectorAll('.modal-backdrop.open').forEach(function (m) { m.classList.remove('open'); }); } });
  });
  return { esc: esc, api: api, get: get, post: post, put: put, del: del, toast: toast, busy: busy, ring: ring, bar: bar, animate: animate, chips: chips, empty: empty, errorBox: errorBox, qs: qs, safeNext: safeNext, ApiError: ApiError };
})();
