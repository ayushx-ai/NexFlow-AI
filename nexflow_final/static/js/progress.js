document.addEventListener('DOMContentLoaded', async function () {
  var out = document.getElementById('prog-out'), esc = NF.esc;
  try {
    var d = (await NF.get('/api/progress')).data;
    if (!d.items.length) { out.innerHTML = NF.empty('No progress to show yet', 'Select a career pathway and complete roadmap steps - your progress will appear here.', '<a class="btn btn-primary" href="/recommendations">Choose a pathway</a>'); return; }
    var html = '<div class="grid g-3"><div class="card stat"><span class="label-s">Overall progress</span><div class="completion">' + NF.ring(d.overall_percentage, 92, 10) + '<span class="sub">across ' + d.items.length + ' pathway' + (d.items.length > 1 ? 's' : '') + '</span></div></div>' +
      '<div class="card stat"><div class="ico"><svg class="i"><use href="#i-check"/></svg></div><span class="label-s">Steps completed</span><span class="big">' + d.tasks_completed + '</span><span class="sub">milestones ticked off</span></div>' +
      '<div class="card stat"><div class="ico"><svg class="i"><use href="#i-flag"/></svg></div><span class="label-s">Selected pathway</span><span class="big" style="font-size:1.25rem">' + esc((d.items.find(function (i) { return i.career_slug === d.selected_career; }) || {}).career_title || 'None') + '</span><span class="sub">your current focus</span></div></div>' +
      '<div class="card" style="margin-top:var(--s-5)"><div class="card-title"><h3>Pathways</h3></div>' +
      d.items.map(function (i) {
        return '<div class="list-row" style="display:block"><div class="prog-item"><div><b>' + esc(i.career_title) + '</b>' + (i.career_slug === d.selected_career ? ' <span class="badge badge-orange">Selected</span>' : '') +
          '<br><span class="muted" style="font-size:.85rem">' + i.completed_tasks.length + ' of ' + i.total_tasks + ' steps</span></div><a class="btn btn-outline btn-sm" href="/roadmap?career=' + encodeURIComponent(i.career_slug) + '">' + (i.completion_percentage ? 'Resume' : 'Start') + '</a>' +
          '<div class="bar" style="margin-top:.4rem"><i data-w="' + i.completion_percentage + '"></i></div></div></div>';
      }).join('') + '</div>';
    out.innerHTML = html; NF.animate(out);
  } catch (err) { out.innerHTML = NF.errorBox(err.message); }
});
