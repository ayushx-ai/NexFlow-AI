document.addEventListener('DOMContentLoaded', async function () {
  var $ = function (id) { return document.getElementById(id); }, esc = NF.esc, out = $('guide-out'), pick = $('career-pick'), recs = [];
  function list(items, cls) { return items && items.length ? '<ul class="g-list ' + (cls || '') + '">' + items.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul>' : '<p class="muted" style="margin:0">Nothing to show here yet.</p>'; }
  function section(icon, title, body) { return '<div class="card g-section"><h4><svg class="i" style="color:var(--accent)"><use href="#' + icon + '"/></svg>' + title + '</h4>' + body + '</div>'; }

  function render(data) {
    var g = data.guidance, d = g.data, r = data.recommendation, c = r.category_scores, isAi = g.source === 'ai';
    var when = g.generated_at ? new Date(g.generated_at).toLocaleString() : '';
    var html = '<div class="source-bar"><div class="rec-actions">' +
      (isAi ? '<span class="badge badge-green">AI-generated &middot; ' + esc(g.provider) + (g.model ? ' / ' + esc(g.model) : '') + '</span>' : '<span class="badge badge-orange">Rule-based explanation (not AI)</span>') +
      (when ? '<span class="muted" style="font-size:.82rem">' + esc(when) + (g.cached ? ' &middot; saved' : '') + '</span>' : '') + '</div>' +
      '<button class="btn btn-outline btn-sm" id="retry-btn"><svg class="i"><use href="#i-refresh"/></svg>' + (isAi ? 'Regenerate' : 'Retry AI') + '</button></div>';
    if (!isAi && g.message) html += '<div class="alert alert-info">' + esc(g.message) + '</div>';
    html += '<div class="grid g-21"><div>' +
      section('i-chat', 'Why ' + esc(data.career.title) + ' matches you', '<p style="margin:0;color:var(--text)">' + esc(d.career_explanation) + '</p>') +
      section('i-check', 'Your strengths', list(d.strengths)) +
      section('i-layers', 'Skill gaps', list(d.skill_gaps)) +
      section('i-book', 'Learning steps', list(d.learning_steps, 'steps-n')) +
      section('i-zap', 'Project ideas', list(d.project_suggestions)) +
      section('i-map', 'Roadmap summary', '<p style="margin:0;color:var(--text)">' + esc(d.roadmap_summary) + '</p>') +
      '</div><div><div class="card" style="position:sticky;top:84px"><div class="completion">' + NF.ring(r.total_score, 84, 9) + '<div><b>' + esc(data.career.title) + '</b><br><span class="muted" style="font-size:.85rem">Rank #' + r.rank + ' &middot; rule-based score</span></div></div><div style="margin-top:var(--s-4)">' +
      NF.bar('Skills', c.skills) + NF.bar('Interests', c.interests) + NF.bar('Education', c.education) + NF.bar('Goals', c.goals) + '</div>' +
      '<h4 style="margin-top:var(--s-4);font-size:.82rem;text-transform:uppercase;letter-spacing:.06em;color:var(--text-3)">Recommended skills</h4><div class="chips">' + NF.chips(d.recommended_skills) + '</div>' +
      '<div class="rec-actions" style="margin-top:var(--s-5)"><button class="btn btn-primary btn-block" id="select-btn"><svg class="i"><use href="#i-flag"/></svg>Select this pathway</button></div></div></div></div>';
    out.innerHTML = html; NF.animate(out);
    $('retry-btn').addEventListener('click', function () { explain(true); });
    $('select-btn').addEventListener('click', async function (e) {
      NF.busy(e.currentTarget, true);
      try { await NF.post('/api/progress', { career_slug: data.career.slug }); NF.toast('Pathway selected', 'success'); setTimeout(function () { location.href = '/roadmap'; }, 500); }
      catch (err) { NF.toast(err.message, 'error'); NF.busy(e.currentTarget, false); }
    });
  }
  async function explain(force) {
    if (!pick.value) { NF.toast('Please choose a career first', 'error'); return; }
    var btn = $('explain-btn'); NF.busy(btn, true);
    out.innerHTML = '<div class="grid g-21"><div class="grid"><div class="skeleton" style="height:130px"></div><div class="skeleton" style="height:110px"></div><div class="skeleton" style="height:150px"></div></div><div class="skeleton" style="height:300px"></div></div>';
    try { render((await NF.post('/api/guidance/explain', { career_slug: pick.value, force: !!force })).data); history.replaceState(null, '', '/guidance?career=' + encodeURIComponent(pick.value)); }
    catch (err) { out.innerHTML = NF.errorBox(err.message) + (err.status === 400 ? '<a class="btn btn-primary" href="/profile">Go to profile</a>' : ''); }
    NF.busy(btn, false);
  }
  try {
    recs = (await NF.get('/api/recommendations')).data.recommendations;
    if (!recs.length) { out.innerHTML = NF.empty('Generate recommendations first', 'AI guidance explains your ranked matches, so we need those first.', '<a class="btn btn-primary" href="/recommendations">Go to recommendations</a>'); $('explain-btn').disabled = true; return; }
    pick.innerHTML = '<option value="">Choose a career...</option>' + recs.map(function (r) { return '<option value="' + esc(r.career_slug) + '">#' + r.rank + ' ' + esc(r.career_title) + ' (' + r.total_score + ')</option>'; }).join('');
    var want = NF.qs('career'); if (want && recs.some(function (r) { return r.career_slug === want; })) { pick.value = want; explain(false); }
  } catch (err) { out.innerHTML = NF.errorBox(err.message); }
  $('explain-btn').addEventListener('click', function () { explain(false); });
  pick.addEventListener('change', function () { if (pick.value) explain(false); });
});
