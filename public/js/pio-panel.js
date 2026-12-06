/* Integrity Office panel for the editorial office (IA v1):
 *   IA-05  Restricted Accept banner          IA-07  COI basis: confirm / dismiss / escalate
 *   IA-08  Sanctions resolution              IA-09  Flag for PIO review, recorded thread with files
 *   IA-10  Post-publication review banner and linked submissions
 * Used on the Review page ("Integrity Office" tab) and in the MSC Integrity Check overlay.
 * Editors only: reviewers never see the editorial office ↔ PIO record. */
const PioPanel = (() => {
  const { api, esc, fmtDate, toast } = UEP;
  const RES_PILL = { Confirmed: 'red', Dismissed: 'green', Escalated: 'amber' };
  const FLAG_PILL = { Open: 'amber', 'In review': 'blue', Closed: 'grey' };

  function banners(d) {
    const out = [];
    if (d.restrictedAccept) out.push(`<div class="alert warn pio-banner"><b>🔒 Restricted Accept</b> (IA-05) · set ${fmtDate(d.restrictedAccept.at)}<br>${esc(d.restrictedAccept.reason)}<div class="small muted">You can keep working with the reviewers. Accept and Assign to PE are blocked until the Integrity Office lifts the restriction.</div></div>`);
    if (d.postPublication) out.push(`<div class="alert info pio-banner"><b>↺ Post-publication review</b> (IA-10) · re-activated ${fmtDate(d.postPublication.at)} by ${esc(d.postPublication.by)} (previous decision: ${esc(d.postPublication.previousDecision)})<br>${esc(d.postPublication.reason)}</div>`);
    if (d.state === 'Released') out.push('<div class="alert ok pio-banner small"><b>Released by the Integrity Office</b> after quarantine screening (IA-04).</div>');
    return out.join('');
  }

  function signalCard(s, res) {
    return `<div class="pio-signal" data-signal="${esc(s.id)}">
      <div class="row small"><b>${esc(s.id)} · ${esc(s.kind)}</b><span class="pill ${s.status === 'fail' ? 'red' : 'amber'}">${s.status === 'flag' ? 'flagged' : 'failed'}</span>
        ${res ? `<span class="pill ${RES_PILL[res.decision]}">${esc(res.decision)}</span>` : '<span class="pill grey">Not resolved</span>'}</div>
      <div class="small">${esc(s.finding)}</div>
      ${s.basis ? `<div class="small muted pio-basis"><b>Basis:</b> ${esc(s.basis)}</div>` : ''}
      ${res ? `<div class="small pio-res">${esc(res.decision)} by ${esc(res.by)} · ${fmtDate(res.at)} — ${esc(res.rationale)}</div>` : ''}
      <textarea class="pio-rationale" placeholder="Rationale (recorded with your decision)…"></textarea>
      <div class="row small pio-actions">
        <button type="button" class="small" data-resolve="Confirmed">Confirm</button>
        <button type="button" class="small secondary" data-resolve="Dismissed">Dismiss</button>
        <button type="button" class="small ghost" data-resolve="Escalated">Escalate to PIO</button>
      </div>
    </div>`;
  }

  function message(m) {
    return `<div class="pio-msg ${m.role === 'PIO' ? 'from-pio' : 'from-ed'}">
      <div class="pio-msg-head">${UEP.avatar(m.by, m.role === 'PIO' ? 'PIO' : 'Editor', 22)} <b>${esc(m.by)}</b> <span class="muted small">${fmtDate(m.at)}</span></div>
      ${m.text ? `<div class="pio-msg-text">${esc(m.text)}</div>` : ''}
      ${(m.files || []).map(f => `<a class="small pio-file" href="/api/pio/files/${esc(f.id)}">📎 ${esc(f.name)} <span class="muted">(${Math.max(1, Math.round(f.size / 1024))} KB)</span></a>`).join('')}
    </div>`;
  }

  function html(d, opts) {
    const signals = d.signals || [];
    return `
      ${banners(d)}
      <div class="section-title">Conflict of interest &amp; sanctions (IA-07, IA-08)</div>
      ${signals.length ? signals.map(s => signalCard(s, d.resolutions[s.id])).join('') : '<div class="small muted">No conflict-of-interest or sanctions signals for this MSC in its current workflow state.</div>'}

      <div class="section-title">Request Integrity Office review (IA-09)</div>
      <div class="pio-flag-form">
        <select data-k="pioFlagCat">${d.options.flagCategories.map(c => `<option>${esc(c)}</option>`).join('')}</select>
        <textarea data-k="pioFlagText" placeholder="Describe the concern for the Publishing Integrity Office…"></textarea>
        <button type="button" class="small" data-k="pioFlagBtn">⚑ Flag for PIO review</button>
      </div>
      ${d.flags.length ? `<div class="pio-flags">${d.flags.slice().reverse().map(f => `<div class="small pio-flag"><span class="pill ${FLAG_PILL[f.status] || 'grey'}">${esc(f.status)}</span> <b>${esc(f.category)}</b> · ${esc(f.by)} · ${fmtDate(f.at)}<div>${esc(f.text)}</div></div>`).join('')}</div>` : ''}

      <div class="section-title">Communication with the Integrity Office</div>
      <div class="small muted" style="margin-bottom:6px">Recorded on the MSC record; no e-mail needed. Files can be attached.</div>
      <div class="pio-thread">${d.messages.length ? d.messages.map(message).join('') : '<div class="small muted">No messages yet.</div>'}</div>
      <div class="pio-compose">
        <textarea data-k="pioMsgText" placeholder="Message to the Integrity Office…"></textarea>
        <div class="row small"><input type="file" data-k="pioMsgFile"><span class="spacer"></span><button type="button" class="small" data-k="pioMsgBtn">Send</button></div>
      </div>

      ${d.linked.length ? `<div class="section-title">Linked submissions (IA-10)</div>${d.linked.map(l => `<div class="small"><b>${esc(l.id)}</b> · ${esc(l.type)} · ${esc(l.status)} · ${fmtDate(l.at)}${l.note ? ` — ${esc(l.note)}` : ''}</div>`).join('')}` : ''}
      ${opts.compact ? '' : '<div class="small muted" style="margin-top:12px">Integrity results are signals for human review, not findings. Every decision is recorded with who, when and why.</div>'}`;
  }

  async function render(el, mscId, opts = {}) {
    if (!el) return null;
    el.innerHTML = '<div class="small muted">Loading the Integrity Office record…</div>';
    let d;
    try { d = await api(`/api/mscs/${encodeURIComponent(mscId)}/pio`); } catch (ex) { el.innerHTML = `<div class="alert error small">${esc(ex.message)}</div>`; return null; }
    const draw = data => {
      d = { ...d, ...data };
      el.innerHTML = html(d, opts);
      el.querySelectorAll('[data-resolve]').forEach(b => b.addEventListener('click', async () => {
        const card = b.closest('[data-signal]');
        try {
          const out = await api(`/api/mscs/${encodeURIComponent(mscId)}/pio/resolution`, { method: 'POST', body: { clauseId: card.dataset.signal, decision: b.dataset.resolve, rationale: card.querySelector('.pio-rationale').value } });
          toast(`${card.dataset.signal}: ${b.dataset.resolve}`);
          draw(out);
          if (opts.onChange) opts.onChange(d);
        } catch (ex) { toast(ex.message); }
      }));
      el.querySelector('[data-k=pioFlagBtn]').addEventListener('click', async () => {
        try {
          const out = await api(`/api/mscs/${encodeURIComponent(mscId)}/pio/flag`, { method: 'POST', body: { category: el.querySelector('[data-k=pioFlagCat]').value, text: el.querySelector('[data-k=pioFlagText]').value } });
          toast('Flagged for Integrity Office review');
          draw(out);
          if (opts.onChange) opts.onChange(d);
        } catch (ex) { toast(ex.message); }
      });
      el.querySelector('[data-k=pioMsgBtn]').addEventListener('click', async () => {
        const fd = new FormData();
        fd.append('text', el.querySelector('[data-k=pioMsgText]').value);
        const f = el.querySelector('[data-k=pioMsgFile]').files[0];
        if (f) fd.append('file', f);
        try {
          const out = await api(`/api/mscs/${encodeURIComponent(mscId)}/pio/messages`, { method: 'POST', body: fd });
          toast('Message recorded on the MSC');
          draw(out);
        } catch (ex) { toast(ex.message); }
      });
    };
    draw({});
    return d;
  }

  return { render, banners };
})();
