/* Coloration syntaxique légère pour les blocs <pre><code> des guides.
   Aucune dépendance, aucun réseau : fonctionne hors ligne.
   Ajoute des <span class="tok-*"> consommés par la feuille de style. */
(() => {
  'use strict';

  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

  const KEY = /^(?:def|class|return|import|from|for|in|if|else|elif|with|as|raise|while|break|continue|assert|not|and|or|pass|True|False|None|try|except|finally|lambda|yield|global|nonlocal|del|is|await|async|self|match|case|const|let|var|function|new|typeof|instanceof|export|default|extends|this|null|undefined|void|switch|do|throw|catch|interface|type|enum|public|private|protected|static|final|package|boolean|String|Integer|Double|Float|println)$/;
  const FUNC = /^(?:print|range|len|super|enumerate|map|filter|zip|sum|min|max|abs|round|int|float|str|bool|list|dict|set|tuple|sorted|reversed|open|isinstance|hasattr|getattr|setattr|type|np|pd|torch|tf|numpy|pandas|json|math|random|append|format|join|split|strip|lower|upper|replace)$/;

  const token = /#[^\n]*|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\b[A-Za-z_]\w*\b|\b\d+(?:\.\d+)?\b|[^A-Za-z0-9_#"']+/g;

  function classify(t) {
    if (t[0] === '#') return 'tok-comment';
    if (t[0] === '"' || t[0] === "'") return 'tok-string';
    if (/^\d/.test(t)) return 'tok-number';
    if (KEY.test(t)) return 'tok-key';
    if (FUNC.test(t)) return 'tok-func';
    if (/^[+\-*/%=<>!&|^~?:]+$/.test(t)) return 'tok-op';
    return '';
  }

  function run(el) {
    if (!el || el.dataset.hl === '1') return;
    const source = el.textContent;
    let out = '', m;
    token.lastIndex = 0;
    while ((m = token.exec(source)) !== null) {
      const t = m[0];
      const cls = classify(t);
      out += cls ? '<span class="' + cls + '">' + esc(t) + '</span>' : esc(t);
    }
    el.innerHTML = out;
    el.dataset.hl = '1';
  }

  function start() {
    document.querySelectorAll('pre code').forEach(run);
    document.querySelectorAll('pre').forEach(pre => {
      if (!pre.querySelector('code')) run(pre);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();
