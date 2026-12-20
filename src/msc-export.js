'use strict';

/**
 * MSC export — turns an uploaded manuscript (.docx) into the
 * "UEP MSC Exchange" format, version 1.0, as JSON and as XML.
 *
 * The two formats carry the same content:
 *   - source file and document properties
 *   - front matter (title, authors, affiliations, correspondence, ORCID, keywords)
 *   - body sections in reading order, each a list of blocks:
 *       paragraph · heading · list · figure (image, base64) · table (rows / cells)
 *       · graph (native Word chart: type, title, axes, series, data points)
 *       · equation (display formula)
 *   - equations (OMML from Word, converted to LaTeX and plain text)
 *   - references (text, DOI, URL)
 *   - embedded objects (OLE, e.g. ChemDraw) and statistics
 *
 * Schemas: public/schemas/uep-msc-1.0.schema.json (JSON Schema 2020-12)
 * and public/schemas/uep-msc-1.0.xsd (XML Schema). Documentation:
 * docs/MSC_EXPORT_SCHEMA.md.
 */
const crypto = require('crypto');
const path = require('path');
const JSZip = require('jszip');
const mammoth = require('mammoth');
const { DOMParser } = require('@xmldom/xmldom');
const { parseForPreview } = require('./integrity');
const { buildOutline } = require('./outline');

const SCHEMA_VERSION = '1.0';
const SCHEMA_NS = 'urn:uep:msc-exchange:1.0';
const JSON_SCHEMA_ID = 'https://unified-editorial-platform.onrender.com/schemas/uep-msc-1.0.schema.json';
const XSD_URL = 'https://unified-editorial-platform.onrender.com/schemas/uep-msc-1.0.xsd';

const EQ = (n) => `\u27E6EQ:${n}\u27E7`;
const GR = (rid) => `\u27E6GRAPH:${rid}\u27E7`;
const PLACEHOLDER_RE = /\u27E6(EQ|GRAPH):([^\u27E7]+)\u27E7/g;

const sha256 = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
const xmlDecode = (s) => String(s).replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(+d)).replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16))).replace(/&amp;/g, '&');
const parseXml = (s) => new DOMParser({ onError: () => {} }).parseFromString(s, 'text/xml');
const kids = (n) => Array.from(n.childNodes || []).filter(c => c.nodeType === 1);
const local = (n) => n.localName || String(n.nodeName).replace(/^.*:/, '');
const kid = (n, name) => n && kids(n).find(c => local(c) === name);
const descendants = (n, name) => {
  const out = [];
  (function walk(x) { kids(x).forEach(c => { if (local(c) === name) out.push(c); walk(c); }); })(n);
  return out;
};
const attr = (n, name) => {
  if (!n || !n.attributes) return null;
  for (const a of Array.from(n.attributes)) if (a.name === name || a.localName === name) return a.value;
  return null;
};

// ---------------------------------------------------------------- OMML → LaTeX

const NARY_LATEX = { '∑': '\\sum', '∏': '\\prod', '∫': '\\int', '∬': '\\iint', '∭': '\\iiint', '∮': '\\oint', '⋃': '\\bigcup', '⋂': '\\bigcap' };
const SYMBOL_LATEX = {
  α: '\\alpha', β: '\\beta', γ: '\\gamma', δ: '\\delta', ε: '\\epsilon', ζ: '\\zeta', η: '\\eta', θ: '\\theta', κ: '\\kappa',
  λ: '\\lambda', μ: '\\mu', ν: '\\nu', ξ: '\\xi', π: '\\pi', ρ: '\\rho', σ: '\\sigma', τ: '\\tau', φ: '\\phi', χ: '\\chi',
  ψ: '\\psi', ϵ: '\\epsilon', ϕ: '\\phi', ϑ: '\\vartheta', ω: '\\omega', Γ: '\\Gamma', Δ: '\\Delta', Θ: '\\Theta', Λ: '\\Lambda', Π: '\\Pi', Σ: '\\Sigma', Φ: '\\Phi',
  Ψ: '\\Psi', Ω: '\\Omega', '×': '\\times', '·': '\\cdot', '±': '\\pm', '∓': '\\mp', '≤': '\\leq', '≥': '\\geq', '≠': '\\neq',
  '≈': '\\approx', '∞': '\\infty', '→': '\\rightarrow', '←': '\\leftarrow', '⇌': '\\rightleftharpoons', '∂': '\\partial',
  '∇': '\\nabla', '°': '^{\\circ}', '∝': '\\propto', '−': '-', '…': '\\ldots', '⋯': '\\cdots', '∈': '\\in', '√': '\\surd', 'Å': '\\text{\\AA}', 'Å': '\\text{\\AA}'
};
const latexText = (s) => Array.from(s).map(ch => SYMBOL_LATEX[ch] ? `${SYMBOL_LATEX[ch]} ` : (/[$%&_{}]/.test(ch) ? `\\${ch}` : ch)).join('');
const grp = (s) => (s.length === 1 ? s : `{${s}}`);

