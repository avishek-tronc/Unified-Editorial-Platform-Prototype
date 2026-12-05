(async () => {
  const { api, esc, fmtDate, fmtElapsed, toast } = UEP;
  const me = await UEP.initTopbar('dashboard');
  // Reviewer view: only the MSCs assigned to the reviewer, and no KPIs & Metrics section.
  const REVIEWER = me.role === 'Reviewer';

  const COLORS = { green: '#12805c', amber: '#e19a17', red: '#c0392b', blue: '#0039a6', violet: '#6d3fc0', grey: '#9aa4b8', teal: '#16a085' };
  const DECISION_COLORS = { Accept: COLORS.green, Reject: COLORS.red, Transfer: COLORS.violet, Revise: COLORS.amber, 'Assign to PE': '#0e6a7d', Pending: COLORS.grey };
  let page = 1;
  let tab = 'active'; // 'active' = Open & In Progress, 'complete' = Complete
  let pageSize = Number(localStorage.getItem('uep.pageSize')) || 20;
  let data = { mscs: [], editors: [], reviewers: [] };
  let journals = [];
  let sort = { key: 'submittedAt', dir: -1 };
  const charts = {};
  const $ = id => document.getElementById(id);

  journals = await api('/api/journals');
  $('fJournal').innerHTML = '<option value="">All journals</option>' + journals.map(j => `<option value="${j.id}">${esc(j.shortName)}</option>`).join('');
  // Prominent journal selector at the top of the page; mirrors the Journal filter below.
  $('fJournalTop').innerHTML = '<option value="">All journals</option>' + journals.map(j => `<option value="${j.id}">${esc(j.name)}</option>`).join('');
  $('fJournalTop').addEventListener('change', () => { $('fJournal').value = $('fJournalTop').value; page = 1; render(); });

  if (REVIEWER) {
    const panelEl = $('chartsPanel');
    if (panelEl) panelEl.remove();
    document.querySelectorAll('#mscTable .col-lookup').forEach(th => th.remove());
    $('dashTitle').textContent = 'My assigned MSCs';
    $('dashSub').textContent = `Manuscripts assigned to ${me.displayName.replace(/ \(Reviewer\)$/, '')} for review. Unassigned MSCs are not shown.`;
    document.title = 'My assigned MSCs · Unified Editorial Platform';
  }
  const COLS = REVIEWER ? 18 : 19;

  async function load() {
    data = await api('/api/editor/mscs');
    const authors = [...new Set(data.mscs.map(m => m.authorName))].sort();
    const keepA = $('fAuthor').value; const keepR = $('fReviewer').value;
    $('fAuthor').innerHTML = '<option value="">All authors</option>' + authors.map(a => `<option>${esc(a)}</option>`).join('');
    $('fReviewer').innerHTML = '<option value="">All reviewers</option>' + data.reviewers.map(r => `<option value="${r.id}">${esc(r.name)}</option>`).join('');
    $('fAuthor').value = keepA; $('fReviewer').value = keepR;
    if (REVIEWER) {
      // A reviewer only sees the journals that have MSCs in their queue (Open / In Progress).
      const queued = new Set(data.mscs.filter(m => m.reviewStatus !== 'Complete').map(m => m.journalId));
      const list = journals.filter(j => queued.has(j.id));
      const keepJ = $('fJournal').value;
      $('fJournal').innerHTML = '<option value="">All my journals</option>' + list.map(j => `<option value="${j.id}">${esc(j.shortName)}</option>`).join('');
      $('fJournalTop').innerHTML = '<option value="">All my journals</option>' + list.map(j => `<option value="${j.id}">${esc(j.name)} (${data.mscs.filter(m => m.journalId === j.id && m.reviewStatus !== 'Complete').length} in queue)</option>`).join('');
      $('fJournal').value = list.some(j => j.id === keepJ) ? keepJ : '';
    }
    $('updatedAt').textContent = `Updated ${new Date().toLocaleTimeString()}`;
    render();
  }

  // Selection made by clicking a number in "Today's MSC processing status":
  // 'total' | 'pending' | 'complete' | a decision ('Accept', 'Reject', …) | null
  let dayView = null;
  const isToday = m => new Date(m.submittedAt).toDateString() === new Date().toDateString();
  const DAY_VIEWS = {
    total: { label: 'received today', test: () => true },
    pending: { label: 'received today and pending (Open & In Progress)', test: m => m.reviewStatus === 'Open' || m.reviewStatus === 'In Progress', tab: 'active' },
    complete: { label: 'received today and complete (decision made)', test: m => m.reviewStatus === 'Complete' && !!m.finalDecision, tab: 'complete' }
  };
  const DAY_DECISIONS = [['Accept', 'Accepted', 'green'], ['Reject', 'Rejected', 'red'], ['Transfer', 'Transferred', 'violet'], ['Revise', 'Revised', 'amber'], ['Assign to PE', 'Assigned to PE', 'teal']];
  function dayViewDef(v) {
    if (DAY_VIEWS[v]) return DAY_VIEWS[v];
    const d = DAY_DECISIONS.find(x => x[0] === v);
    if (d && v === 'Transfer') return { label: 'received today and transferred to another journal', test: m => m.transferred };
    return d ? { label: `received today and ${d[1].toLowerCase()}`, test: m => m.reviewStatus === 'Complete' && m.finalDecision === v, tab: 'complete' } : null;
  }
  function setDayView(v) {
    dayView = dayView === v ? null : v;
    const def = dayViewDef(dayView);
    if (def && def.tab) {
      tab = def.tab;
      document.querySelectorAll('#mscTabs button').forEach(x => x.classList.toggle('active', x.dataset.tab === tab));
    }
    page = 1;
    render();
    if (dayView) $('mscTable').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  document.querySelectorAll('[data-day]').forEach(b => b.addEventListener('click', () => { assistView = null; setDayView(b.dataset.day); }));

  // List of MSC IDs opened from the Editor Assistant (chatbot), e.g. "MSCs at the bottleneck stage".
  // The ★ / ⇄ legends at the top right use the same mechanism.
  let assistView = null; // { label, ids: Set, legend? }

  function setLegendView(kind) {
    if (assistView && assistView.legend === kind) { assistView = null; page = 1; render(); return; }
    dayView = null;
    const rows = filteredBase();
    const ids = rows.filter(kind === 'pending' ? m => m.decisionPending : m => m.transferred).map(m => m.id);
    assistView = { legend: kind, label: kind === 'pending' ? '★ review complete, final decision pending' : '⇄ transferred to another journal', ids: new Set(ids), icon: kind === 'pending' ? '★' : '⇄' };
    tab = kind === 'pending' || rows.some(m => m.transferred && m.reviewStatus !== 'Complete') ? 'active' : 'complete';
    document.querySelectorAll('#mscTabs button').forEach(x => x.classList.toggle('active', x.dataset.tab === tab));
    page = 1;
    render();
    $('mscTable').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  $('legendPending').addEventListener('click', () => setLegendView('pending'));
  $('legendTransfer').addEventListener('click', () => setLegendView('transfer'));
  function renderLegend(rows) {
    const pend = rows.filter(m => m.decisionPending).length;
    const tr = rows.filter(m => m.transferred).length;
    $('legendPendingCount').textContent = pend;
    $('legendTransferCount').textContent = tr;
    $('legendPending').classList.toggle('on', !!(assistView && assistView.legend === 'pending'));
    $('legendTransfer').classList.toggle('on', !!(assistView && assistView.legend === 'transfer'));
    $('legendPending').classList.toggle('has', pend > 0);
    if (REVIEWER) {
      $('legendPending').title = 'MSCs whose feedback you have submitted; the editor\'s final decision is pending. Click to show them.';
      $('legendPending').querySelector('small').textContent = 'Editor decision pending';
    }
  }

  function filtered(opts = {}) {
    let rows = filteredBase();
    if (assistView && !opts.skipDay) rows = rows.filter(m => assistView.ids.has(m.id));
    const def = !opts.skipDay && dayViewDef(dayView);
    return def ? rows.filter(m => isToday(m) && def.test(m)) : rows;
  }

  function filteredBase() {
    const f = {
      from: $('fFrom').value, to: $('fTo').value, author: $('fAuthor').value, reviewer: $('fReviewer').value,
      assigned: $('fAssigned').value, elapsed: $('fElapsed').value, journal: $('fJournal').value,
      status: $('fStatus').value, feedback: $('fFeedback').value, decision: $('fDecision').value,
      q: $('fSearch').value.trim().toLowerCase()
    };
    return data.mscs.filter(m => {
      const day = m.submittedAt.slice(0, 10);
      const localDay = new Date(m.submittedAt).toLocaleDateString('en-CA');
      if (f.from && localDay < f.from && day < f.from) return false;
      if (f.to && localDay > f.to && day > f.to) return false;
      if (f.author && m.authorName !== f.author) return false;
      if (f.reviewer && !(m.assignedReviewerId === f.reviewer && m.reviewStatus !== 'Complete')) return false;
      if (f.assigned === 'Assigned' && !m.assignedReviewerId) return false;
      if (f.assigned === 'Unassigned' && m.assignedReviewerId) return false;
      // Time-elapsed bands apply to Open / In Progress MSCs only.
      if (f.elapsed && (m.reviewStatus === 'Complete' || m.elapsedBand !== f.elapsed)) return false;
      if (f.journal && m.journalId !== f.journal) return false;
      if (f.status && m.reviewStatus !== f.status) return false;
      if (f.feedback && m.feedbackStatus !== f.feedback) return false;
      if (f.decision === 'none' && m.finalDecision) return false;
      if (f.decision === 'Transfer' && !m.transferred) return false;
      if (f.decision && !['none', 'Transfer'].includes(f.decision) && m.finalDecision !== f.decision) return false;
      if (f.q && !(`${m.id} ${m.title} ${m.authorName}`.toLowerCase().includes(f.q))) return false;
      return true;
    });
  }

  function statusPill(s) {
    return `<span class="pill ${s === 'Open' ? 'blue' : s === 'In Progress' ? 'amber' : 'green'}">${s}</span>`;
  }

  // IA v1 Integrity Office markers: Restricted Accept, post-publication review, PIO flags, linked submissions.
  function pioBadges(m) {
    const p = m.pio;
    if (!p) return '';
    const b = [];
    if (p.restrictedAccept) b.push('<span class="pill amber pio-badge" title="Restricted Accept (IA-05): Accept is blocked while the Integrity Office reviews the MSC">🔒 Restricted Accept</span>');
    if (p.postPublication) b.push('<span class="pill violet pio-badge" title="Re-activated for post-publication review (IA-10)">↺ Post-pub review</span>');
    if (!REVIEWER && p.openFlags) b.push(`<span class="pill red pio-badge" title="Open Integrity Office flags (IA-09)">⚑ PIO ${p.openFlags}</span>`);
    if (!REVIEWER && p.linked) b.push(`<span class="pill grey pio-badge" title="Linked submissions (IA-10)">🔗 ${p.linked}</span>`);
    return b.length ? `<div class="pio-badges">${b.join('')}</div>` : '';
  }

  function decisionCell(m) {
    if (!m.finalDecision) return '<span class="muted">Pending</span>';
    const cls = { Accept: 'green', Reject: 'red', Transfer: 'violet', Revise: 'amber', 'Assign to PE': 'teal' }[m.finalDecision];
    const extra = m.finalDecision === 'Revise' ? ` (${m.revisionType})` : m.finalDecision === 'Transfer' ? ` → ${m.transferredTo}` : m.finalDecision === 'Assign to PE' && m.publishingEditor ? ` → ${m.publishingEditor}` : '';
    return `<span class="pill ${cls}">${m.finalDecision}${extra}</span>${m.feedbackStatus ? `<div class="muted small">Feedback: ${m.feedbackStatus}</div>` : ''}`;
  }

  function fmtDateShort(iso) {
    if (!iso) return '—';
    const d = new Date(iso);
    return `${d.toLocaleDateString(undefined, { day: '2-digit', month: 'short', year: '2-digit' })}<br><span class="muted">${d.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' })}</span>`;
  }

  function renderTable(allRows) {
    const activeRows = allRows.filter(m => m.reviewStatus !== 'Complete');
    const completeRows = allRows.filter(m => m.reviewStatus === 'Complete');
    $('tabActiveCount').textContent = activeRows.length;
    $('tabCompleteCount').textContent = completeRows.length;
    const rows = tab === 'active' ? activeRows : completeRows;
    const k = sort.key;
    rows.sort((a, b) => {
      const va = a[k] == null ? '' : a[k]; const vb = b[k] == null ? '' : b[k];
      return (va > vb ? 1 : va < vb ? -1 : 0) * sort.dir;
    });
    document.querySelectorAll('#mscTable th[data-sort]').forEach(th => {
      th.textContent = th.textContent.replace(/ [▲▼]$/, '') + (th.dataset.sort === k ? (sort.dir > 0 ? ' ▲' : ' ▼') : '');
    });
    const pages = Math.max(1, Math.ceil(rows.length / pageSize));
    page = Math.min(Math.max(1, page), pages);
    const from = (page - 1) * pageSize;
    const pageRows = rows.slice(from, from + pageSize);
    $('countLabel').textContent = rows.length
      ? `Showing ${from + 1}–${from + pageRows.length} of ${rows.length} ${tab === 'active' ? 'open & in-progress' : 'complete'} MSCs`
      : `No ${tab === 'active' ? 'open or in-progress' : 'complete'} MSCs match the filters`;
    renderPager(pages);
    const tb = document.querySelector('#mscTable tbody');
    if (!rows.length) { tb.innerHTML = `<tr><td colspan="${COLS}" class="muted" style="text-align:center;padding:30px">No manuscripts in this tab match the filters.</td></tr>`; return; }
    tb.innerHTML = pageRows.map(m => {
      const active = m.reviewStatus === 'Open' || m.reviewStatus === 'In Progress';
      const blockedTip = !active ? 'Review is complete'
        : !m.assignedReviewerId ? 'Assign a reviewer first (Look up) to enable review'
        : m.invitationStatus === 'Pending' ? 'Waiting for the reviewer to accept the invitation' : 'Review not available';
      const j = journals.find(x => x.id === m.journalId);
      const transferred = m.transferred;
      const star = m.decisionPending ? `<span class="msc-star" title="${REVIEWER ? 'Feedback submitted · editor decision pending' : 'Review completed by the reviewer · your final decision is pending'}" aria-label="Review complete, decision pending">★</span>` : '';
      return `<tr class="${transferred ? 'row-transferred' : ''} ${m.decisionPending ? 'row-pending' : ''}">
        <td><div class="msc-id-cell">${star}${REVIEWER && m.canReview ? `<a class="msc-link" href="/review/${encodeURIComponent(m.id)}" title="Open the MSC review &amp; feedback page">${esc(m.id)}</a>` : `<span class="msc-id" title="${blockedTip}">${esc(m.id)}</span>`}</div>
          ${transferred ? `<div class="transfer-tag" title="Transferred ${esc(m.transferStage ? m.transferStage.toLowerCase() : '')}">⇄ ${esc(m.transferredFrom || '')} → ${esc(m.transferredTo)}</div>` : ''}</td>
        <td class="title-cell" title="${esc(m.intro)}">${esc(m.title)}</td>
        <td>${UEP.personChip(m.authorName, 'Author')}</td>
        <td>${fmtDateShort(m.submittedAt)}</td>
        <td><button type="button" class="btn small analysis-launch" data-analysis="${esc(m.id)}" title="MSC summary, integrity check and journal fitment">🔍 Analyse</button></td>
        <td><span class="pill ${m.integrityPassed ? 'green' : 'red'}">${m.integrityPassed ? 'PASSED' : 'FAILED'}</span></td>
        <td title="${m.integrityFlags ? `${m.integrityFlags.fail} failed · ${m.integrityFlags.flag} flagged of 21 integrity clauses` : ''}"><b>${m.integrityScore}</b> / 10${m.integrityFlags && (m.integrityFlags.fail || m.integrityFlags.flag) ? `<div class="muted small">${m.integrityFlags.fail ? `${m.integrityFlags.fail} fail` : ''}${m.integrityFlags.fail && m.integrityFlags.flag ? ' · ' : ''}${m.integrityFlags.flag ? `${m.integrityFlags.flag} flag` : ''}</div>` : ''}</td>
        <td><b>${m.fitmentIndex ?? '—'}</b> <span class="muted small">${esc(j ? j.shortName : m.journalId)}</span>
          ${m.recommendedJournal && m.recommendedJournal.journalId !== m.journalId && m.recommendedJournal.fitmentIndex >= m.fitmentIndex + 15 ? `<div class="small" style="color:var(--violet)">Better fit: ${esc(m.recommendedJournal.journalId)} (${m.recommendedJournal.fitmentIndex})</div>` : ''}</td>
        <td>${m.revisions ? `<span class="pill violet">Yes (${m.revisions})</span>` : '<span class="pill grey">No</span>'}</td>
        <td>${UEP.personChip(m.assignedEditor, 'Editor')}</td>
        <td>${reviewerCell(m)}</td>
        ${REVIEWER ? '' : `<td>${active && !m.feedbackSubmitted ? `<a href="#" data-lookup="${esc(m.id)}">🔍 ${m.assignedReviewer ? 'Change' : 'Look up'}</a>` : '<span class="muted">—</span>'}</td>`}
        <td>${statusPill(m.reviewStatus)}${pioBadges(m)}</td>
        <td><span class="pill ${m.elapsedBand}" title="${m.reviewStatus === 'Complete' ? 'Time from receipt to decision' : 'Time since receipt'}">${fmtElapsed(m.elapsedHours)}</span></td>
        <td>${fmtDateShort(m.reviewStartAt)}</td>
        <td><div class="progress"><div class="bar"><span style="width:${m.reviewProgress}%;background:${m.reviewProgress >= 100 ? COLORS.green : COLORS.blue}"></span></div><small>${m.reviewProgress}%</small></div></td>
        <td>${feedbackCell(m)}</td>
        <td>${decisionCell(m)}</td>
        <td>${!REVIEWER ? `<span class="btn small disabled" title="Review &amp; annotation is done by the reviewer. Use 🗂 Feedback to read the reviewer's feedback and take the decision.">🔒 Reviewer only</span>`
          : m.canReview ? `<a class="btn small" href="/review/${encodeURIComponent(m.id)}">${m.feedbackSubmitted ? 'View →' : 'Review →'}</a>` : active ? `<span class="btn small disabled" title="${blockedTip}">🔒 Review</span>` : '<span class="btn small disabled" title="Review is complete">Closed</span>'}</td>
      </tr>`;
    }).join('');
    tb.querySelectorAll('[data-lookup]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); openModal(a.dataset.lookup); }));
    tb.querySelectorAll('[data-invite]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); openInvitation(a.dataset.invite); }));
    tb.querySelectorAll('[data-refresh]').forEach(b => b.addEventListener('click', () => refreshInvitation(b)));
    tb.querySelectorAll('[data-respond]').forEach(b => b.addEventListener('click', () => respondInvitation(b.dataset.respond, b.dataset.accept === '1')));
    tb.querySelectorAll('[data-analysis]').forEach(b => b.addEventListener('click', () => openAnalysis(b.dataset.analysis)));
    tb.querySelectorAll('[data-feedback]').forEach(b => b.addEventListener('click', () => openFeedback(b.dataset.feedback)));
  }

  // ----- reviewer feedback control (consolidated highlights · notes · underlines) -----
  function feedbackCell(m) {
    const c = m.feedbackCounts || { highlight: 0, comment: 0, underline: 0 };
    const counts = `<div class="fb-mini"><span title="Highlights">🖍 ${c.highlight}</span><span title="Notes">📝 ${c.comment}</span><span title="Underlines">U̲ ${c.underline}</span></div>`;
    if (REVIEWER) {
      return m.feedbackSubmitted ? `<span class="pill green">✓ Submitted</span>${counts}` : m.annotationCount ? `<span class="pill amber">Draft · auto-saved</span>${counts}` : '<span class="muted small">Not started</span>';
    }
    const why = !m.assignedReviewerId ? 'No reviewer assigned to this MSC'
      : !m.feedbackSubmitted ? (m.invitationStatus === 'Pending' ? 'The reviewer has not accepted the invitation yet' : 'The reviewer has not submitted the review and feedback yet') : '';
    return m.feedbackSubmitted
      ? `<button type="button" class="btn small fb-btn ${m.decisionPending ? 'pending' : ''}" data-feedback="${esc(m.id)}" title="View the reviewer's consolidated feedback${m.decisionPending ? ' and take the decision' : ''}">🗂 Feedback</button>${counts}`
      : `<button type="button" class="btn small fb-btn" disabled title="${esc(why)}">🗂 Feedback</button><div class="muted small">${!m.assignedReviewerId ? 'No reviewer' : 'Not submitted'}</div>`;
  }

  let fbState = null;
  async function openFeedback(id) {
    const m = data.mscs.find(x => x.id === id);
    if (!m) return;
    fbState = { id };
    $('fbSub').textContent = `${m.id} · ${m.journalName} · consolidated reviewer feedback`;
    $('fbTitle').textContent = m.title;
    $('fbFoot').textContent = '';
    $('fbBody').innerHTML = '<p class="muted">Loading feedback…</p>';
    $('fbModal').classList.remove('hidden');
    try {
      const fb = await api(`/api/editor/mscs/${encodeURIComponent(id)}/feedback`);
      fbState.fb = fb;
      renderFeedback(m, fb, 'all');
    } catch (ex) { $('fbBody').innerHTML = `<div class="alert error">${esc(ex.message)}</div>`; }
  }

  const HL_HEX = { yellow: '#fff3a3', green: '#c6f1c0', blue: '#bfe6ff', pink: '#ffcfe6', orange: '#ffd8a8', purple: '#e2d3ff' };
  function fbItem(a) {
    const kind = a.type === 'comment' ? 'Note' : a.type === 'highlight' ? 'Highlight' : 'Underline';
    const quoteStyle = a.type === 'highlight' ? `style="background:${HL_HEX[a.color] || HL_HEX.yellow}"` : '';
    return `<div class="fb-item fb-${a.type}">
      <div class="fb-kind"><span class="pill ${a.type === 'comment' ? 'blue' : a.type === 'highlight' ? 'grey' : 'red'}" ${a.type === 'highlight' ? `style="background:${HL_HEX[a.color] || HL_HEX.yellow};color:#1d2433"` : ''}>${kind}</span><span class="muted small">${esc(UEP.fmtDate(a.updatedAt || a.createdAt))}</span></div>
      <blockquote class="${a.type === 'underline' ? 'ul' : ''}" ${quoteStyle}>${esc(a.quote.length > 400 ? `${a.quote.slice(0, 400)}…` : a.quote)}</blockquote>
      ${a.comment ? `<div class="fb-note">📝 ${esc(a.comment)}</div>` : ''}
    </div>`;
  }

  function renderFeedback(m, fb, filter) {
    const groups = [
      ['all', 'All', fb.all.length],
      ['comment', '📝 Notes', fb.notes.length],
      ['highlight', '🖍 Highlights', fb.highlights.length],
      ['underline', 'U̲ Underlines', fb.underlines.length]
    ];
    const ordered = filter === 'all' ? fb.all : filter === 'comment' ? fb.notes : filter === 'highlight' ? fb.highlights : fb.underlines;
    const decided = fb.decision;
    $('fbFoot').textContent = fb.submittedAt ? `Submitted ${UEP.fmtDate(fb.submittedAt)}` : '';
    $('fbBody').innerHTML = `
      <div class="fb-head">
        <div class="fb-reviewer">${fb.reviewer ? `${UEP.avatar(fb.reviewer.name, 'Reviewer', 34)}<div><b>${esc(fb.reviewer.name)}</b><div class="muted small">${esc(fb.reviewer.affiliation || '')} · ${esc(fb.reviewer.email)}</div></div>` : ''}</div>
        <div class="fb-summary">
          <div class="fb-stat"><b>${fb.counts.highlight}</b><span>Highlights</span></div>
          <div class="fb-stat"><b>${fb.counts.comment}</b><span>Notes</span></div>
          <div class="fb-stat"><b>${fb.counts.underline}</b><span>Underlines</span></div>
        </div>
      </div>
      <div class="fb-grid">
        <div>
          <div class="section-title" style="margin-top:0">General feedback</div>
          <div class="fb-general">${fb.generalFeedback ? esc(fb.generalFeedback).replace(/\n/g, '<br>') : '<span class="muted">No general feedback.</span>'}</div>
          <div class="seg fb-filter" id="fbFilter">${groups.map(([k, l, n]) => `<button type="button" data-fbf="${k}" class="${k === filter ? 'active' : ''}">${l} <span class="muted">${n}</span></button>`).join('')}</div>
          <div class="fb-list">${ordered.length ? ordered.map(fbItem).join('') : '<p class="muted small">Nothing in this group.</p>'}</div>
          <a class="small" href="/review/${encodeURIComponent(m.id)}">View the manuscript with the annotations in place (read-only) →</a>
        </div>
        <div class="fb-decide" id="fbDecide">${decided ? decisionSummary(decided) : decisionForm(m, fb)}</div>
      </div>`;
    $('fbBody').querySelectorAll('[data-fbf]').forEach(b => b.addEventListener('click', () => renderFeedback(m, fb, b.dataset.fbf)));
    if (!decided) wireDecisionForm(m, fb);
  }

  function decisionSummary(d) {
    const cls = { Accept: 'ok', Reject: 'error', Transfer: 'info', Revise: 'warn', 'Assign to PE': 'info' }[d.type];
    return `<div class="section-title" style="margin-top:0">Final decision</div><div class="alert ${cls}"><b>${esc(d.type.toUpperCase())}${d.revisionType ? ` (${esc(d.revisionType)})` : ''}${d.alternateJournalId ? ` → ${esc(d.alternateJournalId)}` : ''}</b><br>${esc(d.summary)}<div class="small" style="margin-top:4px">${esc(UEP.fmtDate(d.decidedAt))}</div></div>`;
  }

  function decisionForm(m, fb) {
    return `<div class="section-title" style="margin-top:0">Your decision <span class="msc-star" style="font-size:14px">★</span></div>
      <p class="muted small" style="margin-top:0">The reviewer has completed the review. Based on the feedback, take the final decision on ${esc(m.id)}.</p>
      <div class="decision-opts fb-dec-opts">
        <input type="radio" name="fbDec" id="fbA" value="Accept" ${fb.restrictedAccept ? 'disabled' : ''}><label for="fbA" class="accept ${fb.restrictedAccept ? 'locked' : ''}" ${fb.restrictedAccept ? 'title="Restricted Accept: the Integrity Office is reviewing this MSC (IA-05)"' : ''}>ACCEPT${fb.restrictedAccept ? ' 🔒' : ''}</label>
        <input type="radio" name="fbDec" id="fbR" value="Reject"><label for="fbR" class="reject">REJECT</label>
        <input type="radio" name="fbDec" id="fbV" value="Revise"><label for="fbV" class="revise">REVISE</label>
      </div>
      <div id="fbRevOpts" class="hidden row small" style="margin-top:8px"><label style="margin:0;font-weight:400"><input type="radio" name="fbRevType" value="Minor" checked> Minor revision</label><label style="margin:0;font-weight:400"><input type="radio" name="fbRevType" value="Major"> Major revision</label></div>
      <label for="fbSummary">Decision summary for the author</label>
      <textarea id="fbSummary" placeholder="Key reasons for the decision, drawing on the reviewer's feedback…"></textarea>
      <div id="fbErr" class="alert error small hidden"></div>
      <button id="fbSubmit" style="width:100%;margin-top:10px" disabled>Choose a decision</button>
      <div class="small muted" style="margin-top:10px">Better suited to another journal? <a href="#" id="fbToTransfer">⇄ Transfer instead</a> (from the MSC analysis).</div>`;
  }

  function wireDecisionForm(m, fb) {
    const pane = $('fbDecide');
    pane.querySelectorAll('input[name=fbDec]').forEach(r => r.addEventListener('change', () => {
      const v = pane.querySelector('input[name=fbDec]:checked').value;
      $('fbRevOpts').classList.toggle('hidden', v !== 'Revise');
      $('fbSubmit').disabled = false;
      $('fbSubmit').textContent = `Submit decision: ${v.toUpperCase()}`;
    }));
    $('fbToTransfer').addEventListener('click', e => { e.preventDefault(); closeFeedback(); openAnalysis(m.id, 'transfer'); });
    $('fbSubmit').addEventListener('click', async () => {
      const type = pane.querySelector('input[name=fbDec]:checked').value;
      const body = { type, summary: $('fbSummary').value };
      if (type === 'Revise') body.revisionType = pane.querySelector('input[name=fbRevType]:checked').value;
      $('fbSubmit').disabled = true;
      try {
        const updated = await api(`/api/mscs/${encodeURIComponent(m.id)}/decision`, { method: 'POST', body });
        const i = data.mscs.findIndex(x => x.id === m.id);
        if (i >= 0) data.mscs[i] = { ...data.mscs[i], ...pickRow(updated) };
        fb.decision = updated.decision;
        toast(`Decision recorded for ${m.id}: ${type}${type === 'Revise' ? ` (${body.revisionType})` : ''}`, 4000);
        renderFeedback(data.mscs[i] || m, fb, 'all');
        render();
      } catch (ex) {
        $('fbErr').textContent = ex.message; $('fbErr').classList.remove('hidden');
        $('fbSubmit').disabled = false;
      }
    });
  }
  // The review payload is a superset of the dashboard row; keep the row fields only.
  function pickRow(p) { const { html, annotations, versions, integrity, alternates, publishingEditors, reviewerDetails, decisionHistory, ...row } = p; return row; }
  function closeFeedback() { $('fbModal').classList.add('hidden'); fbState = null; }
  $('fbClose').addEventListener('click', closeFeedback);
  $('fbDone').addEventListener('click', closeFeedback);
  $('fbModal').addEventListener('click', e => { if (e.target.id === 'fbModal') closeFeedback(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && fbState) closeFeedback(); });

  // ----- MSC analysis overlay (Summary · Integrity check · Journal fitment) -----
  function openAnalysis(id, tab) {
    const m = data.mscs.find(x => x.id === id);
    if (!m) return;
    const note = m.reviewStatus === 'Complete' ? 'Review is complete (read-only)'
      : !REVIEWER ? 'Feedback points are added by the reviewer'
      : m.feedbackSubmitted ? 'Your feedback has been submitted (read-only)'
      : !m.canReview ? 'Feedback opens once you accept the invitation' : '';
    MscAnalysis.open(m, {
      tab,
      readOnly: !REVIEWER || !m.canReview || m.feedbackSubmitted,
      readOnlyNote: note,
      // Editor: Transfer decision from the analysis context, before or after the reviewer assignment and review.
      transfer: !REVIEWER && m.reviewStatus !== 'Complete' ? {
        onTransfer: async (journalId, summary) => {
          const updated = await api(`/api/mscs/${encodeURIComponent(m.id)}/decision`, { method: 'POST', body: { type: 'Transfer', alternateJournalId: journalId, summary } });
          const i = data.mscs.findIndex(x => x.id === m.id);
          if (i >= 0) data.mscs[i] = { ...data.mscs[i], ...pickRow(updated) };
          render();
        }
      } : null,
      // Picked points are appended to the MSC's general feedback (shown on the review page).
      onAddFeedback: async (points, heading) => {
        const block = `${heading ? `${heading}:\n` : ''}${points.map(p => `• ${p}`).join('\n')}`;
        await api(`/api/mscs/${encodeURIComponent(m.id)}/feedback`, { method: 'PUT', body: { generalFeedback: block, append: true } });
      }
    });
  }

  // ----- reviewer: accept / decline an invitation from the dashboard -----
  async function respondInvitation(id, accept) {
    try {
      const out = await api(`/api/reviewer/mscs/${encodeURIComponent(id)}/respond`, { method: 'POST', body: { accept } });
      if (accept) {
        const i = data.mscs.findIndex(m => m.id === id);
        if (i >= 0) data.mscs[i] = out.row;
        toast(`✓ Invitation accepted. ${id} is ready to review.`, 4000);
      } else {
        data.mscs = data.mscs.filter(m => m.id !== id);
        toast(`Invitation declined. ${id} has been returned to the editor.`, 4000);
      }
      render();
    } catch (ex) { toast(ex.message); }
  }

  // Re-checks one pending invitation; when accepted, the row unlocks Review.
  async function refreshInvitation(btn) {
    btn.disabled = true; btn.classList.add('spinning');
    try {
      const row = await api(`/api/editor/mscs/${encodeURIComponent(btn.dataset.refresh)}`);
      const i = data.mscs.findIndex(m => m.id === row.id);
      if (i >= 0) data.mscs[i] = row;
      if (row.invitationStatus === 'Accepted') toast(`✓ ${row.assignedReviewer} accepted the invitation for ${row.id}. Review is now enabled.`, 4000);
      else if (!row.assignedReviewerId) toast(`The reviewer declined the invitation for ${row.id}. Look up another reviewer.`, 4000);
      else toast(`${row.assignedReviewer} has not accepted the invitation for ${row.id} yet.`);
      render();
    } catch (ex) {
      toast(ex.message);
      btn.disabled = false; btn.classList.remove('spinning');
    }
  }

  function reviewerCell(m) {
    if (!m.assignedReviewer) return '<span class="pill amber">Unassigned</span>';
    if (REVIEWER) {
      return `<div class="rv-cell"><div class="rv-name">${UEP.avatar(m.assignedReviewer, 'Reviewer', 26)}<b>${esc(m.assignedReviewer)}</b></div>
        ${m.invitationStatus === 'Pending'
          ? `<div><span class="pill amber" title="Invitation received ${esc(UEP.fmtDate(m.invitationSentAt))}">✉ Invitation pending</span></div>
             <div class="row small rv-respond"><button type="button" class="small" data-respond="${esc(m.id)}" data-accept="1">✓ Accept</button><button type="button" class="small secondary" data-respond="${esc(m.id)}" data-accept="0">Decline</button></div>`
          : '<div><span class="pill green">✓ Accepted</span></div>'}</div>`;
    }
    const pill = m.invitationStatus === 'Pending'
      ? `<span class="pill amber" title="Invitation sent ${esc(UEP.fmtDate(m.invitationSentAt))}">✉ Invited</span>`
      : '<span class="pill green" title="Reviewer accepted the invitation">✓ Accepted</span>';
    const refresh = m.invitationStatus === 'Pending'
      ? `<button type="button" class="rv-refresh" data-refresh="${esc(m.id)}" title="Check whether ${esc(m.assignedReviewer)} has accepted the invitation" aria-label="Refresh invitation status"><span>⟳</span></button>`
      : '';
    return `<div class="rv-cell"><div class="rv-name">${UEP.avatar(m.assignedReviewer, 'Reviewer', 26)}<b>${esc(m.assignedReviewer)}</b>${refresh}</div>
      <a class="rv-mail small" href="mailto:${esc(m.assignedReviewerEmail)}" title="${esc(m.assignedReviewerEmail)}">${esc(m.assignedReviewerEmail).replace('@', '<wbr>@')}</a>
      <div>${pill}${m.invitationSentAt ? ` <a href="#" class="small" data-invite="${esc(m.id)}" title="View the invitation e-mail">View invite</a>` : ''}</div></div>`;
  }

  function renderPager(pages) {
    const btn = (label, p, opts = {}) => `<button type="button" data-page="${p}" ${opts.disabled ? 'disabled' : ''} class="${opts.current ? 'current' : ''}">${label}</button>`;
    let html = btn('‹ Prev', page - 1, { disabled: page <= 1 });
    for (let p = 1; p <= pages; p++) html += btn(p, p, { current: p === page });
    html += btn('Next ›', page + 1, { disabled: page >= pages });
    $('pager').innerHTML = pages > 1 ? html : '';
    $('pager').querySelectorAll('button[data-page]').forEach(b => b.addEventListener('click', () => {
      page = Number(b.dataset.page);
      renderTable(filtered());
      document.getElementById('mscTable').scrollIntoView({ behavior: 'smooth', block: 'start' });
    }));
  }

  function renderKpis(rows) {
    const active = rows.filter(m => m.reviewStatus !== 'Complete');
    const done = rows.filter(m => m.reviewStatus === 'Complete');
    const avgFul = done.length ? done.reduce((s, m) => s + m.elapsedHours, 0) / done.length : null;
    const avgScore = rows.length ? rows.reduce((s, m) => s + m.integrityScore, 0) / rows.length : null;
    const overdue = active.filter(m => m.elapsedBand === 'red').length;
    const unassigned = active.filter(m => !m.assignedReviewerId).length;
    const tiles = [
      ['Total MSCs', rows.length, `${journals.length} journals in portfolio`],
      ['Open', rows.filter(m => m.reviewStatus === 'Open').length, 'awaiting review start'],
      ['In progress', rows.filter(m => m.reviewStatus === 'In Progress').length, 'being reviewed'],
      ['Complete', done.length, 'decision made'],
      ['★ Decision pending', rows.filter(m => m.decisionPending).length, 'review complete, awaiting editor', rows.some(m => m.decisionPending) ? '#b7791f' : null],
      ['Delayed > 24 h', overdue, 'active MSCs in red', overdue ? 'var(--red)' : null],
      ['Unassigned', unassigned, 'active MSCs without reviewer', unassigned ? 'var(--amber)' : null],
      ['Avg time of fulfillment', avgFul == null ? '—' : fmtElapsed(avgFul), 'receipt → decision'],
      ['Avg integrity score', avgScore == null ? '—' : avgScore.toFixed(1), 'out of 10']
    ];
    $('kpis').innerHTML = tiles.map(([l, v, s, c]) => `<div class="kpi"><div class="label">${l}</div><div class="value" ${c ? `style="color:${c}"` : ''}>${v}</div><div class="sub">${s}</div></div>`).join('');
  }

  function chart(id, config) {
    if (charts[id]) { charts[id].data = config.data; charts[id].update(); return; }
    charts[id] = new Chart(document.getElementById(id), {
      ...config,
      options: Object.assign({ responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom', labels: { boxWidth: 8, font: { size: 10 }, padding: 6 } } } }, config.options || {})
    });
  }

  function renderCharts(rows) {
    const active = rows.filter(m => m.reviewStatus !== 'Complete');
    const bands = ['green', 'amber', 'red'];
    chart('chElapsed', {
      type: 'doughnut',
      data: { labels: ['< 8 h', '8–24 h', '> 24 h'], datasets: [{ data: bands.map(b => active.filter(m => m.elapsedBand === b).length), backgroundColor: [COLORS.green, COLORS.amber, COLORS.red] }] },
      options: { onClick: (e, els) => { if (els.length) { $('fElapsed').value = bands[els[0].index]; render(); } } }
    });
    const decisions = ['Accept', 'Reject', 'Transfer', 'Revise', 'Assign to PE', 'Pending'];
    chart('chDecision', {
      type: 'bar',
      data: { labels: decisions, datasets: [{ label: 'MSCs', data: decisions.map(d => d === 'Transfer' ? rows.filter(m => m.transferred).length : rows.filter(m => (m.finalDecision || 'Pending') === d).length), backgroundColor: decisions.map(d => DECISION_COLORS[d]) }] },
      options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
        onClick: (e, els) => { if (els.length) { const d = decisions[els[0].index]; $('fDecision').value = d === 'Pending' ? 'none' : d; render(); } } }
    });
    const jIds = journals.map(j => j.id).filter(id => rows.some(m => m.journalId === id));
    const statuses = [['Open', COLORS.blue], ['In Progress', COLORS.amber], ['Complete', COLORS.green]];
    chart('chJournal', {
      type: 'bar',
      data: { labels: jIds.map(id => journals.find(j => j.id === id).shortName), datasets: statuses.map(([s, c]) => ({ label: s, backgroundColor: c, data: jIds.map(id => rows.filter(m => m.journalId === id && m.reviewStatus === s).length) })) },
      options: { scales: { x: { stacked: true }, y: { stacked: true, beginAtZero: true, ticks: { precision: 0 } } },
        onClick: (e, els) => { if (els.length) { $('fJournal').value = jIds[els[0].index]; render(); } } }
    });
    chart('chAssigned', {
      type: 'doughnut',
      data: { labels: ['Assigned', 'Unassigned'], datasets: [{ data: [rows.filter(m => m.assignedReviewerId).length, rows.filter(m => !m.assignedReviewerId).length], backgroundColor: [COLORS.blue, COLORS.amber] }] },
      options: { onClick: (e, els) => { if (els.length) { $('fAssigned').value = els[0].index ? 'Unassigned' : 'Assigned'; render(); } } }
    });
    // The busiest editors only, so the small chart stays readable (the full team is on the Editorial Team tab).
    const edLoad = e => active.filter(m => m.assignedEditorId === e.id).length;
    const topEditors = data.editors.slice().sort((a, b) => edLoad(b) - edLoad(a) || a.name.localeCompare(b.name)).slice(0, 6);
    chart('chEditor', {
      type: 'bar',
      data: { labels: topEditors.map(e => e.name.replace(/^(Dr|Prof)\.\s*/, '').split(' ').pop()), datasets: [
        { label: 'Open', backgroundColor: COLORS.blue, data: topEditors.map(e => rows.filter(m => m.assignedEditorId === e.id && m.reviewStatus === 'Open').length) },
        { label: 'In Progress', backgroundColor: COLORS.amber, data: topEditors.map(e => rows.filter(m => m.assignedEditorId === e.id && m.reviewStatus === 'In Progress').length) }
      ] },
      options: { indexAxis: 'y', scales: { x: { stacked: true, beginAtZero: true, ticks: { precision: 0 } }, y: { stacked: true } } }
    });
    const done = rows.filter(m => m.reviewStatus === 'Complete');
    const fj = journals.filter(j => done.some(m => m.journalId === j.id));
    chart('chFulfil', {
      type: 'bar',
      data: { labels: fj.map(j => j.shortName), datasets: [{ label: 'Avg hours to decision', backgroundColor: COLORS.teal, data: fj.map(j => { const d = done.filter(m => m.journalId === j.id); return Math.round(d.reduce((s, m) => s + m.elapsedHours, 0) / d.length); }) }] },
      options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } }
    });
  }

  // ----- received today -----
  const TODAY_CATS = [
    ['Open', COLORS.blue, m => m.reviewStatus === 'Open' && m.elapsedBand === 'green'],
    ['In Progress', COLORS.amber, m => m.reviewStatus === 'In Progress' && m.elapsedBand === 'green'],
    ['Completed', COLORS.green, m => m.reviewStatus === 'Complete'],
    ['Delayed (> 8 h)', COLORS.red, m => m.reviewStatus !== 'Complete' && m.elapsedBand !== 'green']
  ];
  function renderToday(rows) {
    const today = new Date().toDateString();
    const list = rows.filter(m => new Date(m.submittedAt).toDateString() === today);
    const counts = TODAY_CATS.map(([, , fn]) => list.filter(fn).length);
    $('todayDate').textContent = new Date().toLocaleDateString(undefined, { weekday: 'short', day: '2-digit', month: 'short' });
    $('todayTotal').textContent = list.length;
    $('todayBar').innerHTML = list.length
      ? TODAY_CATS.map(([l, c], i) => counts[i] ? `<span title="${l}: ${counts[i]}" style="width:${(counts[i] / list.length) * 100}%;background:${c}"></span>` : '').join('')
      : '';
    $('todayLegend').innerHTML = TODAY_CATS.map(([l, c], i) => `<span><i style="background:${c}"></i>${l} <b>${counts[i]}</b>${list.length ? ` <span class="muted">(${Math.round((counts[i] / list.length) * 100)}%)</span>` : ''}</span>`).join('');
    chart('chToday', {
      type: 'bar',
      data: { labels: TODAY_CATS.map(c => c[0]), datasets: [{ label: 'MSCs', data: counts, backgroundColor: TODAY_CATS.map(c => c[1]) }] },
      options: { indexAxis: 'y', plugins: { legend: { display: false } }, scales: { x: { beginAtZero: true, ticks: { precision: 0, font: { size: 11 } } }, y: { ticks: { font: { size: 11 } } } } }
    });
  }

  // ----- processing outcome by week / month -----
  let period = 'week';
  function bucketStart(date) {
    const d = new Date(date);
    d.setHours(0, 0, 0, 0);
    if (period === 'month') { d.setDate(1); return d; }
    const day = (d.getDay() + 6) % 7; // Monday = 0
    d.setDate(d.getDate() - day);
    return d;
  }
  function renderPeriod(rows) {
    const done = rows.filter(m => m.reviewStatus === 'Complete' && m.finalDecision && m.completedAt);
    const count = period === 'week' ? 12 : 6;
    const buckets = [];
    let cur = bucketStart(new Date());
    for (let i = 0; i < count; i++) {
      buckets.unshift(new Date(cur));
      if (period === 'week') cur.setDate(cur.getDate() - 7); else cur.setMonth(cur.getMonth() - 1);
    }
    const label = d => period === 'week'
      ? `Wk of ${d.toLocaleDateString(undefined, { day: '2-digit', month: 'short' })}`
      : d.toLocaleDateString(undefined, { month: 'short', year: 'numeric' });
    const decisions = ['Accept', 'Reject', 'Transfer', 'Revise', 'Assign to PE'];
    chart('chPeriod', {
      type: 'bar',
      data: {
        labels: buckets.map(label),
        datasets: decisions.map(dec => ({
          label: dec,
          backgroundColor: DECISION_COLORS[dec],
          data: buckets.map(b => done.filter(m => m.finalDecision === dec && bucketStart(m.completedAt).getTime() === b.getTime()).length)
        }))
      },
      options: { scales: { x: { stacked: true }, y: { stacked: true, beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: 'MSCs decided' } } } }
    });
  }
  document.querySelectorAll('#periodSeg button').forEach(b => b.addEventListener('click', () => {
    period = b.dataset.period;
    document.querySelectorAll('#periodSeg button').forEach(x => x.classList.toggle('active', x === b));
    if (!REVIEWER) renderPeriod(filtered());
  }));

  // ----- today's MSC processing status (top-right panel) -----
  function renderDayStatus(rows) {
    const list = rows.filter(isToday);
    const pending = list.filter(m => m.reviewStatus === 'Open' || m.reviewStatus === 'In Progress').length;
    const complete = list.filter(m => m.reviewStatus === 'Complete' && m.finalDecision).length;
    $('dayStatusDate').textContent = new Date().toLocaleDateString(undefined, { weekday: 'short', day: '2-digit', month: 'short', year: 'numeric' });
    $('dayTotal').textContent = list.length;
    $('dayPending').textContent = pending;
    $('dayComplete').textContent = complete;
    $('dayBar').innerHTML = list.length
      ? [[pending, 'var(--amber)', 'Pending'], [complete, 'var(--green)', 'Complete']].map(([n, c, l]) => n ? `<span title="${l}: ${n}" style="width:${(n / list.length) * 100}%;background:${c}"></span>` : '').join('')
      : '';
    // Review decisions among today's MSCs (each one is clickable too)
    $('dayDecisions').innerHTML = '<span class="dd-title">Decisions today:</span>' + DAY_DECISIONS
      .filter(([d]) => d !== 'Assign to PE' || list.some(m => m.finalDecision === d))
      .map(([d, label, cls]) => {
        const n = d === 'Transfer' ? list.filter(m => m.transferred).length : list.filter(m => m.reviewStatus === 'Complete' && m.finalDecision === d).length;
        return `<button type="button" class="dd ${dayView === d ? 'on' : ''}" data-dayd="${esc(d)}" title="Show today's ${label.toLowerCase()} MSCs"><i class="pill-dot ${cls}"></i>${label} <b>${n}</b></button>`;
      }).join('');
    $('dayDecisions').querySelectorAll('[data-dayd]').forEach(b => b.addEventListener('click', () => setDayView(b.dataset.dayd)));
    document.querySelectorAll('.day-legend[data-day]').forEach(b => { b.classList.toggle('on', dayView === b.dataset.day); b.setAttribute('aria-pressed', dayView === b.dataset.day); });
    const def = dayViewDef(dayView);
    $('dayFilterNote').classList.toggle('hidden', !def && !assistView);
    if (assistView && !def) {
      $('dayFilterNote').innerHTML = `<span class="ea-note-ico" aria-hidden="true">${assistView.icon || '🤖'}</span> ${assistView.legend ? 'Legend view' : 'Editorial Assistant view'}: <b>${esc(assistView.label)}</b> (${assistView.ids.size} MSC${assistView.ids.size === 1 ? '' : 's'}). <a href="#" id="clearAssist">Show all MSCs</a>`;
      $('clearAssist').addEventListener('click', e => { e.preventDefault(); assistView = null; page = 1; render(); });
    }
    if (def) {
      $('dayFilterNote').innerHTML = `Showing only MSCs <b>${esc(def.label)}</b> (from Today's MSC processing status). <a href="#" id="clearDay">Show all MSCs</a>`;
      $('clearDay').addEventListener('click', e => { e.preventDefault(); setDayView(dayView); });
    }
    const j = journals.find(x => x.id === $('fJournal').value);
    $('dayScope').textContent = `${j ? j.shortName : 'All journals'}${REVIEWER ? ' · assigned to you' : ''} · follows the active filters`;
  }

  function renderJournalHome() {
    const j = journals.find(x => x.id === $('fJournal').value);
    $('journalHome').innerHTML = j
      ? `${UEP.journalCover(j, 'xs')}<a class="small" href="${esc(j.homepage)}" target="_blank" rel="noopener">Journal homepage ↗</a>`
      : `<a class="jcover jcover-xs acs-home" href="https://pubs.acs.org/" target="_blank" rel="noopener" title="ACS Publications — all journals"><span>ACS</span></a><a class="small" href="https://pubs.acs.org/" target="_blank" rel="noopener">ACS Publications ↗</a>`;
  }

  function render() {
    if (assistView && assistView.legend) {
      // legend views follow the current data (e.g. after a decision the ★ disappears)
      const base = filteredBase();
      assistView.ids = new Set(base.filter(assistView.legend === 'pending' ? m => m.decisionPending : m => m.transferred).map(m => m.id));
    }
    renderLegend(filteredBase());
    renderDayStatus(filtered({ skipDay: true }));
    const rows = filtered();
    $('fJournalTop').value = $('fJournal').value;
    renderJournalHome();
    const j = journals.find(x => x.id === $('fJournal').value);
    $('journalPickNote').textContent = j ? `${rows.length} MSC${rows.length === 1 ? '' : 's'} for ${j.shortName}` : `${rows.length} MSCs across all journals`;
    renderKpis(rows);
    if (!REVIEWER) {
      renderCharts(rows);
      renderToday(rows);
      renderPeriod(rows);
    }
    renderTable(rows);
  }

  function clearFilters() {
    document.querySelectorAll('#filters input, #filters select').forEach(el => { el.value = ''; });
    dayView = null;
    assistView = null;
  }

  // Hook for the Editor Assistant: applies a view (filters, tab, today's status, or an MSC ID list) to the table.
  window.UEPDashboard = {
    applyView(v = {}) {
      clearFilters();
      Object.entries(v.filters || {}).forEach(([id, val]) => { if ($(id)) $(id).value = val; });
      if (v.ids) assistView = { label: v.label || 'selected by the assistant', ids: new Set(v.ids) };
      if (v.tab) {
        tab = v.tab;
        document.querySelectorAll('#mscTabs button').forEach(x => x.classList.toggle('active', x.dataset.tab === tab));
      }
      page = 1;
      if (v.day) { dayView = null; setDayView(v.day); return; }
      render();
      $('mscTable').scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  document.querySelectorAll('#filters input, #filters select').forEach(el => el.addEventListener(el.tagName === 'INPUT' && el.type === 'text' ? 'input' : 'change', () => { page = 1; render(); }));
  document.querySelectorAll('#mscTabs button').forEach(b => b.addEventListener('click', () => {
    tab = b.dataset.tab;
    document.querySelectorAll('#mscTabs button').forEach(x => x.classList.toggle('active', x === b));
    page = 1;
    renderTable(filtered());
  }));
  $('pageSize').value = String(pageSize);
  $('pageSize').addEventListener('change', () => {
    pageSize = Number($('pageSize').value);
    localStorage.setItem('uep.pageSize', pageSize);
    page = 1;
    renderTable(filtered());
  });
  // KPIs & Metrics panel: collapsed by default; resize charts when expanded.
  const panel = $('chartsPanel');
  if (panel) panel.addEventListener('toggle', () => {
    if (panel.open) Object.values(charts).forEach(c => c.resize());
  });
  $('resetFilters').addEventListener('click', () => { clearFilters(); page = 1; render(); });
  document.querySelectorAll('#mscTable th[data-sort]').forEach(th => th.addEventListener('click', () => {
    sort = { key: th.dataset.sort, dir: sort.key === th.dataset.sort ? -sort.dir : 1 };
    render();
  }));
  $('refreshBtn').addEventListener('click', async () => {
    clearFilters();
    page = 1;
    sort = { key: 'submittedAt', dir: -1 };
    await load();
    toast('Dashboard refreshed and filters cleared');
  });

  // ----- reviewer selection & invitation modal -----
  let modalMsc = null; let selected = null; let modalRow = null; let reviewerList = [];
  function setFooter(mode) {
    $('mAssign').classList.toggle('hidden', mode !== 'select');
    $('mCancel').textContent = mode === 'select' ? 'Cancel' : 'Close';
  }
  function updateSendButton() {
    const r = reviewerList.find(x => x.id === selected);
    $('mAssign').disabled = !r || r.invitationStatus === 'Accepted';
    $('mAssign').textContent = r && r.current && r.invitationStatus === 'Pending' ? '✉ Re-send invitation e-mail' : '✉ Send invitation e-mail';
  }
  async function openModal(id) {
    modalMsc = id; selected = null;
    $('mErr').classList.add('hidden');
    setFooter('select');
    $('mAssign').disabled = true;
    $('mIntro').classList.remove('hidden');
    $('mList').innerHTML = '<p class="muted">Loading reviewers…</p>';
    $('modal').classList.remove('hidden');
    const res = await api(`/api/editor/mscs/${encodeURIComponent(id)}/reviewers`);
    modalRow = res.msc; reviewerList = res.reviewers;
    $('mTitle').textContent = `Select reviewer · ${res.msc.id}`;
    $('mSub').textContent = `${res.msc.title} — ${res.msc.journalName}`;
    const cur = reviewerList.find(r => r.current);
    const banner = cur ? `<div class="alert ${cur.invitationStatus === 'Pending' ? 'warn' : 'ok'} small">
        ${cur.invitationStatus === 'Pending'
          ? `Invitation sent to <b>${esc(cur.name)}</b> <button type="button" class="rv-refresh" id="mRefresh" title="Check whether ${esc(cur.name)} has accepted the invitation" aria-label="Refresh invitation status"><span>⟳</span></button> &lt;${esc(cur.email)}&gt; on ${esc(UEP.fmtDate(res.msc.invitationSentAt))} is <b>awaiting acceptance</b>. Re-send it, or pick another reviewer to withdraw it. <a href="#" id="mViewInvite">View invitation e-mail</a>`
          : `<b>${esc(cur.name)}</b> accepted the invitation. Choosing another reviewer sends them a new invitation and locks the review until they accept.`}
      </div>` : '';
    $('mList').innerHTML = banner + reviewerList.map(r => `
      <div class="reviewer ${r.available || r.current ? '' : 'disabled'} ${r.current ? 'selected' : ''}" data-id="${r.id}" data-ok="${r.available || r.current}">
        <input type="radio" name="rv" value="${r.id}" ${r.available || r.current ? '' : 'disabled'} ${r.current ? 'checked' : ''} aria-label="Select ${esc(r.name)}">
        <div>
          <div>${UEP.avatar(r.name, 'Reviewer', 30)} <b>${esc(r.name)}</b> <a class="rv-email" href="mailto:${esc(r.email)}" onclick="event.stopPropagation()">&lt;${esc(r.email)}&gt;</a>
            ${r.recommended ? '<span class="pill green">Recommended</span>' : ''}
            ${r.current ? (r.invitationStatus === 'Pending' ? '<span class="pill amber">✉ Invited · pending</span>' : '<span class="pill blue">✓ Accepted · assigned</span>') : ''}</div>
          <div class="small muted">${esc(r.affiliation)} · ${esc(r.expertise.join(' · '))}</div>
          <div class="small">${esc(r.reason)}</div>
        </div>
        <div style="text-align:right">
          ${r.onLeave ? '<span class="pill red">On leave</span>' : r.available ? '<span class="pill green">Available</span>' : '<span class="pill amber">Full</span>'}
          <div class="small muted">${r.activeReviews}/${r.capacity} active</div>
        </div>
      </div>`).join('');
    if ($('mViewInvite')) $('mViewInvite').addEventListener('click', e => { e.preventDefault(); openInvitation(id); });
    if ($('mRefresh')) $('mRefresh').addEventListener('click', async () => {
      $('mRefresh').disabled = true; $('mRefresh').classList.add('spinning');
      const row = await api(`/api/editor/mscs/${encodeURIComponent(id)}`).catch(ex => { toast(ex.message); return null; });
      if (!row) { $('mRefresh').disabled = false; $('mRefresh').classList.remove('spinning'); return; }
      const i = data.mscs.findIndex(m => m.id === row.id);
      if (i >= 0) { data.mscs[i] = row; render(); }
      if (row.invitationStatus === 'Pending') { toast(`${row.assignedReviewer} has not accepted the invitation yet.`); $('mRefresh').disabled = false; $('mRefresh').classList.remove('spinning'); return; }
      toast(row.invitationStatus === 'Accepted' ? `✓ ${row.assignedReviewer} accepted the invitation.` : 'The reviewer declined the invitation.', 4000);
      openModal(id); // re-render the modal with the new status
    });
    if (cur) { selected = cur.id; updateSendButton(); }
    $('mList').querySelectorAll('.reviewer').forEach(el => el.addEventListener('click', () => {
      if (el.dataset.ok !== 'true') return;
      $('mList').querySelectorAll('.reviewer').forEach(x => x.classList.toggle('selected', x === el));
      el.querySelector('input').checked = true;
      selected = el.dataset.id;
      updateSendButton();
    }));
  }

  function emailHtml(email, status) {
    const statusPill = status === 'Accepted' ? '<span class="pill green">✓ Accepted by reviewer</span>'
      : status === 'Pending' ? '<span class="pill amber">Awaiting reviewer acceptance</span>'
      : status ? `<span class="pill grey">${esc(status)}</span>` : '';
    return `<div class="email-preview">
      <div class="email-head">
        <div><span class="lbl">From</span> ${esc(email.from)}</div>
        <div><span class="lbl">To</span> <b>${esc(email.to)}</b></div>
        <div><span class="lbl">Subject</span> ${esc(email.subject)}</div>
        <div><span class="lbl">Sent</span> ${esc(UEP.fmtDate(email.sentAt))} · <span class="muted small">${esc(email.delivery)}</span> ${statusPill}</div>
      </div>
      <pre class="email-body">${esc(email.body).replace(esc(email.link), `<a href="${esc(email.link)}" target="_blank" rel="noopener">${esc(email.link)}</a>`)}</pre>
      ${status === 'Pending' ? `<div class="row"><a class="btn small" href="${esc(email.link)}" target="_blank" rel="noopener">Open invitation link (as the reviewer) ↗</a>
        <button class="secondary small" id="mCopyLink">Copy link</button></div>
        <p class="small muted">This prototype does not deliver real e-mail: the message is kept in the platform outbox. Open the link to accept or decline as the reviewer; the dashboard unlocks <b>Review</b> once it is accepted.</p>` : ''}
    </div>`;
  }
  function wireCopy(email) {
    const b = $('mCopyLink');
    if (b) b.addEventListener('click', async () => { try { await navigator.clipboard.writeText(email.link); toast('Invitation link copied'); } catch { toast(email.link, 6000); } });
  }

  async function openInvitation(id) {
    modalMsc = id;
    $('mErr').classList.add('hidden');
    $('mIntro').classList.add('hidden');
    setFooter('view');
    $('modal').classList.remove('hidden');
    $('mList').innerHTML = '<p class="muted">Loading invitation…</p>';
    try {
      const res = await api(`/api/editor/mscs/${encodeURIComponent(id)}/invitation`);
      $('mTitle').textContent = `Reviewer invitation · ${id}`;
      $('mSub').textContent = res.email.subject;
      $('mList').innerHTML = emailHtml(res.email, res.status);
      wireCopy(res.email);
    } catch (ex) { $('mList').innerHTML = `<div class="alert error">${esc(ex.message)}</div>`; }
  }

  function closeModal() { $('modal').classList.add('hidden'); }
  $('mClose').addEventListener('click', closeModal);
  $('mCancel').addEventListener('click', closeModal);
  $('modal').addEventListener('click', e => { if (e.target.id === 'modal') closeModal(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });
  $('mAssign').addEventListener('click', async () => {
    try {
      $('mAssign').disabled = true;
      const res = await api(`/api/editor/mscs/${encodeURIComponent(modalMsc)}/assign`, { method: 'POST', body: { reviewerId: selected } });
      toast(`Invitation e-mail sent to ${res.row.assignedReviewer}`);
      $('mIntro').classList.add('hidden');
      setFooter('sent');
      $('mTitle').textContent = `Invitation sent · ${res.row.id}`;
      $('mList').innerHTML = `<div class="alert ok small">✉ Invitation e-mail sent to <b>${esc(res.row.assignedReviewer)}</b> &lt;${esc(res.row.assignedReviewerEmail)}&gt;. Review &amp; annotation unlock once the reviewer accepts.</div>` + emailHtml(res.email, 'Pending');
      wireCopy(res.email);
      load();
    } catch (ex) {
      $('mAssign').disabled = false;
      $('mErr').textContent = ex.message;
      $('mErr').classList.remove('hidden');
    }
  });

  await load();
  setInterval(load, 60000);
})();
