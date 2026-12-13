/* Documentation page: Requirements (use cases, swimlane, process flow) and Release Notes. Every signed-in role. */
(async () => {
  const { api, esc } = UEP;
  await UEP.initTopbar('documentation');
  const $ = id => document.getElementById(id);
  const REPO = 'https://github.com/avishek-tronc/Unified-Editorial-Platform-Prototype';

  // ----- sub tabs (kept in the URL hash so a link can open Release Notes directly) -----
  const TABS = ['requirements', 'release-notes'];
  function showTab(name) {
    if (!TABS.includes(name)) name = 'requirements';
    document.querySelectorAll('#docTabs button').forEach(b => b.classList.toggle('active', b.dataset.tab === name));
    TABS.forEach(t => $(`tab-${t}`).classList.toggle('hidden', t !== name));
    if (location.hash.slice(1) !== name) history.replaceState(null, '', `#${name}`);
  }
  document.querySelectorAll('#docTabs button').forEach(b => { b.onclick = () => showTab(b.dataset.tab); });
  document.querySelectorAll('[data-jump]').forEach(a => {
    a.onclick = e => { e.preventDefault(); $(a.dataset.jump).scrollIntoView({ behavior: 'smooth', block: 'start' }); };
  });
  showTab(location.hash.slice(1));

  // ----- diagrams: zoom in / out / fit, open full size -----
  document.querySelectorAll('.docs-zoom').forEach(box => {
    const img = $(box.dataset.for);
    let z = 1;
    const apply = () => { img.style.width = `${Math.round(z * 100)}%`; pct.textContent = `${Math.round(z * 100)}%`; };
    box.innerHTML = '<button class="secondary small" data-z="-1" title="Zoom out">−</button><span class="small muted docs-zoom-pct">100%</span><button class="secondary small" data-z="1" title="Zoom in">+</button><button class="secondary small" data-z="0" title="Fit to width">Fit</button>'
      + `<a class="btn small secondary" href="${img.getAttribute('src')}" target="_blank" rel="noopener" title="Open the diagram on its own">⤢ Full size</a>`;
    const pct = box.querySelector('.docs-zoom-pct');
    box.querySelectorAll('button').forEach(b => {
      b.onclick = () => { const d = +b.dataset.z; z = d === 0 ? 1 : Math.min(4, Math.max(0.5, z + d * 0.25)); apply(); };
    });
  });
  const ALT = [
    ['A1', 'Readiness correction', '#0D9488'], ['A2', 'Integrity hold (PIO)', '#92400E'], ['A3', 'Transfer to another journal', '#1D4ED8'],
    ['A4', 'Editor reassignment', '#C2410C'], ['A5', 'Reviewer replenishment', '#9333EA'], ['A6', 'Revision loop', '#0891B2'], ['A7', 'Post-publication', '#DB2777']
  ];
  $('altLegend').innerHTML = '<b class="small">Alternate paths</b>' + ALT.map(([k, t, c]) => `<span class="docs-alt" style="--c:${c}"><b>${k}</b>${esc(t)}</span>`).join('');

  // ----- Requirements: use cases -----
  const req = await api('/api/docs/requirements');
  const MODS = Object.fromEntries(req.modules.map(m => [m.code, m]));
  $('ucSource').textContent = `Source: ${req.source}`;
  const PRI = ['Must Have', 'Should Have', 'Could Have', 'Nice to Have'];
  const CPX = ['High', 'Medium', 'Low'];
  $('ucPri').insertAdjacentHTML('beforeend', PRI.map(p => `<option>${p}</option>`).join(''));
  $('ucCpx').insertAdjacentHTML('beforeend', CPX.map(p => `<option>${p}</option>`).join(''));
  const modChip = code => { const m = MODS[code]; return `<span class="docs-mod" style="--c:${m.color}" title="${esc(m.name)}">${esc(code)}</span>`; };
  const priCls = { 'Must Have': 'red', 'Should Have': 'amber', 'Could Have': 'blue', 'Nice to Have': 'grey' };
  const cpxCls = { High: 'violet', Medium: 'blue', Low: 'grey' };
  let modFilter = '';

  function renderModules() {
    const count = c => req.rows.filter(r => r.mod === c).length;
    $('ucModules').innerHTML = `<button class="docs-modbtn ${modFilter ? '' : 'active'}" data-m="">All modules <b>${req.rows.length}</b></button>`
      + req.modules.map(m => `<button class="docs-modbtn ${modFilter === m.code ? 'active' : ''}" data-m="${m.code}" style="--c:${m.color}"><span class="dot"></span>${esc(m.code)} · ${esc(m.name)} <b>${count(m.code)}</b></button>`).join('');
    $('ucModules').querySelectorAll('button').forEach(b => { b.onclick = () => { modFilter = b.dataset.m; renderModules(); renderUc(); }; });
  }
  function filteredUc() {
    const q = $('ucSearch').value.trim().toLowerCase();
    const pri = $('ucPri').value, cpx = $('ucCpx').value, mvp = $('ucMvp').value;
    return req.rows.filter(r => (!modFilter || r.mod === modFilter) && (!pri || r.pri === pri) && (!cpx || r.cpx === cpx) && (!mvp || r.mvp === mvp)
      && (!q || [`uep-uc-${r.sl}`, String(r.sl), r.title, r.dep, r.mod, MODS[r.mod].name, ...r.cov].join(' ').toLowerCase().includes(q)));
  }
  function renderUc() {
    const rows = filteredUc();
    $('ucCount').textContent = `${rows.length} of ${req.rows.length} use cases`;
    $('ucTable').querySelector('tbody').innerHTML = rows.map(r => `<tr>
      <td class="nowrap"><b>${r.sl}</b><div class="muted tiny">UEP-UC-${r.sl}</div></td>
      <td>${modChip(r.mod)}</td>
      <td class="docs-uc-title">${esc(r.title)}${r.prop ? ' <span class="pill amber" title="Rating is a proposal">Proposed</span>' : ''}</td>
      <td><span class="pill ${priCls[r.pri] || 'grey'}">${esc(r.pri)}</span></td>
      <td><span class="pill ${cpxCls[r.cpx] || 'grey'}">${esc(r.cpx)}</span></td>
      <td>${r.mvp === 'YES' ? '<span class="pill green">YES</span>' : '<span class="pill grey">NO</span>'}</td>
      <td class="small">${esc(r.dep)}</td>
      <td class="docs-covers">${r.cov.map(c => `<span class="docs-cov ${c.split(' ')[0] === r.mod ? '' : 'other'}" title="${esc(MODS[c.split(' ')[0]].name)} page, use case ${esc(c.split(' ')[1])}">${esc(c)}</span>`).join('')}</td>
    </tr>`).join('') || '<tr><td colspan="8" class="muted">No use cases match these filters.</td></tr>';
  }
  ['ucSearch', 'ucPri', 'ucCpx', 'ucMvp'].forEach(id => { $(id).addEventListener('input', renderUc); });
  $('ucCsv').onclick = () => {
    const cell = v => `"${String(v).replace(/"/g, '""')}"`;
    const lines = [['Sl. No#', 'Module', 'Use case', 'Priority', 'Complexity', 'MVP', 'Proposed rating', 'Dependency', 'Covers'].map(cell).join(',')]
      .concat(filteredUc().map(r => [r.sl, `${r.mod} - ${MODS[r.mod].name}`, r.title, r.pri, r.cpx, r.mvp, r.prop ? 'Yes' : 'No', r.dep, r.cov.join('; ')].map(cell).join(',')));
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob(['﻿' + lines.join('\r\n')], { type: 'text/csv' }));
    a.download = 'UEP_Use_Cases.csv';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };
  renderModules();
  renderUc();

  // use cases in scope, grouped by module, under the process flow
  $('scopeGrid').innerHTML = req.modules.map(m => {
    const rows = req.rows.filter(r => r.mod === m.code);
    return `<details class="docs-scope-mod" style="--c:${m.color}"><summary>${modChip(m.code)} <b>${esc(m.name)}</b> <span class="muted small">${rows.length} use cases · ${rows[0].sl}–${rows[rows.length - 1].sl} · ${rows.filter(r => r.mvp === 'YES').length} MVP</span></summary>
      <ol>${rows.map(r => `<li value="${r.sl}">${esc(r.title)}</li>`).join('')}</ol></details>`;
  }).join('');

  // ----- Release notes -----
  const rn = await api('/api/docs/release-notes');
  const MAG = ['Major', 'Minor', 'Patch'];
  const magCls = { Major: 'red', Minor: 'blue', Patch: 'grey' };
  const magFilter = new Set(MAG);
  $('rnNote').textContent = rn.note;
  const entries = rn.entries.slice().reverse().sort((a, b) => b.date.localeCompare(a.date));
  const days = new Set(entries.map(e => e.date));
  const n = m => entries.filter(e => e.magnitude === m).length;
  const fmtDay = d => new Date(`${d}T12:00:00Z`).toLocaleDateString(undefined, { day: '2-digit', month: 'short', year: 'numeric' });
  $('rnKpis').innerHTML = [
    ['Changes', entries.length, `on ${days.size} release days`],
    ['Major', n('Major'), 'new capability, role or workflow'],
    ['Minor', n('Minor'), 'enhancements'],
    ['Patch', n('Patch'), 'fixes and tweaks'],
    ['Latest', fmtDay(entries[0].date), entries[0].ref.startsWith('#') ? `PR ${entries[0].ref}` : entries[0].ref]
  ].map(([l, v, s]) => `<div class="kpi"><div class="label">${l}</div><div class="value">${esc(v)}</div><div class="sub">${esc(s)}</div></div>`).join('');
  $('rnMag').innerHTML = MAG.map(m => `<button class="docs-magbtn active" data-m="${m}"><span class="pill ${magCls[m]}">${m}</span></button>`).join('');
  $('rnMag').querySelectorAll('button').forEach(b => {
    b.onclick = () => { magFilter.has(b.dataset.m) ? magFilter.delete(b.dataset.m) : magFilter.add(b.dataset.m); b.classList.toggle('active'); renderRn(); };
  });
  const refLink = r => r.startsWith('#')
    ? `<a href="${REPO}/pull/${r.slice(1)}" target="_blank" rel="noopener">PR ${esc(r)}</a>`
    : `<a href="${REPO}/commit/${esc(r)}" target="_blank" rel="noopener"><code>${esc(r)}</code></a>`;
  function renderRn() {
    const q = $('rnSearch').value.trim().toLowerCase();
    const rows = entries.filter(e => magFilter.has(e.magnitude) && (!q || [e.change, e.area, e.ref, e.magnitude, fmtDay(e.date)].join(' ').toLowerCase().includes(q)));
    $('rnCount').textContent = `${rows.length} of ${entries.length} changes`;
    const byDay = {};
    rows.forEach(e => { (byDay[e.date] = byDay[e.date] || []).push(e); });
    $('rnTable').querySelector('tbody').innerHTML = Object.keys(byDay).map(d => byDay[d].map((e, i) => `<tr class="${i === 0 ? 'rn-first' : ''}">
      ${i === 0 ? `<td rowspan="${byDay[d].length}" class="rn-date"><b>${fmtDay(d)}</b><div class="muted tiny">${byDay[d].length} change${byDay[d].length > 1 ? 's' : ''}</div>${MAG.map(m => { const c = byDay[d].filter(x => x.magnitude === m).length; return c ? `<span class="rn-dot ${magCls[m]}" title="${c} ${m}">${c} ${m}</span>` : ''; }).join('')}</td>` : ''}
      <td>${esc(e.change)}</td>
      <td class="nowrap small">${esc(e.area)}</td>
      <td><span class="pill ${magCls[e.magnitude]}">${esc(e.magnitude)}</span></td>
      <td class="nowrap small">${refLink(e.ref)}</td>
    </tr>`).join('')).join('') || '<tr><td colspan="5" class="muted">No changes match these filters.</td></tr>';
  }
  $('rnSearch').addEventListener('input', renderRn);
  renderRn();
})();