// Word numbers equations as "expression#(1)" inside an equation array
const tagNumber = (row) => row.replace(/\s*#\s*\\left\(\s*([^()]*?)\s*\\right\)\s*$/, ' \\tag{$1}').replace(/\s*#\s*\(([^()]*)\)\s*$/, ' \\tag{$1}');

function ommlToLatex(node) {
  const all = (n) => kids(n).map(ommlToLatex).join('');
  const part = (n, name) => { const c = kid(n, name); return c ? all(c) : ''; };
  const prop = (n, prName, valName) => { const pr = kid(n, prName); const v = pr && kid(pr, valName); return v ? attr(v, 'm:val') || attr(v, 'val') : null; };
  switch (local(node)) {
    case 'r': { const t = descendants(node, 't').map(x => x.textContent).join(''); return latexText(t); }
    case 't': return latexText(node.textContent);
    case 'f': {
      const type = prop(node, 'fPr', 'type');
      return type === 'lin' ? `${part(node, 'num')}/${part(node, 'den')}` : `\\frac{${part(node, 'num')}}{${part(node, 'den')}}`;
    }
    case 'sSup': return `${grp(part(node, 'e'))}^{${part(node, 'sup')}}`;
    case 'sSub': return `${grp(part(node, 'e'))}_{${part(node, 'sub')}}`;
    case 'sSubSup': return `${grp(part(node, 'e'))}_{${part(node, 'sub')}}^{${part(node, 'sup')}}`;
    case 'sPre': return `{}_{${part(node, 'sub')}}^{${part(node, 'sup')}}${part(node, 'e')}`;
    case 'rad': { const deg = part(node, 'deg'); return deg ? `\\sqrt[${deg}]{${part(node, 'e')}}` : `\\sqrt{${part(node, 'e')}}`; }
    case 'nary': {
      const chr = prop(node, 'naryPr', 'chr') || '∫';
      const sub = part(node, 'sub'); const sup = part(node, 'sup');
      return `${NARY_LATEX[chr] || latexText(chr)}${sub ? `_{${sub}}` : ''}${sup ? `^{${sup}}` : ''} ${part(node, 'e')}`;
    }
    case 'd': {
      const beg = prop(node, 'dPr', 'begChr'); const end = prop(node, 'dPr', 'endChr');
      const inner = kids(node).filter(c => local(c) === 'e').map(all).join(prop(node, 'dPr', 'sepChr') || ',');
      const L = beg == null ? '(' : beg; const R = end == null ? ')' : end;
      const esc = (c) => (c === '{' ? '\\{' : c === '}' ? '\\}' : c === '' ? '.' : c);
      return `\\left${esc(L)}${inner}\\right${esc(R)}`;
    }
    case 'acc': { const chr = prop(node, 'accPr', 'chr') || '\u0302'; const cmd = { '\u0302': 'hat', '\u0303': 'tilde', '\u0307': 'dot', '\u0308': 'ddot', '\u20D7': 'vec', '\u0305': 'bar', '¯': 'bar' }[chr] || 'hat'; return `\\${cmd}{${part(node, 'e')}}`; }
    case 'bar': return `\\overline{${part(node, 'e')}}`;
    case 'func': return `\\operatorname{${part(node, 'fName')}}${part(node, 'e')}`;
    case 'limLow': return `${part(node, 'e')}_{${part(node, 'lim')}}`;
    case 'limUpp': return `${part(node, 'e')}^{${part(node, 'lim')}}`;
    case 'groupChr': return `\\underbrace{${part(node, 'e')}}`;
    case 'box': case 'borderBox': case 'phant': return part(node, 'e');
    case 'eqArr': return `\\begin{aligned}${kids(node).filter(c => local(c) === 'e').map(all).map(tagNumber).join(' \\\\ ')}\\end{aligned}`;
    case 'm': return `\\begin{matrix}${kids(node).filter(c => local(c) === 'mr').map(r => kids(r).filter(c => local(c) === 'e').map(all).join(' & ')).join(' \\\\ ')}\\end{matrix}`;
    default:
      if (/Pr$/.test(local(node))) return ''; // property elements carry no content
      return all(node);
  }
}

function equationFromOmml(xml, id, display) {
  const doc = parseXml(`<m:wrap xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">${xml}</m:wrap>`);
  const root = doc.documentElement;
  const maths = descendants(root, 'oMath');
  const latex = maths.map(ommlToLatex).join(' \\\\ ').replace(/\s+/g, ' ').trim();
  const text = descendants(root, 't').map(t => t.textContent).join('').replace(/\s+/g, ' ').trim();
  return { id, display, text, latex, omml: xml };
}

// ---------------------------------------------------------------- charts (graphs)

const CHART_TYPES = {
  barChart: 'bar', bar3DChart: 'bar', lineChart: 'line', line3DChart: 'line', pieChart: 'pie', pie3DChart: 'pie',
  ofPieChart: 'pie', doughnutChart: 'doughnut', areaChart: 'area', area3DChart: 'area', scatterChart: 'scatter',
  bubbleChart: 'bubble', radarChart: 'radar', stockChart: 'stock', surfaceChart: 'surface', surface3DChart: 'surface'
};

function cacheValues(node) {
  if (!node) return [];
  const cache = descendants(node, 'strCache')[0] || descendants(node, 'numCache')[0] || descendants(node, 'strLit')[0] || descendants(node, 'numLit')[0];
  if (!cache) return [];
  const pts = [];
  descendants(cache, 'pt').forEach(pt => { const v = kid(pt, 'v'); pts[+attr(pt, 'idx') || 0] = v ? v.textContent : null; });
  return Array.from(pts, v => (v === undefined ? null : v));
}
const richText = (n) => (n ? descendants(n, 't').map(t => t.textContent).join('').trim() || descendants(n, 'v').map(t => t.textContent).join('').trim() : '');
const num = (v) => (v == null || v === '' || isNaN(+v) ? v : +v);

function parseChart(xml, partName) {
  const doc = parseXml(xml);
  const chart = descendants(doc.documentElement, 'chart')[0] || doc.documentElement;
  const plot = descendants(chart, 'plotArea')[0];
  const title = richText(kid(chart, 'title'));
  const types = [];
  const series = [];
  if (plot) {
    kids(plot).filter(c => CHART_TYPES[local(c)]).forEach(group => {
      let type = CHART_TYPES[local(group)];
      const dir = kid(group, 'barDir');
      if (type === 'bar' && dir && attr(dir, 'val') === 'col') type = 'column';
      types.push(type);
      kids(group).filter(c => local(c) === 'ser').forEach(ser => {
        const name = richText(kid(ser, 'tx'));
        const xs = cacheValues(kid(ser, 'cat') || kid(ser, 'xVal'));
        const ys = cacheValues(kid(ser, 'val') || kid(ser, 'yVal'));
        const sizes = cacheValues(kid(ser, 'bubbleSize'));
        const isXY = !!(kid(ser, 'xVal'));
        const points = ys.map((y, i) => {
          const p = isXY ? { x: num(xs[i]), y: num(y) } : { category: xs[i] != null ? String(xs[i]) : String(i + 1), value: num(y) };
          if (sizes[i] != null) p.size = num(sizes[i]);
          return p;
        });
        series.push({ name: name || `Series ${series.length + 1}`, chartType: type, points });
      });
    });
  }
  const axes = plot ? kids(plot).filter(c => /^(catAx|valAx|dateAx|serAx)$/.test(local(c))).map(ax => {
    const pos = kid(ax, 'axPos');
    return { kind: local(ax).replace('Ax', ''), position: pos ? attr(pos, 'val') : null, title: richText(kid(ax, 'title')) || null };
  }) : [];
  return { chartType: types.length > 1 ? 'combo' : (types[0] || 'unknown'), title: title || null, axes, series, sourcePart: partName };
}

// ---------------------------------------------------------------- docx preparation

/**
 * Reads the .docx package: document properties, equations and charts.
 * Equations and charts (which the HTML conversion drops) are swapped for
 * placeholder text, so their place in the reading order is kept.
 */
async function prepareDocx(buffer) {
  const zip = await JSZip.loadAsync(buffer);
  const docPath = 'word/document.xml';
  let xml = await zip.file(docPath).async('string');
  const relsFile = zip.file('word/_rels/document.xml.rels');
  const rels = {};
  if (relsFile) {
    const r = await relsFile.async('string');
    (r.match(/<Relationship\b[^>]*>/g) || []).forEach(tag => {
      const id = (tag.match(/\bId="([^"]+)"/) || [])[1];
      const target = (tag.match(/\bTarget="([^"]+)"/) || [])[1];
      const type = (tag.match(/\bType="([^"]+)"/) || [])[1] || '';
      if (id) rels[id] = { target, type };
    });
  }

  // equations: display (oMathPara) first, then inline (oMath)
  const equations = [];
  const addEq = (match, display) => {
    const id = `E${equations.length + 1}`;
    equations.push(equationFromOmml(match, id, display));
    return `<w:r><w:t xml:space="preserve">${EQ(id)}</w:t></w:r>`;
  };
  xml = xml.replace(/<m:oMathPara\b[\s\S]*?<\/m:oMathPara>/g, m => addEq(m, 'block'));
  xml = xml.replace(/<m:oMath\b[^>]*>[\s\S]*?<\/m:oMath>/g, m => addEq(m, 'inline'));

  // native Word charts (graphs)
  const charts = {};
  const chartTag = /<[A-Za-z0-9]+:chart\b[^>]*\br:id="([^"]+)"/;
  const swapChart = (block) => {
    const m = block.match(chartTag);
    if (!m) return block;
    charts[m[1]] = null;
    return `<w:t xml:space="preserve">${GR(m[1])}</w:t>`;
  };
  xml = xml.replace(/<mc:AlternateContent>[\s\S]*?<\/mc:AlternateContent>/g, b => (chartTag.test(b) && !/<mc:AlternateContent>[\s\S]*<mc:AlternateContent>/.test(b) ? swapChart(b) : b));
  xml = xml.replace(/<w:drawing>[\s\S]*?<\/w:drawing>/g, swapChart);
  for (const rid of Object.keys(charts)) {
    const rel = rels[rid];
    if (!rel) continue;
    const part = path.posix.normalize(path.posix.join('word', rel.target.replace(/^\//, '').replace(/^word\//, '')));
    const f = zip.file(part);
    if (f) charts[rid] = parseChart(await f.async('string'), part);
  }

  // embedded objects (OLE): ChemDraw structures, Excel sheets, …
  const embeddedObjects = [];
  (xml.match(/<o:OLEObject\b[^>]*>/g) || []).forEach(tag => {
    const progId = (tag.match(/\bProgID="([^"]+)"/) || [])[1] || null;
    const rid = (tag.match(/\br:id="([^"]+)"/) || [])[1];
    const rel = rid && rels[rid];
    const part = rel ? path.posix.normalize(path.posix.join('word', rel.target)) : null;
    const f = part && zip.file(part);
    embeddedObjects.push({ id: `O${embeddedObjects.length + 1}`, progId, fileName: part ? path.posix.basename(part) : null, sizeBytes: f && f._data ? f._data.uncompressedSize : null });
  });

  // document properties
  const props = {};
  const core = zip.file('docProps/core.xml');
  if (core) {
    const c = await core.async('string');
    const get = (tag) => { const m = c.match(new RegExp(`<${tag}\\b[^>]*>([\\s\\S]*?)</${tag}>`)); return m ? xmlDecode(m[1]).trim() || null : null; };
    Object.assign(props, { title: get('dc:title'), subject: get('dc:subject'), creator: get('dc:creator'), keywords: get('cp:keywords'), lastModifiedBy: get('cp:lastModifiedBy'), created: get('dcterms:created'), modified: get('dcterms:modified') });
  }

  zip.file(docPath, xml);
  const prepared = await zip.generateAsync({ type: 'nodebuffer' });
  return { prepared, equations, charts, embeddedObjects, props };
}

// ---------------------------------------------------------------- HTML → blocks

function imageSize(buf, mediaType) {
  try {
    if (mediaType === 'image/png' && buf.length > 24) return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
    if (mediaType === 'image/gif' && buf.length > 10) return { width: buf.readUInt16LE(6), height: buf.readUInt16LE(8) };
    if (mediaType === 'image/jpeg') {
      let i = 2;
      while (i + 9 < buf.length) {
        if (buf[i] !== 0xff) { i++; continue; }
        const marker = buf[i + 1];
        const len = buf.readUInt16BE(i + 2);
        if (marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker)) return { width: buf.readUInt16BE(i + 7), height: buf.readUInt16BE(i + 5) };
        i += 2 + len;
      }
    }
  } catch (e) { /* unknown size */ }
  return { width: null, height: null };
}

const EXT = { 'image/png': 'png', 'image/jpeg': 'jpg', 'image/gif': 'gif', 'image/bmp': 'bmp', 'image/tiff': 'tif', 'image/svg+xml': 'svg', 'image/x-emf': 'emf', 'image/x-wmf': 'wmf' };

const MARKS = { strong: 'bold', b: 'bold', em: 'italic', i: 'italic', u: 'underline', s: 'strike', del: 'strike', strike: 'strike', sup: 'superscript', sub: 'subscript' };
const CAPTION_RE = /^(figure|fig\.|scheme|chart|graph|table)\s*(S?\d+[A-Za-z]?|[IVX]+)\s*[.:|]\s*/i;

function makeContext(eqIndex, charts) {
  const ctx = { eqIndex, charts, counters: { p: 0, fig: 0, tbl: 0, graph: 0 }, usedCharts: new Set() };
  return ctx;
}

/** Inline runs of an element: [{ text, marks?, href? } | { formula, text }]. Collects images and graph placeholders. */
function inlineRuns(node, ctx, sink, marks = [], href = null) {
  const runs = [];
  const pushText = (text) => {
    if (!text) return;
    let last = 0; let m;
    PLACEHOLDER_RE.lastIndex = 0;
    while ((m = PLACEHOLDER_RE.exec(text))) {
      if (m.index > last) runs.push(textRun(text.slice(last, m.index), marks, href));
      if (m[1] === 'EQ') { const eq = ctx.eqIndex[m[2]]; runs.push({ formula: m[2], text: eq ? eq.latex || eq.text : '' }); if (eq) sink.inlineEquations.push(m[2]); }
      else sink.graphs.push(m[2]);
      last = m.index + m[0].length;
    }
    if (last < text.length) runs.push(textRun(text.slice(last), marks, href));
  };
  Array.from(node.childNodes || []).forEach(c => {
    if (c.nodeType === 3) return pushText(c.nodeValue);
    if (c.nodeType !== 1) return;
    const tag = local(c).toLowerCase();
    if (tag === 'img') { sink.images.push({ src: attr(c, 'src') || '', alt: attr(c, 'alt') || '' }); return; }
    if (tag === 'br') { runs.push(textRun('\n', marks, href)); return; }
    if (tag === 'a') { const h = attr(c, 'href'); runs.push(...inlineRuns(c, ctx, sink, marks, h && !/^#/.test(h) ? h : href)); return; }
    const mk = MARKS[tag];
    runs.push(...inlineRuns(c, ctx, sink, mk && !marks.includes(mk) ? [...marks, mk] : marks, href));
  });
  return mergeRuns(runs);
}
function textRun(text, marks, href) { const r = { text }; if (marks.length) r.marks = [...marks]; if (href) r.href = href; return r; }
function mergeRuns(runs) {
  const out = [];
  runs.forEach(r => {
    const prev = out[out.length - 1];
    if (prev && r.text != null && prev.text != null && !r.formula && !prev.formula && String(prev.marks) === String(r.marks) && prev.href === r.href) prev.text += r.text;
    else out.push({ ...r });
  });
  return out.filter(r => r.formula || r.text !== '');
}
const runsText = (runs) => runs.map(r => (r.formula ? r.text : r.text)).join('').replace(/[ \t]+/g, ' ').replace(/ ?\n ?/g, '\n').trim();

function figureFromImage(img, ctx) {
  const m = /^data:([^;,]+);base64,(.*)$/s.exec(img.src);
  if (!m) return null;
  const mediaType = m[1];
  const buf = Buffer.from(m[2], 'base64');
  const n = ++ctx.counters.fig;
  return {
    type: 'figure', id: `F${n}`, label: null, caption: null, altText: img.alt || null,
    image: { mediaType, fileName: `figure-${n}.${EXT[mediaType] || 'bin'}`, sizeBytes: buf.length, sha256: sha256(buf), ...imageSize(buf, mediaType), encoding: 'base64', data: m[2] }
  };
}

function graphBlock(rid, ctx) {
  const chart = ctx.charts[rid];
  ctx.usedCharts.add(rid);
  const n = ++ctx.counters.graph;
  return { type: 'graph', id: `G${n}`, label: null, caption: null, ...(chart || { chartType: 'unknown', title: null, axes: [], series: [], sourcePart: null }) };
}

/** Converts one top-level HTML element into blocks. */
function elementBlocks(el, ctx) {
  const tag = local(el).toLowerCase();
  const sink = () => ({ images: [], graphs: [], inlineEquations: [] });
  const out = [];
  const media = (s) => {
    s.images.forEach(img => { const f = figureFromImage(img, ctx); if (f) out.push(f); });
    s.graphs.forEach(rid => out.push(graphBlock(rid, ctx)));
  };

  if (/^h[1-6]$/.test(tag)) {
    const s = sink(); const content = inlineRuns(el, ctx, s);
    const text = runsText(content);
    if (text) out.push({ type: 'heading', level: +tag[1], text, content });
    media(s);
    return out;
  }
  if (tag === 'p' || tag === 'blockquote') {
    const s = sink(); const content = inlineRuns(el, ctx, s);
    const text = runsText(content);
    const onlyFormula = content.length && content.every(r => r.formula || !r.text.trim());
    if (onlyFormula && content.filter(r => r.formula).length) {
      content.filter(r => r.formula).forEach(r => out.push({ type: 'equation', ref: r.formula, display: 'block', text: r.text }));
    } else if (text) {
      out.push({ type: 'paragraph', id: `P${++ctx.counters.p}`, text, content });
    }
    media(s);
    return out;
  }
  if (tag === 'ul' || tag === 'ol') {
    const s = sink();
    const items = kids(el).filter(li => local(li).toLowerCase() === 'li').map(li => { const content = inlineRuns(li, ctx, s); return { text: runsText(content), content }; });
    out.push({ type: 'list', ordered: tag === 'ol', items });
    media(s);
    return out;
  }
  if (tag === 'table') return tableBlocks(el, ctx);
  return out;
}

function tableBlocks(el, ctx) {
  const rows = [];
  const cellMedia = [];
  const trs = descendants(el, 'tr').filter(tr => {
    let p = tr.parentNode; // ignore rows of nested tables
    while (p && p !== el) { if (local(p).toLowerCase() === 'table') return false; p = p.parentNode; }
    return true;
  });
  trs.forEach(tr => {
    const cells = kids(tr).filter(c => /^(td|th)$/i.test(local(c))).map(td => {
      const s = { images: [], graphs: [], inlineEquations: [] };
      const parts = kids(td).length ? kids(td).map(k => inlineRuns(k, ctx, s)) : [inlineRuns(td, ctx, s)];
      const content = mergeRuns(parts.flatMap((r, i) => (i ? [{ text: '\n' }, ...r] : r)));
      const cell = { header: /^th$/i.test(local(td)), colspan: +(attr(td, 'colspan') || 1), rowspan: +(attr(td, 'rowspan') || 1), text: runsText(content), content };
      cellMedia.push({ cell, s });
      return cell;
    });
    rows.push({ cells });
  });
  // header row heuristic: first row fully bold → header cells
  if (rows.length > 1 && rows[0].cells.every(c => !c.text || c.content.every(r => r.formula || !r.text.trim() || (r.marks || []).includes('bold')))) rows[0].cells.forEach(c => { c.header = true; });

  const nonCaptionText = cellMedia.filter(({ cell }) => cell.text && !(CAPTION_RE.test(cell.text) && !/^table/i.test(cell.text)));
  const hasMedia = cellMedia.some(({ s }) => s.images.length || s.graphs.length);
  // layout table that only holds figures and their captions → figures, not a data table
  if (hasMedia && nonCaptionText.length === 0) {
    const out = [];
    cellMedia.forEach(({ cell, s }) => {
      s.images.forEach(img => { const f = figureFromImage(img, ctx); if (f) out.push(f); });
      s.graphs.forEach(rid => out.push(graphBlock(rid, ctx)));
      if (cell.text) out.push({ type: 'paragraph', id: `P${++ctx.counters.p}`, text: cell.text, content: cell.content });
    });
    return out;
  }
  const columnCount = rows.reduce((n, r) => Math.max(n, r.cells.reduce((k, c) => k + c.colspan, 0)), 0);
  const table = { type: 'table', id: `T${++ctx.counters.tbl}`, label: null, caption: null, rowCount: rows.length, columnCount, rows, footnotes: [] };
  cellMedia.forEach(({ cell, s }) => {
    const imgs = s.images.map(img => figureFromImage(img, ctx)).filter(Boolean).map(f => ({ ...f.image, altText: f.altText }));
    if (imgs.length) cell.images = imgs;
  });
  return [table];
}

/** Attaches "Figure n." / "Table n." caption paragraphs to their figure, graph or table. */
function attachCaptions(blocks) {
  const isVisual = (b) => b && (b.type === 'figure' || b.type === 'graph');
  const out = [];
  for (let i = 0; i < blocks.length; i++) {
    const b = blocks[i];
    if (b.type === 'paragraph') {
      const m = CAPTION_RE.exec(b.text);
      if (m) {
        const isTable = /^table/i.test(m[1]);
        const label = b.text.slice(0, m[0].length).replace(/[\s.:|]+$/, '').trim();
        const caption = b.text.slice(m[0].length).trim();
        let target = null;
        if (isTable) {
          if (blocks[i + 1] && blocks[i + 1].type === 'table' && !blocks[i + 1].caption) target = blocks[i + 1];
          else if (out.length && out[out.length - 1].type === 'table' && !out[out.length - 1].caption) target = out[out.length - 1];
        } else {
          // the caption usually follows the image; collect a run of unlabelled visuals above it
          const prev = out[out.length - 1];
          if (isVisual(prev) && !prev.caption) target = prev;
          else if (isVisual(blocks[i + 1]) && !blocks[i + 1].caption) target = blocks[i + 1];
        }
        if (target) { target.label = label; target.caption = caption; target.captionContent = trimLabel(b.content, m[0].length); continue; }
      }
    }
    // table footnotes: short paragraphs starting with a superscript letter or "a" right after a table
    const prev = out[out.length - 1];
    if (b.type === 'paragraph' && prev && prev.type === 'table' && /^(\(?[a-z]\)|[a-z] |\*)/.test(b.text) && b.content[0] && (b.content[0].marks || []).includes('superscript')) { prev.footnotes.push(b.text); continue; }
    out.push(b);
  }
  return out;
}
function trimLabel(content, n) {
  const out = []; let skip = n;
  content.forEach(r => {
    if (skip <= 0 || r.formula) { out.push(r); return; }
    const t = r.text || '';
    if (t.length <= skip) { skip -= t.length; return; }
    out.push({ ...r, text: t.slice(skip) }); skip = 0;
  });
  if (out[0] && out[0].text) out[0].text = out[0].text.replace(/^\s+/, '');
  return out.filter(r => r.formula || r.text);
}

function htmlBlocks(html, ctx) {
  if (!html || !html.trim()) return [];
  const doc = parseXml(`<root>${html}</root>`);
  return attachCaptions(kids(doc.documentElement).flatMap(el => elementBlocks(el, ctx)));
}

// ---------------------------------------------------------------- references

function referenceList(html, ctx) {
  const blocks = htmlBlocks(html, ctx);
  const items = [];
  blocks.forEach(b => {
    if (b.type === 'list') b.items.forEach(it => items.push(it));
    else if (b.type === 'paragraph') items.push({ text: b.text, content: b.content });
  });
  return items.filter(it => it.text.length > 15).map((it, i) => {
    const doi = (it.text.match(/\b(10\.\d{4,9}\/[^\s"<>]+[^\s"<>.,;)\]])/) || [])[1] || null;
    const url = (it.text.match(/https?:\/\/[^\s"<>]+[^\s"<>.,;)\]]/) || [])[0] || null;
    const lead = it.text.match(/^\s*(\[\d+\]|\(\d+\)|\d+[.)])\s*/);
    return { id: `R${i + 1}`, seq: i + 1, label: lead ? lead[1] : null, text: lead ? it.text.slice(lead[0].length) : it.text, doi, url, content: it.content };
  });
}

