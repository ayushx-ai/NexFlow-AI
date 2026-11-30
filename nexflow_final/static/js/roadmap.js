document.addEventListener('DOMContentLoaded', async function () {
  var $ = function (id) { return document.getElementById(id); }, esc = NF.esc, out = $('road-out'), pick = $('road-pick'), regen = $('regen-btn'), road = null;
  var KIND = { project: ['badge-red', 'Project'], milestone: ['badge-green', 'Milestone'], learn: ['badge-gray', 'Learn'] };

  function stageDone(s) { return s.tasks.every(function (t) { return road.completed_tasks.indexOf(t.id) !== -1; }); }
  function render() {
    var total = road.stages.reduce(function (n, s) { return n + s.tasks.length; }, 0), done = road.completed_tasks.length;
    var firstOpen = road.stages.findIndex(function (s) { return !stageDone(s); });
    $('road-title').textContent = road.career_title + ' roadmap';
    var html = '<div class="card pathway-card" style="margin-bottom:var(--s-5)"><div class="completion">' + NF.ring(road.completion_percentage, 92, 10) + '<div><b style="font-size:1.1rem">' + esc(road.career_title) + '</b><br><span class="muted" id="road-count">' + done + ' of ' + total + ' steps complete</span></div></div>' +
      '<div style="flex:1;min-width:200px"><div class="bar"><i data-w="' + road.completion_percentage + '"></i></div></div></div>';
    html += road.stages.map(function (s, i) {
      var sd = stageDone(s);
      return '<section class="stage ' + (sd ? 'done' : i === firstOpen ? 'active' : '') + '" data-stage="' + i + '"><div class="node">' + (sd ? '<svg class="i"><use href="#i-check"/></svg>' : (i + 1)) + '</div>' +
        '<div class="card"><div class="card-title"><div><h3>' + esc(s.title) + (i === firstOpen ? ' <span class="badge badge-orange">Continue here</span>' : '') + '</h3><p class="muted" style="margin:0;font-size:.88rem">' + esc(s.description) + '</p></div></div>' +
        '<div class="tasks">' + s.tasks.map(function (t) {
          var k = KIND[t.type] || KIND.learn, on = road.completed_tasks.indexOf(t.id) !== -1;
          return '<label class="task"><input type="checkbox" data-task="' + esc(t.id) + '" ' + (on ? 'checked' : '') + '><span class="box"><svg class="i" style="width:14px;height:14px;stroke-width:3"><use href="#i-check"/></svg></span><span class="txt">' + esc(t.text) + '</span><span class="badge ' + k[0] + ' kind">' + k[1] + '</span></label>';
        }).join('') + '</div></div></section>';
    }).join('');
    out.innerHTML = html; NF.animate(out);
  }
  async function load(slug) {
    out.innerHTML = '<div class="loading-block"><div class="spinner"></div>Loading roadmap...</div>';
    try {
      var d = (await NF.get('/api/roadmap' + (slug ? '?career=' + encodeURIComponent(slug) : ''))).data;
      if (!d.roadmap) { regen.classList.add('hidden'); out.innerHTML = NF.empty('No pathway selected yet', 'Pick a career from your recommendations and we will build a personalised roadmap for you.', '<a class="btn btn-primary" href="/recommendations">Choose a pathway</a>'); return; }
      road = d.roadmap; regen.classList.remove('hidden'); pick.value = road.career_slug; render();
    } catch (err) { out.innerHTML = NF.errorBox(err.message); }
  }
  out.addEventListener('change', async function (e) {
    var cb = e.target.closest('[data-task]'); if (!cb) return;
    var id = cb.dataset.task, on = cb.checked, prev = road.completed_tasks.slice();
    road.completed_tasks = on ? prev.concat(id) : prev.filter(function (x) { return x !== id; });
    try {
      var p = (await NF.put('/api/progress/' + road.progress_id, { task_id: id, completed: on })).data.progress;
      road.completed_tasks = p.completed_tasks; road.completion_percentage = p.completion_percentage; render();
      var again = out.querySelector('[data-task="' + id + '"]'); again && again.focus({ preventScroll: true });
      if (p.completion_percentage === 100) NF.toast('Roadmap complete - fantastic work! 🎉', 'success');
    } catch (err) { road.completed_tasks = prev; cb.checked = !on; NF.toast(err.message, 'error'); }
  });
  regen.addEventListener('click', async function () {
    NF.busy(regen, true);
    try { road = (await NF.post('/api/roadmap/regenerate', { career_slug: road.career_slug })).data.roadmap; render(); NF.toast('Roadmap refreshed from your latest profile', 'success'); }
    catch (err) { NF.toast(err.message, 'error'); }
    NF.busy(regen, false);
  });
  pick.addEventListener('change', function () { load(pick.value); });
  try {
    var p = (await NF.get('/api/progress')).data;
    if (p.items.length > 1) { pick.innerHTML = p.items.map(function (i) { return '<option value="' + esc(i.career_slug) + '">' + esc(i.career_title) + ' (' + i.completion_percentage + '%)</option>'; }).join(''); pick.classList.remove('hidden'); }
    load(NF.qs('career') || p.selected_career);
  } catch (err) { out.innerHTML = NF.errorBox(err.message); }
});
