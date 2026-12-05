(async () => {
  const { api, esc, fmtDate, fmtElapsed, scoreColor, toast } = UEP;
  await UEP.initTopbar('dashboard');
  const $ = id => document.getElementById(id);
  const mscId = decodeURIComponent(location.pathname.split('/').pop());
  const paper = $('paper');
  const journals = await api('/api/journals');
  // Reviewers annotate and submit feedback; Editors read it and take the decision.
  const IS_REVIEWER = !!(UEP.me && UEP.me.role === 'Reviewer');
  let msc;

  try {
    msc = await api(`/api/mscs/${encodeURIComponent(mscId)}`);
    if (msc.reviewStatus !== 'Complete' && msc.assignedReviewerId && msc.invitationStatus === 'Pending') {
      $('head').innerHTML = `<div class="alert warn"><b>${esc(msc.id)} cannot be reviewed yet.</b> The invitation e-mail sent to <b>${esc(msc.assignedReviewer)}</b> <button type="button" class="rv-refresh" id="invRefresh" title="Check whether ${esc(msc.assignedReviewer)} has accepted the invitation" aria-label="Refresh invitation status"><span>⟳</span></button> &lt;${esc(msc.assignedReviewerEmail)}&gt; on ${esc(UEP.fmtDate(msc.invitationSentAt))} has not been accepted. The review starts once the reviewer accepts the invitation.</div><a class="btn" href="/dashboard">← Back to dashboard</a>`;
      document.querySelector('.review-layout').classList.add('hidden');
      $('invRefresh').addEventListener('click', async () => {
        const b = $('invRefresh'); b.disabled = true; b.classList.add('spinning');
        try {
          const now = await api(`/api/mscs/${encodeURIComponent(mscId)}`);
          if (now.invitationStatus === 'Pending' && now.assignedReviewerId) {
            toast(`${now.assignedReviewer} has not accepted the invitation yet.`);
            b.disabled = false; b.classList.remove('spinning');
          } else {
            toast(now.assignedReviewerId ? 'Invitation accepted. Opening the review…' : 'The reviewer declined the invitation.');
            setTimeout(() => location.reload(), 700);
          }
        } catch (ex) { toast(ex.message); b.disabled = false; b.classList.remove('spinning'); }
      });
      return;
    }
    if (msc.reviewStatus !== 'Complete' && !msc.assignedReviewerId) {
      $('head').innerHTML = `<div class="alert warn"><b>${esc(msc.id)} cannot be reviewed yet.</b> No reviewer has been assigned. Use <b>Look up reviewer</b> on the dashboard to assign one, then open Review &amp; annotate.</div><a class="btn" href="/dashboard">← Back to dashboard</a>`;
      document.querySelector('.review-layout').classList.add('hidden');
      return;
    }
    if (IS_REVIEWER && msc.reviewStatus !== 'Complete' && !msc.feedbackSubmitted) msc = await api(`/api/mscs/${encodeURIComponent(mscId)}/start`, { method: 'POST' });
  } catch (ex) {
    $('head').innerHTML = `<div class="alert error">${esc(ex.message)}</div>`;
    return;
  }
  // Feedback is editable by the assigned reviewer until it is submitted to the editor.
  const readOnly = () => !IS_REVIEWER || msc.reviewStatus === 'Complete' || !!msc.feedbackSubmitted;
  const typeLabel = t => (t === 'comment' ? 'note' : t);
  // ---------- highlight palette ----------
  const HL_COLORS = [
    { id: 'yellow', name: 'Yellow', hex: '#fff3a3' },
    { id: 'green', name: 'Green', hex: '#c6f1c0' },
    { id: 'blue', name: 'Sky blue', hex: '#bfe6ff' },
    { id: 'pink', name: 'Pink', hex: '#ffcfe6' },
    { id: 'orange', name: 'Orange', hex: '#ffd8a8' },
    { id: 'purple', name: 'Lavender', hex: '#e2d3ff' }
  ];
  const hlColor = a => (HL_COLORS.some(c => c.id === a.color) ? a.color : 'yellow');
  const hlHex = id => (HL_COLORS.find(c => c.id === id) || HL_COLORS[0]).hex;
  let currentHl = HL_COLORS.some(c => c.id === localStorage.getItem('uep.hlColor')) ? localStorage.getItem('uep.hlColor') : 'yellow';
  function renderPalette() {
    $('hlPalette').innerHTML = HL_COLORS.map(c => `<button type="button" class="swatch ${c.id === currentHl ? 'active' : ''}" role="radio" aria-checked="${c.id === currentHl}" data-hl="${c.id}" title="Highlight in ${c.name}" aria-label="${c.name}" style="background:${c.hex}"></button>`).join('');
    $('hlCurrent').style.background = hlHex(currentHl);
  }
  renderPalette();

  const jName = id => { const j = journals.find(x => x.id === id); return j ? j.name : id; };

  // ---------- header ----------
  function renderHead() {
    $('head').innerHTML = `
      <div class="row" style="align-items:flex-start;flex-wrap:nowrap">
        ${UEP.journalCover(journals.find(x => x.id === msc.journalId), 'lg')}
        <div style="flex:1;min-width:300px">
          <div class="muted small">${esc(msc.id)} · ${esc(jName(msc.journalId))}</div>
          <h1 style="margin:4px 0">${esc(msc.title)}</h1>
          <div>${esc((msc.authors || []).join(', '))} <span class="muted small">${esc(msc.authorEmail)}</span></div>
          <div class="row" style="margin-top:10px">
            <button class="analysis-launch" id="openAnalysis" title="Open the MSC summary, integrity check and journal fitment">🔍 MSC Analysis</button>
            <span class="muted small">Summary · Integrity check · Journal fitment</span>
          </div>
          ${msc.pio && (msc.pio.restrictedAccept || msc.pio.postPublication) ? `<div style="margin-top:10px">${PioPanel.banners(msc.pio)}</div>` : ''}
        </div>
        <dl class="kv" style="grid-template-columns:auto auto;min-width:420px">
          <dt>Submitted</dt><dd>${fmtDate(msc.submittedAt)} <span class="pill ${msc.elapsedBand}">${fmtElapsed(msc.elapsedHours)}</span></dd>
          <dt>MSC validation</dt><dd><span class="pill ${msc.integrityPassed ? 'green' : 'red'}">${msc.integrityPassed ? 'PASSED' : 'FAILED'}</span> <b style="color:${scoreColor(msc.integrityScore)}">${msc.integrityScore}</b>/10${msc.integrityFlags ? ` · <span class="muted small">${msc.integrityFlags.fail} failed, ${msc.integrityFlags.flag} flagged clause(s)</span>` : ''} · fitment ${msc.fitmentIndex}/100</dd>
          <dt>People</dt><dd class="review-people">${msc.authorName ? UEP.personChip(msc.authorName, 'Author', 'Author') : ''}${UEP.personChip(msc.assignedEditor, 'Editor', 'Editor')}${msc.assignedReviewer ? UEP.personChip(msc.assignedReviewer, 'Reviewer', `Reviewer · ${esc(msc.assignedReviewerEmail)}`) : '<span class="pill amber">Reviewer unassigned</span>'}</dd>
          <dt>Review</dt><dd><span class="pill ${msc.reviewStatus === 'Complete' ? 'green' : msc.reviewStatus === 'In Progress' ? 'amber' : 'blue'}">${msc.reviewStatus}</span> started ${fmtDate(msc.reviewStartAt)} · <b id="progressLabel">${msc.reviewProgress}%</b>${msc.decisionPending ? ' <span class="pill star-pill" title="The reviewer submitted the feedback; the editor\'s decision is pending">★ Review complete · decision pending</span>' : msc.feedbackSubmitted ? ` <span class="pill green" title="Reviewer feedback submitted">✓ Feedback submitted ${fmtDate(msc.feedbackSubmittedAt)}</span>` : ''}</dd>
          <dt>Revisions</dt><dd>${msc.revisions ? `Yes (${msc.revisions}) — version ${msc.versions.length}` : 'No'}</dd>
        </dl>
      </div>`;
    $('openAnalysis').addEventListener('click', () => MscAnalysis.open(msc, { readOnly: readOnly(), onAddFeedback: addToGeneralFeedback, transfer: transferOpt() }));
    $('immutableBar').innerHTML = `🔒 <b>Immutable manuscript</b> — version ${msc.versions.length}, ${esc(msc.fileName || '')} · SHA-256 <code title="${esc(msc.contentHash)}">${esc(msc.contentHash.slice(0, 16))}…</code> · annotations are stored separately`;
  }

  // ---------- manuscript + annotations ----------
  function textNodes(root) {
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const out = [];
    while (w.nextNode()) out.push(w.currentNode);
    return out;
  }

  function locate(a, full) {
    if (Number.isInteger(a.start) && Number.isInteger(a.end) && full.slice(a.start, a.end) === a.quote) return [a.start, a.end];
    const i = full.indexOf(a.quote);
    return i >= 0 ? [i, i + a.quote.length] : null;
  }

  function wrap(start, end, a) {
    let pos = 0;
    for (const node of textNodes(paper)) {
      const len = node.nodeValue.length;
      const s = Math.max(start, pos); const e = Math.min(end, pos + len);
      if (s < e) {
        let target = node;
        if (s - pos > 0) target = target.splitText(s - pos);
        if (e - s < target.nodeValue.length) target.splitText(e - s);
        const mark = document.createElement('mark');
        mark.className = `ann ${a.type}${a.type === 'highlight' ? ` hl-${hlColor(a)}` : ''}`;
        mark.dataset.id = a.id;
        mark.title = a.comment ? `${a.author}: ${a.comment}` : `${a.type} by ${a.author}`;
        target.parentNode.insertBefore(mark, target);
        mark.appendChild(target);
      }
      pos += len;
      if (pos >= end) break;
    }
  }

  function renderPaper() {
    const scroll = paper.scrollTop;
    paper.innerHTML = msc.html;
    const full = paper.textContent;
    msc.annotations.forEach(a => {
      const loc = locate(a, full);
      a._found = !!loc;
      if (loc) wrap(loc[0], loc[1], a);
    });
    paper.querySelectorAll('mark.ann').forEach(m => m.addEventListener('click', () => focusAnn(m.dataset.id, false)));
    paper.scrollTop = scroll;
  }

  function renderAnnList() {
    const filter = $('annFilter').value;
    // Highlight shows every highlight, whatever its colour.
    const list = msc.annotations.filter(a => !filter || a.type === filter);
    $('annCount').textContent = `(${msc.annotations.length})`;
    $('annList').innerHTML = list.length ? list.map(a => `
      <div class="ann-item" data-id="${a.id}">
        <blockquote>${esc(a.quote.length > 160 ? a.quote.slice(0, 160) + '…' : a.quote)}</blockquote>
        ${a.comment ? `<div>${esc(a.comment)}</div>` : ''}
        ${a.type === 'highlight' && !readOnly() ? `<div class="recolor small"><span class="muted">Colour</span>${HL_COLORS.map(c => `<button type="button" class="swatch ${c.id === hlColor(a) ? 'active' : ''}" data-recolor="${a.id}" data-hl="${c.id}" title="${c.name}" aria-label="Change to ${c.name}" style="background:${c.hex}"></button>`).join('')}</div>` : ''}
        <div class="meta"><span class="pill ${a.type === 'comment' ? 'blue' : a.type === 'highlight' ? 'grey' : 'red'}" ${a.type === 'highlight' ? `style="background:${hlHex(hlColor(a))};color:#1d2433"` : ''}>${typeLabel(a.type)}</span>
          ${esc(a.author)} · ${fmtDate(a.createdAt)} ${a._found === false ? '<span class="pill grey">text not found</span>' : ''}
          <span class="spacer"></span>
          ${readOnly() ? '' : `<button class="ghost small" data-edit="${a.id}">${a.comment ? 'Edit' : 'Add note'}</button><button class="ghost small" data-del="${a.id}" style="color:var(--red)">Delete</button>`}
        </div>
      </div>`).join('') : '<p class="muted small">No annotations yet.</p>';
    $('annList').querySelectorAll('.ann-item').forEach(el => el.addEventListener('click', e => { if (!e.target.closest('button')) focusAnn(el.dataset.id, true); }));
    $('annList').querySelectorAll('[data-recolor]').forEach(b => b.addEventListener('click', async e => {
      e.stopPropagation();
      try {
        const updated = await api(`/api/mscs/${encodeURIComponent(msc.id)}/annotations/${b.dataset.recolor}`, { method: 'PUT', body: { color: b.dataset.hl } });
        Object.assign(msc.annotations.find(x => x.id === updated.id), updated);
        renderPaper(); renderAnnList();
      } catch (ex) { toast(ex.message); }
    }));
    $('annList').querySelectorAll('[data-del]').forEach(b => b.addEventListener('click', async () => {
      await api(`/api/mscs/${encodeURIComponent(msc.id)}/annotations/${b.dataset.del}`, { method: 'DELETE' });
      msc.annotations = msc.annotations.filter(a => a.id !== b.dataset.del);
      renderPaper(); renderAnnList(); markSaved();
    }));
    $('annList').querySelectorAll('[data-edit]').forEach(b => b.addEventListener('click', () => {
      const a = msc.annotations.find(x => x.id === b.dataset.edit);
      const item = b.closest('.ann-item');
      if (item.querySelector('textarea')) return;
      item.insertAdjacentHTML('beforeend', `<textarea style="margin-top:6px;min-height:60px">${esc(a.comment)}</textarea><div class="row" style="justify-content:flex-end;margin-top:4px"><button class="small">Save</button></div>`);
      item.querySelector('.row button').addEventListener('click', async () => {
        const updated = await api(`/api/mscs/${encodeURIComponent(msc.id)}/annotations/${a.id}`, { method: 'PUT', body: { comment: item.querySelector('textarea').value } });
        Object.assign(a, updated);
        renderPaper(); renderAnnList(); markSaved();
      });
    }));
  }

  function focusAnn(id, scrollPaper) {
    showTab('feedback');
    document.querySelectorAll('.ann-item').forEach(el => el.style.borderColor = el.dataset.id === id ? 'var(--brand-2)' : '');
    const item = document.querySelector(`.ann-item[data-id="${id}"]`);
    if (item && !scrollPaper) item.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    const marks = paper.querySelectorAll(`mark[data-id="${id}"]`);
    marks.forEach(m => { m.classList.add('flash'); setTimeout(() => m.classList.remove('flash'), 1500); });
    if (scrollPaper && marks[0]) marks[0].scrollIntoView({ block: 'center', behavior: 'smooth' });
  }
  $('annFilter').addEventListener('change', renderAnnList);

  // ---------- selection toolbar ----------
  const toolbar = $('selToolbar');
  const commentBox = $('commentBox');
  let pending = null;

  function selectionInPaper() {
    const sel = window.getSelection();
    if (!sel.rangeCount || sel.isCollapsed) return null;
    const range = sel.getRangeAt(0);
    if (!paper.contains(range.commonAncestorContainer)) return null;
    const pre = document.createRange();
    pre.selectNodeContents(paper);
    pre.setEnd(range.startContainer, range.startOffset);
    const start = pre.toString().length;
    const quote = range.toString();
    if (!quote.trim()) return null;
    return { start, end: start + quote.length, quote, rect: range.getBoundingClientRect() };
  }

  paper.addEventListener('mouseup', () => setTimeout(() => {
    if (readOnly()) return;
    const s = selectionInPaper();
    if (!s) { toolbar.classList.add('hidden'); return; }
    pending = s;
    toolbar.style.top = `${window.scrollY + s.rect.top - 44}px`;
    toolbar.style.left = `${window.scrollX + s.rect.left + s.rect.width / 2 - 140}px`;
    toolbar.classList.remove('hidden');
  }, 0));
  document.addEventListener('mousedown', e => {
    if (!toolbar.contains(e.target) && !commentBox.contains(e.target) && !paper.contains(e.target)) toolbar.classList.add('hidden');
  });
  paper.addEventListener('scroll', () => { toolbar.classList.add('hidden'); });

  async function addAnnotation(type, comment) {
    const body = { type, start: pending.start, end: pending.end, quote: pending.quote, comment };
    if (type === 'highlight') body.color = currentHl;
    const a = await api(`/api/mscs/${encodeURIComponent(msc.id)}/annotations`, { method: 'POST', body });
    msc.annotations.push(a);
    window.getSelection().removeAllRanges();
    toolbar.classList.add('hidden');
    commentBox.classList.add('hidden');
    if (msc.reviewStatus === 'Open') msc.reviewStatus = 'In Progress';
    if (type === 'comment') clearDraft();
    renderPaper(); renderAnnList(); renderSubmit(); markSaved();
    toast(`${typeLabel(type)[0].toUpperCase() + typeLabel(type).slice(1)} added · saved automatically`);
  }

  // keep the text selection while using the toolbar
  toolbar.addEventListener('mousedown', e => { if (e.target.closest('button')) e.preventDefault(); });
  // picking a colour selects it for future highlights and highlights the current selection
  $('hlPalette').addEventListener('click', async e => {
    const sw = e.target.closest('[data-hl]');
    if (!sw) return;
    currentHl = sw.dataset.hl;
    localStorage.setItem('uep.hlColor', currentHl);
    renderPalette();
    if (pending) { try { await addAnnotation('highlight', ''); } catch (ex) { toast(ex.message); } }
  });
  toolbar.querySelectorAll('button[data-act]').forEach(b => b.addEventListener('click', async () => {
    if (!pending) return;
    const act = b.dataset.act;
    if (act === 'comment') {
      commentBox.style.top = toolbar.style.top;
      commentBox.style.left = toolbar.style.left;
      $('commentQuote').textContent = `“${pending.quote.slice(0, 120)}${pending.quote.length > 120 ? '…' : ''}”`;
      $('commentText').value = '';
      saveDraft();
      toolbar.classList.add('hidden');
      commentBox.classList.remove('hidden');
      $('commentText').focus();
    } else {
      try { await addAnnotation(act, ''); } catch (ex) { toast(ex.message); }
    }
  }));
  $('commentCancel').addEventListener('click', () => { commentBox.classList.add('hidden'); clearDraft(); });
  $('commentText').addEventListener('input', saveDraft);
  $('commentSave').addEventListener('click', async () => {
    const text = $('commentText').value.trim();
    if (!text) { $('commentText').focus(); return; }
    try { await addAnnotation('comment', text); } catch (ex) { toast(ex.message); }
  });

  // ---------- general feedback ----------
  $('general').value = msc.generalFeedback || '';
  // ---------- auto-save: every change is stored on the server as it is made ----------
  let dirty = false;
  function markSaved(at) {
    const t = at ? new Date(at) : new Date();
    $('saveState').innerHTML = `<span class="autosave-ok">✓</span> All feedback saved automatically · ${esc(t.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }))}`;
  }
  async function saveGeneral(opts = {}) {
    if (readOnly()) return;
    const value = $('general').value;
    try {
      const r = await api(`/api/mscs/${encodeURIComponent(msc.id)}/feedback`, { method: 'PUT', body: { generalFeedback: value }, keepalive: !!opts.keepalive });
      msc.generalFeedback = value;
      if ($('general').value === value) dirty = false;
      markSaved(r.savedAt);
      renderSubmit();
    } catch (ex) {
      $('saveState').innerHTML = `<span style="color:var(--red)">Not saved: ${esc(ex.message)}</span> — retrying when you type again`;
      throw ex;
    }
  }
  // Leaving the page (or closing the tab) flushes unsaved general feedback.
  window.addEventListener('pagehide', () => { if (dirty && !readOnly()) saveGeneral({ keepalive: true }).catch(() => {}); });
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden' && dirty && !readOnly()) saveGeneral({ keepalive: true }).catch(() => {}); });

  // A note being typed is kept as a draft in this browser until it is added.
  const DRAFT_KEY = `uep.noteDraft.${msc.id}`;
  function saveDraft() {
    if (readOnly() || !pending) return;
    try { localStorage.setItem(DRAFT_KEY, JSON.stringify({ start: pending.start, end: pending.end, quote: pending.quote, text: $('commentText').value, at: Date.now() })); } catch { /* storage full */ }
  }
  function clearDraft() { localStorage.removeItem(DRAFT_KEY); $('draftNote').classList.add('hidden'); }
  function offerDraft() {
    let d = null;
    try { d = JSON.parse(localStorage.getItem(DRAFT_KEY) || 'null'); } catch { d = null; }
    if (!d || readOnly() || !d.quote) { $('draftNote').classList.add('hidden'); return; }
    $('draftNote').innerHTML = `<b>Unfinished note</b> on “${esc(d.quote.slice(0, 90))}${d.quote.length > 90 ? '…' : ''}”${d.text ? `: <i>${esc(d.text.slice(0, 120))}</i>` : ''}
      <div class="row" style="margin-top:6px;justify-content:flex-end"><button class="small secondary" id="draftDiscard">Discard</button><button class="small" id="draftResume">Continue this note</button></div>`;
    $('draftNote').classList.remove('hidden');
    $('draftDiscard').addEventListener('click', clearDraft);
    $('draftResume').addEventListener('click', () => {
      pending = { start: d.start, end: d.end, quote: d.quote };
      const mark = [...textNodes(paper)].length ? paper : null;
      commentBox.style.top = `${window.scrollY + (mark ? paper.getBoundingClientRect().top : 120) + 20}px`;
      commentBox.style.left = `${window.scrollX + paper.getBoundingClientRect().left + 40}px`;
      $('commentQuote').textContent = `“${d.quote.slice(0, 120)}${d.quote.length > 120 ? '…' : ''}”`;
      $('commentText').value = d.text || '';
      commentBox.classList.remove('hidden');
      $('commentText').focus();
    });
  }

  // ---------- submit the feedback to the editor (reviewer) ----------
  function renderSubmit() {
    const card = $('submitCard');
    if (!IS_REVIEWER) { card.classList.add('hidden'); return; }
    card.classList.remove('hidden');
    const n = t => msc.annotations.filter(a => a.type === t).length;
    const counts = `<span class="fb-count hl">🖍 ${n('highlight')} highlight${n('highlight') === 1 ? '' : 's'}</span><span class="fb-count nt">📝 ${n('comment')} note${n('comment') === 1 ? '' : 's'}</span><span class="fb-count ul">U̲ ${n('underline')} underline${n('underline') === 1 ? '' : 's'}</span>`;
    if (msc.feedbackSubmitted || msc.reviewStatus === 'Complete') {
      card.innerHTML = `<div class="fb-submit-head"><b>✓ Feedback submitted</b><span class="muted small">${fmtDate(msc.feedbackSubmittedAt || msc.completedAt)}</span></div>
        <div class="fb-counts">${counts}</div>
        <div class="small muted">${msc.finalDecision ? `The editor has taken the final decision on this MSC.` : 'The editor is reviewing your feedback and will take the decision (Accept, Reject, Revise or Transfer). Your feedback is now read-only.'}</div>`;
      return;
    }
    const empty = !msc.annotations.length && !String($('general').value || '').trim();
    card.innerHTML = `<div class="fb-submit-head"><b>Your feedback</b><span class="muted small">Draft · auto-saved</span></div>
      <div class="fb-counts">${counts}</div>
      <div class="small muted">As a reviewer you annotate and comment; the editor takes the decision. When you have finished, submit the feedback to the editor. After submitting, it can no longer be changed.</div>
      <div id="submitConfirm" class="hidden alert warn small" style="margin:8px 0 0">Submit this feedback to the editor now? You will not be able to change it afterwards.
        <div class="row" style="justify-content:flex-end;margin-top:6px"><button class="small secondary" id="submitNo">Keep editing</button><button class="small" id="submitYes">Yes, submit</button></div></div>
      <button id="submitFeedback" class="fb-submit-btn" ${empty ? 'disabled title="Add at least one highlight, note, underline or general feedback"' : ''}>Submit feedback to the editor</button>`;
    $('submitFeedback').addEventListener('click', () => { $('submitConfirm').classList.remove('hidden'); $('submitFeedback').classList.add('hidden'); });
    $('submitNo').addEventListener('click', () => { $('submitConfirm').classList.add('hidden'); $('submitFeedback').classList.remove('hidden'); });
    $('submitYes').addEventListener('click', async () => {
      $('submitYes').disabled = true;
      try {
        if (dirty) await saveGeneral();
        const updated = await api(`/api/mscs/${encodeURIComponent(msc.id)}/submit-feedback`, { method: 'POST' });
        msc = { ...updated, annotations: updated.annotations || msc.annotations };
        clearDraft();
        toast('✓ Feedback submitted to the editor', 4000);
        renderAll();
      } catch (ex) { toast(ex.message, 5000); $('submitYes').disabled = false; }
    });
  }
  $('saveGeneral').addEventListener('click', saveGeneral);
  // Points picked in the MSC analysis overlay are appended to the general feedback.
  async function addToGeneralFeedback(points, heading) {
    if (readOnly()) return;
    const cur = $('general').value.replace(/\s+$/, '');
    const block = `${heading ? `${heading}:\n` : ''}${points.map(p => `• ${p}`).join('\n')}`;
    $('general').value = cur ? `${cur}\n\n${block}` : block;
    await saveGeneral();
  }
  let genTimer;
  $('general').addEventListener('input', () => { dirty = true; $('saveState').textContent = 'Saving…'; clearTimeout(genTimer); genTimer = setTimeout(() => saveGeneral().catch(() => {}), 1200); renderSubmitSoon(); });
  let subTimer;
  function renderSubmitSoon() { clearTimeout(subTimer); subTimer = setTimeout(() => { if (!$('submitConfirm') || $('submitConfirm').classList.contains('hidden')) renderSubmit(); }, 300); }

  // ---------- continue where you left off (scroll position in this browser) ----------
  const POS_KEY = `uep.reviewPos.${msc.id}`;
  let posTimer;
  paper.addEventListener('scroll', () => { clearTimeout(posTimer); posTimer = setTimeout(() => localStorage.setItem(POS_KEY, String(Math.round(paper.scrollTop))), 400); });

  // ---------- reading progress ----------
  let lastSent = msc.reviewProgress; let progTimer;
  paper.addEventListener('scroll', () => {
    if (readOnly()) return;
    const pct = Math.round(((paper.scrollTop + paper.clientHeight) / paper.scrollHeight) * 100);
    clearTimeout(progTimer);
    progTimer = setTimeout(async () => {
      if (pct <= lastSent) return;
      const r = await api(`/api/mscs/${encodeURIComponent(msc.id)}/progress`, { method: 'POST', body: { percent: pct } });
      lastSent = r.reviewProgress; msc.reviewProgress = r.reviewProgress;
      const pl = $('progressLabel'); if (pl) pl.textContent = `${r.reviewProgress}%`;
    }, 800);
  });

  // ---------- decision ----------
  function renderDecision() {
    const pane = $('decisionPane');
    if (msc.decision) {
      const d = msc.decision;
      const cls = { Accept: 'ok', Reject: 'error', Transfer: 'info', Revise: 'warn', 'Assign to PE': 'info' }[d.type];
      const pe = (msc.publishingEditors || []).find(p => p.id === d.publishingEditorId);
      pane.innerHTML = `<div class="alert ${cls}"><b>Final decision: ${d.type.toUpperCase()}${d.type === 'Revise' ? ` (${d.revisionType} revision)` : ''}${d.type === 'Transfer' ? ` → ${esc(jName(d.alternateJournalId))}${d.transferStage ? ` <span class="small">(${esc(d.transferStage.toLowerCase())})</span>` : ''}` : ''}${d.type === 'Assign to PE' && pe ? ` → ${esc(pe.name)} (Publishing Editor)` : ''}</b><br>${esc(d.summary)}<div class="small" style="margin-top:4px">Decided ${fmtDate(d.decidedAt)}</div></div>
        ${d.type === 'Revise' ? `<p class="muted small">The MSC has been sent back to the author for revision. Feedback incorporation: <b>${esc(msc.feedbackStatus)}</b>.</p>` : ''}
        <a class="btn secondary" href="/dashboard">Back to dashboard</a>`;
      return;
    }
    if (IS_REVIEWER) { pane.innerHTML = ''; return; }
    const fit = msc.integrity.fitment || { index: 0, scores: {} };
    const proposed = msc.alternates[0];
    // IA-05: Restricted Accept blocks Accept and Assign to PE while the PIO review runs.
    const restricted = !!(msc.pio && msc.pio.restrictedAccept);
    const lock = restricted ? 'disabled title="Accept is restricted by the Integrity Office (IA-05)"' : '';
    // Accept, Reject, Revise and Assign to PE are taken on the reviewer's submitted feedback; Transfer at any time.
    const waiting = !msc.feedbackSubmitted;
    const wlock = waiting ? 'disabled title="Available once the reviewer submits the feedback"' : '';
    pane.innerHTML = `
      <p class="muted small">Review the reviewer's feedback (highlights, notes, underlines and general feedback) and record the final decision. The decision completes the MSC review.</p>
      ${waiting ? `<div class="alert info small"><b>Waiting for the reviewer's feedback.</b> Accept, Reject and Revise open once the reviewer submits the feedback. A <b>Transfer</b> to another journal can be made at any time.</div>` : '<div class="alert ok small">★ The reviewer has submitted the feedback. Your decision is pending.</div>'}
      ${restricted ? `<div class="alert warn small"><b>🔒 Restricted Accept.</b> ${esc(msc.pio.restrictedAccept.reason)} Accept and Assign to PE are unavailable until the Integrity Office lifts the restriction.</div>` : ''}
      <div class="decision-opts">
        <input type="radio" name="dec" id="dA" value="Accept" ${lock || wlock}><label for="dA" class="accept ${restricted || waiting ? 'locked' : ''}">ACCEPT${restricted ? ' 🔒' : ''}</label>
        <input type="radio" name="dec" id="dR" value="Reject" ${wlock}><label for="dR" class="reject ${waiting ? 'locked' : ''}">REJECT</label>
        <input type="radio" name="dec" id="dT" value="Transfer"><label for="dT" class="transfer">TRANSFER</label>
        <input type="radio" name="dec" id="dV" value="Revise" ${wlock}><label for="dV" class="revise ${waiting ? 'locked' : ''}">REVISE</label>
        <input type="radio" name="dec" id="dP" value="Assign to PE" ${lock || wlock}><label for="dP" class="pe ${restricted || waiting ? 'locked' : ''}">ASSIGN TO PE (PUBLISHING EDITOR)${restricted ? ' 🔒' : ''}</label>
      </div>

      <div id="peOpts" class="hidden">
        <label for="peSelect">Publishing Editor</label>
        <select id="peSelect">
          ${(msc.publishingEditors || []).map(p => `<option value="${p.id}">${esc(p.name)} — ${esc(p.team)}</option>`).join('')}
        </select>
        <p class="muted small">The MSC is handed over to the selected Publishing Editor for production.</p>
      </div>

      <div id="reviseOpts" class="hidden">
        <div class="section-title">Revision type</div>
        <div class="row"><label style="margin:0;font-weight:400"><input type="radio" name="revType" value="Minor" checked> Minor revision</label>
        <label style="margin:0;font-weight:400"><input type="radio" name="revType" value="Major"> Major revision</label></div>
        <p class="muted small">The MSC will be sent back to the author, who must incorporate the feedback and re-submit.</p>
      </div>

      <div class="section-title">Journal applicability</div>
      <div class="small">Fitment of this MSC with <b>${esc(jName(msc.journalId))}</b>: <b>${fit.index}/100</b>
        ${fit.index < 50 ? '<span class="pill amber">weak fit</span>' : '<span class="pill green">good fit</span>'}</div>
      <div class="small muted" style="margin-top:4px">System-proposed alternate (journal mapping by genre, context &amp; subject): <b>${esc(proposed.name)}</b> (fitment ${proposed.fitmentIndex}/100${proposed.mapped ? ', mapped' : ''})</div>

      <div id="transferOpts">
        <label for="altJournal">Alternate journal <span class="muted small">(only for Transfer)</span></label>
        <select id="altJournal" disabled>
          ${msc.alternates.map((a, i) => `<option value="${a.id}" ${i === 0 ? 'selected' : ''}>${esc(a.name)} — fitment ${a.fitmentIndex}${a.mapped ? ' · mapped' : ''}${i === 0 ? ' · proposed' : ''}</option>`).join('')}
        </select>
        <div class="muted small" id="altGenre"></div>
      </div>

      <label for="summary">Decision summary for the author</label>
      <textarea id="summary" placeholder="Key reasons for the decision…"></textarea>
      <div id="decErr" class="alert error hidden"></div>
      <button id="submitDecision" style="width:100%;margin-top:12px" disabled>Submit decision</button>`;

    const alt = $('altJournal');
    const showGenre = () => { const a = msc.alternates.find(x => x.id === alt.value); $('altGenre').textContent = a ? a.genre : ''; };
    alt.addEventListener('change', showGenre); showGenre();
    pane.querySelectorAll('input[name=dec]').forEach(r => r.addEventListener('change', () => {
      const v = pane.querySelector('input[name=dec]:checked').value;
      $('reviseOpts').classList.toggle('hidden', v !== 'Revise');
      $('peOpts').classList.toggle('hidden', v !== 'Assign to PE');
      alt.disabled = v !== 'Transfer';
      $('submitDecision').disabled = false;
      $('submitDecision').textContent = `Submit decision: ${v.toUpperCase()}`;
    }));
    $('submitDecision').addEventListener('click', async () => {
      const type = pane.querySelector('input[name=dec]:checked').value;
      const body = { type, summary: $('summary').value };
      if (type === 'Revise') body.revisionType = pane.querySelector('input[name=revType]:checked').value;
      if (type === 'Transfer') body.alternateJournalId = alt.value;
      if (type === 'Assign to PE') body.publishingEditorId = $('peSelect').value;
      try {
        const updated = await api(`/api/mscs/${encodeURIComponent(msc.id)}/decision`, { method: 'POST', body });
        msc = { ...updated, annotations: msc.annotations };
        toast(type === "Transfer" ? `⇄ Transferred to ${jName(updated.journalId)} · the MSC stays in review` : `Decision recorded: ${type}`, 4000);
        renderAll();
      } catch (ex) {
        $('decErr').textContent = ex.message;
        $('decErr').classList.remove('hidden');
      }
    });
  }

  // ---------- integrity report ----------
  function renderIntegrity() {
    const r = msc.integrity;
    const v = r.validation;
    $('integrityPane').innerHTML = `
      <div class="row"><b style="font-size:22px;color:${scoreColor(r.score)}">${r.score}/10</b><span class="pill ${r.passed ? 'green' : 'red'}">${r.passed ? 'PASSED' : 'FAILED'}</span>
        <span class="muted small">MSC validation · 21 integrity clauses</span></div>
      ${v ? `<div class="small muted" style="margin:4px 0 6px">${v.counts.fail} failed and ${v.counts.flag} flagged clause(s); −${v.deductions} point(s) from 10.${r.uploadScore != null && r.uploadScore !== r.score ? ` Score at author upload: ${r.uploadScore}/10 (re-screened for the current editor, reviewer and review activity).` : ''}</div>` : `<div class="small muted" style="margin:4px 0 10px">${esc(r.summary)}</div>`}
      ${v ? `<div class="section-title">Score by integrity area</div>${ClauseUI.areaBars(v)}` : ''}
      ${ClauseUI.render(v, { compact: true, openFailed: false, filter: 'open' })}
      <button type="button" class="ghost small" id="openIntegrityModal" style="margin-top:6px">Open the full MSC Integrity Check →</button>
      <div class="section-title">Version history</div>
      ${msc.versions.map(v => `<div class="small">v${v.version} · ${fmtDate(v.submittedAt)} · score ${v.score}</div>`).join('')}
      ${msc.decisionHistory.length ? `<div class="section-title">Decision history</div>${msc.decisionHistory.map(d => `<div class="small">${fmtDate(d.decidedAt)} · v${d.version} · <b>${d.type}${d.revisionType ? ` (${d.revisionType})` : ''}</b> — ${esc(d.summary)}</div>`).join('')}` : ''}`;
  }

  function wireIntegrity() {
    ClauseUI.wire($('integrityPane'));
    const f = $('integrityPane').querySelector('[data-clfilter="open"]');
    if (f && (msc.integrity.validation || {}).counts && (msc.integrity.validation.counts.flag + msc.integrity.validation.counts.fail)) f.click();
    const b = $('openIntegrityModal');
    if (b) b.addEventListener('click', () => MscAnalysis.open(msc, { tab: 'integrity', readOnly: readOnly(), onAddFeedback: addToGeneralFeedback, transfer: transferOpt() }));
  }

  // Editor: Transfer decision from the MSC analysis (any stage of the review).
  function transferOpt() {
    if (IS_REVIEWER || msc.reviewStatus === 'Complete') return null;
    return {
      onTransfer: async (journalId, summary) => {
        const updated = await api(`/api/mscs/${encodeURIComponent(msc.id)}/decision`, { method: 'POST', body: { type: 'Transfer', alternateJournalId: journalId, summary } });
        msc = { ...updated, annotations: msc.annotations };
        renderAll();
      }
    };
  }

  function showTab(name) {
    document.querySelectorAll('#side .tabs button').forEach(b => b.classList.toggle('active', b.dataset.tab === name));
    document.querySelectorAll('#side [data-pane]').forEach(p => p.classList.toggle('hidden', p.dataset.pane !== name));
  }
  document.querySelectorAll('#side .tabs button').forEach(b => b.addEventListener('click', () => showTab(b.dataset.tab)));

  // ---------- Integrity Office (IA v1) — editors only ----------
  const isEditor = UEP.me && UEP.me.role === 'Editor';
  function renderPio() {
    if (!isEditor) return;
    $('pioTabBtn').classList.remove('hidden');
    const open = ((msc.pio && msc.pio.flags) || []).filter(f => f.status !== 'Closed').length + ((msc.integritySignals || []).filter(s => !(msc.pio && msc.pio.resolutions && msc.pio.resolutions[s.id])).length);
    $('pioTabBadge').textContent = open;
    $('pioTabBadge').classList.toggle('hidden', !open);
    PioPanel.render($('pioPane'), msc.id, { onChange: d => { msc.pio = { ...msc.pio, ...d }; } });
  }

  function renderAll() {
    renderHead();
    renderPio();
    renderPaper();
    renderAnnList();
    renderDecision();
    renderIntegrity();
    wireIntegrity();
    renderSubmit();
    const ro = readOnly();
    $('general').disabled = ro;
    $('saveGeneral').classList.toggle('hidden', ro);
    $('howto').classList.toggle('hidden', ro);
    $('decisionTabBtn').classList.toggle('hidden', IS_REVIEWER);
    $('readonlyNote').classList.toggle('hidden', !ro);
    $('readonlyNote').textContent = msc.reviewStatus === 'Complete' ? 'The review of this MSC is complete. Annotations and feedback are read-only.'
      : !IS_REVIEWER ? (msc.feedbackSubmitted ? `The reviewer submitted this feedback on ${fmtDate(msc.feedbackSubmittedAt)}. Read it here and record your decision on the Decision tab.` : 'Annotations and feedback are added by the reviewer. They are shown here as the reviewer saves them; the decision opens once the reviewer submits the feedback (Transfer is available at any time).')
      : 'Your feedback has been submitted to the editor and is read-only.';
    if (ro) toolbar.classList.add('hidden');
    if (!ro && msc.feedbackSavedAt) markSaved(msc.feedbackSavedAt);
    offerDraft();
  }
  renderAll();
  // Continue where the reviewer left off
  const savedPos = Number(localStorage.getItem(`uep.reviewPos.${msc.id}`));
  if (IS_REVIEWER && savedPos > 200 && !readOnly()) {
    paper.scrollTop = savedPos;
    toast('Continuing where you left off · your feedback so far is restored', 3500);
  }
})();