// ---------------------------------------------------------------- main

/**
 * Builds the UEP MSC Exchange 1.0 object from a .docx buffer.
 * @returns {Promise<object>} canonical export (serialise with toJson / toXml)
 */
async function buildExport(buffer, originalName, opts = {}) {
  const parsed = await parseForPreview(buffer, originalName);
  if (!parsed.valid) {
    const err = new Error(parsed.formatErrors.map(e => `${e.message} ${e.remediation}`).join(' '));
    err.status = 422;
    throw err;
  }
  const { prepared, equations, charts, embeddedObjects, props } = await prepareDocx(buffer);
  const { value: html } = await mammoth.convertToHtml({ buffer: prepared });
  const outline = buildOutline(html, parsed, { keepFront: true });
  const eqIndex = Object.fromEntries(equations.map(e => [e.id, e]));
  const ctx = makeContext(eqIndex, charts);

  const frontSec = outline.sections.find(s => s.key === 'front');
  const frontBlocks = frontSec ? htmlBlocks(frontSec.html, ctx) : [];
  const refSec = outline.sections.find(s => s.key === 'references');
  const references = refSec ? referenceList(refSec.html, ctx) : [];

  const sections = outline.sections.filter(s => s.key !== 'front' && s.key !== 'references').map((s, i) => ({
    id: `S${i + 1}`,
    type: s.key,
    label: s.label,
    title: s.heading || s.label,
    blocks: htmlBlocks(s.html, ctx)
  }));

  const kwSec = sections.find(s => s.type === 'keywords');
  const keywords = kwSec
    ? kwSec.blocks.filter(b => b.type === 'paragraph').map(b => b.text).join('; ').split(/\s*[;,•·]\s*/).map(k => k.replace(/\.$/, '').trim()).filter(Boolean)
    : (props.keywords ? props.keywords.split(/\s*[;,]\s*/).filter(Boolean) : []);

  // graphs referenced by relationship but not reached through the body → keep them at the end
  const orphanGraphs = Object.keys(charts).filter(rid => !ctx.usedCharts.has(rid)).map(rid => graphBlock(rid, ctx));
  if (orphanGraphs.length) sections.push({ id: `S${sections.length + 1}`, type: 'unplaced', label: 'Unplaced graphs', title: 'Unplaced graphs', blocks: orphanGraphs });

  const meta = parsed.meta || {};
  const corrName = (meta.correspondingAuthor || '').trim();
  const authors = (meta.authors || []).map((name, i) => {
    const a = { seq: i + 1, name, corresponding: !!corrName && (name === corrName || name.includes(corrName) || corrName.includes(name)) };
    return a;
  });

  const all = sections.flatMap(s => s.blocks).concat(frontBlocks);
  const count = (t) => all.filter(b => b.type === t).length;
  const cellImages = all.filter(b => b.type === 'table').reduce((n, t) => n + t.rows.reduce((k, r) => k + r.cells.reduce((j, c) => j + (c.images ? c.images.length : 0), 0), 0), 0);
  const words = (s) => (s.match(/[A-Za-z0-9À-ɏ]+/g) || []).length;
  const textOf = (b) => (b.type === 'list' ? b.items.map(it => it.text).join(' ') : b.type === 'table' ? b.rows.map(r => r.cells.map(c => c.text).join(' ')).join(' ') : [b.text, b.caption].filter(Boolean).join(' '));

  return {
    $schema: JSON_SCHEMA_ID,
    schema: { name: 'UEP MSC Exchange', version: SCHEMA_VERSION, namespace: SCHEMA_NS },
    source: {
      fileName: originalName,
      mediaType: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
      sizeBytes: buffer.length,
      sha256: sha256(buffer),
      exportedAt: new Date().toISOString(),
      exportedBy: opts.exportedBy || null,
      generator: 'Unified Editorial Platform prototype',
      documentProperties: props
    },
    front: {
      articleType: outline.articleType,
      title: meta.title || props.title || '',
      authors,
      affiliations: (meta.affiliations || []).map((text, i) => ({ id: `aff${i + 1}`, text })),
      correspondence: { name: corrName || null, email: meta.correspondingEmail || null },
      orcids: meta.orcids || [],
      keywords,
      blocks: frontBlocks
    },
    body: { sections },
    references,
    equations,
    embeddedObjects,
    missingSections: outline.missing,
    statistics: {
      sections: sections.length,
      paragraphs: count('paragraph'),
      words: sections.reduce((n, s) => n + s.blocks.reduce((k, b) => k + words(textOf(b)), 0), 0),
      figures: count('figure'),
      tableCellImages: cellImages,
      tables: count('table'),
      graphs: count('graph'),
      equations: equations.length,
      references: references.length,
      embeddedObjects: embeddedObjects.length
    }
  };
}

