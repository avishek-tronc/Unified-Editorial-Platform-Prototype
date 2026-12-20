(async () => {
  const { api, esc, fmtDate, scoreColor, toast } = UEP;
  await UEP.initTopbar('author');

  const journalSel = document.getElementById('journal');
  const journalInfo = document.getElementById('journalInfo');
  const templateLink = document.getElementById('templateLink');
  const fileInput = document.getElementById('file');
  const dropzone = document.getElementById('dropzone');
  const fileName = document.getElementById('fileName');
  const form = document.getElementById('uploadForm');
  const uploadErr = document.getElementById('uploadErr');
  const checkBtn = document.getElementById('checkBtn');
  const result = document.getElementById('result');
  const resultEmpty = document.getElementById('resultEmpty');
  const revisionBanner = document.getElementById('revisionBanner');
  const cancelRevision = document.getElementById('cancelRevision');
  const previewCard = document.getElementById('previewCard');
  document.getElementById('previewCheckBtn').addEventListener('click', () => form.requestSubmit());

  let journals = [];
  let revisingMsc = null;
  let lastCheck = null;
  let submitted = false;

  // ----- Submit MSC for review (top of the page) -----
  // Disabled by default; enabled only when the MSC passes validation AND its score is above 6.
  const submitBtn = document.getElementById('submitBtn');
  const submitHint = document.getElementById('submitHint');
  function canSubmit(check) {
    const r = check && check.report;
    return !!(r && r.valid && r.passed && Number(r.score) > 6);
  }
  function updateSubmit() {
    const ok = canSubmit(lastCheck) && !submitted;
    submitBtn.disabled = !ok;
    if (submitted) {
      submitBtn.textContent = 'Submitted ✓';
      submitHint.textContent = 'The MSC is with the editorial team.';
    } else {
      submitBtn.textContent = lastCheck && lastCheck.revisingMscId ? `Submit revision of ${lastCheck.revisingMscId} →` : 'Submit MSC for review →';
      submitHint.textContent = ok
        ? `MSC validation passed (${lastCheck.report.score}/10). Ready to submit.`
        : lastCheck && lastCheck.report
          ? `Not available: the MSC must pass validation with a score above 6 (current ${lastCheck.report.score}/10).`
          : 'Enabled once the MSC passes validation with a score above 6';
    }
    submitBtn.title = ok ? '' : 'Available once the MSC passes MSC validation with a score above 6';
  }
  function resetCheck() {
    lastCheck = null;
    submitted = false;
    updateSubmit();
    renderFit(null);
  }
  submitBtn.addEventListener('click', submit);

  journals = await api('/api/journals');
  journalSel.innerHTML = journals.map(j => `<option value="${j.id}">${esc(j.name)} (${esc(j.shortName)})</option>`).join('');
  function updateJournal() {
    const j = journals.find(x => x.id === journalSel.value);
    templateLink.href = `/api/template/${j.id}`;
    templateLink.textContent = `⬇ Download ${j.shortName} MSC template`;
    document.getElementById('journalCover').innerHTML = UEP.journalCover(j, 'sm');
    journalInfo.innerHTML = `<b>Scope:</b> ${esc(j.context)}.<br><b>Limits:</b> abstract ≤ ${j.limits.abstractWords} words · total ≤ ${j.limits.totalWords} words · ≥ ${j.limits.minReferences} references`;
  }
  journalSel.addEventListener('change', updateJournal);
  updateJournal();

  // file picking
  dropzone.addEventListener('click', () => fileInput.click());
  dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('drag'); });
  dropzone.addEventListener('dragleave', () => dropzone.classList.remove('drag'));
  dropzone.addEventListener('drop', e => {
    e.preventDefault();
    dropzone.classList.remove('drag');
    if (e.dataTransfer.files.length) {
      fileInput.files = e.dataTransfer.files;
      showFile();
    }
  });
  fileInput.addEventListener('change', showFile);
  function showFile() {
    const f = fileInput.files[0];
    fileName.textContent = f ? `${f.name} (${(f.size / 1024).toFixed(0)} KB)` : '';
    resetCheck();
    if (f) loadPreview(f);
  }

  // Show the uploaded MSC, organized by section, before any MSC validation.
  // While the preview loads, a spinner is shown and MSC validation is disabled.
  const previewLoading = document.getElementById('previewLoading');
  let previewBusy = false;
  let previewSeq = 0;
  function setPreviewBusy(busy, name) {
    previewBusy = busy;
    previewLoading.classList.toggle('hidden', !busy);
    if (busy) previewLoading.querySelector('.pl-name').textContent = name || '';
    [checkBtn, document.getElementById('previewCheckBtn')].forEach(b => {
      b.disabled = busy;
      b.title = busy ? 'Available once the MSC preview has loaded' : '';
    });
  }
  async function loadPreview(f) {
    const seq = ++previewSeq;
    uploadErr.classList.add('hidden');
    result.classList.add('hidden');
    previewCard.classList.add('hidden');
    resultEmpty.classList.add('hidden');
    const fd = new FormData();
    fd.append('msc', f);
    fileName.textContent = `${f.name} — loading preview…`;
    setPreviewBusy(true, f.name);
    try {
      const res = await api('/api/author/preview', { method: 'POST', body: fd });
      if (seq !== previewSeq) return;
      fileName.textContent = `${f.name} (${(f.size / 1024).toFixed(0)} KB)`;
      renderPreview(res);
      previewCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch (ex) {
      if (seq !== previewSeq) return;
      fileName.textContent = `${f.name} (${(f.size / 1024).toFixed(0)} KB)`;
      previewCard.classList.add('hidden');
      resultEmpty.classList.remove('hidden');
      uploadErr.textContent = ex.message;
      uploadErr.classList.remove('hidden');
    } finally {
      if (seq === previewSeq) setPreviewBusy(false);
    }
  }

  function setRevision(msc) {
    revisingMsc = msc;
    if (msc) {
      resetCheck();
      revisionBanner.innerHTML = `<b>Uploading a revision of ${esc(msc.id)}</b> — “${esc(msc.title)}”. The revised MSC will be re-checked and returned to the reviewer.`;
      revisionBanner.classList.remove('hidden');
      cancelRevision.classList.remove('hidden');
      journalSel.value = msc.journalId;
      journalSel.disabled = true;
      updateJournal();
      checkBtn.textContent = 'Run MSC validation on revision';
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } else {
      revisionBanner.classList.add('hidden');
      cancelRevision.classList.add('hidden');
      journalSel.disabled = false;
      checkBtn.textContent = 'Run MSC validation';
    }
  }
  cancelRevision.addEventListener('click', () => setRevision(null));

  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (previewBusy || validating) return; // wait until the MSC preview has loaded / the current validation finishes
    uploadErr.classList.add('hidden');
    const f = fileInput.files[0];
    if (!f) { uploadErr.textContent = 'Choose an MSC file (.docx) to upload.'; uploadErr.classList.remove('hidden'); return; }
    const fd = new FormData();
    fd.append('journalId', journalSel.value);
    fd.append('msc', f);
    if (revisingMsc) fd.append('mscId', revisingMsc.id);
    resetCheck();
    setValidating(true, f.name);
    try {
      // Keep the spinner up for a moment even when the check is very fast, so it's clear it ran.
      const started = Date.now();
      const res = await api('/api/author/check', { method: 'POST', body: fd });
      await new Promise(ok => setTimeout(ok, Math.max(0, 1200 - (Date.now() - started))));
      lastCheck = res;
      setValidating(false);
      renderPreview(lastCheck);
      renderResult(lastCheck);
      renderFit(lastCheck);
      updateSubmit();
    } catch (ex) {
      setValidating(false);
      if (!result.innerHTML) resultEmpty.classList.remove('hidden');
      uploadErr.textContent = ex.message;
      uploadErr.classList.remove('hidden');
    } finally {
      checkBtn.textContent = revisingMsc ? 'Run MSC validation on revision' : 'Run MSC validation';
    }
  });

  // Spinner card shown while the MSC validation runs in the background.
  const validationLoading = document.getElementById('validationLoading');
  let validating = false;
  function setValidating(busy, name) {
    validating = busy;
    validationLoading.classList.toggle('hidden', !busy);
    if (busy) {
      validationLoading.querySelector('.vl-name').textContent = name || '';
      result.classList.add('hidden');
      result.innerHTML = '';
      resultEmpty.classList.add('hidden');
      validationLoading.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
    [checkBtn, document.getElementById('previewCheckBtn')].forEach(b => {
      b.disabled = busy;
      if (busy) b.innerHTML = '<span class="btn-spinner" aria-hidden="true"></span> Validating…';
    });
    if (!busy) document.getElementById('previewCheckBtn').textContent = 'Run MSC validation →';
  }

  // ----- Journal fit (left pane) -----
  const FIT_GOOD = 60, FIT_MIN = 35;
  function renderFit(check) {
    const body = document.getElementById('fitBody');
    const r = check && check.report;
    if (!r || !r.valid || !r.fitment) {
      body.className = 'muted small';
      body.innerHTML = r && !r.valid
        ? 'Journal fit is shown once the MSC is in a valid format.'
        : 'Run the MSC validation to see how well the MSC fits the proposed journal and, if it isn\'t a good fit, the most appropriate journal for it.';
      return;
    }
    const fit = r.fitment;
    const journal = journals.find(j => j.id === r.journalId) || { name: r.journalId, shortName: r.journalId };
    const idx = fit.index;
    const isFit = !fit.transfer && idx >= FIT_MIN;
    const level = !isFit ? 'poor' : idx >= FIT_GOOD ? 'good' : 'mid';
    const verdict = { good: 'Good fit', mid: 'Moderate fit', poor: 'Not a good fit' }[level];
    const ringColor = { good: 'var(--green)', mid: 'var(--amber)', poor: 'var(--red)' }[level];
    // Best-matching alternative journal when the proposed one is not a fit.
    const alt = !isFit
      ? (fit.transfer || (fit.recommended && fit.recommended.journalId !== r.journalId ? fit.recommended : null))
      : null;
    const altJ = alt ? journals.find(j => j.id === alt.journalId) : null;
    body.className = '';
    body.innerHTML = `
      <div class="fit-head">
        <div class="score-ring fit-ring" style="--p:${idx};--c:${ringColor}"><div><b style="color:${ringColor}">${idx}%</b></div></div>
        <div>
          <div class="fit-verdict ${level}">${verdict} for ${esc(journal.shortName)}</div>
          <div class="muted small">Proposed journal: <b>${esc(journal.name)}</b> · fitment ${idx}/100 based on the title, abstract, keywords and body against the journal's scope.</div>
        </div>
      </div>
      ${isFit
        ? `<div class="alert ok small" style="margin-top:12px">${fit.recommended.journalId === r.journalId
            ? `${esc(journal.name)} is the best-fit journal in the portfolio for this MSC.`
            : `${esc(journal.name)} is a suitable journal for this MSC. ${esc(fit.recommended.journalName)} scores slightly higher (${fit.recommended.fitmentIndex}/100), but not by enough to recommend a change.`}</div>`
        : alt
          ? `<div class="small" style="margin-top:12px"><b>Most appropriate journal for this MSC:</b></div>
             <div class="fit-alt">${altJ ? UEP.journalCover(altJ, 'sm') : ''}
               <div><div><b>${esc(alt.journalName)}</b>${altJ ? ` (${esc(altJ.shortName)})` : ''}</div>
               <div class="small"><span class="pill green">${alt.fitmentIndex}% fit</span> vs ${idx}% for ${esc(journal.shortName)}</div>
               ${altJ && altJ.context ? `<div class="muted small" style="margin-top:4px">Scope: ${esc(altJ.context)}</div>` : ''}</div>
             </div>
             ${revisingMsc ? '' : `<button type="button" class="secondary small" id="useAltJournal" style="margin-top:10px">Switch to ${esc(altJ ? altJ.shortName : alt.journalName)} and re-run validation</button>`}`
          : `<div class="alert warn small" style="margin-top:12px">No journal in the portfolio is a clearly better fit. Clarify in the title, abstract and keywords how the work relates to ${esc(journal.shortName)}'s scope.</div>`}`;
    const useAlt = document.getElementById('useAltJournal');
    if (useAlt) useAlt.addEventListener('click', () => {
      journalSel.value = alt.journalId;
      updateJournal();
      form.requestSubmit();
    });
  }

  function sevPill(s) {
    return `<span class="pill ${s === 'critical' ? 'red' : s === 'major' ? 'amber' : s === 'minor' ? 'blue' : 'grey'}">${s}</span>`;
  }

  function issueHtml(i) {
    return `<div class="issue ${i.severity}">
      <div class="row" style="gap:8px">${sevPill(i.severity)}<span class="muted small">${esc(i.categoryLabel || '')}</span></div>
      <div style="margin-top:4px">${esc(i.message)}</div>
      ${i.remediation ? `<div class="fix">${esc(i.remediation)}</div>` : ''}
    </div>`;
  }

  function renderResult(check) {
    const r = check.report;
    const journal = journals.find(j => j.id === r.journalId);
    resultEmpty.classList.add('hidden');
    result.classList.remove('hidden');
    const pct = Math.round((r.score / 10) * 100);
    const color = scoreColor(r.score);

    if (!r.valid) {
      result.innerHTML = `
        <div class="score-hero">
          <div class="score-ring" style="--p:${pct};--c:var(--red)"><div><div><b>${r.score}</b><div class="muted small">/ 10</div></div></div></div>
          <div><div class="verdict fail">INVALID MSC FORMAT</div><div class="muted">${esc(r.summary)}</div></div>
        </div>
        <h3 style="margin-top:16px">What to fix</h3>
        ${r.formatErrors.map(issueHtml).join('')}
        <div class="alert error">Fix the file and upload it again.</div>`;
      return;
    }

    const fit = r.fitment;
    const counts = r.counts;
    const fitRows = Object.entries(fit.scores).sort((a, b) => b[1] - a[1]).map(([id, v]) => {
      const j = journals.find(x => x.id === id);
      return `<div class="cat"><div>${esc(j ? j.name : id)} ${id === r.journalId ? '<span class="pill blue">selected</span>' : ''} ${id === fit.recommended.journalId ? '<span class="pill green">best fit</span>' : ''}</div>
        <div class="bar"><span style="width:${v}%;background:${id === r.journalId ? 'var(--brand-2)' : '#9fbcd6'}"></span></div><b>${v}</b></div>`;
    }).join('');

    result.innerHTML = `
      <div class="score-hero">
        <div class="score-ring" style="--p:${pct};--c:${color}"><div><div><b style="color:${color}">${r.score}</b><div class="muted small">/ 10</div></div></div></div>
        <div style="flex:1">
          <div class="verdict ${r.passed ? 'pass' : 'fail'}">${r.passed ? 'PASS' : 'FAIL — REVISION NEEDED'}</div>
          <div>${esc(r.summary)}</div>
          <div class="row small" style="margin-top:6px">
            ${r.validation ? ClauseUI.tally(r.validation) : `<span class="pill red">${counts.critical} critical</span><span class="pill amber">${counts.major} major</span><span class="pill blue">${counts.minor} minor</span>`}
            <span class="muted">Attempt #${check.attempt} · ${esc(journal ? journal.shortName : r.journalId)} · ${(r.validation && r.validation.clauseCount) || 23} integrity clauses (I-01 to I-${String((r.validation && r.validation.clauseCount) || 23).padStart(2, "0")})</span>
          </div>
          ${r.caps && r.caps.length ? `<div class="muted small" style="margin-top:4px">${r.caps.map(esc).join(' ')}</div>` : ''}
        </div>
        ${journal ? `<div class="hero-cover">${UEP.journalCover(journal, 'md')}<div class="small muted">${esc(journal.shortName)}</div></div>` : ''}
      </div>

      <div style="margin-top:16px">
        ${r.passed
          ? `<div class="alert ok"><b>The MSC passed the MSC validation.</b> Use <b>Submit MSC for review</b> at the top of the page to send it for editorial review now, or address the remaining suggestions first and re-check.</div>`
          : `<div class="alert error"><b>The score is 6 or below.</b> Fix the failed and flagged clauses below (start with the largest deductions) and re-submit the MSC. Submit MSC for review stays disabled until the MSC passes.</div>
             <button class="secondary" id="resubmitBtn">Upload corrected MSC</button>`}
      </div>

      <div class="tabs" style="margin-top:18px">
        <button class="active" data-tab="clauses">MSC validation breakdown (${r.validation ? r.validation.counts.flag + r.validation.counts.fail : 0} to fix)</button>
        <button data-tab="issues">Readiness feedback (${r.issues.filter(i => i.severity !== 'info').length})</button>
        <button data-tab="scope">Journal fit</button>
        <button data-tab="details">MSC details</button>
        ${check.screening ? '<button data-tab="screening">Integrity pre-screening</button>' : ''}
        <button type="button" id="jumpPreview" style="margin-left:auto">↑ View uploaded MSC</button>
      </div>
      <div data-pane="clauses">
        ${ClauseUI.render(r.validation, { openFailed: true })}
      </div>
      <div data-pane="issues" class="hidden">
        <div class="alert info small">Guidance on completeness, language, figures, tables and conformance. These items help the editor and reviewers but are <b>not</b> part of the MSC validation score, which is computed from the 21 integrity clauses.</div>
        ${r.issues.length ? r.issues.map(issueHtml).join('') : '<div class="alert ok">No issues found.</div>'}
      </div>
      <div data-pane="scope" class="hidden">
        <p>Journal fitment index for <b>${esc(journal.name)}</b>: <b>${fit.index}/100</b>.</p>
        ${fit.transfer
          ? `<div class="alert warn"><b>Recommended transfer path:</b> ${esc(fit.transfer.journalName)} (fitment ${fit.transfer.fitmentIndex}/100) is a better fit for this MSC.</div>`
          : fit.recommended.journalId === r.journalId
            ? `<div class="alert ok">${esc(journal.name)} is the best-fit journal in the portfolio.</div>`
            : `<div class="alert info">Closest alternative: ${esc(fit.recommended.journalName)} (${fit.recommended.fitmentIndex}/100).</div>`}
        ${fitRows}
      </div>
      <div data-pane="details" class="hidden">
        <dl class="kv">
          <dt>Title</dt><dd>${esc(r.meta.title) || '—'}</dd>
          <dt>Authors</dt><dd>${esc((r.meta.authors || []).join(', ')) || '—'}</dd>
          <dt>Affiliations</dt><dd>${esc((r.meta.affiliations || []).join('; ')) || '—'}</dd>
          <dt>Corresponding</dt><dd>${esc(r.meta.correspondingAuthor)} ${esc(r.meta.correspondingEmail)}</dd>
          <dt>ORCID</dt><dd>${esc((r.meta.orcids || []).join(', ')) || '—'}</dd>
          <dt>Keywords</dt><dd>${esc((r.meta.keywords || []).join('; ')) || '—'}</dd>
          <dt>Sections found</dt><dd>${esc((r.meta.sections || []).join(' · '))}</dd>
          <dt>Words</dt><dd>${r.stats.totalWords} (abstract ${r.stats.abstractWords})</dd>
          <dt>References</dt><dd>${r.stats.references}</dd>
          <dt>Figures / equations</dt><dd>${r.stats.images} image(s), ${r.stats.figureCaptions} figure caption(s), ${r.stats.equations} equation(s)</dd>
          <dt>Tables</dt><dd>${r.stats.tables}</dd>
          <dt>Similarity</dt><dd>${r.stats.similarity}%${(r.stats.similaritySources || []).length ? ' — ' + r.stats.similaritySources.map(s => `${esc(s.source)} (${s.overlapPct}%)`).join('; ') : ''}</dd>
          <dt>Typos</dt><dd>${r.stats.typoCount} (${r.stats.typosPer1000Words} per 1,000 words)</dd>
          <dt>File fingerprint</dt><dd class="small" style="word-break:break-all">SHA-256 ${esc(r.contentHash)}</dd>
        </dl>
      </div>
      ${check.screening ? screeningPane(check.screening) : ''}`;

    result.querySelectorAll('.tabs button[data-tab]').forEach(b => b.addEventListener('click', () => {
      result.querySelectorAll('.tabs button[data-tab]').forEach(x => x.classList.toggle('active', x === b));
      result.querySelectorAll('[data-pane]').forEach(p => p.classList.toggle('hidden', p.dataset.pane !== b.dataset.tab));
    }));
    ClauseUI.wire(result);
    const jump = document.getElementById('jumpPreview');
    if (jump) jump.addEventListener('click', e => { e.stopPropagation(); previewCard.scrollIntoView({ behavior: 'smooth' }); });
    const resubmitBtn = document.getElementById('resubmitBtn');
    if (resubmitBtn) resubmitBtn.addEventListener('click', () => { fileInput.value = ''; showFile(); fileInput.click(); });
    result.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  // ----- IA v1 pre-screening (device ID, tools that run for this article type, screening outcome) -----
  function screeningPane(sc) {
    return `<div data-pane="screening" class="hidden">
      <div class="alert info small">On submission the MSC is also screened by the <b>Publishing Integrity Office</b> (ACS Integrity Assurance, IA v1). These screens don't change your MSC validation score.</div>
      <dl class="kv">
        <dt>Device ID</dt><dd>${sc.deviceRecorded ? `<span class="pill green">Recorded</span> <code class="small">${esc(sc.deviceId)}</code> <span class="muted small">UUID v4, kept with your submission activity (IA-02)</span>` : '<span class="pill grey">Not recorded</span>'}</dd>
        <dt>Article type</dt><dd>${esc(sc.articleType)} <span class="muted small">— decides which integrity tools run automatically (IA-03)</span></dd>
      </dl>
      <div class="section-title">Integrity tools for this article type</div>
      <div class="row small">${sc.tools.map(t => `<span class="pill ${t.runs ? 'blue' : 'grey'}" title="${t.runs ? 'Runs automatically on submission' : 'Not run automatically for this article type'}">${t.runs ? '✓' : '–'} ${esc(t.name)}</span>`).join('')}</div>
      <div class="section-title">Screens run on submission</div>
      <ul class="small">${sc.screens.map(x => `<li>${esc(x.label)}</li>`).join('')}</ul>
      ${sc.hold
        ? '<div class="alert warn small"><b>Additional integrity review.</b> After you submit, the MSC will be held for a review by the Publishing Integrity Office before it goes to the editors. You don\'t need to do anything; you will be contacted if more information is needed.</div>'
        : '<div class="alert ok small">No pre-screening holds. After you submit, the MSC goes straight to the editorial office.</div>'}
    </div>`;
  }

  // ----- MSC download as XML / JSON (UEP MSC Exchange 1.0) -----
  const exportBtns = document.getElementById('exportBtns');
  const exportErr = document.getElementById('exportErr');
  let exportId = null;
  let exportFile = '';
  exportBtns.querySelectorAll('button[data-format]').forEach(btn => btn.addEventListener('click', async () => {
    if (!exportId) return;
    const format = btn.dataset.format;
    const label = btn.textContent;
    exportErr.classList.add('hidden');
    exportBtns.querySelectorAll('button').forEach(b => { b.disabled = true; });
    btn.textContent = 'Preparing…';
    try {
      const res = await fetch(`/api/author/export/${encodeURIComponent(exportId)}/${format}`, { credentials: 'same-origin' });
      if (res.status === 401) { location.href = '/login'; return; }
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.error || `Download failed (${res.status})`);
      }
      const blob = await res.blob();
      const name = ((res.headers.get('Content-Disposition') || '').match(/filename="([^"]+)"/) || [])[1]
        || `${exportFile.replace(/\.docx$/i, '') || 'msc'}.uep-msc.${format}`;
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url; a.download = name;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 2000);
    } catch (ex) {
      exportErr.textContent = ex.message;
      exportErr.classList.remove('hidden');
    } finally {
      btn.textContent = label;
      exportBtns.querySelectorAll('button').forEach(b => { b.disabled = !exportId; });
    }
  }));
  function setExport(check) {
    exportId = (check && check.exportId) || null;
    exportFile = (check && check.fileName) || '';
    exportBtns.classList.toggle('hidden', !exportId);
    exportBtns.querySelectorAll('button').forEach(b => { b.disabled = !exportId; });
    exportErr.classList.add('hidden');
  }

  // ----- organized MSC preview -----

  function renderPreview(check) {
    const pv = check.preview;
    if (!pv) { previewCard.classList.add('hidden'); return; }
    previewCard.classList.remove('hidden');
    setExport(check);
    const f = pv.front;
    document.getElementById('previewSub').textContent = `${check.fileName} · read-only preview, organized by section${check.report ? '' : ' · MSC validation not run yet'}`;
    document.getElementById('previewStats').innerHTML = `
      <span class="pill grey">${pv.sections.length} parts</span>
      <span class="pill grey">${pv.totals.words.toLocaleString()} words</span>
      <span class="pill grey">${pv.totals.figures} figure(s)</span>
      <span class="pill grey">${pv.totals.tables} table(s)</span>
      ${pv.missing.length ? `<span class="pill red">${pv.missing.length} required section(s) missing</span>` : '<span class="pill green">All required sections present</span>'}`;

    const counts = s => [s.words ? `${s.words} w` : '', s.figures ? `${s.figures} fig` : '', s.tables ? `${s.tables} tbl` : '', s.references !== undefined ? `${s.references} refs` : ''].filter(Boolean).join(' · ');
    document.getElementById('previewNav').innerHTML =
      pv.sections.map(s => `<a href="#${s.id}" data-target="${s.id}">${esc(s.label)}<span class="n">${counts(s)}</span></a>`).join('') +
      pv.missing.map(m => `<div class="missing">✕ ${esc(m)} <span class="n">missing</span></div>`).join('');

    document.getElementById('previewPaper').innerHTML = pv.sections.map(s => {
      if (s.key === 'front') {
        return `<section id="${s.id}"><div class="title-page">
          <h1>${esc(f.title) || '<span class="muted">Title not found</span>'}</h1>
          <dl class="kv">
            <dt>Authors</dt><dd>${esc(f.authors.join(', ')) || '—'}</dd>
            <dt>Affiliations</dt><dd>${f.affiliations.map(esc).join('<br>') || '—'}</dd>
            <dt>Corresponding</dt><dd>${esc(f.correspondingAuthor)}${f.correspondingEmail ? ` · <a href="mailto:${esc(f.correspondingEmail)}">${esc(f.correspondingEmail)}</a>` : ''}</dd>
            <dt>ORCID</dt><dd>${esc(f.orcids.join(', ')) || '—'}</dd>
          </dl></div></section>`;
      }
      return `<section id="${s.id}">
        <div class="sec-head"><h2>${esc(s.heading)}</h2><span class="meta">${counts(s)}</span></div>
        <div class="${s.key === 'references' ? 'refs' : ''}">${s.html || '<p class="muted">(empty)</p>'}</div>
      </section>`;
    }).join('');

    const paperEl = document.getElementById('previewPaper');
    paperEl.scrollTop = 0;
    document.querySelectorAll('#previewNav a').forEach(a => a.addEventListener('click', e => {
      e.preventDefault();
      const target = document.getElementById(a.dataset.target);
      paperEl.scrollTo({ top: target.offsetTop - 8, behavior: 'smooth' });
      document.querySelectorAll('#previewNav a').forEach(x => x.classList.toggle('active', x === a));
    }));
  }

  async function submit() {
    if (!canSubmit(lastCheck) || submitted) return;
    const btn = submitBtn;
    btn.disabled = true;
    try {
      const res = await api('/api/author/submit', { method: 'POST', body: { checkId: lastCheck.checkId } });
      result.insertAdjacentHTML('afterbegin', res.held
        ? `<div class="alert warn"><b>${res.revision ? 'Revision submitted' : 'Submitted'}:</b> ${esc(res.mscId)} is in an integrity screening by the Publishing Integrity Office and will go to the editorial team once it is released.</div>`
        : `<div class="alert ok"><b>${res.revision ? 'Revision submitted' : 'Submitted'}:</b> ${esc(res.mscId)} is now with the editorial team for review.</div>`);
      submitted = true;
      updateSubmit();
      toast(`${res.mscId} submitted for review`);
      setRevision(null);
      loadSubs();
    } catch (ex) {
      btn.disabled = false;
      toast(ex.message);
    }
  }

  function decisionPill(d, s) {
    if (!d && s && s.transferRejected) return UEP.decisionBadge('Transfer-Rejected', '', { title: 'You rejected the transfer to another journal: end of the cycle for this MSC' });
    if (!d && s && s.transferPending) return '<span class="pill amber" title="Approve or reject the proposed transfer in Notifications">⏳ Transfer awaiting you</span>';
    if (!d) return '<span class="muted">—</span>';
    if (d.screeningReject) return UEP.decisionBadge('Reject', '', { title: 'Rejected by the Editor on the MSC validation and integrity check (final decision)' });
    const extra = d.type === 'Revise' ? ` (${d.revisionType})` : d.type === 'Transfer' ? ` → ${d.alternateJournalId}` : d.type === 'Assign to PE' && d.publishingEditor ? ` → ${d.publishingEditor}` : '';
    return UEP.decisionBadge(d.type, extra, d.publisherReject ? { label: 'Reject (Publisher)' } : {});
  }

  async function loadSubs() {
    const subs = await api('/api/author/submissions');
    const el = document.getElementById('subs');
    if (!subs.length) { el.innerHTML = '<p class="muted">No submissions yet. MSCs that pass the MSC validation and are submitted appear here.</p>'; return; }
    // IA-06: peer review is blinded — authors see decisions and comments, never reviewers or the review process.
    el.innerHTML = `<div class="muted small blind-note">🔒 Peer review is blinded: reviewer identities and the review process are not shown to authors.</div><div class="table-wrap"><table class="data"><thead><tr>
      <th class="nosort">MSC ID</th><th class="nosort">Title</th><th class="nosort">Journal</th><th class="nosort">Submitted</th><th class="nosort">MSC validation</th>
      <th class="nosort">Revisions</th><th class="nosort">Review status</th><th class="nosort">Decision</th><th class="nosort">Reviewer feedback</th><th class="nosort"></th></tr></thead><tbody>
      ${subs.map(s => `<tr>
        <td><b>${esc(s.id)}</b></td>
        <td class="title-cell">${esc(s.title)}</td>
        <td>${esc(s.journalName)}${s.transfers && s.transfers.length ? `<div class="small" style="color:var(--violet)" title="${esc(s.transfers[s.transfers.length - 1].summary)}">⇄ Transferred from ${esc(s.transfers[0].from)}</div>` : ''}${s.transferPending ? `<div class="small" style="color:#8a5a00" title="${esc(s.transferPending.summary)}">⏳ Transfer to ${esc(s.transferPending.toAcronym)} proposed · awaiting you</div>` : ''}${s.transferRejected ? `<div class="small" style="color:#5b3f8f">⇄✕ Transfer to ${esc(s.transferRejected.toAcronym)} rejected</div>` : ''}</td>
        <td>${fmtDate(s.submittedAt)}</td>
        <td><span class="pill ${s.integrityPassed ? 'green' : 'red'}">${s.integrityPassed ? 'PASSED' : 'FAILED'}</span> ${s.integrityScore}</td>
        <td>${s.revisions ? `Yes (${s.revisions})` : 'No'}</td>
        <td>${s.integrityScreening ? '<span class="pill amber" title="The Publishing Integrity Office is screening this MSC before it goes to the editors">Integrity screening</span>' : s.reviewStatus === 'Transfer-Rejected' ? '<span class="pill transfer-rejected">⇄✕ Transfer-Rejected</span>' : esc(s.reviewStatus)}</td>
        <td>${decisionPill(s.decision, s)}${s.feedbackStatus ? `<div class="muted small">Feedback: ${esc(s.feedbackStatus)}</div>` : ''}</td>
        <td style="min-width:260px">${s.reviewerFeedback ? `<div>${esc(s.reviewerFeedback.summary)}</div>
          ${s.reviewerFeedback.general ? `<div class="muted small" style="margin-top:4px">${esc(s.reviewerFeedback.general)}</div>` : ''}
          ${s.reviewerFeedback.comments.map(c => `<div class="small" style="margin-top:4px">“<i>${esc(c.quote)}</i>” — ${esc(c.comment)}</div>`).join('')}` : '<span class="muted">—</span>'}</td>
        <td>${s.canRevise ? `<button class="small" data-revise="${esc(s.id)}">Upload revision</button>` : ''}</td>
      </tr>`).join('')}
      </tbody></table></div>`;
    el.querySelectorAll('[data-revise]').forEach(b => b.addEventListener('click', () => setRevision(subs.find(s => s.id === b.dataset.revise))));
  }
  // ---- Notifications: journal transfers proposed by the Editor (approve / reject) ----
  async function loadNotifs() {
    const card = document.getElementById('notifCard');
    let list = [];
    try { list = await api('/api/author/notifications'); } catch { list = []; }
    document.getElementById('notifCount').textContent = list.length;
    card.classList.toggle('hidden', !list.length);
    const el = document.getElementById('notifs');
    el.innerHTML = list.map(n => `<div class="notif-item" data-msc="${esc(n.mscId)}">
      <div>
        <div><b>⇄ Transfer proposed for ${esc(n.mscId)}</b> <span class="muted small">· ${fmtDate(n.at)}${n.demo ? ' · demo MSC' : ''}</span></div>
        <div class="small" style="margin:2px 0 6px"><i>${esc(n.title)}</i></div>
        <div class="small">The Editor${n.by ? ` (${esc(n.by)})` : ''} proposes to transfer your MSC from <b>${esc(n.fromName)}</b> to <b>${esc(n.toName)}</b>.</div>
        ${n.summary ? `<div class="alert info small" style="margin:6px 0 0">${esc(n.summary)}</div>` : ''}
        <div class="muted small" style="margin-top:6px">Approve: the MSC moves to ${esc(n.toName)} and continues with its Editors and Reviewers. Reject: the cycle ends for this MSC and its status becomes Transfer-Rejected.</div>
        <label class="small" for="nc-${esc(n.mscId)}" style="margin-top:6px">Comment to the Editor (optional)</label>
        <input type="text" id="nc-${esc(n.mscId)}" maxlength="500" placeholder="Optional comment">
        <div class="alert error small hidden" data-err></div>
      </div>
      <div class="notif-actions">
        <button type="button" class="success" data-approve="1">✓ Approve transfer</button>
        <button type="button" class="danger-btn" data-approve="0">✕ Reject transfer</button>
        <div class="alert warn small hidden" data-confirm></div>
      </div>
    </div>`).join('');
    el.querySelectorAll('.notif-item').forEach(item => {
      const id = item.dataset.msc;
      const n = list.find(x => x.mscId === id);
      const confirmBox = item.querySelector('[data-confirm]');
      item.querySelectorAll('[data-approve]').forEach(b => b.addEventListener('click', () => {
        const approve = b.dataset.approve === '1';
        confirmBox.innerHTML = `${approve ? `Approve the transfer to <b>${esc(n.toName)}</b>?` : 'Reject the transfer? <b>This ends the cycle for the MSC</b> (Transfer-Rejected).'}
          <div class="row" style="justify-content:flex-end;margin-top:6px"><button type="button" class="small secondary" data-no>Cancel</button><button type="button" class="small ${approve ? 'success' : 'danger-btn'}" data-yes>Yes</button></div>`;
        confirmBox.classList.remove('hidden');
        confirmBox.querySelector('[data-no]').addEventListener('click', () => confirmBox.classList.add('hidden'));
        confirmBox.querySelector('[data-yes]').addEventListener('click', async ev => {
          ev.target.disabled = true;
          try {
            await api(`/api/author/mscs/${encodeURIComponent(id)}/transfer-response`, { method: 'POST', body: { approve, comment: document.getElementById(`nc-${id}`).value } });
            toast(approve ? `✓ Transfer approved: ${id} moves to ${n.toName}` : `✕ Transfer rejected: ${id} is closed (Transfer-Rejected)`, 4500);
            loadNotifs(); loadSubs();
          } catch (ex) {
            const e = item.querySelector('[data-err]'); e.textContent = ex.message; e.classList.remove('hidden');
            ev.target.disabled = false;
          }
        });
      }));
    });
  }

  document.getElementById('refreshSubs').addEventListener('click', () => { loadSubs(); loadNotifs(); });
  loadSubs();
  loadNotifs();
})();
