/* Integrity Office page (Publishing Integrity Office role, IA v1 IA-01 … IA-10). */
(async () => {
  const { api, esc, fmtDate, toast } = UEP;
  await UEP.initTopbar('integrity');
  const $ = id => document.getElementById(id);
  let data = null;
  let tab = 'queue';
  let current = null; // open MSC detail
  let search = '';

  const STATE_PILL = { Quarantined: 'red', Released: 'green', 'Publisher Rejected': 'grey' };
  const FLAG_PILL = { Open: 'amber', 'In review': 'blue', Closed: 'grey' };
  const RES_PILL = { Confirmed: 'red', Dismissed: 'green', Escalated: 'amber' };

  async function load() {
    data = await api('/api/pio/overview');
    const c = data.counts;
    $('kpis').innerHTML = [
      ['Quarantined', c.quarantined, 'held from editors (IA-04)', 'red'],
      ['Restricted Accept', c.restricted, 'cannot be accepted (IA-05)', 'amber'],
      ['Open flags', c.openFlags, 'from editorial offices (IA-09)', 'blue'],
      ['Post-publication', c.postPublication, 're-activated MSCs (IA-10)', 'violet'],
      ['Publisher Rejected', c.publisherRejected, 'after quarantine', 'grey']
    ].map(([l, v, s, cls]) => `<div class="pio-kpi ${cls}"><b>${v}</b><span>${l}</span><small>${s}</small></div>`).join('');
    $('nQueue').textContent = c.quarantined;
    $('nFlags').textContent = c.openFlags;
    render();
  }

  function stateCell(m) {
    const b = [];
    if (m.pioState) b.push(`<span class="pill ${STATE_PILL[m.pioState]}">${esc(m.pioState)}</span>`);
    if (m.restrictedAccept) b.push('<span class="pill amber">🔒 Restricted Accept</span>');
    if (m.postPublication) b.push('<span class="pill violet">↺ Post-pub</span>');
    if (m.openFlags) b.push(`<span class="pill red">⚑ ${m.openFlags}</span>`);
    if (m.linked.length) b.push(`<span class="pill grey">🔗 ${m.linked.length}</span>`);
    if (m.signals) b.push(`<span class="pill blue" title="Conflict-of-interest / sanctions signals">COI/sanctions ${m.signals}</span>`);
    return b.join(' ') || '<span class="muted small">—</span>';
  }

  function table(rows, opts = {}) {
    if (!rows.length) return `<p class="muted">${opts.empty || 'No manuscripts.'}</p>`;
    return `<div class="table-wrap"><table class="data pio-table"><thead><tr>
      <th class="nosort">MSC ID</th><th class="nosort">Title</th><th class="nosort">Author</th><th class="nosort">Journal</th><th class="nosort">Submitted</th>
      <th class="nosort">Score</th><th class="nosort">Review / decision</th><th class="nosort">${opts.reasons ? 'Why it is held' : 'Integrity Office'}</th><th class="nosort"></th></tr></thead><tbody>
      ${rows.map(m => `<tr>
        <td><b>${esc(m.id)}</b></td>
        <td class="title-cell">${esc(m.title)}</td>
        <td>${UEP.personChip(m.authorName, 'Author')}</td>
        <td>${esc(m.journalName)}</td>
        <td>${fmtDate(m.submittedAt)}</td>
        <td><span class="pill ${m.integrityPassed ? 'green' : 'red'}">${m.integrityScore}</span></td>
        <td>${esc(m.reviewStatus)}${m.decisionType ? ` · <b>${esc(m.decisionType)}</b>` : ''}</td>
        <td class="small" style="min-width:240px">${opts.reasons ? (m.quarantine ? `<ul class="pio-reasons">${m.quarantine.reasons.map(r => `<li>${esc(r)}</li>`).join('')}</ul><div class="muted">${esc(m.quarantine.by)} · ${fmtDate(m.quarantine.at)}</div>` : '') : stateCell(m)}</td>
        <td><button class="small" data-open="${esc(m.id)}">Open →</button></td>
      </tr>`).join('')}</tbody></table></div>`;
  }

  function wireOpen(root) { root.querySelectorAll('[data-open]').forEach(b => b.addEventListener('click', () => openDetail(b.dataset.open))); }

  function render() {
    document.querySelectorAll('#pioTabs button').forEach(b => b.classList.toggle('active', b.dataset.t === tab));
    const pane = $('pane');
    const rows = data.mscs;
    if (tab === 'queue') {
      const q = rows.filter(m => m.pioState === 'Quarantined');
      pane.innerHTML = `<h2>Quarantine queue</h2>
        <p class="muted small">Submissions held before editors can see them, on integrity tool results or watch-list matches (persons, devices, IP addresses, institutions). Review each one, then <b>release it to the journal</b> or <b>Publisher Reject</b> it (IA-04).</p>
        ${table(q, { reasons: true, empty: 'The quarantine queue is empty.' })}`;
    } else if (tab === 'all') {
      const s = search.toLowerCase();
      const list = rows.filter(m => !s || `${m.id} ${m.title} ${m.authorName} ${m.journalName}`.toLowerCase().includes(s));
      pane.innerHTML = `<div class="row"><h2 style="margin:0">All manuscripts</h2><span class="spacer"></span><input type="search" id="q" placeholder="Search ID, title, author, journal" value="${esc(search)}" style="width:300px"></div>
        <p class="muted small">Every MSC, including ones with final decisions. Open one to quarantine it, set Restricted Accept, run integrity tools on demand, start a post-publication review or create a linked submission.</p>
        ${table(list.slice(0, 200))}`;
      $('q').addEventListener('input', e => { search = e.target.value; const pos = e.target.selectionStart; render(); $('q').focus(); $('q').setSelectionRange(pos, pos); });
    } else if (tab === 'flags') {
      const list = rows.filter(m => m.flags || m.messages);
      pane.innerHTML = `<h2>Flags &amp; communications</h2>
        <p class="muted small">MSCs that editorial offices flagged for PIO review, or that have a recorded PIO conversation (IA-09). Open one to reply, attach files or add PIO-only notes.</p>
        ${table(list, { empty: 'No flags or conversations yet.' })}`;
    } else if (tab === 'tools') {
      renderTools(pane);
    } else if (tab === 'watch') {
      renderWatch(pane);
    } else if (tab === 'nerds') {
      pane.innerHTML = `<h2>Data feed to Snowflake (NERDS)</h2>
        <p class="muted small">Integrity tool results are made available to downstream consumers (IA-03). Each row is one clause result for one MSC, with the tool, its visibility, the MSC score, the PIO state and the decision.</p>
        <div class="row"><a class="btn" href="/api/pio/export/nerds?format=csv">⬇ Download CSV</a><a class="btn secondary" href="/api/pio/export/nerds?format=json">⬇ Download JSON</a></div>
        <div class="muted small" style="margin-top:8px">${data.mscs.length} MSCs × 21 clauses. In production this is a scheduled load into Snowflake (NERDS); here it is a download.</div>`;
    }
    wireOpen(pane);
  }

  // ----- IA-03: tools -----
  function renderTools(pane) {
    const c = data.config;
    pane.innerHTML = `<h2>Integrity tools &amp; visibility</h2>
      <p class="muted small">Integrity providers sit behind defined interfaces, so ACS can add, replace or retire them without changing the workflow (IA-03). Choose which article types each tool runs on automatically (editorials and front matter are skipped by default) and whether its results are shown to the editorial office or kept for the PIO only.</p>
      <div class="table-wrap"><table class="data pio-tools"><thead><tr><th class="nosort">Tool</th><th class="nosort">Status</th><th class="nosort">Clauses</th><th class="nosort">Auto-run</th>
        ${c.articleTypes.map(a => `<th class="nosort">${esc(a)}</th>`).join('')}<th class="nosort">Results visible to</th></tr></thead><tbody>
        ${c.tools.map(t => `<tr data-tool="${esc(t.id)}">
          <td><b>${esc(t.name)}</b><div class="muted small">${esc(t.vendor)}</div></td>
          <td><span class="pill ${t.status === 'Existing' ? 'green' : t.status === 'Near term' ? 'blue' : 'grey'}">${esc(t.status)}</span></td>
          <td class="small">${t.clauses.join(', ')}</td>
          <td><input type="checkbox" data-f="autoRun" ${t.autoRun ? 'checked' : ''}></td>
          ${c.articleTypes.map(a => `<td><input type="checkbox" data-at="${esc(a)}" ${t.articleTypes[a] ? 'checked' : ''}></td>`).join('')}
          <td><select data-f="visibility"><option value="editorial" ${t.visibility === 'editorial' ? 'selected' : ''}>Editorial office + PIO</option><option value="pio" ${t.visibility === 'pio' ? 'selected' : ''}>PIO only</option></select></td>
        </tr>`).join('')}</tbody></table></div>
      <div class="row" style="margin-top:10px"><button id="saveTools">Save tool settings</button><span class="muted small">Results kept PIO-only show as "restricted" to editors and reviewers; the score is unchanged.</span></div>`;
    $('saveTools').addEventListener('click', async () => {
      const tools = [...pane.querySelectorAll('[data-tool]')].map(tr => ({
        id: tr.dataset.tool,
        autoRun: tr.querySelector('[data-f=autoRun]').checked,
        visibility: tr.querySelector('[data-f=visibility]').value,
        articleTypes: Object.fromEntries([...tr.querySelectorAll('[data-at]')].map(x => [x.dataset.at, x.checked]))
      }));
      try { await api('/api/pio/config', { method: 'PUT', body: { tools } }); toast('Tool settings saved'); await load(); } catch (ex) { toast(ex.message); }
    });
  }

  // ----- IA-02 / IA-04: watch-lists and rules -----
  const KIND_LABEL = { devices: 'Devices (UUID v4)', ips: 'IP addresses', persons: 'Persons', institutions: 'Institutions' };
  function renderWatch(pane) {
    const c = data.config;
    pane.innerHTML = `<h2>Watch-lists &amp; quarantine rules</h2>
      <p class="muted small">New submissions are screened against these lists and rules. A match holds the MSC in quarantine before editors see it (IA-04). Device IDs use the same UUID v4 method as S1, so the existing knowledge base of paper-mill devices can be reused (IA-02).</p>
      <div class="pio-rules">
        <label><input type="checkbox" id="rWatch" ${c.rules.watchlist ? 'checked' : ''}> Quarantine on a watch-list match</label>
        <label><input type="checkbox" id="rSanc" ${c.rules.sanctions ? 'checked' : ''}> Quarantine on a failed sanctions screen (I-17)</label>
        <label><input type="checkbox" id="rDup" ${c.rules.duplicateSubmission ? 'checked' : ''}> Quarantine on a duplicate submission (I-02)</label>
        <label>Quarantine when similarity is above <input type="number" id="rSim" min="0" max="100" value="${c.rules.similarityOver}" style="width:70px"> %</label>
        <button class="small" id="saveRules">Save rules</button>
      </div>
      <div class="pio-this-device small">This browser's device ID: <code>${esc(data.thisDevice || '—')}</code> ${data.thisDevice ? '<button class="small ghost" id="addMine">Add this device to the watch-list (demo)</button>' : ''}</div>
      <div class="pio-watch-grid">
        ${Object.keys(KIND_LABEL).map(k => `<div class="pio-watch">
          <div class="section-title">${KIND_LABEL[k]} <span class="pill grey">${c.watchlist[k].length}</span></div>
          ${c.watchlist[k].map((w, i) => `<div class="pio-watch-item"><div><code>${esc(w.value)}</code><div class="muted small">${esc(w.reason)} · ${esc(w.addedBy || '')}</div></div><button class="small ghost" data-del="${k}:${i}" title="Remove">✕</button></div>`).join('') || '<div class="muted small">Empty</div>'}
          <div class="pio-watch-add"><input data-add-v="${k}" placeholder="Value"><input data-add-r="${k}" placeholder="Reason"><button class="small" data-add="${k}">Add</button></div>
        </div>`).join('')}
      </div>`;
    $('saveRules').addEventListener('click', async () => {
      try {
        await api('/api/pio/config', { method: 'PUT', body: { rules: { watchlist: $('rWatch').checked, sanctions: $('rSanc').checked, duplicateSubmission: $('rDup').checked, similarityOver: Number($('rSim').value) } } });
        toast('Quarantine rules saved'); await load();
      } catch (ex) { toast(ex.message); }
    });
    const add = async (kind, value, reason) => {
      try { await api('/api/pio/watchlist', { method: 'POST', body: { kind, value, reason } }); toast('Added to the watch-list'); await load(); } catch (ex) { toast(ex.message); }
    };
    pane.querySelectorAll('[data-add]').forEach(b => b.addEventListener('click', () => add(b.dataset.add, pane.querySelector(`[data-add-v=${b.dataset.add}]`).value, pane.querySelector(`[data-add-r=${b.dataset.add}]`).value)));
    if ($('addMine')) $('addMine').addEventListener('click', () => add('devices', data.thisDevice, 'Demo: this browser — the next MSC submitted from it is quarantined'));
    pane.querySelectorAll('[data-del]').forEach(b => b.addEventListener('click', async () => {
      const [k, i] = b.dataset.del.split(':');
      try { await api(`/api/pio/watchlist/${k}/${i}`, { method: 'DELETE' }); toast('Removed'); await load(); } catch (ex) { toast(ex.message); }
    }));
  }

  // ----- MSC detail -----
  async function openDetail(id) {
    try { current = await api(`/api/pio/mscs/${encodeURIComponent(id)}`); } catch (ex) { toast(ex.message); return; }
    $('detailModal').classList.remove('hidden');
    document.body.classList.add('modal-open');
    drawDetail();
  }
  function closeDetail() { $('detailModal').classList.add('hidden'); document.body.classList.remove('modal-open'); current = null; load(); }
  $('dClose').addEventListener('click', closeDetail);
  $('detailModal').addEventListener('click', e => { if (e.target.id === 'detailModal') closeDetail(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && current) closeDetail(); });

  async function act(name, body) {
    try {
      current = await api(`/api/pio/mscs/${encodeURIComponent(current.row.id)}/${name}`, { method: 'POST', body: body || {} });
      toast('Saved');
      drawDetail();
    } catch (ex) { toast(ex.message); }
  }

  function drawDetail() {
    const d = current;
    const m = d.row;
    const r = d.record;
    const v = d.integrity.validation;
    const accepted = m.decisionType === 'Accept' || m.decisionType === 'Assign to PE';
    $('dSub').textContent = `${m.id} · ${m.journalName} · ${m.reviewStatus}${m.decisionType ? ` · ${m.decisionType}` : ''}`;
    $('dTitle').textContent = m.title;
    $('dBody').innerHTML = `
      <div class="row">${stateCell(m)}<span class="spacer"></span><span class="small muted">Score <b>${d.integrity.score}</b>/10 · device ${esc(m.deviceUuid || 'not recorded')} · IP ${esc(m.authorIp || '—')}</span></div>

      ${m.pioState === 'Quarantined' ? `<div class="alert error" style="margin-top:10px"><b>In quarantine</b> since ${fmtDate(r.quarantine.at)} · ${esc(r.quarantine.by)}
        <ul class="pio-reasons">${r.quarantine.reasons.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
        <textarea id="qNote" placeholder="Note for the record (required for Publisher Reject)…"></textarea>
        <div class="row"><button id="bRelease" class="success">Release to the journal</button><button id="bReject" class="danger">Publisher Reject</button></div></div>` : ''}

      <div class="pio-actions-grid">
        ${m.pioState !== 'Quarantined' && m.pioState !== 'Publisher Rejected' ? `<div class="pio-act"><div class="section-title">Quarantine (IA-04)</div>
          <div class="small muted">Removes the MSC from the editors' view until you release it.</div>
          <textarea id="qReason" placeholder="Reason…"></textarea><button class="small danger" id="bQuar">Move to quarantine</button></div>` : ''}
        <div class="pio-act"><div class="section-title">Restricted Accept (IA-05)</div>
          ${r.restrictedAccept ? `<div class="small">Set ${fmtDate(r.restrictedAccept.at)} by ${esc(r.restrictedAccept.by)} — ${esc(r.restrictedAccept.reason)}</div><button class="small secondary" id="bUnrestrict">Lift restriction</button>`
            : `<div class="small muted">Editors keep managing reviewers but can't accept the MSC.</div><textarea id="raReason" placeholder="Reason…"></textarea><button class="small" id="bRestrict">Restrict Accept</button>`}</div>
        <div class="pio-act"><div class="section-title">Run integrity tools (IA-03)</div>
          <div class="pio-toolpick">${data.config.tools.map(t => `<label class="small"><input type="checkbox" value="${esc(t.id)}" checked> ${esc(t.name)}</label>`).join('')}</div>
          <button class="small" id="bRun">Run selected tools now</button>${m.decisionType ? '<div class="small muted">Runs on MSCs with final decisions too.</div>' : ''}</div>
        <div class="pio-act"><div class="section-title">Post-publication (IA-10)</div>
          ${accepted ? `<textarea id="ppReason" placeholder="Reason for further peer review…"></textarea><button class="small" id="bReact">Re-activate for post-publication review</button>`
            : `<div class="small muted">${r.postPublication ? `Re-activated ${fmtDate(r.postPublication.at)} — ${esc(r.postPublication.reason)}` : 'Available once the MSC is accepted.'}</div>`}
          <div class="row small" style="margin-top:6px"><select id="lkType">${data.options.linkedTypes.map(t => `<option>${esc(t)}</option>`).join('')}</select></div>
          <input id="lkNote" placeholder="Note (optional)"><button class="small secondary" id="bLinked">Create linked submission</button>
          ${r.linked.length ? r.linked.map(l => `<div class="small"><b>${esc(l.id)}</b> · ${esc(l.type)} · ${esc(l.status)}</div>`).join('') : ''}</div>
      </div>

      <div class="section-title">Screening (IA-02, IA-04, IA-08)</div>
      <div class="pio-screens">${d.screening.checks.map(c => `<div class="small"><span class="pill ${c.status === 'hit' ? 'red' : c.status === 'review' ? 'amber' : c.status === 'clear' ? 'green' : 'grey'}">${esc(c.status)}</span> ${esc(c.label)} <span class="muted">${esc(c.detail)}</span></div>`).join('')}</div>

      <div class="section-title">Conflict of interest &amp; sanctions — confirm, dismiss or escalate (IA-07, IA-08)</div>
      ${d.signals.length ? d.signals.map(s => { const res = r.resolutions[s.id]; return `<div class="pio-signal" data-signal="${esc(s.id)}">
        <div class="row small"><b>${esc(s.id)} · ${esc(s.kind)}</b><span class="pill ${s.status === 'fail' ? 'red' : 'amber'}">${s.status}</span>${res ? `<span class="pill ${RES_PILL[res.decision]}">${esc(res.decision)}</span> <span class="muted">${esc(res.by)} · ${fmtDate(res.at)} — ${esc(res.rationale)}</span>` : ''}</div>
        <div class="small">${esc(s.finding)}</div>${s.basis ? `<div class="small muted pio-basis"><b>Basis:</b> ${esc(s.basis)}</div>` : ''}
        <textarea class="pio-rationale" placeholder="Rationale…"></textarea>
        <div class="row small">${data.options.resolutions.map(x => `<button class="small ${x === 'Confirmed' ? '' : 'secondary'}" data-res="${x}">${x === 'Confirmed' ? 'Confirm' : x === 'Dismissed' ? 'Dismiss' : 'Escalate'}</button>`).join('')}</div></div>`; }).join('') : '<div class="small muted">No conflict-of-interest or sanctions signals.</div>'}

      <div class="section-title">Integrity results (all tools, including PIO-only)</div>
      ${v ? ClauseUI.render(v, { compact: true, openFailed: false, filter: 'open' }) : '<div class="small muted">No clause results.</div>'}

      <div class="section-title">Flags from the editorial office (IA-09)</div>
      ${r.flags.length ? r.flags.slice().reverse().map(f => `<div class="pio-flag small"><span class="pill ${FLAG_PILL[f.status]}">${esc(f.status)}</span> <b>${esc(f.category)}</b> · ${esc(f.by)} · ${fmtDate(f.at)}<div>${esc(f.text)}</div>
        <div class="row">${['In review', 'Closed', 'Open'].filter(x => x !== f.status).map(x => `<button class="small ghost" data-flag="${esc(f.id)}" data-st="${x}">Mark ${x.toLowerCase()}</button>`).join('')}</div></div>`).join('') : '<div class="small muted">No flags.</div>'}

      <div class="section-title">Communication with the editorial office</div>
      <div class="pio-thread">${r.messages.length ? r.messages.map(x => `<div class="pio-msg ${x.role === 'PIO' ? 'from-pio' : 'from-ed'} ${x.pioOnly ? 'pio-only' : ''}">
        <div class="pio-msg-head">${UEP.avatar(x.by, x.role === 'PIO' ? 'PIO' : 'Editor', 22)} <b>${esc(x.by)}</b> <span class="muted small">${fmtDate(x.at)}</span>${x.pioOnly ? ' <span class="pill red">PIO only</span>' : ''}</div>
        ${x.text ? `<div class="pio-msg-text">${esc(x.text)}</div>` : ''}
        ${(x.files || []).map(f => `<a class="small pio-file" href="/api/pio/files/${esc(f.id)}">📎 ${esc(f.name)}</a>`).join('')}</div>`).join('') : '<div class="small muted">No messages yet.</div>'}</div>
      <div class="pio-compose"><textarea id="mText" placeholder="Message to the editorial office, or a PIO-only note…"></textarea>
        <div class="row small"><input type="file" id="mFile"><label class="small" style="margin:0"><input type="checkbox" id="mOnly"> PIO-only note (hidden from editors)</label><span class="spacer"></span><button class="small" id="bSend">Send</button></div></div>

      <div class="section-title">Tool runs</div>
      ${r.toolRuns.slice().reverse().map(t => `<div class="small">${fmtDate(t.at)} · ${esc(t.by)} · ${esc(t.trigger)} · score ${t.score} · <span class="muted">${esc(t.tools.join(', '))}</span></div>`).join('') || '<div class="small muted">None recorded.</div>'}
      <div class="section-title">Audit history</div>
      ${r.history.slice().reverse().map(h => `<div class="small">${fmtDate(h.at)} · <b>${esc(h.action)}</b> · ${esc(h.by)}${h.detail ? ` — <span class="muted">${esc(h.detail)}</span>` : ''}</div>`).join('') || '<div class="small muted">No PIO actions yet.</div>'}`;

    ClauseUI.wire($('dBody'));
    const on = (id, fn) => { const el = $(id); if (el) el.addEventListener('click', fn); };
    on('bRelease', () => act('release', { note: $('qNote').value }));
    on('bReject', () => act('publisher-reject', { note: $('qNote').value }));
    on('bQuar', () => act('quarantine', { reason: $('qReason').value }));
    on('bRestrict', () => act('restrict-accept', { on: true, reason: $('raReason').value }));
    on('bUnrestrict', () => act('restrict-accept', { on: false, reason: 'Lifted by PIO' }));
    on('bRun', () => act('run-tools', { tools: [...document.querySelectorAll('.pio-toolpick input:checked')].map(x => x.value) }));
    on('bReact', () => act('reactivate', { reason: $('ppReason').value }));
    on('bLinked', () => act('linked', { type: $('lkType').value, note: $('lkNote').value }));
    $('dBody').querySelectorAll('[data-flag]').forEach(b => b.addEventListener('click', () => act('flag-status', { flagId: b.dataset.flag, status: b.dataset.st })));
    $('dBody').querySelectorAll('[data-res]').forEach(b => b.addEventListener('click', async () => {
      const card = b.closest('[data-signal]');
      try {
        await api(`/api/mscs/${encodeURIComponent(current.row.id)}/pio/resolution`, { method: 'POST', body: { clauseId: card.dataset.signal, decision: b.dataset.res, rationale: card.querySelector('.pio-rationale').value } });
        current = await api(`/api/pio/mscs/${encodeURIComponent(current.row.id)}`);
        toast('Resolution recorded'); drawDetail();
      } catch (ex) { toast(ex.message); }
    }));
    on('bSend', async () => {
      const fd = new FormData();
      fd.append('text', $('mText').value);
      fd.append('pioOnly', $('mOnly').checked ? 'true' : 'false');
      if ($('mFile').files[0]) fd.append('file', $('mFile').files[0]);
      try { current = await api(`/api/mscs/${encodeURIComponent(current.row.id)}/pio/messages`, { method: 'POST', body: fd }); toast('Recorded'); drawDetail(); } catch (ex) { toast(ex.message); }
    });
  }

  document.querySelectorAll('#pioTabs button').forEach(b => b.addEventListener('click', () => { tab = b.dataset.t; render(); }));
  await load();
})();
