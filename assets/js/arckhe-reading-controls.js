/* arckhe-reading-controls.js — painel de controle de leitura (botões
 * data-arckhe-set-*). Externalizado para CSP script-src self. */
(function () {
  try {
    var DEF = { theme: 'papel', font: 'serif', fontScale: 100, lineWidth: 66 };
    var p = {};
    try { var raw = localStorage.getItem('arckhe.prefs');
      if (raw) { var j = JSON.parse(raw); if (j && typeof j === 'object') p = j; } } catch (e) {}
    var html = document.documentElement;
    function set(k, v) { p[k] = v; try { localStorage.setItem('arckhe.prefs', JSON.stringify(p)); } catch (e) {} apply(); }
    function apply() {
      var t = p.theme || DEF.theme; if (t === 'dark') t = 'escuro';
      var f = p.font || DEF.font; var s = p.fontScale || DEF.fontScale; var w = p.lineWidth || DEF.lineWidth;
      html.setAttribute('data-theme', t);
      try { html.style.colorScheme = (t === 'escuro') ? 'dark' : 'light'; } catch (e) {}
      html.setAttribute('data-font', f);
      html.setAttribute('data-fontscale', String(s));
      html.setAttribute('data-line-width', String(w));
      var sel = '[data-arckhe-set-theme],[data-arckhe-set-font],[data-arckhe-set-fontscale],[data-arckhe-set-linewidth]';
      document.querySelectorAll(sel).forEach(function (b) {
        var key, val;
        if (b.hasAttribute('data-arckhe-set-theme')) { key = 'theme'; val = b.getAttribute('data-arckhe-set-theme'); }
        else if (b.hasAttribute('data-arckhe-set-font')) { key = 'font'; val = b.getAttribute('data-arckhe-set-font'); }
        else if (b.hasAttribute('data-arckhe-set-fontscale')) { key = 'fontScale'; val = b.getAttribute('data-arckhe-set-fontscale'); }
        else { key = 'lineWidth'; val = b.getAttribute('data-arckhe-set-linewidth'); }
        var cur = p[key] != null ? String(p[key]) : String(DEF[key]);
        if (key === 'theme' && cur === 'dark') cur = 'escuro';
        var on = cur === String(val);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
        b.classList.toggle('is-active', on);
      });
    }
    document.addEventListener('click', function (e) {
      var b = e.target.closest('[data-arckhe-set-theme],[data-arckhe-set-font],[data-arckhe-set-fontscale],[data-arckhe-set-linewidth]');
      if (!b) return;
      if (b.hasAttribute('data-arckhe-set-theme')) set('theme', b.getAttribute('data-arckhe-set-theme'));
      else if (b.hasAttribute('data-arckhe-set-font')) set('font', b.getAttribute('data-arckhe-set-font'));
      else if (b.hasAttribute('data-arckhe-set-fontscale')) set('fontScale', +b.getAttribute('data-arckhe-set-fontscale'));
      else set('lineWidth', +b.getAttribute('data-arckhe-set-linewidth'));
    });
    apply();
  } catch (err) {}
})();
