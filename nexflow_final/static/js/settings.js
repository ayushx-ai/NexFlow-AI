document.addEventListener('DOMContentLoaded', async function () {
  var $ = function (id) { return document.getElementById(id); };
  try { var u = (await NF.get('/api/auth/me')).data.user; $('s-name').value = u.name; $('s-email').value = u.email; } catch (e) {}
  $('name-btn').addEventListener('click', async function (e) {
    NF.busy(e.currentTarget, true);
    try { await NF.put('/api/auth/me', { name: $('s-name').value }); NF.toast('Name updated', 'success'); document.querySelector('.avatar').textContent = $('s-name').value.trim().charAt(0).toUpperCase(); }
    catch (err) { NF.toast(err.message, 'error'); }
    NF.busy(e.currentTarget, false);
  });
  $('pw-btn').addEventListener('click', async function (e) {
    NF.busy(e.currentTarget, true);
    try { await NF.post('/api/auth/change-password', { current_password: $('pw-cur').value, new_password: $('pw-new').value }); NF.toast('Password updated', 'success'); $('pw-cur').value = $('pw-new').value = ''; }
    catch (err) { NF.toast(err.message, 'error'); }
    NF.busy(e.currentTarget, false);
  });
  var modal = $('del-modal');
  $('del-open').addEventListener('click', function () { modal.classList.add('open'); $('del-pw').focus(); });
  $('del-cancel').addEventListener('click', function () { modal.classList.remove('open'); });
  modal.addEventListener('click', function (e) { if (e.target === modal) modal.classList.remove('open'); });
  $('del-confirm').addEventListener('click', async function (e) {
    NF.busy(e.currentTarget, true);
    try { await NF.del('/api/auth/me', { password: $('del-pw').value }); location.href = '/'; }
    catch (err) { NF.toast(err.message, 'error'); NF.busy(e.currentTarget, false); }
  });
});