const toJson = (doc) => JSON.stringify(doc, null, 2);

// ---------------------------------------------------------------- XML serialisation

const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]))
  // characters not allowed in XML 1.0
  .replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\uFFFE\uFFFF]/g, '');
const attrs = (o) => Object.entries(o).filter(([, v]) => v !== null && v !== undefined && v !== '').map(([k, v]) => ` ${k}="${esc(v)}"`).join('');
const el = (name, a, inner) => (inner === undefined || inner === null || inner === '' ? `<${name}${attrs(a || {})}/>` : `<${name}${attrs(a || {})}>${inner}</${name}>`);
const textEl = (name, v, a) => (v === null || v === undefined || v === '' ? '' : el(name, a, esc(v)));
const cdata = (s) => `<![CDATA[${String(s).replace(/\]\]>/g, ']]]]><![CDATA[>')}]]>`;

const MARK_TAG = { bold: 'b', italic: 'i', underline: 'u', strike: 'strike', superscript: 'sup', subscript: 'sub' };
const MARK_ORDER = ['bold', 'italic', 'underline', 'strike', 'superscript', 'subscript'];
function inlineXml(content) {
  return (content || []).map(r => {
    if (r.formula) return el('inline-formula', { ref: r.formula }, esc(r.text));
    let s = esc(r.text).replace(/\n/g, '<br/>');
    MARK_ORDER.slice().reverse().forEach(m => { if ((r.marks || []).includes(m)) s = `<${MARK_TAG[m]}>${s}</${MARK_TAG[m]}>`; });
    if (r.href) s = el('link', { href: r.href }, s);
    return s;
  }).join('');
}

