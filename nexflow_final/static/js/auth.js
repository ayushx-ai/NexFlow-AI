document.addEventListener('DOMContentLoaded', function () {
  var form = document.querySelector('form'), isSignup = form.id === 'signup-form', alertBox = document.getElementById('form-alert');
  document.querySelectorAll('.toggle-pw').forEach(function (b) {
    b.addEventListener('click', function () { var i = b.parentElement.querySelector('input'); var show = i.type === 'password'; i.type = show ? 'text' : 'password'; b.setAttribute('aria-label', show ? 'Hide password' : 'Show password'); });
  });
  function setErr(input, msg) { var f = input.closest('.field'); f.classList.toggle('invalid', !!msg); f.querySelector('.field-error').textContent = msg || ''; input.setAttribute('aria-invalid', msg ? 'true' : 'false'); return !msg; }
  var rules = {
    full_name: function (v) { return v.trim().length < 2 ? 'Please enter your full name.' : ''; },
    email: function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()) ? '' : 'Please enter a valid email address.'; },
    password: function (v) { if (!isSignup) return v ? '' : 'Please enter your password.'; return v.length < 8 ? 'Use at least 8 characters.' : (!/[A-Za-z]/.test(v) || !/\d/.test(v)) ? 'Include at least one letter and one number.' : ''; },
    confirm_password: function (v) { return v !== form.password.value ? 'Passwords do not match.' : ''; }
  };
  Object.keys(rules).forEach(function (n) { var i = form.elements[n]; if (i) i.addEventListener('blur', function () { setErr(i, rules[n](i.value)); }); });
  var bar = document.getElementById('strength-bar');
  if (bar) form.password.addEventListener('input', function () {
    var v = form.password.value, s = 0; if (v.length >= 8) s++; if (v.length >= 12) s++; if (/[A-Za-z]/.test(v) && /\d/.test(v)) s++; if (/[^A-Za-z0-9]/.test(v)) s++;
    bar.style.width = (s * 25) + '%'; bar.style.background = s <= 1 ? 'var(--accent)' : s === 2 ? 'var(--accent-2)' : 'var(--success)';
  });
  form.addEventListener('submit', async function (e) {
    e.preventDefault(); alertBox.classList.add('hidden');
    var ok = true; Object.keys(rules).forEach(function (n) { var i = form.elements[n]; if (i) ok = setErr(i, rules[n](i.value)) && ok; });
    if (!ok) { var first = form.querySelector('.invalid .input'); first && first.focus(); return; }
    var btn = form.querySelector('button[type=submit]'); NF.busy(btn, true);
    var body = { email: form.email.value.trim(), password: form.password.value };
    if (isSignup) { body.full_name = form.full_name.value.trim(); body.confirm_password = form.confirm_password.value; }
    try {
      await NF.post(isSignup ? '/api/auth/signup' : '/api/auth/login', body);
      location.href = isSignup ? '/profile' : NF.safeNext(NF.qs('next'), '/dashboard');
    } catch (err) { alertBox.textContent = err.message; alertBox.classList.remove('hidden'); NF.busy(btn, false); }
  });
});
