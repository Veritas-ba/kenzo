/* ══════════════════════════════════════
   SCRIPT.JS
══════════════════════════════════════ */

/* ── DASHBOARD TAB SWITCHING ── */
function switchPanel(panelId, btn) {
  document.querySelectorAll('.dash-panel').forEach(p => p.classList.remove('active'));
  document.getElementById('panel-' + panelId).classList.add('active');

  document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
  btn.classList.add('active');
}

/* ── RIPPLE EFFECT ── */
document.addEventListener('click', function(e) {
  const btn = e.target.closest('.btn-ripple');
  if (!btn) return;

  const r = document.createElement('span');
  r.className = 'ripple';
  const rect = btn.getBoundingClientRect();
  const size = Math.max(rect.width, rect.height);
  r.style.cssText = `width:${size}px;height:${size}px;left:${e.clientX - rect.left - size/2}px;top:${e.clientY - rect.top - size/2}px;`;
  btn.appendChild(r);
  setTimeout(() => r.remove(), 600);
});