function imageXml(img, tag = 'image') {
  return el(tag, { 'media-type': img.mediaType, 'file-name': img.fileName, 'size-bytes': img.sizeBytes, sha256: img.sha256, width: img.width, height: img.height, encoding: 'base64', 'alt-text': img.altText }, img.data);
}

function blockXml(b) {
  switch (b.type) {
    case 'paragraph': return el('p', { id: b.id }, inlineXml(b.content));
    case 'heading': return el('heading', { level: b.level }, inlineXml(b.content));
    case 'list': return el('list', { type: b.ordered ? 'ordered' : 'bullet' }, b.items.map(it => el('item', null, inlineXml(it.content))).join(''));
    case 'equation': return el('display-formula', { ref: b.ref }, esc(b.text));
    case 'figure': return el('figure', { id: b.id }, textEl('label', b.label) + (b.caption ? el('caption', null, inlineXml(b.captionContent || [{ text: b.caption }])) : '') + textEl('alt-text', b.altText) + imageXml(b.image));
    case 'table': return el('table', { id: b.id, rows: b.rowCount, columns: b.columnCount },
      textEl('label', b.label) + (b.caption ? el('caption', null, inlineXml(b.captionContent || [{ text: b.caption }])) : '') +
      b.rows.map(r => el('row', null, r.cells.map(c => el('cell', { header: c.header ? 'true' : null, colspan: c.colspan > 1 ? c.colspan : null, rowspan: c.rowspan > 1 ? c.rowspan : null },
        inlineXml(c.content) + (c.images || []).map(img => imageXml(img, 'cell-image')).join(''))).join(''))).join('') +
      (b.footnotes.length ? el('footnotes', null, b.footnotes.map(f => textEl('footnote', f)).join('')) : ''));
    case 'graph': return el('graph', { id: b.id, 'chart-type': b.chartType, 'source-part': b.sourcePart },
      textEl('label', b.label) + (b.caption ? el('caption', null, inlineXml(b.captionContent || [{ text: b.caption }])) : '') + textEl('title', b.title) +
      (b.axes.length ? el('axes', null, b.axes.map(a => el('axis', { kind: a.kind, position: a.position }, esc(a.title || ''))).join('')) : '') +
      el('series-list', null, b.series.map(s => el('series', { name: s.name, 'chart-type': s.chartType },
        s.points.map(p => el('point', { category: p.category, x: p.x, y: p.y, value: p.value, size: p.size })).join(''))).join('')));
    default: return '';
  }
}

