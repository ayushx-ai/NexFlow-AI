document.addEventListener('DOMContentLoaded', async function () {
  var out = document.getElementById('dash');
  try {
    var d = (await NF.get('/api/dashboard')).data, e = NF.esc;
    document.getElementById('welcome').textContent = 'Welcome back, ' + (d.name || '').split(' ')[0] + ' 👋';
    var top = d.top_match, sel = d.selected_career;
    var html = '<div class="grid g-4">' +
      '<div class="card stat"><div class="ico"><svg class="i"><use href="#i-user"/></svg></div><span class="label-s">Profile completion</span><span class="big">' + d.profile_completion + '<small>%</small></span><div class="bar thin" style="margin-top:.4rem"><i data-w="' + d.profile_completion + '"></i></div><span class="sub">' + d.skills_count + ' skills &middot; ' + d.interests_count + ' interests</span></div>' +
      '<div class="card stat"><div class="ico"><svg class="i"><use href="#i-target"/></svg></div><span class="label-s">Recommendations</span><span class="big">' + d.total_recommendations + '</span><span class="sub">' + (d.total_recommendations ? 'careers ranked for you' : 'not generated yet') + '</span></div>' +
      '<div class="card stat"><div class="ico"><svg class="i"><use href="#i-trend"/></svg></div><span class="label-s">Top career match</span><span class="big" style="font-size:1.3rem">' + (top ? e(top.title) : '&mdash;') + '</span><span class="sub">' + (top ? 'Score ' + top.score + ' / 100' : 'Generate recommendations to see it') + '</span></div>' +
      '<div class="card stat"><div class="ico"><svg class="i"><use href="#i-map"/></svg></div><span class="label-s">Learning progress</span><span class="big">' + d.roadmap_progress + '<small>%</small></span><div class="bar thin" style="margin-top:.4rem"><i data-w="' + d.roadmap_progress + '"></i></div><span class="sub">' + (sel ? e(sel.title) : 'No pathway selected yet') + '</span></div></div>';
    html += '<div class="card next-action" style="margin-top:var(--s-5)"><div><small>RECOMMENDED NEXT ACTION</small><div class="t" style="font-family:var(--font-head);font-weight:700;font-size:1.15rem;margin-top:.2rem">' + e(d.next_action.text) + '</div></div><a class="btn btn-primary" href="' + e(d.next_action.href) + '">Go <svg class="i"><use href="#i-arrow"/></svg></a></div>';
    if (!d.total_recommendations) {
      html += '<div style="margin-top:var(--s-5)">' + NF.empty('No recommendations yet', d.profile_completion < 40 ? 'Start by adding your skills, interests and goals to your profile.' : 'Your profile is ready - generate your first ranked career matches.',
        '<a class="btn btn-primary" href="' + (d.profile_completion < 40 ? '/profile">Complete profile' : '/recommendations">Generate recommendations') + '</a>') + '</div>';
    } else {
      html += '<div class="grid g-21" style="margin-top:var(--s-5)"><div class="card chart-bars"><div class="card-title"><h3>Career match comparison</h3><a href="/recommendations" class="btn btn-ghost btn-sm">View all</a></div>' +
        d.top_recommendations.map(function (r) { return NF.bar(r.title, r.score); }).join('') + '</div>' +
        '<div class="card"><div class="card-title"><h3>Top match breakdown</h3></div><p class="muted" style="font-size:.88rem">' + e(top.title) + '</p>' +
        NF.bar('Skills (40%)', d.top_recommendations[0].category_scores.skills) + NF.bar('Interests (25%)', d.top_recommendations[0].category_scores.interests) +
        NF.bar('Education (15%)', d.top_recommendations[0].category_scores.education) + NF.bar('Goals (20%)', d.top_recommendations[0].category_scores.goals) + '</div></div>';
    }
    html += '<div class="grid g-2" style="margin-top:var(--s-5)"><div class="card"><div class="card-title"><h3>Roadmap completion</h3></div>' +
      (sel ? '<div class="completion">' + NF.ring(d.roadmap_progress, 96, 10) + '<div><b>' + e(sel.title) + '</b><br><span class="muted" style="font-size:.88rem">Overall learning progress: ' + d.overall_progress + '%</span><br><a class="btn btn-outline btn-sm" style="margin-top:.6rem" href="/roadmap">Resume roadmap</a></div></div>'
        : '<p class="muted">Pick a career pathway to start tracking your roadmap.</p><a class="btn btn-outline btn-sm" href="/recommendations">Choose a pathway</a>') + '</div>' +
      '<div class="card"><div class="card-title"><h3>Recently viewed</h3></div>' +
      (d.recent_views.length ? d.recent_views.map(function (v) { return '<div class="list-row"><span>' + e(v.title) + '</span><a class="btn btn-ghost btn-sm" href="/guidance?career=' + encodeURIComponent(v.slug) + '">Open</a></div>'; }).join('') : '<p class="muted" style="margin:0">Careers you explore will appear here.</p>') + '</div></div>';
    out.innerHTML = html; NF.animate(out);
  } catch (err) { out.innerHTML = NF.errorBox(err.message); }
});
