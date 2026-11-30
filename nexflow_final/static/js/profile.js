document.addEventListener('DOMContentLoaded', async function () {
  var $ = function (id) { return document.getElementById(id); }, esc = NF.esc;
  var opts, saved, state = { skills: [], interests: [] }, dirty = false;
  try {
    var r = await Promise.all([NF.get('/api/meta/options'), NF.get('/api/profile')]);
    opts = r[0].data; saved = r[1].data;
  } catch (err) { document.querySelector('.content').insertAdjacentHTML('afterbegin', NF.errorBox(err.message)); return; }

  function fillSelect(el, items) { items.forEach(function (x) { var o = document.createElement('option'); o.value = x; o.textContent = x; el.appendChild(o); }); }
  fillSelect($('p-level'), opts.education_levels); fillSelect($('g-domain'), opts.domains); fillSelect($('g-learn'), opts.learning_preferences);

  function has(list, v) { return list.some(function (x) { return x.toLowerCase() === v.toLowerCase(); }); }
  function toggle(list, v) { var i = list.findIndex(function (x) { return x.toLowerCase() === v.toLowerCase(); }); i === -1 ? list.push(v) : list.splice(i, 1); }
  function mark() { dirty = true; $('save-state').textContent = 'Unsaved changes'; }

  function render() {
    $('skill-chips').innerHTML = opts.skills.map(function (s) { return '<button type="button" class="chip ' + (has(state.skills, s) ? 'selected' : '') + '" data-skill="' + esc(s) + '" aria-pressed="' + has(state.skills, s) + '">' + esc(s) + '</button>'; }).join('');
    var custom = state.skills.filter(function (s) { return !has(opts.skills, s); });
    $('skill-custom').innerHTML = custom.map(function (s) { return '<span class="chip selected">' + esc(s) + '<button type="button" class="x" data-remove="' + esc(s) + '" aria-label="Remove ' + esc(s) + '">&times;</button></span>'; }).join('');
    $('interest-chips').innerHTML = opts.interests.map(function (s) { return '<button type="button" class="chip ' + (has(state.interests, s) ? 'selected' : '') + '" data-interest="' + esc(s) + '" aria-pressed="' + has(state.interests, s) + '">' + esc(s) + '</button>'; }).join('');
    $('skill-count').textContent = state.skills.length + ' selected'; $('interest-count').textContent = state.interests.length + ' selected';
  }
  function load(d) {
    var p = d.profile; state.skills = p.skills.slice(); state.interests = p.interests.slice();
    $('p-name').value = d.user.name; $('p-email').value = d.user.email;
    $('p-level').value = p.education.level; $('p-degree').value = p.education.degree; $('p-year').value = p.education.year; $('p-inst').value = p.education.institution;
    var g = p.career_goals; $('g-domain').value = g.preferred_domain; $('g-learn').value = g.learning_preference; $('g-short').value = g.short_term; $('g-long').value = g.long_term; $('g-notes').value = g.notes;
    ring(d.completion); render(); dirty = false; $('save-state').textContent = '';
  }
  function ring(pct) {
    $('comp-ring').innerHTML = NF.ring(pct, 64, 7); NF.animate($('comp-ring'));
    $('comp-text').textContent = pct >= 80 ? 'Looking great - your matches will be accurate.' : pct >= 50 ? 'Good start - add more details for better matches.' : 'Add skills, interests and goals to improve matches.';
  }
  document.addEventListener('click', function (e) {
    var s = e.target.closest('[data-skill]'), i = e.target.closest('[data-interest]'), x = e.target.closest('[data-remove]');
    if (s) { toggle(state.skills, s.dataset.skill); render(); mark(); }
    if (i) { toggle(state.interests, i.dataset.interest); render(); mark(); }
    if (x) { toggle(state.skills, x.dataset.remove); render(); mark(); }
  });
  function addCustom() { var v = $('skill-input').value.trim().slice(0, 60); if (!v) return; if (!has(state.skills, v)) state.skills.push(v); $('skill-input').value = ''; render(); mark(); }
  $('skill-add').addEventListener('click', addCustom);
  $('skill-input').addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); addCustom(); } });
  document.querySelectorAll('#profile-form .input, #profile-form .select, #profile-form .textarea').forEach(function (el) { el.addEventListener('input', mark); });
  $('reset-btn').addEventListener('click', function () { load(saved); NF.toast('Changes discarded'); });
  window.addEventListener('beforeunload', function (e) { if (dirty) { e.preventDefault(); e.returnValue = ''; } });

  $('profile-form').addEventListener('submit', async function (e) {
    e.preventDefault(); var btn = $('save-btn'); NF.busy(btn, true);
    try {
      var res = await NF.post('/api/profile', {
        education: { level: $('p-level').value, degree: $('p-degree').value, year: $('p-year').value, institution: $('p-inst').value },
        skills: state.skills, interests: state.interests,
        career_goals: { preferred_domain: $('g-domain').value, learning_preference: $('g-learn').value, short_term: $('g-short').value, long_term: $('g-long').value, notes: $('g-notes').value }
      });
      saved = res.data; load(saved); NF.toast('Profile saved', 'success');
    } catch (err) { NF.toast(err.message, 'error'); }
    NF.busy(btn, false);
  });
  load(saved);
});