function toXml(doc) {
  const s = doc.source; const f = doc.front; const st = doc.statistics; const dp = s.documentProperties || {};
  const parts = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    `<msc xmlns="${SCHEMA_NS}" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="${SCHEMA_NS} ${XSD_URL}" schema-version="${SCHEMA_VERSION}">`,
    el('source', { 'file-name': s.fileName, 'media-type': s.mediaType, 'size-bytes': s.sizeBytes, sha256: s.sha256, 'exported-at': s.exportedAt, 'exported-by': s.exportedBy, generator: s.generator },
      el('document-properties', null, ['title', 'subject', 'creator', 'keywords', 'lastModifiedBy', 'created', 'modified'].map(k => textEl('property', dp[k], { name: k })).join(''))),
    el('front', { 'article-type': f.articleType },
      textEl('title', f.title) +
      el('authors', null, f.authors.map(a => el('author', { seq: a.seq, corresponding: a.corresponding ? 'true' : 'false' }, esc(a.name))).join('')) +
      el('affiliations', null, f.affiliations.map(a => el('affiliation', { id: a.id }, esc(a.text))).join('')) +
      el('correspondence', null, textEl('name', f.correspondence.name) + textEl('email', f.correspondence.email)) +
      el('orcids', null, f.orcids.map(o => textEl('orcid', o)).join('')) +
      el('keywords', null, f.keywords.map(k => textEl('keyword', k)).join('')) +
      el('front-matter', null, f.blocks.map(blockXml).join(''))),
    el('body', null, doc.body.sections.map(sec => el('section', { id: sec.id, type: sec.type, label: sec.label }, textEl('title', sec.title) + sec.blocks.map(blockXml).join(''))).join('')),
    el('references', null, doc.references.map(r => el('reference', { id: r.id, seq: r.seq, label: r.label }, el('text', null, inlineXml(r.content && r.content.length ? r.content : [{ text: r.text }])) + textEl('doi', r.doi) + textEl('url', r.url))).join('')),
    el('equations', null, doc.equations.map(e => el('equation', { id: e.id, display: e.display }, textEl('text', e.text) + textEl('latex', e.latex) + el('omml', null, cdata(e.omml)))).join('')),
    el('embedded-objects', null, doc.embeddedObjects.map(o => el('embedded-object', { id: o.id, 'prog-id': o.progId, 'file-name': o.fileName, 'size-bytes': o.sizeBytes })).join('')),
    el('missing-sections', null, doc.missingSections.map(m => textEl('missing-section', m)).join('')),
    el('statistics', Object.fromEntries(Object.entries(st).map(([k, v]) => [k.replace(/[A-Z]/g, c => `-${c.toLowerCase()}`), v]))),
    '</msc>'
  ];
  return parts.join('\n');
}

module.exports = { buildExport, toJson, toXml, ommlToLatex, parseChart, SCHEMA_VERSION, SCHEMA_NS };
