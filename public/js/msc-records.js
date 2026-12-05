/* Shared Editor dialogs, used on the MSC Dashboard and the Editorial Team page:
 *  - MscFeedback.open(row, opts): consolidated reviewer feedback (highlights, notes,
 *    underlines, general feedback, earlier rounds) + final decision
 *    (ACCEPT / REJECT / REVISE).
 *  - MscHistory.open(row): audit trail and versioning of the MSC.
 * The dialogs are added to the page on first use. */
const MscRecords = (() => {
  const { api, esc, fmtDate, toast } = UEP;
  const $ = id => document.getElementById(id);
  const HL_HEX = { yellow: '#fff3a3', green: '#c6f1c0', blue: '#bfe6ff', pink: '#ffcfe6', orange: '#ffd8a8', purple: '#e2d3ff' };

  function ensureDialog(id, cls) {
    if ($(id)) return;
    document.body.insertAdjacentHTML('beforeend', `
      <div class="modal-back hidden" id="${id}">
        <div class="modal ${cls}" role="dialog" aria-modal="true" aria-labelledby="${id}Title">
          <header>
            <div style="flex:1;min-width:0"><div class="muted small" id="${id}Sub"></div><h2 id="${id}Title" style="margin:2px 0 0"></h2></div>
            <button class="ghost" data-close aria-label="Close">✕</button>
          </header>
          <div class="body" id="${id}Body"></div>
          <footer><span class="muted small" id="${id}Foot" style="margin-right:auto"></span><button class="secondary" data-close>Close</button></footer>
        </div>
      </div>`);
    const back = $(id);
    back.querySelectorAll('[data-close]').forEach(b => b.addEventListener('click', () => back.classList.add('hidden')));
    back.addEventListener('click', e => { if (e.target === back) back.classList.add('hidden'); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && !back.classList.contains('hidden')) back.classList.add('hidden'); });
  }

  // The review payload is a superset of the dashboard row; keep the row fields only.
  function pickRow(p) { const { html, annotations, versions, integrity, alternates, publishingEditors, reviewerDetails, decisionHistory, ...row } = p; return row; }

  // ---------------- reviewer feedback + final decision ----------------
  const kindOf = t => (t === 'comment' ? 'Note' : t === 'highlight' ? 'Highlight' : 'Underline');
  function fbItem(a) {
    const quoteStyle = a.type === 'highlight' ? `style="background:${HL_HEX[a.color] || HL_HEX.yellow}"` : '';
    return `<div class="fb-item fb-${a.type}">
      <div class="fb-kind"><span class="pill ${a.type === 'comment' ? 'blue' : a.type === 'highlight' ? 'grey' : 'red'}" ${a.type === 'highlight' ? `style="background:${HL_HEX[a.color] || HL_HEX.yellow};color:#1d2433"` : ''}>${kindOf(a.type)}</span><span class="muted small">${esc(fmtDate(a.updatedAt || a.createdAt))}</span></div>
      <blockquote class="${a.type === 'underline' ? 'ul' : ''}" ${quoteStyle}>${esc(a.quote.length > 400 ? `${a.quote.slice(0, 400)}…` : a.quote)}</blockquote>
      ${a.comment ? `<div class="fb-note">📝 ${esc(a.comment)}</div>` : ''}
    </div>`;
  }

  function decisionSummary(d) {
    const cls = { Accept: 'ok', Reject: 'error', Revise: 'warn', 'Assign to PE': 'info' }[d.type] || 'info';
    return `<div class="section-title" style="margin-top:0">Final decision</div><div class="alert ${cls}"><b>${esc(d.type.toUpperCase())}${d.revisionType ? ` (${esc(d.revisionType)})` : ''}</b><br>${esc(d.summary)}<div class="small" style="margin-top:4px">${esc(fmtDate(d.decidedAt))}</div></div>`;
  }

  function roundsHtml(rounds) {
    if (!rounds || !rounds.length) return '';
    return `<details class="fb-rounds"><summary>Earlier feedback rounds (${rounds.length}) — kept for the record</summary>
      ${rounds.map(r => `<div class="fb-round">
        <div class="fb-round-head"><b>Round ${r.round} · version ${r.version}</b>${r.reviewerName ? ` · ${esc(r.reviewerName)}` : ''}${r.submittedAt ? ` · submitted ${esc(fmtDate(r.submittedAt))}` : ''}
          ${r.decision ? `<span class="pill ${r.decision.type === 'Revise' ? 'amber' : r.decision.type === 'Reject' ? 'red' : 'green'}">${esc(r.decision.type)}${r.decision.revisionType ? ` (${esc(r.decision.revisionType)})` : ''}</span>` : ''}</div>
        <div class="muted small">🖍 ${r.counts.highlight} · 📝 ${r.counts.comment} · U̲ ${r.counts.underline}${r.reason ? ` · ${esc(r.reason)}` : ''}</div>
        ${r.generalFeedback ? `<div class="fb-general small">${esc(r.generalFeedback).replace(/\n/g, '<br>')}</div>` : ''}
        ${r.annotations.map(fbItem).join('')}
      </div>`).join('')}</details>`;
  }

  function decisionForm(row, fb, opts) {
    return `<div class="section-title" style="margin-top:0">Your decision <span class="msc-star" style="font-size:14px">★</span></div>
      <p class="muted small" style="margin-top:0">The reviewer has completed the review. Based on the feedback, take the final decision on ${esc(row.id)}.</p>
      <div class="decision-opts fb-dec-opts">
        <input type="radio" name="fbDec" id="fbA" value="Accept" ${fb.restrictedAccept ? 'disabled' : ''}><label for="fbA" class="accept ${fb.restrictedAccept ? 'locked' : ''}" ${fb.restrictedAccept ? 'title="Restricted Accept: the Integrity Office is reviewing this MSC (IA-05)"' : ''}>ACCEPT${fb.restrictedAccept ? ' 🔒' : ''}</label>
        <input type="radio" name="fbDec" id="fbR" value="Reject"><label for="fbR" class="reject">REJECT</label>
        <input type="radio" name="fbDec" id="fbV" value="Revise"><label for="fbV" class="revise">REVISE</label>
        <input type="radio" name="fbDec" id="fbP" value="Assign to PE" ${fb.restrictedAccept ? 'disabled' : ''}><label for="fbP" class="pe ${fb.restrictedAccept ? 'locked' : ''}">ASSIGN TO PE${fb.restrictedAccept ? ' 🔒' : ''}</label>
      </div>
      <div id="fbRevOpts" class="hidden row small" style="margin-top:8px"><label style="margin:0;font-weight:400"><input type="radio" name="fbRevType" value="Minor" checked> Minor revision</label><label style="margin:0;font-weight:400"><input type="radio" name="fbRevType" value="Major"> Major revision</label></div>
      <div id="fbPeOpts" class="hidden"><label for="fbPe">Publishing Editor</label><select id="fbPe">${(fb.publishingEditors || []).map(p => `<option value="${esc(p.id)}">${esc(p.name)} — ${esc(p.team)}</option>`).join('')}</select></div>
      <label for="fbSummary">Decision summary for the author</label>
      <textarea id="fbSummary" placeholder="Key reasons for the decision, drawing on the reviewer's feedback…"></textarea>
      <div id="fbErr" class="alert error small hidden"></div>
      <button id="fbSubmit" style="width:100%;margin-top:10px" disabled>Choose a decision</button>
      ${opts.onTransfer ? '<div class="small muted" style="margin-top:10px">Better suited to another journal? <a href="#" id="fbToTransfer">⇄ Transfer to another journal</a> (not a final decision).</div>' : ''}`;
  }

  function renderFeedback(row, fb, filter, opts) {
    const groups = [['all', 'All', fb.all.length], ['comment', '📝 Notes', fb.notes.length], ['highlight', '🖍 Highlights', fb.highlights.length], ['underline', 'U̲ Underlines', fb.underlines.length]];
    const list = filter === 'all' ? fb.all : filter === 'comment' ? fb.notes : filter === 'highlight' ? fb.highlights : fb.underlines;
    $('fbModalFoot').textContent = fb.submittedAt ? `Submitted ${fmtDate(fb.submittedAt)}` : '';
    $('fbModalBody').innerHTML = `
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
          <div class="seg fb-filter">${groups.map(([k, l, n]) => `<button type="button" data-fbf="${k}" class="${k === filter ? 'active' : ''}">${l} <span class="muted">${n}</span></button>`).join('')}</div>
          <div class="fb-list">${list.length ? list.map(fbItem).join('') : '<p class="muted small">Nothing in this group.</p>'}</div>
          ${roundsHtml(fb.previousRounds)}
        </div>
        <div class="fb-decide" id="fbDecide">${fb.decision ? decisionSummary(fb.decision) : decisionForm(row, fb, opts)}</div>
      </div>`;
    $('fbModalBody').querySelectorAll('[data-fbf]').forEach(b => b.addEventListener('click', () => renderFeedback(row, fb, b.dataset.fbf, opts)));
    if (!fb.decision) wireDecision(row, fb, opts);
  }

  function wireDecision(row, fb, opts) {
    const pane = $('fbDecide');
    pane.querySelectorAll('input[name=fbDec]').forEach(r => r.addEventListener('change', () => {
      const v = pane.querySelector('input[name=fbDec]:checked').value;
      $('fbRevOpts').classList.toggle('hidden', v !== 'Revise');
      $('fbPeOpts').classList.toggle('hidden', v !== 'Assign to PE');
      $('fbSubmit').disabled = false;
      $('fbSubmit').textContent = `Submit decision: ${v.toUpperCase()}`;
    }));
    if ($('fbToTransfer')) $('fbToTransfer').addEventListener('click', e => { e.preventDefault(); $('fbModal').classList.add('hidden'); opts.onTransfer(row); });
    $('fbSubmit').addEventListener('click', async () => {
      const type = pane.querySelector('input[name=fbDec]:checked').value;
      const body = { type, summary: $('fbSummary').value };
      if (type === 'Revise') body.revisionType = pane.querySelector('input[name=fbRevType]:checked').value;
      if (type === 'Assign to PE') body.publishingEditorId = $('fbPe').value;
      $('fbSubmit').disabled = true;
      try {
        const updated = await api(`/api/mscs/${encodeURIComponent(row.id)}/decision`, { method: 'POST', body });
        fb.decision = updated.decision;
        toast(`Decision recorded for ${row.id}: ${type}${type === 'Revise' ? ` (${body.revisionType})` : ''}`, 4000);
        const newRow = { ...row, ...pickRow(updated) };
        renderFeedback(newRow, fb, 'all', opts);
        if (opts.onDecided) opts.onDecided(newRow);
      } catch (ex) {
        $('fbErr').textContent = ex.message; $('fbErr').classList.remove('hidden');
        $('fbSubmit').disabled = false;
      }
    });
  }

  async function openFeedback(row, opts = {}) {
    ensureDialog('fbModal', 'fb-modal');
    $('fbModalSub').textContent = `${row.id} · ${row.journalName || row.journalId} · consolidated reviewer feedback`;
    $('fbModalTitle').textContent = row.title;
    $('fbModalFoot').textContent = '';
    $('fbModalBody').innerHTML = '<p class="muted">Loading feedback…</p>';
    $('fbModal').classList.remove('hidden');
    try {
      const fb = await api(`/api/editor/mscs/${encodeURIComponent(row.id)}/feedback`);
      renderFeedback(row, fb, 'all', opts);
    } catch (ex) { $('fbModalBody').innerHTML = `<div class="alert error">${esc(ex.message)}</div>`; }
  }

  /** The Feedback control: enabled once the reviewer has submitted the feedback. */
  function feedbackButton(m) {
    const why = !m.assignedReviewerId ? 'No reviewer assigned to this MSC'
      : !m.feedbackSubmitted ? (m.invitationStatus === 'Pending' ? 'The reviewer has not accepted the invitation yet' : 'The reviewer has not submitted the review and feedback yet') : '';
    return m.feedbackSubmitted
      ? `<button type="button" class="btn small fb-btn ${m.decisionPending ? 'pending' : ''}" data-feedback="${esc(m.id)}" title="View the reviewer's consolidated feedback${m.decisionPending ? ' and take the decision' : ''}">🗂 Feedback</button>`
      : `<button type="button" class="btn small fb-btn" disabled title="${esc(why)}">🗂 Feedback</button>`;
  }

  // ---------------- audit trail & versioning ----------------
  const KIND_ICON = { version: '📄', reviewer: '👤', review: '🔎', feedback: '🗂', decision: '⚖️', transfer: '⇄' };
  async function openHistory(row) {
    ensureDialog('histModal', 'hist-modal');
    $('histModalSub').textContent = `${row.id} · MSC history · audit trail and versions`;
    $('histModalTitle').textContent = row.title;
    $('histModalFoot').textContent = '';
    $('histModalBody').innerHTML = '<p class="muted">Loading history…</p>';
    $('histModal').classList.remove('hidden');
    let h;
    try { h = await api(`/api/editor/mscs/${encodeURIComponent(row.id)}/history`); } catch (ex) { $('histModalBody').innerHTML = `<div class="alert error">${esc(ex.message)}</div>`; return; }
    $('histModalFoot').textContent = `${h.versions.length} version${h.versions.length === 1 ? '' : 's'} · ${h.rounds.length + (h.versions.some(v => v.current && v.feedback) ? 1 : 0)} feedback round(s) · ${h.events.length} workflow events`;
    $('histModalBody').innerHTML = `
      <div class="section-title" style="margin-top:0">Versions of the MSC</div>
      <div class="table-wrap"><table class="data hist-versions"><thead><tr><th>Version</th><th>Uploaded</th><th>File</th><th>Validation</th><th>Fingerprint (SHA-256)</th><th>Reviewer feedback</th><th>Decision</th></tr></thead><tbody>
        ${h.versions.slice().reverse().map(v => `<tr class="${v.current ? 'cur' : ''}">
          <td><b>v${v.version}</b>${v.current ? ' <span class="pill blue">current</span>' : ''}</td>
          <td>${esc(fmtDate(v.submittedAt))}</td>
          <td class="small">${esc(v.fileName || '')}</td>
          <td>${v.score}/10</td>
          <td><code title="${esc(v.contentHash || '')}">${esc((v.contentHash || '').slice(0, 12))}…</code></td>
          <td class="small">${v.feedback ? `${v.feedback.submitted ? '✓ submitted' : 'draft'} · 🖍 ${v.feedback.counts.highlight} 📝 ${v.feedback.counts.comment} U̲ ${v.feedback.counts.underline}` : '<span class="muted">—</span>'}</td>
          <td>${v.decision ? `<span class="pill ${v.decision.type === 'Revise' ? 'amber' : v.decision.type === 'Reject' ? 'red' : 'green'}">${esc(v.decision.type)}${v.decision.revisionType ? ` (${esc(v.decision.revisionType)})` : ''}</span>` : '<span class="muted">—</span>'}</td>
        </tr>`).join('')}
      </tbody></table></div>
      ${h.transfers.length ? `<div class="section-title">Journal transfers</div>${h.transfers.map(t => `<div class="small">⇄ <b>${esc(t.from)} → ${esc(t.to)}</b> · ${esc(fmtDate(t.at))} · ${esc(t.stage || '')}</div>`).join('')}` : ''}
      <div class="section-title">Workflow timeline</div>
      <ol class="hist-timeline">${h.events.map(e => `<li class="k-${e.kind}"><span class="hist-ico" aria-hidden="true">${KIND_ICON[e.kind] || '•'}</span>
        <div><b>${esc(e.label)}</b>${e.detail ? `<div class="small">${esc(e.detail)}</div>` : ''}<div class="muted small">${esc(fmtDate(e.at))}${e.actor ? ` · ${esc(e.actor)}` : ''}</div></div></li>`).join('')}</ol>
      ${h.rounds.length ? `<div class="section-title">Retained feedback from earlier versions</div>${roundsHtml(h.rounds)}` : ''}
      <details class="hist-audit"><summary>System audit log (${h.audit.length} entr${h.audit.length === 1 ? 'y' : 'ies'})</summary>
        ${h.audit.length ? `<table class="data"><thead><tr><th>When</th><th>Event</th><th>User</th><th>Details</th></tr></thead><tbody>${h.audit.map(a => `<tr><td class="small">${esc(fmtDate(a.at))}</td><td><code>${esc(a.event)}</code></td><td class="small">${esc(a.role || '')}</td><td class="small">${esc(Object.entries(a.details || {}).filter(([k]) => k !== 'mscId').map(([k, v]) => `${k}: ${typeof v === 'object' ? JSON.stringify(v) : v}`).join(' · '))}</td></tr>`).join('')}</tbody></table>` : '<p class="muted small">No audit entries recorded for this MSC yet (seeded demo history is shown in the timeline above).</p>'}
      </details>`;
  }

  return { openFeedback, feedbackButton, openHistory, pickRow };
})();
