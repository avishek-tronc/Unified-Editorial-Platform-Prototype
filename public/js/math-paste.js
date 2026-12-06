/*
 * Turns equations found in pasted HTML into LaTeX, so the Outline Tool can store them as its
 * own editable KaTeX equations. Handles what journal and wiki pages put on the clipboard:
 *  - MathJax v2 (HTML-CSS / CommonHTML / SVG): <script type="math/tex|math/mml">, data-mathml,
 *    .MJX_Assistive_MathML <math>
 *  - MathJax v3: <mjx-container> with <mjx-assistive-mml><math>
 *  - KaTeX: <annotation encoding="application/x-tex">
 *  - plain MathML <math> (with or without a TeX annotation)
 *  - images whose alt text is TeX (Wikipedia, many CMSs) and data-tex / data-latex attributes
 * MathML without a TeX source is converted to LaTeX by mathmlToLatex().
 */
window.OLMath = (() => {
  // ---------- MathML -> LaTeX ----------
  const SYM = {
    'α': '\\alpha', 'β': '\\beta', 'γ': '\\gamma', 'δ': '\\delta', 'ε': '\\varepsilon', 'ϵ': '\\epsilon', 'ζ': '\\zeta', 'η': '\\eta',
    'θ': '\\theta', 'ϑ': '\\vartheta', 'ι': '\\iota', 'κ': '\\kappa', 'λ': '\\lambda', 'μ': '\\mu', 'ν': '\\nu', 'ξ': '\\xi', 'π': '\\pi',
    'ϖ': '\\varpi', 'ρ': '\\rho', 'ϱ': '\\varrho', 'σ': '\\sigma', 'ς': '\\varsigma', 'τ': '\\tau', 'υ': '\\upsilon', 'φ': '\\phi',
    'ϕ': '\\phi', 'χ': '\\chi', 'ψ': '\\psi', 'ω': '\\omega', 'Γ': '\\Gamma', 'Δ': '\\Delta', 'Θ': '\\Theta', 'Λ': '\\Lambda',
    'Ξ': '\\Xi', 'Π': '\\Pi', 'Σ': '\\Sigma', 'Υ': '\\Upsilon', 'Φ': '\\Phi', 'Ψ': '\\Psi', 'Ω': '\\Omega',
    '∞': '\\infty', '∂': '\\partial', '∇': '\\nabla', '∑': '\\sum', '∏': '\\prod', '∫': '\\int', '∬': '\\iint', '∮': '\\oint',
    '±': '\\pm', '∓': '\\mp', '×': '\\times', '÷': '\\div', '·': '\\cdot', '⋅': '\\cdot', '∙': '\\bullet', '•': '\\bullet', '∘': '\\circ',
    '−': '-', '–': '-', '≤': '\\leq', '≥': '\\geq', '≠': '\\neq', '≈': '\\approx', '≃': '\\simeq', '≅': '\\cong', '≡': '\\equiv',
    '∼': '\\sim', '∝': '\\propto', '≪': '\\ll', '≫': '\\gg', '→': '\\rightarrow', '←': '\\leftarrow', '↔': '\\leftrightarrow',
    '⇒': '\\Rightarrow', '⇐': '\\Leftarrow', '⇔': '\\Leftrightarrow', '⇌': '\\rightleftharpoons', '⟶': '\\longrightarrow',
    '↑': '\\uparrow', '↓': '\\downarrow', '∈': '\\in', '∉': '\\notin', '⊂': '\\subset', '⊆': '\\subseteq', '∪': '\\cup', '∩': '\\cap',
    '∀': '\\forall', '∃': '\\exists', '¬': '\\neg', '∧': '\\wedge', '∨': '\\vee', '∅': '\\emptyset', '°': '^{\\circ}', '′': "'",
    '″': "''", 'ℏ': '\\hbar', 'ℓ': '\\ell', 'Å': '\\text{Å}', '…': '\\ldots', '⋯': '\\cdots', '⋮': '\\vdots', '⋱': '\\ddots',
    '⟨': '\\langle', '⟩': '\\rangle', '〈': '\\langle', '〉': '\\rangle', '‖': '\\|', '∠': '\\angle', '⊥': '\\perp', '∥': '\\parallel',
    '⊗': '\\otimes', '⊕': '\\oplus', '†': '\\dagger', '‡': '\\ddagger', '√': '\\surd', '\u2061': '', '\u2062': '', '\u2063': '', '\u2064': '', '\u200b': ''
  };
  const BIG = new Set(['∑', '∏', '∫', '∬', '∮', '⋃', '⋂', 'lim', 'max', 'min', 'sup', 'inf']);
  const FUNCS = new Set(['sin', 'cos', 'tan', 'cot', 'sec', 'csc', 'sinh', 'cosh', 'tanh', 'log', 'ln', 'exp', 'lim', 'max', 'min', 'det', 'sup', 'inf', 'arg', 'deg', 'dim', 'ker', 'gcd', 'Pr', 'arcsin', 'arccos', 'arctan']);
  const ACCENT = { '^': '\\hat', 'ˆ': '\\hat', '̂': '\\hat', '~': '\\tilde', '˜': '\\tilde', '̃': '\\tilde', '¯': '\\overline', '‾': '\\overline', '̄': '\\bar', '_': '\\overline',
    '→': '\\vec', '⃗': '\\vec', '˙': '\\dot', '̇': '\\dot', '¨': '\\ddot', '̈': '\\ddot', '⏞': '\\overbrace', '︷': '\\overbrace' };
  const UNDER = { '_': '\\underline', '¯': '\\underline', '⏟': '\\underbrace', '︸': '\\underbrace' };

  const esc = s => s.replace(/[\\{}$%#&_^~]/g, c => ({ '\\': '\\backslash ', '~': '\\sim ', '^': '\\hat{}' }[c] || '\\' + c));
  function chars(s) {
    let out = '';
    for (const ch of s) out += SYM[ch] != null ? (SYM[ch] + (/^\\[a-zA-Z]+$/.test(SYM[ch]) ? ' ' : '')) : /[{}#$%&_]/.test(ch) ? '\\' + ch : ch;
    return out;
  }
  const grp = s => { s = s.trim(); return s.length === 1 || /^\\[a-zA-Z]+\s?$/.test(s) ? s.trim() : `{${s}}`; };
  const kids = el => [...el.children];

  function variant(el, body, isMi) {
    const v = el.getAttribute('mathvariant');
    if (v === 'bold' || v === 'bold-italic') return `\\mathbf{${body}}`;
    if (v === 'normal' && isMi) return el.textContent.trim().length === 1 && /[A-Za-z]/.test(el.textContent) ? `\\mathrm{${body}}` : body;
    if (v === 'double-struck') return `\\mathbb{${body}}`;
    if (v === 'script') return `\\mathcal{${body}}`;
    if (v === 'fraktur') return `\\mathfrak{${body}}`;
    if (v === 'sans-serif') return `\\mathsf{${body}}`;
    if (v === 'monospace') return `\\mathtt{${body}}`;
    return body;
  }

  function conv(el) {
    if (!el) return '';
    if (el.nodeType === 3) return chars(el.data.trim());
    if (el.nodeType !== 1) return '';
    const tag = el.localName.toLowerCase().replace(/^m:/, '');
    const c = kids(el);
    const all = () => c.map(conv).join(' ');
    switch (tag) {
      case 'math': case 'mrow': case 'mstyle': case 'mpadded': case 'merror': case 'mlabeledtr': return all();
      case 'semantics': {
        const tex = el.querySelector('annotation[encoding="application/x-tex"], annotation[encoding="TeX"], annotation[encoding="text/x-latex"]');
        return tex ? tex.textContent.trim() : conv(c[0]);
      }
      case 'annotation': case 'annotation-xml': case 'none': case 'mprescripts': case 'maligngroup': case 'malignmark': return '';
      case 'mi': {
        const t = el.textContent.trim();
        if (!t) return '';
        if (FUNCS.has(t)) return `\\${t} `;
        const body = t.length > 1 && !SYM[t] ? `\\mathrm{${chars(t)}}` : chars(t);
        return variant(el, body, true);
      }
      case 'mn': return variant(el, chars(el.textContent.trim()), false);
      case 'mo': {
        const t = el.textContent.trim();
        if (!t) return '';
        if (FUNCS.has(t)) return `\\${t} `;
        if (t === '{') return '\\{'; if (t === '}') return '\\}';
        if (t.length > 1 && !SYM[t] && /^[A-Za-z]+$/.test(t)) return `\\operatorname{${t}}`;
        return chars(t);
      }
      case 'mtext': { const t = el.textContent; return t.trim() ? `\\text{${esc(t)}}` : '\\ '; }
      case 'ms': return `\\text{"${esc(el.textContent)}"}`;
      case 'mspace': { const w = parseFloat(el.getAttribute('width') || '0'); return w >= 1 ? '\\quad ' : w > 0.2 ? '\\; ' : '\\, '; }
      case 'msup': return `${grp(conv(c[0]))}^${grp(conv(c[1]))}`;
      case 'msub': return `${grp(conv(c[0]))}_${grp(conv(c[1]))}`;
      case 'msubsup': return `${grp(conv(c[0]))}_${grp(conv(c[1]))}^${grp(conv(c[2]))}`;
      case 'mfrac': {
        const lt = el.getAttribute('linethickness');
        if (lt != null && parseFloat(lt) === 0) return `\\genfrac{}{}{0pt}{}{${conv(c[0])}}{${conv(c[1])}}`;
        return el.getAttribute('bevelled') === 'true' ? `{${conv(c[0])}}/{${conv(c[1])}}` : `\\frac{${conv(c[0])}}{${conv(c[1])}}`;
      }
      case 'msqrt': return `\\sqrt{${all()}}`;
      case 'mroot': return `\\sqrt[${conv(c[1])}]{${conv(c[0])}}`;
      case 'mfenced': {
        const open = el.getAttribute('open') ?? '('; const close = el.getAttribute('close') ?? ')';
        const sep = (el.getAttribute('separators') ?? ',').trim() || '';
        const f = d => d === '{' ? '\\{' : d === '}' ? '\\}' : d === '' ? '.' : chars(d);
        return `\\left${f(open)} ${c.map(conv).join(sep ? sep[0] + ' ' : ' ')} \\right${f(close)}`;
      }
      case 'menclose': return /box|roundedbox/.test(el.getAttribute('notation') || '') ? `\\boxed{${all()}}` : /updiagonalstrike|horizontalstrike/.test(el.getAttribute('notation') || '') ? `\\cancel{${all()}}` : all();
      case 'mphantom': return `\\phantom{${all()}}`;
      case 'mover': {
        const base = conv(c[0]); const o = (c[1] && c[1].textContent.trim()) || '';
        if (ACCENT[o] && (el.getAttribute('accent') === 'true' || c[1].localName === 'mo')) return `${ACCENT[o]}{${base}}`;
        if (BIG.has(c[0] && c[0].textContent.trim())) return `${base}^${grp(conv(c[1]))}`;
        return `\\overset{${conv(c[1])}}{${base}}`;
      }
      case 'munder': {
        const base = conv(c[0]); const u = (c[1] && c[1].textContent.trim()) || '';
        if (UNDER[u]) return `${UNDER[u]}{${base}}`;
        if (BIG.has(c[0] && c[0].textContent.trim())) return `${base}_${grp(conv(c[1]))}`;
        return `\\underset{${conv(c[1])}}{${base}}`;
      }
      case 'munderover': {
        const base = conv(c[0]);
        if (BIG.has(c[0] && c[0].textContent.trim())) return `${base}_${grp(conv(c[1]))}^${grp(conv(c[2]))}`;
        return `\\overset{${conv(c[2])}}{\\underset{${conv(c[1])}}{${base}}}`;
      }
      case 'mmultiscripts': {
        const base = conv(c[0]); const post = []; const pre = []; let into = post;
        c.slice(1).forEach(k => { if (k.localName === 'mprescripts') into = pre; else into.push(conv(k)); });
        const sc = a => { let s = ''; for (let i = 0; i < a.length; i += 2) { if (a[i]) s += `_{${a[i]}}`; if (a[i + 1]) s += `^{${a[i + 1]}}`; } return s; };
        return `${pre.length ? `{}${sc(pre)}` : ''}${grp(base)}${sc(post)}`;
      }
      case 'mtable': {
        const rows = c.filter(r => /^(mtr|mlabeledtr)$/.test(r.localName)).map(r => kids(r).filter(d => d.localName === 'mtd').map(conv).join(' & '));
        return `\\begin{matrix} ${rows.join(' \\\\ ')} \\end{matrix}`;
      }
      case 'mtr': return c.map(conv).join(' & ');
      case 'mtd': return all();
      default: return all() || chars(el.textContent.trim());
    }
  }
  function mathmlToLatex(math) {
    if (typeof math === 'string') {
      const d = new DOMParser().parseFromString(`<body>${math}</body>`, 'text/html');
      math = d.querySelector('math'); if (!math) return '';
    }
    const tex = math.querySelector('annotation[encoding="application/x-tex"], annotation[encoding="TeX"], annotation[encoding="text/x-latex"]');
    if (tex && tex.textContent.trim()) return tex.textContent.trim();
    return conv(math).replace(/\s+/g, ' ').replace(/\s*([{}^_])\s*/g, '$1').replace(/\\([a-zA-Z]+)([{}^_])/g, '\\$1$2').trim();
  }
  const isDisplayMathML = m => m && (m.getAttribute('display') === 'block' || m.getAttribute('mode') === 'display');

  // ---------- pasted HTML -> HTML with placeholders ----------
  // Each recognised equation is replaced by <span data-ol-tex="…" data-ol-display="0|1"></span>;
  // the editor swaps those for its own KaTeX equations after sanitising.
  const RENDERED = '.MathJax_Preview, .MathJax, .MathJax_CHTML, .MathJax_SVG, .MathJax_MathML, .mjx-chtml, .MathJax_SVG_Display, .MathJax_Display, mjx-container, .katex-display, .katex, math';
  function placeholder(doc, tex, display) {
    const s = doc.createElement('span');
    s.setAttribute('data-ol-tex', tex.trim());
    s.setAttribute('data-ol-display', display ? '1' : '0');
    return s;
  }
  function outermost(el, root) {
    let top = el;
    for (let p = el.parentElement; p && p !== root; p = p.parentElement) if (p.matches(RENDERED)) top = p;
    return top;
  }
  function texFromRendered(el) {
    // MathJax v2 keeps the source MathML in data-mathml; v3 and assistive MathML keep a <math>; KaTeX keeps a TeX annotation.
    const holder = el.matches('[data-mathml]') ? el : el.querySelector('[data-mathml]');
    if (holder) { const t = mathmlToLatex(holder.getAttribute('data-mathml')); if (t) return { tex: t, display: /display="block"/.test(holder.getAttribute('data-mathml')) }; }
    const ann = el.querySelector('annotation[encoding="application/x-tex"]');
    if (ann && ann.textContent.trim()) return { tex: ann.textContent.trim(), display: false };
    const m = el.localName === 'math' ? el : el.querySelector('math');
    if (m) { const t = mathmlToLatex(m); if (t) return { tex: t, display: isDisplayMathML(m) }; }
    const d = el.getAttribute('data-tex') || el.getAttribute('data-latex');
    if (d) return { tex: d, display: false };
    return null;
  }
  function convertHTML(html) {
    const doc = new DOMParser().parseFromString(`<body><div id="__r">${html}</div></body>`, 'text/html');
    const root = doc.getElementById('__r');
    let count = 0;

    // 1. MathJax v2 source scripts: the most faithful source. Drop the rendered copy beside them.
    root.querySelectorAll('script[type^="math/"]').forEach(sc => {
      const type = sc.getAttribute('type');
      const src = sc.textContent || '';
      const display = /mode=display/.test(type) || /display="block"/.test(src) || !!sc.closest('.MathJax_Display') || (sc.previousElementSibling && sc.previousElementSibling.matches('.MathJax_Display, .MathJax_SVG_Display'));
      const tex = /math\/tex/.test(type) ? src : mathmlToLatex(src);
      // the rendered output sits right before the script (preview + frame, possibly wrapped in a display div)
      let prev = sc.previousElementSibling;
      while (prev && prev.matches(RENDERED)) { const p = prev.previousElementSibling; prev.remove(); prev = p; }
      if (tex && tex.trim()) { sc.replaceWith(placeholder(doc, tex, display)); count++; } else sc.remove();
    });

    // 2. Rendered equations without a script (the usual case for a browser selection copy).
    let guard = 0;
    for (let el = root.querySelector(RENDERED); el && guard < 500; el = root.querySelector(RENDERED), guard++) {
      const top = outermost(el, root);
      if (top.matches('.MathJax_Preview')) { top.remove(); continue; }
      const found = texFromRendered(top);
      const display = !!(found && found.display) || top.matches('.MathJax_Display, .MathJax_SVG_Display, .katex-display') || top.getAttribute('display') === 'true' || isDisplayMathML(top.localName === 'math' ? top : null);
      if (found && found.tex) { top.replaceWith(placeholder(doc, found.tex, display)); count++; }
      else top.remove(); // rendered glyphs without a source would paste as garbage
    }

    // 3. Images and elements that carry TeX (Wikipedia math images, CMS data attributes).
    root.querySelectorAll('img.mwe-math-fallback-image-inline, img.mwe-math-fallback-image-display, img[class*="tex"], img[data-tex], img[data-latex], [data-tex], [data-latex]').forEach(el => {
      const tex = el.getAttribute('data-tex') || el.getAttribute('data-latex') || (el.tagName === 'IMG' ? (el.getAttribute('alt') || '') : '');
      if (!tex.trim()) return;
      const clean = tex.trim().replace(/^\{\\displaystyle\s*([\s\S]*)\}$/, '$1');
      el.replaceWith(placeholder(doc, clean, /display/.test(el.className))); count++;
    });
    // leftovers from MathJax that would show as stray text
    root.querySelectorAll('.MJX_Assistive_MathML, mjx-assistive-mml, .MathJax_Preview').forEach(n => n.remove());
    return { html: root.innerHTML, count };
  }

  // Plain-text paste: a MathML string, or TeX wrapped in $…$, $$…$$, \(…\) or \[…\].
  function fromPlainText(text) {
    const t = (text || '').trim();
    if (/^<math[\s>]/i.test(t) && /<\/math>\s*$/i.test(t)) { const tex = mathmlToLatex(t); return tex ? { tex, display: /display="block"/.test(t) } : null; }
    let m = t.match(/^\$\$([\s\S]+)\$\$$/) || t.match(/^\\\[([\s\S]+)\\\]$/);
    if (m) return { tex: m[1].trim(), display: true };
    m = t.match(/^\$([^$]+)\$$/) || t.match(/^\\\(([\s\S]+)\\\)$/);
    if (m) return { tex: m[1].trim(), display: false };
    return null;
  }

  return { mathmlToLatex, convertHTML, fromPlainText };
})();
