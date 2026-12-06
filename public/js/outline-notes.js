/*
 * Outline Tool: the reviewer's private, date-wise review notes (OneNote-style).
 * Reviewers only (the /outline page and its menu tab are refused to Author and Editor).
 *
 * Notes live in this browser's localStorage under a key that includes the signed-in
 * reviewer's id, so each reviewer only ever sees their own notebook. Nothing is sent
 * to the server. Each note: { id, title, date (YYYY-MM-DD), mscId, html, text, createdAt, updatedAt }.
 *
 * The body is a contenteditable rich-text editor with text formatting, lists, to-dos,
 * links, tables, figures (upload / paste / drop), Chart.js charts and KaTeX equations.
 */
(async () => {
  const { api, esc, toast } = UEP;
  const me = await UEP.initTopbar('outline');
  if (me.role !== 'Reviewer') { location.href = '/'; return; }
  const $ = id => document.getElementById(id);
  const KEY = `uep.outline.v1.${me.reviewerId}`;
  $('olOwner').textContent = me.displayName.replace(/\s*\(Reviewer\)\s*$/, '');

  // ---------- storage ----------
  let notes = [];
  let firstRun = false;
  try {
    const raw = localStorage.getItem(KEY);
    firstRun = raw == null;
    notes = raw ? JSON.parse(raw) : [];
    if (!Array.isArray(notes)) notes = [];
  } catch { notes = []; }
  function persist() {
    try { localStorage.setItem(KEY, JSON.stringify(notes)); return true; }
    catch (ex) {
      toast('Could not save: browser storage is full. Remove large images or delete old notes.', 5000);
      return false;
    }
  }

  // ---------- MSCs assigned to this reviewer (to link notes to an MSC) ----------
  let mscs = [];
  try { mscs = (await api('/api/editor/mscs')).mscs || []; } catch { mscs = []; }
  const mscOpts = mscs.map(m => `<option value="${esc(m.id)}">${esc(m.id)} · ${esc((m.title || '').slice(0, 60))}${(m.title || '').length > 60 ? '…' : ''}</option>`).join('');
  $('olMsc').insertAdjacentHTML('beforeend', mscOpts);
  $('olMscFilter').insertAdjacentHTML('beforeend', mscs.map(m => `<option value="${esc(m.id)}">${esc(m.id)}</option>`).join(''));
  const preMsc = new URLSearchParams(location.search).get('msc');

  // ---------- helpers ----------
  const pad = n => String(n).padStart(2, '0');
  const todayStr = (d = new Date()) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  const uid = () => 'n' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  function dateLabel(ymd) {
    const t = todayStr();
    const y = new Date(); y.setDate(y.getDate() - 1);
    if (ymd === t) return 'Today';
    if (ymd === todayStr(y)) return 'Yesterday';
    const [Y, M, D] = ymd.split('-').map(Number);
    return new Date(Y, M - 1, D).toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' });
  }
  const fmtStamp = iso => new Date(iso).toLocaleString(undefined, { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });

  // Keeps pasted / stored HTML safe: no scripts, frames, event handlers or script URLs.
  const DROP = 'script,style,iframe,object,embed,link,meta,base,form,input,textarea,select,button,svg foreignObject';
  function sanitize(html) {
    const doc = new DOMParser().parseFromString(`<div>${html}</div>`, 'text/html');
    const root = doc.body.firstChild;
    root.querySelectorAll(DROP).forEach(n => n.remove());
    root.querySelectorAll('*').forEach(el => {
      [...el.attributes].forEach(a => {
        const n = a.name.toLowerCase(); const v = a.value.trim().toLowerCase();
        if (n.startsWith('on') || n === 'srcset' || n === 'sizes' || n === 'loading') el.removeAttribute(a.name);
        else if ((n === 'href' || n === 'src' || n === 'xlink:href') && !(/^(https?:|mailto:|#)/.test(v) || (n === 'src' && /^data:image\//.test(v)))) el.removeAttribute(a.name);
      });
      if (el.tagName === 'A') { el.setAttribute('target', '_blank'); el.setAttribute('rel', 'noopener'); }
    });
    return root.innerHTML;
  }
  // Plain text used for search: body text plus equation sources and chart titles/labels.
  function searchText(body) {
    const c = body.cloneNode(true);
    c.querySelectorAll('.ol-eq').forEach(e => { e.textContent = ' ' + (e.dataset.latex || '') + ' '; });
    c.querySelectorAll('.ol-chart').forEach(f => {
      let d = {}; try { d = JSON.parse(f.dataset.chart || '{}'); } catch {}
      const img = f.querySelector('img'); if (img) img.replaceWith(` ${d.title || ''} ${(d.labels || []).join(' ')} ${(d.series || []).map(s => s.name).join(' ')} `);
    });
    c.querySelectorAll('table,figure,td,th,li,p,div,h1,h2,h3,blockquote,pre,figcaption,br').forEach(e => e.append(' '));
    return c.textContent.replace(/\s+/g, ' ').trim();
  }

  // ---------- state ----------
  let current = null;
  const body = $('olBody');
  const titleIn = $('olTitle');

  // ---------- list (date-wise notebook) ----------
  function terms() { return $('olSearch').value.toLowerCase().split(/\s+/).filter(Boolean); }
  function hl(text, ts) {
    if (!ts.length) return esc(text);
    const low = text.toLowerCase(); const on = new Array(text.length).fill(false);
    ts.forEach(t => { let i = 0; while ((i = low.indexOf(t, i)) >= 0) { on.fill(true, i, i + t.length); i += t.length; } });
    let out = ''; let i = 0;
    while (i < text.length) { let j = i; while (j < text.length && on[j] === on[i]) j++; out += on[i] ? `<mark>${esc(text.slice(i, j))}</mark>` : esc(text.slice(i, j)); i = j; }
    return out;
  }
  function snippet(n, ts) {
    const text = n.text || '';
    if (!ts.length) return text.slice(0, 90);
    const low = text.toLowerCase();
    let i = -1; ts.some(t => (i = low.indexOf(t)) >= 0);
    if (i < 0) return text.slice(0, 90);
    const s = Math.max(0, i - 30);
    return (s ? '…' : '') + text.slice(s, s + 100);
  }
  function renderList() {
    const ts = terms();
    const mf = $('olMscFilter').value;
    const hits = notes.filter(n => {
      if (mf && n.mscId !== mf) return false;
      if (!ts.length) return true;
      const hay = `${n.title} ${n.text} ${n.mscId || ''} ${n.date} ${dateLabel(n.date)}`.toLowerCase();
      return ts.every(t => hay.includes(t));
    }).sort((a, b) => b.date.localeCompare(a.date) || b.updatedAt.localeCompare(a.updatedAt));

    $('olCount').textContent = ts.length || mf
      ? `${hits.length} of ${notes.length} note${notes.length === 1 ? '' : 's'} match`
      : `${notes.length} note${notes.length === 1 ? '' : 's'}`;
    if (!hits.length) {
      $('olList').innerHTML = `<div class="ol-none muted small">${notes.length ? 'No notes match your search.' : 'No notes yet. Click <b>New note</b> to begin.'}</div>`;
      return;
    }
    let html = ''; let last = null;
    hits.forEach(n => {
      if (n.date !== last) { html += `<div class="ol-day">${esc(dateLabel(n.date))}</div>`; last = n.date; }
      html += `<button type="button" class="ol-item ${current && current.id === n.id ? 'active' : ''}" data-id="${esc(n.id)}">
        <span class="ol-item-title">${hl(n.title || 'Untitled note', ts)}</span>
        ${n.mscId ? `<span class="ol-item-msc">${hl(n.mscId, ts)}</span>` : ''}
        <span class="ol-item-snip">${hl(snippet(n, ts), ts) || '<i>Empty</i>'}</span>
      </button>`;
    });
    $('olList').innerHTML = html;
  }
  $('olList').addEventListener('click', e => {
    const b = e.target.closest('.ol-item'); if (!b) return;
    flush(); open(b.dataset.id);
  });
  $('olSearch').addEventListener('input', () => { renderList(); markInBody(); });
  $('olSearch').addEventListener('keydown', e => {
    if (e.key === 'Enter') { const f = $('olList').querySelector('.ol-item'); if (f) { flush(); open(f.dataset.id); } }
    if (e.key === 'Escape') { e.target.value = ''; renderList(); markInBody(); }
  });
  $('olMscFilter').addEventListener('change', renderList);

  // Highlight search terms inside the open note without touching its HTML.
  function markInBody() {
    if (!window.CSS || !CSS.highlights || !window.Highlight) return;
    CSS.highlights.delete('ol-search');
    const ts = terms(); if (!ts.length || !current) return;
    const ranges = [];
    const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
      if (node.parentElement.closest('.ol-eq')) continue;
      const low = node.data.toLowerCase();
      ts.forEach(t => { let i = 0; while ((i = low.indexOf(t, i)) >= 0) { const r = new Range(); r.setStart(node, i); r.setEnd(node, i + t.length); ranges.push(r); i += t.length; } });
    }
    if (ranges.length) CSS.highlights.set('ol-search', new Highlight(...ranges));
  }

  // ---------- open / create / save / delete ----------
  function open(id) {
    current = notes.find(n => n.id === id) || null;
    $('olEmpty').classList.toggle('hidden', !!current);
    $('olEditor').classList.toggle('hidden', !current);
    if (!current) { renderList(); return; }
    titleIn.value = current.title;
    $('olDate').value = current.date;
    $('olMsc').value = current.mscId || '';
    body.innerHTML = sanitize(current.html || '');
    stamp();
    $('olSaved').textContent = '';
    $('olTableBar').classList.add('hidden');
    renderList();
    markInBody();
    inlineRemoteImages(true);
    history.replaceState(null, '', `/outline?note=${encodeURIComponent(current.id)}`);
  }
  function stamp() {
    if (!current) return;
    $('olStamp').textContent = `Created ${fmtStamp(current.createdAt)}${current.updatedAt !== current.createdAt ? ` · Last edited ${fmtStamp(current.updatedAt)}` : ''}`;
  }
  function create(extra = {}) {
    flush();
    const now = new Date().toISOString();
    const n = { id: uid(), title: '', date: todayStr(), mscId: $('olMscFilter').value || preMsc || '', html: '', text: '', createdAt: now, updatedAt: now, ...extra };
    notes.push(n); persist();
    $('olSearch').value = '';
    open(n.id);
    titleIn.focus();
    return n;
  }
  $('olNew').onclick = () => create();
  $('olNew2').onclick = () => create();

  let saveTimer = null;
  function dirty() {
    if (!current) return;
    $('olSaved').textContent = 'Saving…';
    clearTimeout(saveTimer);
    saveTimer = setTimeout(flush, 600);
  }
  function flush() {
    clearTimeout(saveTimer); saveTimer = null;
    if (!current) return;
    const html = body.innerHTML;
    const title = titleIn.value.trim();
    const date = $('olDate').value || current.date;
    const mscId = $('olMsc').value;
    if (html === current.html && title === current.title && date === current.date && mscId === (current.mscId || '')) {
      if ($('olSaved').textContent === 'Saving…') $('olSaved').textContent = '✓ Saved';
      return;
    }
    Object.assign(current, { html, title, date, mscId, text: searchText(body), updatedAt: new Date().toISOString() });
    if (persist()) $('olSaved').textContent = '✓ Saved';
    stamp(); renderList();
  }
  body.addEventListener('input', dirty);
  titleIn.addEventListener('input', dirty);
  titleIn.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); body.focus(); } });
  $('olDate').addEventListener('change', flush);
  $('olMsc').addEventListener('change', flush);
  window.addEventListener('pagehide', flush);
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') flush(); });

  $('olDelete').onclick = () => {
    if (!current) return;
    dialog({
      title: 'Delete this note?',
      ok: 'Delete', danger: true,
      html: `<p><b>${esc(current.title || 'Untitled note')}</b> (${esc(dateLabel(current.date))}) will be removed permanently from your notebook.</p>`,
      onOk: () => {
        clearTimeout(saveTimer);
        notes = notes.filter(n => n.id !== current.id); persist();
        current = null; history.replaceState(null, '', '/outline');
        open(null); toast('Note deleted.');
      }
    });
  };

  // Export to PDF: render the note on a clean A4-width page, then split it into A4 pages,
  // breaking between paragraphs/tables/figures where possible. Runs fully in the browser.
  $('olPdf').onclick = async () => {
    if (!current) return;
    if (body.querySelector('img')) await UEP.busy(() => inlineRemoteImages(false), 'Preparing pictures…');
    flush(); if (!current) return;
    if (!window.html2canvas || !window.jspdf) { toast('PDF export is still loading. Try again in a moment.'); return; }
    const btn = $('olPdf'); btn.disabled = true;
    const W = 794; // A4 width in CSS px at 96 dpi
    const page = document.createElement('div');
    page.className = 'ol-pdf-page';
    page.style.cssText = `position:fixed;left:-20000px;top:0;width:${W}px;background:#fff;`;
    page.innerHTML = `<div class="ol-pdf-head"><div class="ol-pdf-kicker">Reviewer Outline Tool · Private review notes</div>
        <h1>${esc(current.title || 'Untitled note')}</h1>
        <div class="ol-pdf-meta">${esc(new Date(current.date + 'T00:00:00').toLocaleDateString(undefined, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }))}${current.mscId ? ` · ${esc(current.mscId)}` : ''} · ${esc(me.displayName)}</div></div>
      <div class="ol-body ol-pdf-body">${sanitize(current.html || '')}</div>`;
    page.querySelectorAll('[contenteditable]').forEach(e => e.removeAttribute('contenteditable'));
    document.body.append(page);
    try {
      await UEP.busy(async () => {
        if (document.fonts) {
          // make sure the equation fonts are loaded before the page is captured
          if (page.querySelector('.katex')) await Promise.all(['KaTeX_Main', 'KaTeX_Math', 'KaTeX_Size1', 'KaTeX_Size2', 'KaTeX_AMS'].map(f => document.fonts.load(`20px ${f}`).catch(() => null)));
          await document.fonts.ready;
        }
        const wait = (img) => Promise.race([img.decode ? img.decode().catch(() => null) : null, new Promise(r => setTimeout(r, 8000))]);
        await Promise.all([...page.querySelectorAll('img')].map(i => i.complete && i.naturalWidth ? 0 : wait(i)));
        // candidate page breaks: bottom edge of each block (and each table row)
        const top0 = page.getBoundingClientRect().top;
        const breaks = new Set([page.scrollHeight]);
        page.querySelectorAll('.ol-pdf-head, .ol-pdf-body > *, .ol-pdf-body tr, .ol-pdf-body li').forEach(el => breaks.add(Math.round(el.getBoundingClientRect().bottom - top0)));
        const SCALE = 2;
        const canvas = await html2canvas(page, { scale: SCALE, backgroundColor: '#ffffff', useCORS: true, logging: false, windowWidth: W });
        const { jsPDF } = window.jspdf;
        const pdf = new jsPDF({ unit: 'pt', format: 'a4', orientation: 'portrait' });
        const pw = pdf.internal.pageSize.getWidth(); const ph = pdf.internal.pageSize.getHeight();
        const k = pw / W;                      // CSS px -> pt
        const marginTop = 28; const marginBottom = 36;
        const usable = (ph - marginTop - marginBottom) / k; // CSS px per page
        const sorted = [...breaks].sort((a, b) => a - b);
        // end at the last block, so trailing padding never spills onto an empty page
        const blocks = sorted.filter(v => v < page.scrollHeight);
        const slices = []; let y = 0; const total = Math.min(page.scrollHeight, (blocks.length ? blocks[blocks.length - 1] : page.scrollHeight) + 2);
        while (y < total - 4) {
          let end = Math.min(total, y + usable);
          if (end < total) {
            const fit = sorted.filter(b => b > y + usable * 0.5 && b <= y + usable);
            if (fit.length) end = fit[fit.length - 1];
          }
          slices.push([y, end]); y = end;
        }
        slices.forEach(([a, b], i) => {
          if (i) pdf.addPage();
          const c = document.createElement('canvas');
          c.width = canvas.width; c.height = Math.max(1, Math.round((b - a) * SCALE));
          const cx = c.getContext('2d'); cx.fillStyle = '#fff'; cx.fillRect(0, 0, c.width, c.height);
          cx.drawImage(canvas, 0, Math.round(a * SCALE), canvas.width, c.height, 0, 0, c.width, c.height);
          pdf.addImage(c.toDataURL('image/jpeg', 0.92), 'JPEG', 0, marginTop, pw, (b - a) * k);
          pdf.setFontSize(8); pdf.setTextColor(120);
          pdf.text(`${(current.title || 'Untitled note').slice(0, 80)} · Private reviewer notes`, 40, ph - 16);
          pdf.text(`Page ${i + 1} of ${slices.length}`, pw - 40, ph - 16, { align: 'right' });
        });
        pdf.setProperties({ title: current.title || 'Untitled note', subject: 'Reviewer Outline Tool notes', author: me.displayName });
        pdf.save(`${fileBase()}.pdf`);
      }, 'Creating PDF…');
    } catch (ex) {
      toast('The PDF could not be created: ' + ex.message, 5000);
    } finally { page.remove(); btn.disabled = false; }
  };
  const fileBase = () => `${(current.title || 'note').replace(/[^\w\- ]+/g, '').trim().replace(/\s+/g, '_') || 'note'}_${current.date}`;

  $('olExport').onclick = () => {
    flush(); if (!current) return;
    const doc = `<!DOCTYPE html><html><head><meta charset="utf-8"><title>${esc(current.title || 'Untitled note')}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16/dist/katex.min.css">
<style>body{font:15px/1.6 Roboto,Arial,sans-serif;max-width:900px;margin:32px auto;padding:0 20px;color:#1a1a1a}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:6px 10px}img{max-width:100%}figure{margin:16px 0}figcaption{color:#555;font-size:13px}.ol-check{display:inline-block;width:14px;height:14px;border:1.5px solid #555;margin-right:6px;vertical-align:-2px}.ol-check[data-done="1"]{background:#0039a6}</style></head>
<body><h1>${esc(current.title || 'Untitled note')}</h1><p style="color:#666">${esc(dateLabel(current.date))}${current.mscId ? ` · ${esc(current.mscId)}` : ''}</p>${current.html}</body></html>`;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([doc], { type: 'text/html' }));
    a.download = `${fileBase()}.html`;
    a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };

  // ---------- toolbar ----------
  document.execCommand('styleWithCSS', false, true);
  let savedRange = null;
  function saveSel() {
    const s = getSelection();
    if (s.rangeCount && body.contains(s.getRangeAt(0).commonAncestorContainer)) savedRange = s.getRangeAt(0).cloneRange();
  }
  function restoreSel() {
    body.focus();
    if (savedRange) { const s = getSelection(); s.removeAllRanges(); s.addRange(savedRange); }
    else { const r = document.createRange(); r.selectNodeContents(body); r.collapse(false); const s = getSelection(); s.removeAllRanges(); s.addRange(r); }
  }
  document.addEventListener('selectionchange', () => { saveSel(); syncToolbar(); });
  function exec(cmd, val = null) { restoreSel(); document.execCommand(cmd, false, val); dirty(); saveSel(); syncToolbar(); }
  function insertHTML(html) { restoreSel(); document.execCommand('insertHTML', false, html); dirty(); saveSel(); }
  // Rich objects (equations, charts, figures) are inserted with the Range API: the browser's
  // insertHTML command can strip their wrapper, e.g. inside a table cell.
  function insertObject(html) {
    restoreSel();
    const sel = getSelection(); const r = sel.getRangeAt(0);
    r.deleteContents();
    const tpl = document.createElement('template'); tpl.innerHTML = html;
    const last = tpl.content.lastChild;
    r.insertNode(tpl.content);
    const after = document.createRange();
    if (last && last.nodeType === 1 && last.tagName === 'P') { after.setStart(last, 0); } else { after.setStartAfter(last); }
    after.collapse(true); sel.removeAllRanges(); sel.addRange(after);
    dirty(); saveSel();
  }

  const tb = $('olToolbar');
  tb.addEventListener('mousedown', e => { if (e.target.closest('button')) e.preventDefault(); }); // keep the caret in the body
  tb.querySelectorAll('[data-cmd]').forEach(b => b.addEventListener('click', () => exec(b.dataset.cmd)));
  $('olBlock').addEventListener('change', e => { exec('formatBlock', `<${e.target.value}>`); });
  $('olFore').addEventListener('input', e => exec('foreColor', e.target.value));
  $('olBack').addEventListener('input', e => exec('hiliteColor', e.target.value));

  function syncToolbar() {
    const s = getSelection();
    if (!s.rangeCount || !body.contains(s.anchorNode)) { $('olTableBar').classList.add('hidden'); return; }
    ['bold', 'italic', 'underline', 'strikeThrough', 'insertUnorderedList', 'insertOrderedList', 'superscript', 'subscript'].forEach(c => {
      const b = tb.querySelector(`[data-cmd="${c}"]`); if (b) b.classList.toggle('on', document.queryCommandState(c));
    });
    const el = s.anchorNode.nodeType === 1 ? s.anchorNode : s.anchorNode.parentElement;
    const blk = el.closest('h1,h2,h3,blockquote,pre');
    $('olBlock').value = blk && body.contains(blk) ? blk.tagName.toLowerCase() : 'p';
    const cell = el.closest('td,th');
    $('olTableBar').classList.toggle('hidden', !(cell && body.contains(cell)));
  }

  // To-do checkboxes
  $('olTodo').onclick = () => insertHTML('<div class="ol-todo"><span class="ol-check" contenteditable="false" data-done="0"></span>&nbsp;</div>');
  body.addEventListener('click', e => {
    const c = e.target.closest('.ol-check');
    if (c) { c.dataset.done = c.dataset.done === '1' ? '0' : '1'; c.parentElement.classList.toggle('done', c.dataset.done === '1'); dirty(); return; }
    const eq = e.target.closest('.ol-eq');
    if (eq) { equationDialog(eq); return; }
    const a = e.target.closest('a');
    if (a && (e.ctrlKey || e.metaKey)) window.open(a.href, '_blank', 'noopener');
  });
  body.addEventListener('dblclick', e => {
    const ch = e.target.closest('.ol-chart');
    if (ch && !e.target.closest('figcaption')) chartDialog(ch);
  });

  // ---------- dialogs ----------
  function dialog({ title, html, ok = 'Insert', danger = false, onOk, onOpen, wide = false }) {
    const back = $('olDialog');
    $('olDlgTitle').textContent = title;
    $('olDlgBody').innerHTML = html;
    const okBtn = $('olDlgOk');
    okBtn.textContent = ok; okBtn.classList.toggle('ol-danger-solid', danger);
    back.querySelector('.ol-dialog').classList.toggle('wide', wide);
    back.classList.remove('hidden'); document.body.classList.add('modal-open');
    const close = () => { back.classList.add('hidden'); document.body.classList.remove('modal-open'); okBtn.onclick = null; document.removeEventListener('keydown', esc_); };
    const esc_ = e => { if (e.key === 'Escape') close(); };
    document.addEventListener('keydown', esc_);
    back.querySelectorAll('[data-close]').forEach(b => { b.onclick = close; });
    back.onclick = e => { if (e.target === back) close(); };
    okBtn.onclick = () => { if (onOk() !== false) close(); };
    if (onOpen) onOpen();
    const f = $('olDlgBody').querySelector('input,textarea,select'); if (f) f.focus();
  }

  // Link
  $('olLink').onclick = () => {
    saveSel();
    const selText = savedRange ? savedRange.toString() : '';
    dialog({
      title: 'Insert link', ok: 'Insert link',
      html: `<label for="dlUrl">Web address</label><input type="text" id="dlUrl" placeholder="https://pubs.acs.org/…">
             ${selText ? '' : '<label for="dlText">Text to show</label><input type="text" id="dlText">'}`,
      onOk: () => {
        let url = $('dlUrl').value.trim(); if (!url) return false;
        if (!/^(https?:|mailto:)/i.test(url)) url = 'https://' + url;
        if (selText) exec('createLink', url);
        else insertHTML(`<a href="${esc(url)}" target="_blank" rel="noopener">${esc(($('dlText').value || url).trim())}</a>&nbsp;`);
        body.querySelectorAll('a:not([target])').forEach(a => { a.target = '_blank'; a.rel = 'noopener'; });
      }
    });
  };

  // Table
  $('olTable').onclick = () => {
    saveSel();
    dialog({
      title: 'Insert table', ok: 'Insert table',
      html: `<div class="ol-dlg-grid">
        <div><label for="dlRows">Rows</label><input type="number" id="dlRows" min="1" max="50" value="3"></div>
        <div><label for="dlCols">Columns</label><input type="number" id="dlCols" min="1" max="12" value="3"></div></div>
        <label class="ol-inline"><input type="checkbox" id="dlHead" checked> First row is a header</label>`,
      onOk: () => {
        const r = Math.min(50, Math.max(1, +$('dlRows').value || 3)); const c = Math.min(12, Math.max(1, +$('dlCols').value || 3));
        const head = $('dlHead').checked;
        let h = '<table class="ol-table"><tbody>';
        for (let i = 0; i < r; i++) {
          h += '<tr>' + Array.from({ length: c }, (_, j) => head && i === 0 ? `<th>Column ${j + 1}</th>` : '<td><br></td>').join('') + '</tr>';
        }
        insertHTML(h.replace('<table class="ol-table">', '<table class="ol-table" data-new="1">') + '</tbody></table><p><br></p>');
        // put the caret in the first cell so the reviewer can type straight away
        const t = body.querySelector('table[data-new]');
        if (t) {
          t.removeAttribute('data-new');
          const cell = t.querySelector('th,td'); const r = document.createRange(); r.selectNodeContents(cell); if (cell.tagName === 'TD') r.collapse(true);
          const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); saveSel(); syncToolbar();
        }
      }
    });
  };
  $('olTableBar').addEventListener('mousedown', e => e.preventDefault());
  $('olTableBar').addEventListener('click', e => {
    const b = e.target.closest('[data-t]'); if (!b) return;
    const s = getSelection(); if (!s.rangeCount) return;
    const el = s.anchorNode.nodeType === 1 ? s.anchorNode : s.anchorNode.parentElement;
    const cell = el.closest('td,th'); if (!cell || !body.contains(cell)) return;
    const row = cell.parentElement; const table = cell.closest('table');
    const ci = [...row.children].indexOf(cell);
    const blankRow = () => { const tr = document.createElement('tr'); [...row.children].forEach(() => { const td = document.createElement('td'); td.innerHTML = '<br>'; tr.append(td); }); return tr; };
    switch (b.dataset.t) {
      case 'rowAbove': row.before(blankRow()); break;
      case 'rowBelow': row.after(blankRow()); break;
      case 'colLeft': case 'colRight':
        table.querySelectorAll('tr').forEach(tr => {
          const ref = tr.children[ci]; if (!ref) return;
          const n = document.createElement(ref.tagName); n.innerHTML = ref.tagName === 'TH' ? 'Column' : '<br>';
          b.dataset.t === 'colLeft' ? ref.before(n) : ref.after(n);
        });
        break;
      case 'delRow': if (table.querySelectorAll('tr').length > 1) row.remove(); else table.remove(); break;
      case 'delCol': if (row.children.length > 1) table.querySelectorAll('tr').forEach(tr => tr.children[ci] && tr.children[ci].remove()); else table.remove(); break;
      case 'delTable': table.remove(); break;
    }
    dirty(); syncToolbar();
  });

  // Figures / images: toolbar upload, paste and drag-and-drop. Large images are scaled down to save space.
  function readImage(file, maxW = 1400) {
    return new Promise((resolve, reject) => {
      const fr = new FileReader();
      fr.onerror = reject;
      fr.onload = () => {
        const src = fr.result;
        if (file.type === 'image/svg+xml' || file.type === 'image/gif') return resolve(src);
        const img = new Image();
        img.onerror = reject;
        img.onload = () => {
          if (img.naturalWidth <= maxW && file.size < 400 * 1024) return resolve(src);
          const k = Math.min(1, maxW / img.naturalWidth);
          const cv = document.createElement('canvas');
          cv.width = Math.round(img.naturalWidth * k); cv.height = Math.round(img.naturalHeight * k);
          const cx = cv.getContext('2d'); cx.fillStyle = '#fff'; cx.fillRect(0, 0, cv.width, cv.height); cx.drawImage(img, 0, 0, cv.width, cv.height);
          resolve(cv.toDataURL('image/jpeg', 0.85));
        };
        img.src = src;
      };
      fr.readAsDataURL(file);
    });
  }
  const figureHTML = (src, caption) => `<figure class="ol-fig"><img src="${esc(src)}" alt="${esc(caption || 'Figure')}"><figcaption>${esc(caption || 'Figure caption')}</figcaption></figure><p><br></p>`;
  $('olImage').onclick = () => {
    saveSel();
    let picked = null;
    dialog({
      title: 'Insert figure', ok: 'Insert figure',
      html: `<label for="dlImg">Image file</label><input type="file" id="dlImg" accept="image/*">
             <div class="ol-img-prev" id="dlImgPrev"><span class="muted small">PNG, JPG, GIF or SVG. Tip: you can also paste a screenshot or drag an image straight into the note.</span></div>
             <label for="dlCap">Caption</label><input type="text" id="dlCap" placeholder="Figure 1. …">`,
      onOpen: () => {
        $('dlImg').onchange = async e => {
          const f = e.target.files[0]; if (!f) return;
          try { picked = await readImage(f); $('dlImgPrev').innerHTML = `<img src="${picked}" alt="">`; } catch { toast('That file could not be read as an image.'); }
          if (!$('dlCap').value) $('dlCap').value = f.name.replace(/\.[^.]+$/, '');
        };
      },
      onOk: () => { if (!picked) { toast('Choose an image first.'); return false; } insertObject(figureHTML(picked, $('dlCap').value.trim())); }
    });
  };
  async function insertFiles(files) {
    for (const f of files) {
      if (!/^image\//.test(f.type)) continue;
      try { insertObject(figureHTML(await readImage(f), f.name && f.name !== 'image.png' ? f.name.replace(/\.[^.]+$/, '') : 'Pasted image')); } catch { toast('An image could not be read.'); }
    }
  }
  body.addEventListener('paste', e => {
    const dt = e.clipboardData; if (!dt) return;
    const files = [...dt.files].filter(f => /^image\//.test(f.type));
    if (files.length) { e.preventDefault(); saveSel(); insertFiles(files); return; }
    const html = dt.getData('text/html');
    if (html) { e.preventDefault(); saveSel(); pasteHTML(html); return; }
    const m = window.OLMath && OLMath.fromPlainText(dt.getData('text/plain'));
    if (m) { e.preventDefault(); saveSel(); insertObject(eqHTML(m.tex, m.display) + '\u00a0'); }
  });
  // Pasted web content: equations (MathJax, MathML, KaTeX, TeX images) become editable equations,
  // and pictures from other sites are copied into the note so they stay and print in the PDF.
  function pasteHTML(raw) {
    const conv = window.OLMath ? OLMath.convertHTML(raw.replace(/<!--[\s\S]*?-->/g, '')) : { html: raw, count: 0 };
    const tpl = document.createElement('template');
    tpl.innerHTML = sanitize(conv.html);
    let rich = 0;
    tpl.content.querySelectorAll('span[data-ol-tex]').forEach(sp => {
      const t = document.createElement('template');
      t.innerHTML = eqHTML(sp.getAttribute('data-ol-tex'), sp.getAttribute('data-ol-display') === '1');
      sp.replaceWith(t.content); rich++;
    });
    tpl.content.querySelectorAll('img[src]').forEach(img => {
      if (isRemote(img.getAttribute('src'))) { img.setAttribute('data-ol-remote', '1'); rich++; }
    });
    if (rich) insertObject(tpl.innerHTML); else insertHTML(tpl.innerHTML);
    if (conv.count) toast(`${conv.count} equation${conv.count === 1 ? '' : 's'} pasted. Click an equation to edit it.`);
    inlineRemoteImages(false);
  }
  const isRemote = src => /^https?:/i.test(src || '') && !(src || '').startsWith(location.origin + '/');
  function blobToDataURL(blob) {
    return new Promise((resolve, reject) => { const fr = new FileReader(); fr.onload = () => resolve(fr.result); fr.onerror = reject; fr.readAsDataURL(blob); });
  }
  async function fetchAsDataURL(src) {
    const res = await fetch('/api/outline/image?url=' + encodeURIComponent(src), { credentials: 'same-origin' });
    if (!res.ok) throw new Error((await res.json().catch(() => ({}))).error || 'download failed');
    const blob = await res.blob();
    const type = blob.type || 'image/png';
    return readImage(new File([blob], 'web-image', { type })).catch(() => blobToDataURL(blob));
  }
  // Replaces web-hosted images in the open note with stored copies. Returns how many could not be copied.
  let inlining = null;
  async function inlineRemoteImages(quiet) {
    if (inlining) return inlining;
    inlining = (async () => {
      const imgs = [...body.querySelectorAll('img')].filter(i => isRemote(i.getAttribute('src')));
      let failed = 0;
      for (const img of imgs) {
        try {
          const url = await fetchAsDataURL(img.getAttribute('src'));
          img.setAttribute('data-src-origin', img.getAttribute('src'));
          img.setAttribute('src', url); img.removeAttribute('data-ol-remote');
        } catch { failed++; img.setAttribute('data-ol-remote', '1'); img.title = 'This picture could not be copied from its website. It may be missing from the PDF.'; }
      }
      if (imgs.length) dirty();
      if (failed && !quiet) toast(`${failed} pasted picture${failed === 1 ? '' : 's'} could not be copied from the website. To keep it, right-click the picture on the site, choose Copy image, and paste it here.`, 7000);
      return failed;
    })();
    try { return await inlining; } finally { inlining = null; }
  }
  body.addEventListener('dragover', e => { if ([...e.dataTransfer.types].includes('Files')) { e.preventDefault(); body.classList.add('drop'); } });
  body.addEventListener('dragleave', () => body.classList.remove('drop'));
  body.addEventListener('drop', e => {
    body.classList.remove('drop');
    const files = [...e.dataTransfer.files].filter(f => /^image\//.test(f.type));
    if (!files.length) return;
    e.preventDefault();
    const r = document.caretRangeFromPoint ? document.caretRangeFromPoint(e.clientX, e.clientY) : null;
    if (r) savedRange = r;
    insertFiles(files);
  });

  // Charts & graphs (Chart.js, stored as an image plus the data so it can be edited later).
  const PALETTE = ['#0039a6', '#e07b00', '#12805c', '#c0392b', '#6d3fc0', '#0e6a7d', '#b8860b', '#5c5c66'];
  function chartConfig(d, forImage) {
    const pie = d.type === 'pie' || d.type === 'doughnut';
    const horiz = d.type === 'hbar';
    return {
      type: horiz ? 'bar' : d.type,
      data: {
        labels: d.labels,
        datasets: d.series.map((s, i) => ({
          label: s.name, data: s.values,
          backgroundColor: pie ? d.labels.map((_, j) => PALETTE[j % PALETTE.length]) : (d.type === 'line' ? PALETTE[i % PALETTE.length] + '33' : PALETTE[i % PALETTE.length]),
          borderColor: pie ? '#fff' : PALETTE[i % PALETTE.length],
          borderWidth: d.type === 'line' ? 2.5 : 1, tension: .25, fill: d.type === 'line' && d.series.length === 1, pointRadius: 3
        }))
      },
      options: {
        indexAxis: horiz ? 'y' : 'x',
        responsive: !forImage, maintainAspectRatio: !forImage, animation: false, devicePixelRatio: forImage ? 2 : undefined,
        plugins: {
          title: { display: !!d.title, text: d.title, font: { size: 16, weight: '600' }, color: '#1a1a1a' },
          legend: { display: pie || d.series.length > 1, position: 'bottom' }
        },
        scales: pie ? {} : { x: { title: { display: !!d.xLabel && !horiz, text: d.xLabel } , grid: { display: false } }, y: { beginAtZero: true, title: { display: !!d.yLabel, text: d.yLabel } } }
      },
      plugins: forImage ? [{ id: 'bg', beforeDraw: c => { const x = c.ctx; x.save(); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.restore(); } }] : []
    };
  }
  function chartImage(d) {
    const cv = document.createElement('canvas'); cv.width = 800; cv.height = 440;
    cv.style.width = '800px'; cv.style.height = '440px';
    const holder = document.createElement('div'); holder.style.cssText = 'position:fixed;left:-10000px;top:0;width:800px;height:440px';
    holder.append(cv); document.body.append(holder);
    const ch = new Chart(cv, chartConfig(d, true));
    const url = ch.toBase64Image('image/png');
    ch.destroy(); holder.remove();
    return url;
  }
  function parseChartForm() {
    const labels = $('dcLabels').value.split(',').map(s => s.trim()).filter(Boolean);
    const series = $('dcSeries').value.split('\n').map(l => l.trim()).filter(Boolean).map((l, i) => {
      const m = l.match(/^([^:]+):(.*)$/);
      const name = m ? m[1].trim() : `Series ${i + 1}`;
      const values = (m ? m[2] : l).split(',').map(v => parseFloat(v)).map(v => (isFinite(v) ? v : 0));
      return { name, values };
    });
    return { type: $('dcType').value, title: $('dcTitle').value.trim(), xLabel: $('dcX').value.trim(), yLabel: $('dcY').value.trim(), labels, series };
  }
  function chartDialog(existing) {
    saveSel();
    let d = { type: 'bar', title: 'Reviewer scores by criterion', xLabel: '', yLabel: 'Score (1–10)', labels: ['Novelty', 'Methods', 'Data', 'Clarity', 'References'], series: [{ name: 'Round 1', values: [7, 6, 8, 5, 7] }] };
    if (existing) { try { d = JSON.parse(existing.dataset.chart); } catch {} }
    let preview = null;
    dialog({
      title: existing ? 'Edit chart' : 'Insert chart or graph', ok: existing ? 'Update chart' : 'Insert chart', wide: true,
      html: `<div class="ol-chart-dlg"><div>
        <div class="ol-dlg-grid">
          <div><label for="dcType">Chart type</label><select id="dcType">
            <option value="bar">Column (bar)</option><option value="hbar">Bar (horizontal)</option><option value="line">Line graph</option>
            <option value="pie">Pie</option><option value="doughnut">Doughnut</option><option value="radar">Radar</option></select></div>
          <div><label for="dcTitle">Title</label><input type="text" id="dcTitle"></div>
          <div><label for="dcX">X-axis label</label><input type="text" id="dcX"></div>
          <div><label for="dcY">Y-axis label</label><input type="text" id="dcY"></div>
        </div>
        <label for="dcLabels">Categories (comma separated)</label><input type="text" id="dcLabels">
        <label for="dcSeries">Data series: one per line, <span class="muted">Name: value, value, …</span></label>
        <textarea id="dcSeries" rows="4"></textarea>
      </div><div class="ol-chart-prev"><canvas id="dcCanvas"></canvas></div></div>`,
      onOpen: () => {
        $('dcType').value = d.type; $('dcTitle').value = d.title || ''; $('dcX').value = d.xLabel || ''; $('dcY').value = d.yLabel || '';
        $('dcLabels').value = (d.labels || []).join(', ');
        $('dcSeries').value = (d.series || []).map(s => `${s.name}: ${s.values.join(', ')}`).join('\n');
        const draw = () => { if (preview) preview.destroy(); preview = new Chart($('dcCanvas'), chartConfig(parseChartForm(), false)); };
        ['dcType', 'dcTitle', 'dcX', 'dcY', 'dcLabels', 'dcSeries'].forEach(id => $(id).addEventListener('input', draw));
        draw();
      },
      onOk: () => {
        const nd = parseChartForm();
        if (!nd.labels.length || !nd.series.length) { toast('Add at least one category and one data series.'); return false; }
        if (preview) preview.destroy();
        const img = chartImage(nd);
        const cap = existing ? (existing.querySelector('figcaption') || {}).innerHTML || esc(nd.title || 'Chart') : esc(nd.title || 'Chart');
        const html = `<figure class="ol-chart" contenteditable="false" data-chart="${esc(JSON.stringify(nd))}" title="Double-click to edit the chart"><img src="${img}" alt="${esc(nd.title || 'Chart')}"><figcaption contenteditable="true">${cap}</figcaption></figure>`;
        if (existing) { existing.outerHTML = html; dirty(); }
        else insertObject(html + '<p><br></p>');
      }
    });
  }
  $('olChart').onclick = () => chartDialog(null);

  // Equations (LaTeX rendered with KaTeX). Click an equation to edit it.
  const EQ_SNIPPETS = [
    ['a/b', '\\frac{a}{b}'], ['√', '\\sqrt{x}'], ['x²', 'x^{2}'], ['xᵢ', 'x_{i}'], ['Σ', '\\sum_{i=1}^{n}'], ['∫', '\\int_{a}^{b}'],
    ['lim', '\\lim_{x\\to\\infty}'], ['±', '\\pm'], ['≤', '\\leq'], ['≥', '\\geq'], ['≈', '\\approx'], ['≠', '\\neq'], ['→', '\\rightarrow'],
    ['⇌', '\\rightleftharpoons'], ['Δ', '\\Delta'], ['α', '\\alpha'], ['β', '\\beta'], ['λ', '\\lambda'], ['μ', '\\mu'], ['σ', '\\sigma'], ['π', '\\pi'], ['°', '^{\\circ}'],
    ['matrix', '\\begin{pmatrix} a & b \\\\ c & d \\end{pmatrix}']
  ];
  const renderEq = (latex, display) => katex.renderToString(latex, { throwOnError: false, displayMode: display, output: 'html' });
  function eqHTML(t, disp) {
    return `<span class="ol-eq${disp ? ' display' : ''}" contenteditable="false" data-latex="${esc(t)}" data-display="${disp ? 1 : 0}" title="Click to edit">${renderEq(t, disp)}</span>`;
  }
  function equationDialog(existing) {
    saveSel();
    const latex0 = existing ? existing.dataset.latex : 'E_a = -R \\, \\frac{d(\\ln k)}{d(1/T)}';
    const disp0 = existing ? existing.dataset.display === '1' : true;
    dialog({
      title: existing ? 'Edit equation' : 'Insert equation', ok: existing ? 'Update equation' : 'Insert equation', wide: true,
      html: `<div class="ol-eq-snips">${EQ_SNIPPETS.map(([l, t]) => `<button type="button" class="secondary small" data-tex="${esc(t)}" title="${esc(t)}">${esc(l)}</button>`).join('')}</div>
        <label for="deTex">Equation (LaTeX)</label><textarea id="deTex" rows="3" spellcheck="false" class="mono"></textarea>
        <label class="ol-inline"><input type="checkbox" id="deDisp"> Display on its own line (centred)</label>
        <div class="ol-eq-prev" id="dePrev"></div>
        ${existing ? '<button type="button" class="secondary small ol-danger" id="deRemove">Remove equation</button>' : ''}`,
      onOpen: () => {
        const ta = $('deTex'); ta.value = latex0; $('deDisp').checked = disp0;
        const draw = () => { $('dePrev').innerHTML = ta.value.trim() ? renderEq(ta.value, true) : '<span class="muted small">Preview</span>'; };
        ta.addEventListener('input', draw); draw();
        $('olDlgBody').querySelector('.ol-eq-snips').addEventListener('click', e => {
          const b = e.target.closest('[data-tex]'); if (!b) return;
          const s = ta.selectionStart; const en = ta.selectionEnd;
          ta.value = ta.value.slice(0, s) + b.dataset.tex + ta.value.slice(en);
          ta.focus(); ta.selectionStart = ta.selectionEnd = s + b.dataset.tex.length; draw();
        });
        if (existing) $('deRemove').onclick = () => { existing.remove(); dirty(); $('olDialog').querySelector('[data-close]').click(); };
      },
      onOk: () => {
        const t = $('deTex').value.trim(); if (!t) return false;
        const disp = $('deDisp').checked;
        const html = eqHTML(t, disp);
        if (existing) { existing.outerHTML = html; dirty(); }
        else insertObject(html + '\u00a0');
      }
    });
  }
  $('olEq').onclick = () => equationDialog(null);

  // ---------- keyboard ----------
  document.addEventListener('keydown', e => {
    if (e.altKey && (e.key === 'n' || e.key === 'N')) { e.preventDefault(); create(); }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') { e.preventDefault(); flush(); toast('Note saved.'); }
  });

  // ---------- first visit: a sample note that shows what the editor can hold ----------
  if (firstRun) {
    const m = mscs[0];
    const tmp = document.createElement('div');
    const chart = { type: 'bar', title: 'My scores by review criterion', xLabel: '', yLabel: 'Score (1–10)', labels: ['Novelty', 'Methods', 'Data quality', 'Clarity', 'References'], series: [{ name: 'Initial read', values: [7, 5, 6, 8, 7] }] };
    tmp.innerHTML = `<h2>How to use the Outline Tool</h2>
      <p>This notebook is <b>private to you</b>. Use it to outline your review of an MSC: key observations, questions for the authors and your recommendation. Notes save automatically and are grouped by date on the left.</p>
      <div class="ol-todo"><span class="ol-check" contenteditable="false" data-done="1"></span>&nbsp;Read the abstract and conclusions</div>
      <div class="ol-todo"><span class="ol-check" contenteditable="false" data-done="0"></span>&nbsp;Check the kinetics data in the SI</div>
      <h3>Observations</h3>
      <table class="ol-table"><tbody><tr><th>Section</th><th>Observation</th><th>Severity</th></tr>
      <tr><td>Methods</td><td>Temperature range for the Arrhenius fit is narrow</td><td>Major</td></tr>
      <tr><td>Figures</td><td>Figure 3 axis units missing</td><td>Minor</td></tr></tbody></table>
      <h3>Equation to verify</h3>
      <p><span class="ol-eq display" contenteditable="false" data-latex="k = A\\,e^{-E_a/RT}" data-display="1">${renderEq('k = A\\,e^{-E_a/RT}', true)}</span></p>
      <figure class="ol-chart" contenteditable="false" data-chart="${esc(JSON.stringify(chart))}" title="Double-click to edit the chart"><img src="${chartImage(chart)}" alt="${esc(chart.title)}"><figcaption contenteditable="true">My scores by review criterion</figcaption></figure>
      <p>Use the toolbar to add tables, figures, charts and equations, or paste a screenshot directly. Delete this note when you no longer need it.</p>`;
    const now = new Date().toISOString();
    tmp.querySelectorAll('.ol-check[data-done="1"]').forEach(c => c.parentElement.classList.add('done'));
    const n = { id: uid(), title: 'Welcome: outlining a review', date: todayStr(), mscId: m ? m.id : '', html: tmp.innerHTML, text: '', createdAt: now, updatedAt: now };
    tmp.className = 'ol-body'; document.body.append(tmp); n.text = searchText(tmp); tmp.remove();
    notes.push(n); persist();
  }

  // ---------- start ----------
  const want = new URLSearchParams(location.search).get('note');
  if (preMsc) $('olMscFilter').value = mscs.some(m => m.id === preMsc) ? preMsc : '';
  const pick = notes.find(n => n.id === want) || [...notes].filter(n => !preMsc || n.mscId === preMsc).sort((a, b) => b.date.localeCompare(a.date) || b.updatedAt.localeCompare(a.updatedAt))[0];
  open(pick ? pick.id : null);
})();
