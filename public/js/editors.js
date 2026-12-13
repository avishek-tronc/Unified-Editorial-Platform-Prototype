/* Editorial Team (Editors only): A–Z directory of editors, their MSCs by status, and two team charts. */
(async () => {
  const { api, esc, fmtDate, fmtElapsed } = UEP;
  const $ = id => document.getElementById(id);
  const me = await UEP.initTopbar('editors');
  if (me.role !== 'Editor') { location.href = '/dashboard'; return; }

  // The four final decisions (a transfer to another journal is not a decision).
  const DECISIONS = [
    ['Accept', '#12805c'], ['Reject', '#c0392b'], ['Revise', '#e19a17'], ['Assign to PE', '#0e6a7d'], ['Transfer-Rejected', '#8a6fb8']
  ];
  const DEC_COLOR = Object.fromEntries(DECISIONS);
  const TABS = [
    { key: 'open', label: 'Open', hint: 'Assigned to the editor, review not started yet',
      icon: '<svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><path d="M3 11 L5.5 4 H14.5 L17 11 V16 H3 Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M3 11 H7 L8 13 H12 L13 11 H17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>' },
    { key: 'inProgress', label: 'In Progress', hint: 'Under review right now',
      icon: '<svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><path d="M5 2.5 H15 M5 17.5 H15 M6 2.5 C6 7 10 8 10 10 C10 12 6 13 6 17.5 M14 2.5 C14 7 10 8 10 10 C10 12 14 13 14 17.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><path d="M7.5 16 L10 13.5 L12.5 16 Z" fill="currentColor"/></svg>' },
    { key: 'completed', label: 'Completed', hint: 'Review complete and decision made',
      icon: '<svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><circle cx="10" cy="10" r="7.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M6.6 10.2 L9 12.6 L13.6 7.8" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg>' }
  ];
  const PALETTE = ['#0039a6', '#12805c', '#6d3fc0', '#0e6a7d', '#b45309', '#c0392b', '#3361b8', '#7a5c00', '#8e2f8a', '#2d6a4f'];

  const params = new URLSearchParams(location.search);
  const state = {
    q: '',
    letter: (params.get('letter') || '').toUpperCase().slice(0, 1),
    selected: params.get('editor') || null,
    tab: TABS.some(t => t.key === params.get('tab')) ? params.get('tab') : 'open',
    journal: params.get('journal') || ''
  };
  let data = { editors: [] };
  let journals = [];
  const charts = {};

  const AV_SIZE = { md: 44, lg: 84 };
  const avatar = (e, size = 'md') => UEP.avatar(e.name, 'Editor', AV_SIZE[size] || size);
  const journalById = id => journals.find(j => j.id === id);
  const jShort = id => UEP.journalAcronym(journalById(id)) || id;

  // Highlights the matched part of a name or e-mail.
  function mark(text, q) {
    const t = String(text || '');
    if (!q) return esc(t);
    const i = t.toLowerCase().indexOf(q.toLowerCase());
    return i < 0 ? esc(t) : `${esc(t.slice(0, i))}<mark>${esc(t.slice(i, i + q.length))}</mark>${esc(t.slice(i + q.length))}`;
  }

  function filtered() {
    const q = state.q.trim().toLowerCase();
    return data.editors.filter(e =>
      (!state.letter || e.initial === state.letter) &&
      (!q || e.displayName.toLowerCase().includes(q) || e.name.toLowerCase().includes(q) || e.email.toLowerCase().includes(q)));
  }

  function syncUrl() {
    const p = new URLSearchParams();
    if (state.letter) p.set('letter', state.letter);
    if (state.selected) p.set('editor', state.selected);
    if (state.tab !== 'open') p.set('tab', state.tab);
    if (state.journal) p.set('journal', state.journal);
    const qs = p.toString();
    history.replaceState(null, '', `/editors${qs ? `?${qs}` : ''}`);
  }

  // ---------- KPIs ----------
  function renderKpis() {
    const eds = data.editors;
    const sum = k => eds.reduce((s, e) => s + e.counts[k], 0);
    const dec = k => eds.reduce((s, e) => s + e.decisions[k], 0);
    const processed = sum('processed');
    const withAvg = eds.filter(e => e.avgDecisionHours != null);
    const avg = withAvg.length ? withAvg.reduce((s, e) => s + e.avgDecisionHours * e.counts.processed, 0) / Math.max(1, withAvg.reduce((s, e) => s + e.counts.processed, 0)) : null;
    const tiles = [
      ['👥', 'Editors', eds.length, `handling ${new Set(eds.flatMap(e => e.journals)).size} journals`],
      ['📥', 'MSCs received', sum('received'), `${sum('open')} open · ${sum('inProgress')} in progress`],
      ['✅', 'MSCs processed', processed, `${sum('received') ? Math.round(processed / sum('received') * 100) : 0}% of received`],
      ['👍', 'Acceptance rate', processed ? `${Math.round((dec('Accept') + dec('Assign to PE')) / processed * 100)}%` : '—', `${dec('Accept') + dec('Assign to PE')} accepted (incl. Assign to PE) of ${processed}`],
      ['⏱️', 'Avg time to decision', avg == null ? '—' : fmtElapsed(avg), 'receipt → decision']
    ];
    $('etKpis').innerHTML = tiles.map(([i, l, v, s]) =>
      `<div class="kpi et-kpi"><div class="label"><span aria-hidden="true">${i}</span> ${l}</div><div class="value">${esc(v)}</div><div class="sub">${esc(s)}</div></div>`).join('');
  }

  // ---------- team wall (hero): one avatar per editor ----------
  function renderWall() {
    $('etWall').innerHTML = data.editors.map(e => `<button type="button" class="et-wall-face ${state.selected === e.id ? 'on' : ''}" data-id="${esc(e.id)}" title="${esc(e.name)}">${UEP.avatar(e.name, 'Editor', 38)}</button>`).join('');
  }

  // ---------- A–Z panel ----------
  function renderAz() {
    const q = state.q.trim().toLowerCase();
    const pool = data.editors.filter(e => !q || e.displayName.toLowerCase().includes(q) || e.name.toLowerCase().includes(q) || e.email.toLowerCase().includes(q));
    const count = l => pool.filter(e => e.initial === l).length;
    const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('');
    $('etAz').innerHTML = `<a href="/editors" class="et-az-all ${state.letter ? '' : 'on'}" data-letter="" title="Show all editors">All <small>${pool.length}</small></a>`
      + letters.map(l => {
        const n = count(l);
        return n
          ? `<a href="/editors?letter=${l}" class="${state.letter === l ? 'on' : ''}" data-letter="${l}" title="${n} editor${n === 1 ? '' : 's'} whose name starts with ${l}">${l}<small>${n}</small></a>`
          : `<span class="off" title="No editors whose name starts with ${l}" aria-disabled="true">${l}</span>`;
      }).join('');
  }

  // ---------- editor list ----------
  function renderList() {
    const list = filtered();
    const q = state.q.trim();
    $('etCount').textContent = `${list.length} of ${data.editors.length} editors${state.letter ? ` · starting with “${state.letter}”` : ''}${q ? ` · matching “${q}”` : ''}`;
    if (!list.length) {
      $('etList').innerHTML = `<div class="et-empty"><div aria-hidden="true">🔎</div><b>No editors found</b><span class="muted small">Try another letter or clear the search.</span><button class="secondary small" id="etClear">Clear filters</button></div>`;
      $('etClear').onclick = () => { state.q = ''; state.letter = ''; $('etSearch').value = ''; renderAll(); };
      return;
    }
    let lastLetter = '';
    $('etList').innerHTML = list.map(e => {
      const head = e.initial !== lastLetter ? `<div class="et-letter" aria-hidden="true">${esc(e.initial)}</div>` : '';
      lastLetter = e.initial;
      const busy = e.counts.open + e.counts.inProgress;
      return `${head}<button type="button" class="et-row ${state.selected === e.id ? 'on' : ''}" data-id="${esc(e.id)}" aria-pressed="${state.selected === e.id}">
        ${avatar(e)}
        <span class="et-row-main">
          <span class="et-row-name">${e.title ? `<span class="et-title">${esc(e.title)}</span> ` : ''}${mark(e.displayName, q)}</span>
          <span class="et-row-mail">${mark(e.email, q)}</span>
          <span class="et-row-counts">
            <span class="et-chip open" title="Open">${e.counts.open}</span>
            <span class="et-chip prog" title="In Progress">${e.counts.inProgress}</span>
            <span class="et-chip done" title="Completed">${e.counts.completed}</span>
          </span>
        </span>
        <span class="et-load ${busy >= 5 ? 'hi' : busy >= 3 ? 'mid' : 'lo'}" title="${busy} active MSC${busy === 1 ? '' : 's'} (Open + In Progress)">${busy}</span>
      </button>`;
    }).join('');
  }

  // ---------- detail ----------
  function mscRow(m, tab) {
    const status = tab === 'completed'
      ? UEP.decisionBadge(m.decisionGroup || m.finalDecision, m.revisionType ? ` (${m.revisionType})` : '', m.finalDecision && m.decisionGroup && m.finalDecision !== m.decisionGroup ? { label: m.finalDecision } : {})
      : tab === 'inProgress'
        ? `<span class="et-prog" title="Review progress ${m.reviewProgress || 0}%"><span style="width:${m.reviewProgress || 0}%"></span></span><small>${m.reviewProgress || 0}%</small>`
        : `<span class="pill ${m.assignedReviewer ? (m.invitationStatus === 'Accepted' ? 'green' : 'amber') : 'grey'}">${m.assignedReviewer ? (m.invitationStatus === 'Accepted' ? 'Reviewer accepted' : 'Invitation sent') : 'Awaiting reviewer'}</span>`;
    const when = tab === 'completed'
      ? `Decided ${esc(fmtDate(m.completedAt, false))} · ${esc(fmtElapsed(m.elapsedHours))} to decision`
      : `Received ${esc(fmtDate(m.submittedAt, false))} · <span class="et-age ${m.elapsedBand}">${esc(fmtElapsed(m.elapsedHours))} elapsed</span>`;
    // Editors don't open the Review & Feedback page (reviewers only); they read the submitted feedback here.
    return `<li class="et-msc ${m.decisionPending ? 'pending' : ''}">
      <div class="et-msc-id">${m.decisionPending ? '<span class="msc-star" title="Review complete · final decision pending">★</span>' : ''}<b>${esc(m.id)}</b><span class="pill blue" title="${esc((journalById(m.journalId) || {}).name || m.journalName)}">${esc(m.journalAcronym || m.journalName)}</span>${m.transferred ? `<span class="transfer-tag" title="Transferred from ${esc(jShort(m.transferredFrom))}">⇄ from ${esc(jShort(m.transferredFrom))}</span>` : ''}</div>
      <div class="et-msc-main">
        <span class="et-msc-title">${esc(m.title)}</span>
        <div class="et-people">
          ${UEP.personChip(m.authorName || 'Unknown author', 'Author', 'Author')}
          ${m.assignedReviewer ? UEP.personChip(m.assignedReviewer, 'Reviewer', 'Reviewer') : '<span class="person-chip et-noone"><span class="et-noone-ico" aria-hidden="true">?</span><span class="person-chip-text"><span class="person-chip-name">No reviewer yet</span><span class="person-chip-sub">Reviewer</span></span></span>'}
        </div>
        <div class="muted small">${when}</div>
      </div>
      <div class="et-msc-status">${status}
        <div class="et-msc-actions">${MscRecords.feedbackButton(m)}<button type="button" class="link-btn small" data-history="${esc(m.id)}" title="Audit trail and versions">🕘 History</button></div></div>
    </li>`;
  }

  function renderDetail() {
    const e = data.editors.find(x => x.id === state.selected);
    if (!e) {
      $('etDetail').innerHTML = `<div class="et-placeholder"><div aria-hidden="true" class="et-ph-ico">👈</div><h2>Select an editor</h2><p class="muted">Pick an editor from the list, a letter from the A–Z panel, or a bar in the charts above to see their MSCs.</p></div>`;
      return;
    }
    const covers = e.journals.map(id => journalById(id)).filter(Boolean).map(j => UEP.journalCover(j, 'xs')).join('');
    const list = e.msc[state.tab] || [];
    const tabInfo = TABS.find(t => t.key === state.tab);
    const total = e.counts.processed;
    $('etDetail').innerHTML = `
      <div class="et-card-head">
        ${avatar(e, 'lg')}
        <div class="et-card-id">
          <h2>${e.title ? `<span class="et-title">${esc(e.title)}</span> ` : ''}${esc(e.displayName)}</h2>
          <div><a href="mailto:${esc(e.email)}" title="E-mail ${esc(e.displayName)}">✉️ ${esc(e.email)}</a></div>
          <div class="muted small">🏛️ ${esc(e.affiliation || '')}</div>
          <div class="et-journals" title="Journals this editor handles">${covers}<span class="muted small">${e.journals.map(jShort).map(esc).join(' · ')}</span></div>
        </div>
        <div class="et-mini">
          <div class="et-mini-chart"><canvas id="chMini" width="120" height="120"></canvas><div class="et-mini-c"><b>${total}</b><small>decided</small></div></div>
          <ul class="et-mini-legend">${DECISIONS.map(([d, c]) => `<li><i style="background:${c}"></i>${d}<b>${e.decisions[d]}</b></li>`).join('')}</ul>
        </div>
      </div>
      <div class="et-stats">
        <div><b>${e.counts.received}</b><span>Received</span></div>
        <div><b>${e.counts.processed}</b><span>Processed</span></div>
        <div><b>${e.counts.received ? Math.round(e.counts.processed / e.counts.received * 100) : 0}%</b><span>Processed rate</span></div>
        <div><b>${e.avgDecisionHours == null ? '—' : esc(fmtElapsed(e.avgDecisionHours))}</b><span>Avg time to decision</span></div>
      </div>
      <div class="tabs et-tabs" role="tablist" aria-label="MSCs by status">
        ${TABS.map(t => `<button type="button" role="tab" class="${state.tab === t.key ? 'active' : ''}" data-tab="${t.key}" aria-selected="${state.tab === t.key}" title="${esc(t.hint)}">
          ${t.icon} ${t.label} <span class="pill ${t.key === 'open' ? 'blue' : t.key === 'inProgress' ? 'amber' : 'green'}">${e.counts[t.key]}</span></button>`).join('')}
      </div>
      ${list.length
        ? `<ul class="et-mscs" role="tabpanel">${list.map(m => mscRow(m, state.tab)).join('')}</ul>`
        : `<div class="et-empty small"><div aria-hidden="true">${state.tab === 'completed' ? '🗂️' : '🎉'}</div><b>No ${esc(tabInfo.label.toLowerCase())} MSCs</b><span class="muted">${esc(e.displayName)} has nothing ${state.tab === 'completed' ? 'completed yet' : `${tabInfo.label.toLowerCase()} right now`}.</span></div>`}`;
    // Mini decision doughnut for this editor.
    if (charts.mini) charts.mini.destroy();
    const vals = DECISIONS.map(([d]) => e.decisions[d]);
    charts.mini = new Chart($('chMini'), {
      type: 'doughnut',
      data: { labels: DECISIONS.map(([d]) => d), datasets: [{ data: vals.some(Boolean) ? vals : [1], backgroundColor: vals.some(Boolean) ? DECISIONS.map(([, c]) => c) : ['#e3e7ef'], borderWidth: 2 }] },
      options: { responsive: false, cutout: '68%', plugins: { legend: { display: false }, tooltip: { enabled: vals.some(Boolean) } } }
    });
  }

  // ---------- team charts ----------
  function renderCharts() {
    const eds = filtered();
    const shown = eds.length ? eds : [];
    const h = Math.max(140, shown.length * 26 + 60);
    $('etBox1').style.height = `${h}px`;
    $('etBox2').style.height = `${h}px`;
    const scope = state.letter || state.q.trim() ? `${shown.length} editor${shown.length === 1 ? '' : 's'} (filtered)` : `all ${shown.length} editors`;
    $('etChartScope1').textContent = scope;
    $('etChartScope2').textContent = scope;
    const labels = shown.map(e => e.displayName);
    const sel = shown.findIndex(e => e.id === state.selected);
    const dim = (c, i) => (sel < 0 || i === sel ? c : `${c}55`);
    const onClick = (evt, els) => { if (els.length) selectEditor(shown[els[0].index].id, true); };
    const tickColor = ctx => (ctx.index === sel ? '#0039a6' : '#4a4a52');
    const tickFont = ctx => ({ weight: ctx.index === sel ? '700' : '400', size: 11 });
    const common = (stacked) => ({
      indexAxis: 'y', responsive: true, maintainAspectRatio: false, onClick,
      onHover: (evt, els) => { evt.native.target.style.cursor = els.length ? 'pointer' : 'default'; },
      plugins: { legend: { position: 'bottom', labels: { boxWidth: 10, font: { size: 11 } } } },
      scales: {
        x: { stacked, beginAtZero: true, ticks: { precision: 0 }, grid: { color: '#eef0f4' } },
        y: { stacked, ticks: { color: tickColor, font: tickFont }, grid: { display: false } }
      }
    });
    const ds1 = [
      { label: 'Received', data: shown.map(e => e.counts.received), backgroundColor: shown.map((e, i) => dim('#3361b8', i)), borderRadius: 3 },
      { label: 'Processed', data: shown.map(e => e.counts.processed), backgroundColor: shown.map((e, i) => dim('#12805c', i)), borderRadius: 3 }
    ];
    const ds2 = DECISIONS.map(([d, c]) => ({ label: d, data: shown.map(e => e.decisions[d]), backgroundColor: shown.map((e, i) => dim(c, i)) }));
    if (charts.received) {
      charts.received.data.labels = labels; charts.received.data.datasets.forEach((d, k) => Object.assign(d, ds1[k]));
      charts.received.options.onClick = onClick; charts.received.update();
      charts.decisions.data.labels = labels; charts.decisions.data.datasets.forEach((d, k) => Object.assign(d, ds2[k]));
      charts.decisions.options.onClick = onClick; charts.decisions.update();
      return;
    }
    charts.received = new Chart($('chReceived'), { type: 'bar', data: { labels, datasets: ds1 }, options: common(false) });
    charts.decisions = new Chart($('chDecisions'), {
      type: 'bar', data: { labels, datasets: ds2 },
      options: { ...common(true), plugins: { legend: { position: 'bottom', labels: { boxWidth: 10, font: { size: 11 } } },
        tooltip: { callbacks: { footer: items => { const e = shown[items[0].dataIndex]; return e ? `${e.counts.processed} decided in total` : ''; } } } } }
    });
  }

  function selectEditor(id, scroll) {
    state.selected = id;
    syncUrl();
    renderWall();
    renderList();
    renderDetail();
    renderCharts();
    if (scroll) $('etDetail').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function renderAll() {
    const list = filtered();
    // Keep the selection inside the filtered list; otherwise open the first editor shown.
    if (!list.some(e => e.id === state.selected)) state.selected = list.length ? list[0].id : null;
    syncUrl();
    renderAz();
    renderWall();
    renderList();
    renderDetail();
    renderCharts();
  }

  // ---------- events ----------
  $('etAz').addEventListener('click', ev => {
    const a = ev.target.closest('a[data-letter]');
    if (!a) return;
    ev.preventDefault();
    state.letter = state.letter === a.dataset.letter ? '' : a.dataset.letter;
    renderAll();
  });
  $('etWall').addEventListener('click', ev => {
    const b = ev.target.closest('.et-wall-face');
    if (!b) return;
    if (!filtered().some(e => e.id === b.dataset.id)) { state.letter = ''; state.q = ''; $('etSearch').value = ''; state.selected = b.dataset.id; renderAll(); }
    selectEditor(b.dataset.id, true);
  });
  $('etRoles').innerHTML = UEP.roleLegend();
  $('etList').addEventListener('click', ev => {
    const b = ev.target.closest('.et-row');
    if (b) selectEditor(b.dataset.id, window.innerWidth < 900);
  });
  $('etList').addEventListener('keydown', ev => {
    if (!['ArrowDown', 'ArrowUp'].includes(ev.key)) return;
    const rows = [...document.querySelectorAll('.et-row')];
    const i = rows.indexOf(document.activeElement);
    if (i < 0) return;
    ev.preventDefault();
    const next = rows[Math.min(rows.length - 1, Math.max(0, i + (ev.key === 'ArrowDown' ? 1 : -1)))];
    next.focus();
    selectEditor(next.dataset.id, false);
    document.querySelector(`.et-row[data-id="${CSS.escape(next.dataset.id)}"]`).focus();
  });
  $('etDetail').addEventListener('click', ev => {
    const fbBtn = ev.target.closest('[data-feedback]');
    if (fbBtn) { openFeedback(fbBtn.dataset.feedback); return; }
    const hBtn = ev.target.closest('[data-history]');
    if (hBtn) { const m = findMsc(hBtn.dataset.history); if (m) MscRecords.openHistory(m); return; }
    const t = ev.target.closest('.et-tabs button[data-tab]');
    if (!t) return;
    state.tab = t.dataset.tab;
    syncUrl();
    renderDetail();
  });
  let searchTimer = null;
  $('etSearch').addEventListener('input', ev => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => { state.q = ev.target.value; renderAll(); }, 120);
  });
  document.addEventListener('keydown', ev => {
    if (ev.key === '/' && document.activeElement !== $('etSearch') && !/input|textarea|select/i.test(document.activeElement.tagName)) {
      ev.preventDefault(); $('etSearch').focus();
    }
    if (ev.key === 'Escape' && document.activeElement === $('etSearch')) { $('etSearch').value = ''; state.q = ''; renderAll(); }
  });

  // ---------- reviewer feedback + final decision (shared dialog) ----------
  const findMsc = id => { for (const e of data.editors) for (const k of ['open', 'inProgress', 'completed']) { const m = e.msc[k].find(x => x.id === id); if (m) return m; } return null; };
  function openFeedback(id) {
    const m = findMsc(id);
    if (!m) return;
    MscRecords.openFeedback(m, { onDecided: () => load() });
  }

  // ---------- journal filter ----------
  function renderJournalHome() {
    const j = journalById(state.journal);
    $('etJournalHome').innerHTML = j
      ? `${UEP.journalCover(j, 'xs')}<a class="small" href="${esc(j.homepage)}" target="_blank" rel="noopener">Journal homepage ↗</a>`
      : `<a class="jcover jcover-xs acs-home" href="https://pubs.acs.org/" target="_blank" rel="noopener" title="ACS Publications — all journals"><span>ACS</span></a><a class="small" href="https://pubs.acs.org/" target="_blank" rel="noopener">ACS Publications ↗</a>`;
    const n = data.editors.reduce((s, e) => s + e.counts.received, 0);
    $('etJournalNote').textContent = j ? `${data.editors.length} editor${data.editors.length === 1 ? '' : 's'} and ${n} MSC${n === 1 ? '' : 's'} for ${j.shortName}` : `${data.editors.length} editors · ${n} MSCs across all journals`;
  }
  async function load() {
    data = await api(`/api/editors/directory${state.journal ? `?journal=${encodeURIComponent(state.journal)}` : ''}`);
    renderJournalHome();
    renderKpis();
    renderAll();
  }
  $('etJournal').addEventListener('change', () => { state.journal = $('etJournal').value; load(); });

  // ---------- load ----------
  journals = await api('/api/journals');
  $('etJournal').innerHTML = '<option value="">All journals</option>' + journals.map(j => `<option value="${esc(j.id)}">${esc(UEP.journalAcronym(j))} — ${esc(j.name)}</option>`).join('');
  if (!journals.some(j => j.id === state.journal)) state.journal = '';
  $('etJournal').value = state.journal;
  await load();
})();
