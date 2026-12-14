/* arckhe-prefs.js — aplica preferencias de leitura (tema/fonte/escala/linha)
 * a partir de localStorage arckhe.prefs no load. Externalizado para CSP
 * script-src self (lint XSS do repositório). */
(function () {
    try {
      var html = document.documentElement;
      var DEF = { theme: 'papel', font: 'serif', fontScale: 100, lineWidth: 66 };
      var p = clone(DEF);
      function clone(o) { var r = {}; for (var x in o) r[x] = o[x]; return r; }
      try {
        var raw = localStorage.getItem('arckhe.prefs');
        if (raw) {
          var parsed = JSON.parse(raw);
          if (parsed && typeof parsed === 'object') {
            for (var k in DEF) if (parsed[k] != null) p[k] = parsed[k];
          }
        }
      } catch (e) { p = clone(DEF); }
      var THEMES = { 'papel': { attr: 'papel', cs: 'light' }, 'sepia': { attr: 'sepia', cs: 'light' }, 'escuro': { attr: 'escuro', cs: 'dark' }, 'dark': { attr: 'escuro', cs: 'dark' } };
      var t = THEMES[p.theme] || THEMES['papel'];
      html.setAttribute('data-theme', t.attr);
      html.style.colorScheme = t.cs;
      var font = (p.font === 'sans' || p.font === 'hyperlegible') ? p.font : 'serif';
      html.setAttribute('data-font', font);
      var s = html.style;
      var scale = (+p.fontScale || 100);
      s.setProperty('--fontscale', scale + '%');
      html.setAttribute('data-fontscale', String(scale));
      var lw = (+p.lineWidth || 66);
      s.setProperty('--measure', lw + 'ch');
      html.setAttribute('data-line-width', lw <= 62 ? 'estreito' : (lw >= 70 ? 'largo' : 'medio'));
    } catch (err) {
      try { document.documentElement.setAttribute('data-theme', 'papel'); document.documentElement.style.colorScheme = 'light'; } catch (e) {}
    }
  })();
