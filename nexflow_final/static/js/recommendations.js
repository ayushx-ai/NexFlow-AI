document.addEventListener('DOMContentLoaded', function () {
  var $ = function (id) { return document.getElementById(id); }, esc = NF.esc, recs = [], metaInfo = {};
  var list = $('rec-list');

  function cardHtml(r) {
    var c = r.category_scores;
    return '<article class="card hoverable rec" data-slug="' + esc(r.career_slug) + '">' +
      '<div class="rank-no" aria-label="Rank ' + r.rank + '">#' + r.rank + '</div>' +
      '<div><div class="top"><h3>' + esc(r.career_title) + '</h3><span class="badge badge-orange">' + esc(r.domain) + '</span></div><p class="desc">' + esc(r.description) + '</p></div>' +
      NF.ring(r.total_score, 72, 8) +
      '<div class="rec-details">' +
        '<h4>Score breakdown</h4>' + NF.bar('Skills (40%)', c.skills) + NF.bar('Interests (25%)', c.interests) + NF.bar('Education (15%)', c.education) + NF.bar('Goals (20%)', c.goals) +
        (r.factors.length ? '<h4>Why it matched</h4><ul class="g-list">' + r.factors.map(function (f) { return '<li>' + esc(f) + '</li>'; }).join('') + '</ul>' : '') +
        '<h4>Skills you have</h4><div class="chips">' + (r.matched_skills.length ? NF.chips(r.matched_skills, 'selected') : '<span class="muted" style="font-size:.9rem">None matched yet</span>') + '</div>' +
        '<h4>Skills to learn</h4><div class="chips">' + (r.missing_skills.length ? NF.chips(r.missing_skills) : '<span class="muted" style="font-size:.9rem">Nothing missing - great!</span>') + '</div>' +
      '</div>' +
      '<div class="rec-actions" style="grid-column:1/-1"><button class="btn btn-outline btn-sm" data-toggle aria-expanded="false"><svg class="i"><use href="#i-chevron"/></svg><span>Details</span></button>' +
        '<a class="btn btn-outline btn-sm" href="/guidance?career=' + encodeURIComponent(r.career_slug) + '"><svg class="i"><use href="#i-zap"/></svg>AI guidance</a>' +
        '<button class="btn btn-primary btn-sm" data-select><svg class="i"><use href="#i-flag"/></svg>Select pathway</button></div></article>';
  }
  function render() {
    var q = $('rec-search').value.trim().toLowerCase(), dom = $('rec-domain').value;
    var shown = recs.filter(function (r) { return (!dom || r.domain === dom) && (!q || (r.career_title + ' ' + r.domain + ' ' + r.description).toLowerCase().indexOf(q) !== -1); });
    list.innerHTML = shown.length ? shown.map(cardHtml).join('') : NF.empty('No careers match your filter', 'Try a different search or domain.');
    NF.animate(list);
  }
  function show(data) {
    recs = data.recommendations; metaInfo = data;
    var chartBox = $('rec-chart'), tb = $('rec-toolbar'), alertBox = $('rec-alert'); alertBox.innerHTML = '';
    if (!recs.length) {
      chartBox.innerHTML = ''; tb.classList.add('hidden');
      var low = data.profile_completion < 40;
      list.innerHTML = NF.empty('No recommendations yet', low ? 'Your profile is still quite empty. Add some skills and interests first, then generate your matches.' : 'Your profile is ready. Generate your ranked career matches.',
        low ? '<a class="btn btn-primary" href="/profile">Complete your profile</a>' : '<button class="btn btn-primary" id="empty-gen">Generate recommendations</button>');
      var eg = $('empty-gen'); eg && eg.addEventListener('click', generate);
      return;
    }
    if (data.stale) alertBox.innerHTML = '<div class="alert alert-info">Your profile changed after these were generated. <button class="btn btn-ghost btn-sm" id="regen-inline">Regenerate now</button></div>';
    else if (data.confidence === 'low') alertBox.innerHTML = '<div class="alert alert-info">Confidence is <b>low</b> - your profile is missing: ' + esc(data.missing_fields.join(', ') || 'details') + '. <a href="/profile">Improve profile</a></div>';
    var ri = $('regen-inline'); ri && ri.addEventListener('click', generate);
    var doms = Array.from(new Set(recs.map(function (r) { return r.domain; }))).sort(), sel = $('rec-domain'), cur = sel.value;
    sel.innerHTML = '<option value="">All domains</option>' + doms.map(function (d) { return '<option>' + esc(d) + '</option>'; }).join(''); sel.value = cur;
    tb.classList.remove('hidden');
    chartBox.innerHTML = '<div class="card chart-bars" style="margin-bottom:var(--s-5)"><div class="card-title"><h3>Top 8 career match comparison</h3><span class="badge badge-gray">Confidence: ' + esc(data.confidence) + '</span></div>' + recs.slice(0, 8).map(function (r) { return NF.bar(r.career_title, r.total_score); }).join('') + '</div>';
    NF.animate(chartBox); render();
  }
  async function generate() {
    var btn = $('gen-btn'); NF.busy(btn, true);
    try { var res = await NF.post('/api/recommendations'); show(res.data); NF.toast('Recommendations updated', 'success'); }
    catch (err) { $('rec-alert').innerHTML = '<div class="alert alert-error" role="alert">' + esc(err.message) + (err.status === 400 ? ' <a href="/profile">Go to profile</a>' : '') + '</div>'; }
    NF.busy(btn, false);
  }
  $('gen-btn').addEventListener('click', generate);
  $('rec-search').addEventListener('input', render); $('rec-domain').addEventListener('change', render);
  list.addEventListener('click', async function (e) {
    var card = e.target.closest('.rec'); if (!card) return;
    var t = e.target.closest('[data-toggle]');
    if (t) { var o = card.classList.toggle('open'); t.setAttribute('aria-expanded', o); t.querySelector('span').textContent = o ? 'Hide details' : 'Details'; NF.animate(card); return; }
    if (e.target.closest('[data-select]')) {
      var b = e.target.closest('[data-select]'); NF.busy(b, true);
      try { await NF.post('/api/progress', { career_slug: card.dataset.slug }); NF.toast('Pathway selected', 'success'); setTimeout(function () { location.href = '/roadmap'; }, 500); }
      catch (err) { NF.toast(err.message, 'error'); NF.busy(b, false); }
    }
  });
  NF.get('/api/recommendations').then(function (r) { show(r.data); }).catch(function (err) { list.innerHTML = NF.errorBox(err.message); });
});
