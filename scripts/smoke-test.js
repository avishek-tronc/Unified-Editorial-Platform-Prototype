'use strict';
/**
 * End-to-end API smoke test. Starts the app on a random port with a
 * temporary data directory and walks through the author and editor flows.
 * Usage: npm test
 */
const fs = require('fs');
const os = require('os');
const path = require('path');
const assert = require('assert');

process.env.UEP_DATA_DIR = fs.mkdtempSync(path.join(os.tmpdir(), 'uep-test-'));
const { app, init } = require('../server');

const samples = path.join(__dirname, '..', 'samples');

(async () => {
  await init();
  const server = app.listen(0);
  const base = `http://127.0.0.1:${server.address().port}`;
  let cookie = '';
  let device = ''; // IA-02: browser device ID (UUID v4) sent as X-UEP-Device
  const call = async (method, url, body, isForm) => {
    const res = await fetch(base + url, {
      method,
      headers: { cookie, ...(device ? { 'X-UEP-Device': device } : {}), ...(body && !isForm ? { 'Content-Type': 'application/json' } : {}) },
      body: body ? (isForm ? body : JSON.stringify(body)) : undefined,
      redirect: 'manual'
    });
    const set = res.headers.get('set-cookie');
    if (set) cookie = set.split(';')[0];
    const ct = res.headers.get('content-type') || '';
    return { status: res.status, body: ct.includes('json') ? await res.json() : await res.arrayBuffer() };
  };
  const upload = (file, journalId, mscId) => {
    const fd = new FormData();
    fd.append('journalId', journalId);
    if (mscId) fd.append('mscId', mscId);
    fd.append('msc', new Blob([fs.readFileSync(path.join(samples, file))]), file);
    return call('POST', '/api/author/check', fd, true);
  };
  const step = (name) => console.log(`✓ ${name}`);

  try {
    // login
    assert.strictEqual((await call('POST', '/api/login', { username: 'admin', password: 'x', role: 'Author' })).status, 401);
    assert.strictEqual((await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Author' })).status, 200);
    step('Admin/Admin login (Author) and bad credentials rejected');

    // Documentation tab (every role): use cases, diagrams, release notes
    const docPage = await call('GET', '/documentation');
    assert.strictEqual(docPage.status, 200);
    const ucs = await call('GET', '/api/docs/requirements');
    assert.strictEqual(ucs.body.rows.length, 126, '126 consolidated use cases');
    assert.strictEqual(ucs.body.modules.length, 8);
    for (const d of ['swimlane', 'process-flow']) {
      const svg = await call('GET', `/api/docs/diagram/${d}`);
      assert.strictEqual(svg.status, 200);
      assert.ok(Buffer.from(svg.body).toString('utf8', 0, 200).includes('<svg'), `${d} is an SVG`);
    }
    assert.strictEqual((await call('GET', '/api/docs/diagram/nope')).status, 404);
    const relNotes = await call('GET', '/api/docs/release-notes');
    assert.ok(relNotes.body.entries.length >= 40 && relNotes.body.entries.every(e => /^\d{4}-\d{2}-\d{2}$/.test(e.date) && ['Major', 'Minor', 'Patch'].includes(e.magnitude) && e.change));
    step(`Documentation: ${ucs.body.rows.length} use cases, swimlane + process flow diagrams, ${relNotes.body.entries.length} release notes`);

    // template
    const tpl = await call('GET', '/api/template/JACS');
    assert.strictEqual(tpl.status, 200);
    assert.ok(tpl.body.byteLength > 5000);
    step('JACS MSC template download');

    // invalid format
    const fd = new FormData();
    fd.append('journalId', 'JACS');
    fd.append('msc', new Blob(['hello']), 'paper.pdf');
    const bad = await call('POST', '/api/author/check', fd, true);
    assert.strictEqual(bad.body.report.valid, false);
    step('Non-.docx upload rejected with remediation');

    // MSC download as XML / JSON (UEP MSC Exchange 1.0)
    const pfd = new FormData();
    pfd.append('msc', new Blob([fs.readFileSync(path.join(__dirname, '..', 'samples', 'sample-msc-graph-JACS.docx'))]), 'sample-msc-graph-JACS.docx');
    const pv = await call('POST', '/api/author/preview', pfd, true);
    assert.strictEqual(pv.status, 200);
    assert.ok(/^[0-9a-f]{24}$/.test(pv.body.exportId), 'preview returns an export id');
    const ej = await call('GET', `/api/author/export/${pv.body.exportId}/json`);
    assert.strictEqual(ej.status, 200);
    const ex = ej.body;
    assert.strictEqual(ex.schema.version, '1.0');
    assert.ok(/Photoinduced Copper/.test(ex.front.title) && ex.front.authors.length === 4);
    const blocks = ex.body.sections.flatMap(s => s.blocks);
    const figs = blocks.filter(b => b.type === 'figure');
    assert.strictEqual(figs.length, 2, 'two image figures');
    assert.ok(figs.every(f => f.label && f.caption && f.image.mediaType === 'image/png' && f.image.data.length > 100 && f.image.width > 0), 'figures carry caption + base64 image');
    const tbl = blocks.find(b => b.type === 'table');
    assert.ok(tbl && tbl.label === 'Table 1' && tbl.rowCount === 6 && tbl.rows[0].cells[0].header, 'table rows, cells and header');
    const graph = blocks.find(b => b.type === 'graph');
    assert.ok(graph && graph.chartType === 'column' && graph.series.length === 2 && graph.series[0].points[3].value === 94, 'native graph with series data');
    assert.ok(ex.equations.length === 1 && ex.equations[0].latex, 'equation exported with LaTeX');
    assert.ok(ex.references.length >= 10, 'references exported');
    const ex2 = await call('GET', `/api/author/export/${pv.body.exportId}/xml`);
    assert.strictEqual(ex2.status, 200);
    const xml = Buffer.from(ex2.body).toString('utf8');
    assert.ok(xml.startsWith('<?xml') && /<msc xmlns="urn:uep:msc-exchange:1.0"/.test(xml) && /<graph id="G1" chart-type="column"/.test(xml) && (xml.match(/<figure /g) || []).length === 2 && /<table id="T1"/.test(xml));
    try { // optional: validate against the published schemas (dev dependencies / xmllint)
      const Ajv = require('ajv/dist/2020').default;
      const ajv = new Ajv({ strictRequired: false, strictTypes: false, allowUnionTypes: true });
      require('ajv-formats')(ajv);
      const valid = ajv.compile(require('../public/schemas/uep-msc-1.0.schema.json'));
      assert.ok(valid(ex), `JSON export matches the JSON Schema: ${JSON.stringify(valid.errors)}`);
    } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; }
    assert.strictEqual((await call('GET', `/api/author/export/${pv.body.exportId}/pdf`)).status, 400);
    assert.strictEqual((await call('GET', '/api/author/export/0123456789abcdef01234567/json')).status, 404);
    step(`MSC download as JSON and XML: ${figs.length} figures, 1 table, 1 graph, ${ex.equations.length} equation, ${ex.references.length} references`);

    // failing MSC
    const fail = await upload('sample-msc-fail.docx', 'JACS');
    assert.strictEqual(fail.body.report.passed, false);
    assert.ok(fail.body.report.score <= 6);
    assert.strictEqual((await call('POST', '/api/author/submit', { checkId: fail.body.checkId })).status, 422);
    const fv = fail.body.report.validation;
    assert.strictEqual(fv.results.length, 23, '23 integrity clauses evaluated');
    assert.deepStrictEqual(fv.results.map(r => r.id), Array.from({ length: 23 }, (_, i) => `I-${String(i + 1).padStart(2, '0')}`));
    assert.ok(fv.results.every(r => r.useCase >= 32 && r.useCase <= 40), 'every clause maps to a consolidated use case (UEP-UC-32 … 40)');
    assert.ok(fv.results.filter(r => ['I-14', 'I-15', 'I-16', 'I-23'].includes(r.id)).every(r => r.blinded && !/Prof\.|Dr\./.test(r.evidence.join(' '))), 'author view is blinded to reviewers (UC-30)');
    for (const id of ['I-03', 'I-07', 'I-11', 'I-17', 'I-18', 'I-19']) assert.strictEqual(fv.results.find(r => r.id === id).status, 'fail', `${id} fails on the weak sample`);
    assert.ok(fv.results.every(r => r.evidence.length), 'every clause carries evidence');
    assert.strictEqual(fv.areas.length, 9);
    // Clause set v2 parameters (consolidated use cases UC-36, UC-37, UC-32)
    assert.strictEqual(fv.results.find(r => r.id === 'I-09').status, 'flag', 'repeated reference + malformed DOI flagged (UC-37)');
    assert.ok(/Python script/.test(fv.results.find(r => r.id === 'I-10').evidence.join(' ')), 'custom code without availability recorded (UC-36)');
    assert.strictEqual(fv.results.find(r => r.id === 'I-22').status, 'fail', '112% yield is a fabrication indicator (UC-36)');
    const ring = require('../src/clauses').evaluateClauses(fail.body.report.evidence, { reviewerMode: 'assigned', reviewers: [], reciprocal: [{ text: 'reviewer X is an author of MSC-1, which is reviewed by Y' }] });
    assert.strictEqual(ring.results.find(r => r.id === 'I-23').status, 'flag', 'reciprocal reviewing flagged (UC-32)');
    step(`Weak MSC fails (score ${fail.body.report.score}; ${fv.counts.fail} clauses failed, ${fv.counts.flag} flagged) and cannot be submitted`);

    // passing MSC
    const pass = await upload('sample-msc-pass-JACS.docx', 'JACS');
    assert.strictEqual(pass.body.report.passed, true);
    const sub = await call('POST', '/api/author/submit', { checkId: pass.body.checkId });
    assert.strictEqual(sub.status, 200);
    const mscId = sub.body.mscId;
    assert.strictEqual(pass.body.report.validation.counts.fail, 0, 'good sample fails no clause');
    step(`Good MSC passes (score ${pass.body.report.score}, ${pass.body.report.validation.counts.pass}/23 clauses pass) and is submitted as ${mscId}`);

    // author cannot reach editor API
    assert.strictEqual((await call('GET', '/api/editor/mscs')).status, 403);

    // editor
    await call('POST', '/api/logout');
    assert.strictEqual((await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Editor' })).status, 200);
    const dash = await call('GET', '/api/editor/mscs');
    const jl = (await call('GET', '/api/journals')).body;
    assert.ok(jl.find(j => j.id === 'JACS').acronym === 'JACS' && jl.every(j => j.acronym), 'journal acronyms');
    assert.ok(dash.body.mscs.every(m => m.journalAcronym), 'dashboard rows carry the journal acronym');
    const row = dash.body.mscs.find(m => m.id === mscId);
    assert.ok(row && row.reviewStatus === 'Open' && row.elapsedBand === 'green');
    step(`Dashboard lists ${dash.body.mscs.length} MSCs including the new one`);

    assert.strictEqual((await call('GET', `/api/editor/mscs/${mscId}/feedback`)).status, 409, 'no reviewer feedback until a reviewer is assigned');
    assert.strictEqual(row.canReview, false);
    step('Review & annotate blocked until a reviewer is assigned');

    const revs = await call('GET', `/api/editor/mscs/${mscId}/reviewers`);
    const pick = revs.body.reviewers.find(r => r.recommended);
    assert.ok(pick);
    assert.ok(revs.body.reviewers.every(r => /@/.test(r.email)), 'every reviewer has an e-mail address');
    const inv = await call('POST', `/api/editor/mscs/${mscId}/assign`, { reviewerId: pick.id });
    assert.strictEqual(inv.status, 200);
    assert.ok(inv.body.email.to.includes(pick.email) && inv.body.email.link.includes('/invite/'));
    assert.strictEqual(inv.body.row.invitationStatus, 'Pending');
    assert.strictEqual(inv.body.row.canReview, false);
    const unavailable = revs.body.reviewers.find(r => !r.available);
    if (unavailable) assert.strictEqual((await call('POST', `/api/editor/mscs/${mscId}/assign`, { reviewerId: unavailable.id })).status, 409);
    step(`Reviewer selected with e-mail (${pick.name} <${pick.email}>) and invitation e-mail sent`);

    assert.strictEqual((await call('POST', `/api/mscs/${mscId}/start`)).status, 403, 'only the reviewer starts the review');
    assert.strictEqual((await call('POST', `/api/mscs/${mscId}/decision`, { type: 'Accept', summary: 'x' })).status, 409, 'Accept needs the reviewer feedback');
    const token = inv.body.email.link.split('/invite/')[1];
    const saved = cookie; cookie = ''; // the reviewer opens the link without logging in
    const view = await call('GET', `/api/invitations/${token}`);
    assert.strictEqual(view.body.status, 'Pending');
    assert.strictEqual(view.body.msc.id, mscId);
    assert.strictEqual((await call('GET', '/api/invitations/' + 'f'.repeat(36))).status, 404);
    const acc = await call('POST', `/api/invitations/${token}/respond`, { accept: true });
    assert.strictEqual(acc.body.status, 'Accepted');
    assert.strictEqual((await call('POST', `/api/invitations/${token}/respond`, { accept: false })).status, 409);
    cookie = saved;
    assert.strictEqual((await call('GET', `/api/editor/mscs/${mscId}/invitation`)).body.status, 'Accepted');
    const refreshed = await call('GET', `/api/editor/mscs/${mscId}`);
    assert.strictEqual(refreshed.body.invitationStatus, 'Accepted', 'refresh icon endpoint reports the accepted invitation');
    assert.ok(refreshed.body.canReview);
    step('Review blocked until the reviewer accepts the invitation link (no login needed)');

    const other = dash.body.mscs.find(m => m.reviewStatus === 'Open' && !m.assignedReviewerId && m.id !== mscId);
    const orevs = await call('GET', `/api/editor/mscs/${other.id}/reviewers`);
    const inv2 = await call('POST', `/api/editor/mscs/${other.id}/assign`, { reviewerId: orevs.body.reviewers.find(r => r.available).id });
    const resend = await call('POST', `/api/editor/mscs/${other.id}/assign`, { reviewerId: inv2.body.row.assignedReviewerId });
    assert.strictEqual(resend.status, 200);
    assert.strictEqual((await call('GET', `/api/invitations/${inv2.body.email.link.split('/invite/')[1]}`)).status, 404, 'a re-sent invitation replaces the old link');
    const dec2 = await call('POST', `/api/invitations/${resend.body.email.link.split('/invite/')[1]}/respond`, { accept: false });
    assert.strictEqual(dec2.body.status, 'Declined');
    const otherRow = (await call('GET', '/api/editor/mscs')).body.mscs.find(m => m.id === other.id);
    assert.strictEqual(otherRow.assignedReviewerId, null);
    step('Re-sent invitation replaces the old link; declining frees the MSC for another reviewer');

    // The reviewer annotates; the editor can't annotate or start the review
    const editorCookie = cookie;
    assert.strictEqual((await call('POST', `/api/mscs/${mscId}/annotations`, { type: 'comment', quote: 'aryl chlorides', comment: 'x' })).status, 403, 'editors do not annotate');
    cookie = '';
    await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Reviewer', reviewerId: pick.id });
    const started = await call('POST', `/api/mscs/${mscId}/start`);
    assert.strictEqual(started.body.reviewStatus, 'In Progress');
    assert.strictEqual((await call('POST', `/api/mscs/${mscId}/decision`, { type: 'Accept', summary: 'x' })).status, 403, 'reviewers take no decision');
    const ann = await call('POST', `/api/mscs/${mscId}/annotations`, { type: 'comment', quote: 'aryl chlorides', comment: 'Define scope.' });
    assert.strictEqual(ann.status, 200);
    const hl = await call('POST', `/api/mscs/${mscId}/annotations`, { type: 'highlight', quote: 'copper', color: 'green' });
    assert.strictEqual(hl.body.color, 'green');
    assert.strictEqual((await call('PUT', `/api/mscs/${mscId}/annotations/${hl.body.id}`, { color: 'purple' })).body.color, 'purple');
    assert.strictEqual((await call('PUT', `/api/mscs/${mscId}/annotations/${hl.body.id}`, { color: 'black' })).status, 400);
    await call('POST', `/api/mscs/${mscId}/progress`, { percent: 60 });
    const ul = await call('POST', `/api/mscs/${mscId}/annotations`, { type: 'underline', quote: 'copper' });
    assert.strictEqual(ul.status, 200);
    const fbSave = await call('PUT', `/api/mscs/${mscId}/feedback`, { generalFeedback: 'Solid study; see notes.' });
    assert.ok(fbSave.body.savedAt, 'general feedback auto-save returns the save time');
    let rowNow = (await call('GET', `/api/editor/mscs/${mscId}`)).body;
    assert.strictEqual(rowNow.feedbackSubmitted, false);
    assert.strictEqual(rowNow.decisionPending, false);
    const fbSub = await call('POST', `/api/mscs/${mscId}/submit-feedback`);
    assert.strictEqual(fbSub.status, 200);
    assert.strictEqual(fbSub.body.reviewStatus, 'In Progress', 'submitted feedback keeps the MSC In Progress until the editor decides');
    assert.strictEqual(fbSub.body.decisionPending, true);
    assert.strictEqual((await call('POST', `/api/mscs/${mscId}/annotations`, { type: 'highlight', quote: 'copper' })).status, 409, 'feedback is read-only once submitted');
    assert.strictEqual((await call('POST', `/api/mscs/${mscId}/submit-feedback`)).status, 409);
    cookie = editorCookie;
    const fbView = await call('GET', `/api/editor/mscs/${mscId}/feedback`);
    assert.strictEqual(fbView.status, 200);
    assert.strictEqual(fbView.body.highlights.length, 1);
    assert.strictEqual(fbView.body.underlines.length, 1);
    assert.ok(fbView.body.notes.length >= 1 && fbView.body.generalFeedback);
    const openRow = dash.body.mscs.find(m => !m.assignedReviewerId && m.reviewStatus === 'Open' && m.id !== mscId && !m.transferPending);
    if (openRow) assert.strictEqual((await call('GET', `/api/editor/mscs/${openRow.id}/feedback`)).status, 409, 'feedback control disabled without reviewer');
    step('Reviewer annotates (highlight, note, underline), feedback auto-saved and submitted; editor sees the consolidated feedback');

    const an = await call('GET', `/api/mscs/${mscId}/analysis`);
    assert.strictEqual(an.status, 200);
    assert.ok(an.body.summary.blocks.length >= 2, 'summary has sections');
    const reviewMsc = (await call('GET', `/api/mscs/${mscId}`)).body;
    assert.strictEqual(an.body.integrity.score, reviewMsc.integrity.score, 'reviewer integrity score matches the Author upload check');
    assert.strictEqual(an.body.integrity.passed, an.body.integrity.score > 6);
    assert.strictEqual(an.body.integrity.results.length, 23, 'dashboard/review modal shows the 23-clause breakdown');
    assert.strictEqual(reviewMsc.integrity.validation.results.length, 23, 'review page payload carries the clause breakdown');
    assert.ok(!reviewMsc.integrity.evidence, 'raw evidence is not sent to the browser');
    assert.strictEqual(an.body.fitment.journal.id, reviewMsc.journalId);
    assert.strictEqual(an.body.fitment.index, reviewMsc.fitmentIndex);
    step(`MSC analysis: summary, integrity ${an.body.integrity.score}/10 (same rules), fitment ${an.body.fitment.index}% with ${an.body.fitment.journal.shortName}`);

    assert.strictEqual((await call('POST', `/api/mscs/${mscId}/decision`, { type: 'Accept', alternateJournalId: 'ORGLETT', summary: 'x' })).status, 400);
    const dec = await call('POST', `/api/mscs/${mscId}/decision`, { type: 'Revise', revisionType: 'Minor', summary: 'Please address comments.' });
    assert.strictEqual(dec.body.reviewStatus, 'Complete');
    assert.strictEqual(dec.body.feedbackStatus, 'In Progress');
    assert.strictEqual((await call('POST', `/api/mscs/${mscId}/decision`, { type: 'Reject', summary: 'x' })).status, 409, 'one decision per review');
    assert.strictEqual((await call('POST', `/api/mscs/${mscId}/decision`, { type: 'Transfer', alternateJournalId: 'ORGLETT', summary: 'x' })).status, 400, 'Transfer is not a final decision');
    step('Editor decides on the reviewer feedback (Revise); final decisions are Accept, Reject, Revise, Assign to PE; decision completes the review');

    // author revision
    await call('POST', '/api/logout');
    await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Author' });
    const mine = await call('GET', '/api/author/submissions');
    assert.ok(mine.body.find(m => m.id === mscId).canRevise);
    const rev = await upload('sample-msc-pass-JACS.docx', 'JACS', mscId);
    assert.strictEqual(rev.body.report.passed, true, 'revision should not be flagged as plagiarising its own earlier version');
    const rsub = await call('POST', '/api/author/submit', { checkId: rev.body.checkId });
    assert.strictEqual(rsub.body.revision, true);
    const after = (await call('GET', '/api/author/submissions')).body.find(m => m.id === mscId);
    assert.strictEqual(after.revisions, 1);
    assert.strictEqual(after.reviewStatus, 'Open');
    assert.strictEqual(after.feedbackStatus, 'Complete');
    step('Author re-submits revision; MSC back to Open with revisions = 1');

    // transfer
    await call('POST', '/api/logout');
    await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Editor' });
    const prop = await call('POST', `/api/editor/mscs/${mscId}/transfer`, { journalId: 'ORGLETT', summary: 'Better suited to Org. Lett.' });
    assert.strictEqual(prop.status, 200);
    assert.strictEqual(prop.body.journalId, 'JACS', 'a proposed transfer waits for the author before the MSC moves');
    assert.strictEqual(prop.body.transferPending.to, 'ORGLETT');
    assert.strictEqual((await call('POST', `/api/editor/mscs/${mscId}/transfer`, { journalId: 'ORGLETT', summary: 'again' })).status, 409, 'one transfer proposal at a time');
    assert.strictEqual((await call('POST', `/api/editor/mscs/${mscId}/reject`, { reasons: ['Integrity check'], summary: 'x' })).status, 409, 'no rejection while the author decides on the transfer');
    // the author is notified and approves
    await call('POST', '/api/logout');
    await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Author' });
    const notes = await call('GET', '/api/author/notifications');
    assert.ok(notes.body.some(n => n.mscId === mscId && n.to === 'ORGLETT'), 'author is notified of the transfer');
    assert.ok(notes.body.some(n => n.demo), 'demo transfer proposal awaiting the author');
    assert.strictEqual((await call('POST', `/api/author/mscs/${mscId}/transfer-response`, {})).status, 400);
    const appr = await call('POST', `/api/author/mscs/${mscId}/transfer-response`, { approve: true });
    assert.strictEqual(appr.body.status, 'Approved');
    assert.strictEqual(appr.body.msc.journalId, 'ORGLETT');
    assert.strictEqual((await call('POST', `/api/author/mscs/${mscId}/transfer-response`, { approve: true })).status, 409);
    await call('POST', '/api/logout');
    await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Editor' });
    const tr = await call('GET', `/api/mscs/${mscId}`);
    assert.strictEqual(tr.body.finalDecision, null, 'Transfer is not a final decision');
    assert.strictEqual(tr.body.reviewStatus, 'Open', 'Transfer does not complete the MSC');
    assert.strictEqual(tr.body.journalId, 'ORGLETT', 'the MSC moves to the new journal');
    assert.strictEqual(tr.body.transferredTo, 'ORGLETT');
    assert.strictEqual(tr.body.transferredFrom, 'JACS');
    assert.ok(tr.body.transferred && !tr.body.transferPending);
    assert.ok(tr.body.transferStage, 'transfer records the workflow stage');
    if (openRow) {
      const early = await call('POST', `/api/editor/mscs/${openRow.id}/transfer`, { journalId: openRow.journalId === 'ORGLETT' ? 'JACS' : 'ORGLETT', summary: 'Out of scope; better suited elsewhere.' });
      assert.strictEqual(early.status, 200, 'transfer allowed before reviewer assignment');
      assert.strictEqual(early.body.transferPending.stage, 'Before reviewer assignment');
      assert.strictEqual(early.body.reviewStatus, 'Open');
      assert.strictEqual((await call('POST', `/api/mscs/${openRow.id}/decision`, { type: 'Reject', summary: 'x' })).status, 409, 'no final decision while the transfer awaits the author');
      // the author rejects: end of the cycle, status Transfer-Rejected
      const edCookie = cookie;
      cookie = '';
      await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Author' });
      const rj = await call('POST', `/api/author/mscs/${openRow.id}/transfer-response`, { approve: false, comment: 'We prefer to stay with this journal.' });
      assert.strictEqual(rj.body.status, 'Rejected');
      cookie = edCookie;
      const closed = (await call('GET', `/api/mscs/${openRow.id}`)).body;
      assert.strictEqual(closed.statusLabel, 'Transfer-Rejected');
      assert.strictEqual(closed.finalDecision, 'Transfer-Rejected');
      assert.strictEqual(closed.reviewStatus, 'Complete', 'end of the cycle');
      assert.strictEqual(closed.journalId, openRow.journalId, 'the MSC does not move');
      assert.strictEqual((await call('POST', `/api/editor/mscs/${openRow.id}/transfer`, { journalId: 'JACS', summary: 'x' })).status, 409);
    }
    // final rejection from the Check Fitment modal (MSC validation / integrity check)
    const rjRow = (await call('GET', '/api/editor/mscs')).body.mscs.find(m => m.reviewStatus !== 'Complete' && !m.transferPending && !m.feedbackSubmitted);
    assert.strictEqual((await call('POST', `/api/editor/mscs/${rjRow.id}/reject`, { reasons: [], summary: 'x' })).status, 400);
    assert.strictEqual((await call('POST', `/api/editor/mscs/${rjRow.id}/reject`, { reasons: ['Integrity check'] })).status, 400);
    const sr = await call('POST', `/api/editor/mscs/${rjRow.id}/reject`, { reasons: ['MSC validation', 'Integrity check'], summary: 'The integrity check raised critical issues.' });
    assert.strictEqual(sr.status, 200);
    assert.strictEqual(sr.body.finalDecision, 'Reject');
    assert.strictEqual(sr.body.reviewStatus, 'Complete', 'rejection is final');
    assert.ok(sr.body.screeningReject);
    assert.strictEqual((await call('POST', `/api/editor/mscs/${rjRow.id}/reject`, { reasons: ['Integrity check'], summary: 'x' })).status, 409);
    step('Check Fitment: final Reject on the MSC validation / integrity check; transfer needs the author: approve moves the MSC, reject ends it as Transfer-Rejected');
    // feedback retained across the revision; audit trail + versions
    const hist = await call('GET', `/api/editor/mscs/${mscId}/history`);
    assert.strictEqual(hist.status, 200);
    assert.strictEqual(hist.body.versions.length, 2, 'both MSC versions are kept');
    assert.strictEqual(hist.body.rounds.length, 1, 'the reviewer feedback on version 1 is retained after the revision');
    assert.ok(hist.body.rounds[0].annotations.length >= 3 && hist.body.rounds[0].generalFeedback);
    assert.ok(hist.body.events.some(e => e.kind === 'transfer') && hist.body.events.some(e => e.kind === 'decision') && hist.body.events.filter(e => e.kind === 'version').length === 2);
    assert.ok(hist.body.audit.some(e => e.event === 'msc.transferred') && hist.body.audit.some(e => e.event === 'msc.transfer.proposed'), 'audit log entries for the MSC');
    assert.strictEqual((await call('GET', `/review/${mscId}`)).status, 302, 'editors cannot open the review & feedback page');
    const dirJ = (await call('GET', '/api/editors/directory?journal=ORGLETT')).body;
    assert.ok(dirJ.editors.length > 0 && dirJ.editors.every(e => ['open', 'inProgress', 'completed'].every(k => e.msc[k].every(m => m.journalId === 'ORGLETT'))), 'directory filtered by journal');
    step('Transfer (separate action) before reviewer assignment and after the review; feedback kept across versions; MSC history and audit trail; Editorial Team journal filter');

    const inProg = (await call('GET', '/api/editor/mscs')).body.mscs.find(m => m.decisionPending && !(m.pio && m.pio.restrictedAccept));
    assert.ok(inProg, 'demo data has reviews completed and awaiting the editor decision');
    assert.strictEqual((await call('POST', `/api/mscs/${inProg.id}/decision`, { type: 'Assign to PE', summary: 'Ready for production.' })).status, 400);
    const pe = await call('POST', `/api/mscs/${inProg.id}/decision`, { type: 'Assign to PE', publishingEditorId: 'PE-1', summary: 'Ready for production.' });
    assert.strictEqual(pe.body.finalDecision, 'Assign to PE');
    assert.strictEqual(pe.body.publishingEditor, 'Margaret Ellis');
    step('Assign to PE decision requires and records a Publishing Editor');

    // usage metrics & audit trail
    assert.strictEqual((await call('POST', '/api/track/page', { path: '/dashboard', title: 'MSC Dashboard' })).body.ok, true);
    assert.strictEqual((await call('POST', '/api/track/heartbeat')).body.ok, true);
    await call('POST', '/api/track/page', { path: `/review/${mscId}`, title: 'Review' });
    const met = await call('GET', '/api/metrics');
    assert.ok(met.body.kpis.sessions >= 4 && met.body.kpis.pageViews >= 2);
    const me = met.body.sessions.find(x => x.id === met.body.currentSessionId);
    assert.ok(me && me.active && me.ip && me.os && me.footprint && me.location && me.pages.length === 2);
    assert.ok(met.body.pages.find(p => p.path === '/review/:id'));
    const aud = await call('GET', '/api/metrics/audit');
    for (const ev of ['login', 'login.failed', 'logout', 'page.view', 'invitation.sent', 'invitation.accepted', 'invitation.declined', 'review.started', 'review.decision', 'msc.submitted']) {
      assert.ok(aud.body.events.includes(ev), `audit trail records ${ev}`);
    }
    const csv = await call('GET', '/api/metrics/export/audit');
    assert.strictEqual(csv.status, 200);
    assert.ok(Buffer.from(csv.body).toString().startsWith('at,event,user'));
    step(`Usage metrics: sessions, IP, OS, footprint, pages and ${aud.body.total} audit events recorded`);

    // reviewer view: own login, only assigned MSCs, same review flow
    const profiles = (await call('GET', '/api/login/reviewers')).body;
    assert.ok(profiles.length > 1 && profiles[0].id);
    await call('POST', '/api/logout');
    const rvLogin = await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Reviewer', reviewerId: profiles[0].id });
    assert.strictEqual(rvLogin.body.redirect, '/dashboard');
    assert.strictEqual((await call('GET', '/api/me')).body.reviewerId, profiles[0].id);
    const rvDash = (await call('GET', '/api/editor/mscs')).body;
    assert.ok(rvDash.mscs.length > 0 && rvDash.mscs.every(m => m.assignedReviewerId === profiles[0].id));
    const notMine = (await call('GET', '/api/editor/mscs')).body.mscs.length;
    assert.ok(notMine === profiles[0].assigned);
    const mineActive = rvDash.mscs.find(m => m.canReview && !m.feedbackSubmitted);
    if (mineActive) {
      assert.strictEqual((await call('GET', `/api/mscs/${mineActive.id}`)).status, 200);
      const an = await call('GET', `/api/mscs/${mineActive.id}/analysis`);
      assert.ok(an.body.integrity && an.body.fitment && an.body.summary);
      assert.strictEqual((await call('PUT', `/api/mscs/${mineActive.id}/feedback`, { generalFeedback: 'Point A', append: true })).status, 200);
    }
    assert.strictEqual((await call('GET', `/api/mscs/${mscId}`)).status, 404, 'reviewer cannot open an MSC assigned to someone else');
    assert.strictEqual((await call('GET', `/api/editor/mscs/${mscId}/reviewers`)).status, 403, 'reviewer cannot assign reviewers');
    step(`Reviewer login (${profiles[0].name}) sees only their ${rvDash.mscs.length} assigned MSCs and can review them`);

    // Outline Tool (private notes): reviewer only
    const ol = await call('GET', '/outline');
    assert.strictEqual(ol.status, 200, 'reviewer can open the Outline Tool');
    assert.strictEqual((await call('GET', '/vendor/katex/katex.min.js')).status, 200, 'equation renderer is served');
    assert.strictEqual((await call('GET', '/vendor/jspdf/jspdf.umd.min.js')).status, 200, 'PDF export library is served');
    assert.strictEqual((await call('GET', '/vendor/html2canvas/html2canvas.min.js')).status, 200, 'PDF page capture library is served');
    assert.strictEqual((await call('GET', '/js/math-paste.js')).status, 200, 'equation paste converter is served');
    for (const bad of ['http://127.0.0.1:1/x.png', 'http://169.254.169.254/latest', 'http://[::1]/x', 'file:///etc/passwd', 'not a url']) {
      assert.strictEqual((await call('GET', `/api/outline/image?url=${encodeURIComponent(bad)}`)).status, 400, `image fetch refuses ${bad}`);
    }
    await call('POST', '/api/logout');
    await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Editor' });
    assert.strictEqual((await call('GET', '/outline')).status, 302, 'editor is redirected away from the Outline Tool');
    assert.strictEqual((await call('GET', '/api/outline/image?url=https%3A%2F%2Fexample.com%2Fa.png')).status, 403, 'editor cannot use the image fetch');
    await call('POST', '/api/logout');
    await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Author' });
    assert.strictEqual((await call('GET', '/outline')).status, 302, 'author is redirected away from the Outline Tool');
    step('Outline Tool notes page is open to reviewers only');

    // Editorial Team directory: editor only
    assert.strictEqual((await call('GET', '/editors')).status, 302, 'author is redirected away from the Editorial Team');
    assert.strictEqual((await call('GET', '/api/editors/directory')).status, 403, 'author cannot read the editor directory');
    await call('POST', '/api/logout');
    await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Reviewer', reviewerId: profiles[0].id });
    assert.strictEqual((await call('GET', '/editors')).status, 302, 'reviewer is redirected away from the Editorial Team');
    assert.strictEqual((await call('GET', '/api/editors/directory')).status, 403, 'reviewer cannot read the editor directory');
    await call('POST', '/api/logout');
    await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Editor' });
    assert.strictEqual((await call('GET', '/editors')).status, 200, 'editor can open the Editorial Team');
    const dir = (await call('GET', '/api/editors/directory')).body;
    assert.ok(dir.editors.length >= 10, 'directory lists the editorial team');
    const names = dir.editors.map(e => e.displayName);
    assert.deepStrictEqual(names, names.slice().sort((a, b) => a.localeCompare(b, undefined, { sensitivity: 'base' })), 'editors are sorted A–Z');
    for (const e of dir.editors) {
      assert.strictEqual(e.counts.received, e.msc.open.length + e.msc.inProgress.length + e.msc.completed.length, `${e.id} buckets add up`);
      assert.strictEqual(Object.values(e.decisions).reduce((s, n) => s + n, 0), e.counts.completed, `${e.id} decisions add up`);
      assert.ok(e.msc.inProgress.every(m => m.reviewStatus === 'In Progress') && e.msc.completed.every(m => m.reviewStatus === 'Complete'), `${e.id} buckets are by status`);
    }
    step(`Editorial Team directory (${dir.editors.length} editors, A–Z) is open to editors only`);

    // ---------- Integrity Office (IA v1: IA-01 … IA-10) ----------
    const login = (role, extra) => call('POST', '/api/login', { username: 'Admin', password: 'Admin', role, ...(extra || {}) });
    await call('POST', '/api/logout');
    assert.strictEqual((await call('GET', '/api/pio/overview')).status, 401);
    await login('Editor');
    assert.strictEqual((await call('GET', '/api/pio/overview')).status, 403, 'editors cannot open the Integrity Office API');
    assert.strictEqual((await call('GET', '/integrity')).status, 302, 'editors are redirected away from the Integrity Office');
    const edRows = (await call('GET', '/api/editor/mscs')).body.mscs;
    await call('POST', '/api/logout');
    const pl = await login('PIO');
    assert.strictEqual(pl.status, 200);
    assert.strictEqual(pl.body.redirect, '/integrity');
    assert.strictEqual((await call('GET', '/integrity')).status, 200);
    let ov = (await call('GET', '/api/pio/overview')).body;
    const quarantined = ov.mscs.filter(m => m.pioState === 'Quarantined');
    assert.ok(quarantined.length >= 2, 'demo quarantine queue');
    assert.ok(quarantined.every(q => !edRows.some(r => r.id === q.id)), 'quarantined MSCs are not on the editor dashboard');
    const restricted = ov.mscs.find(m => m.restrictedAccept);
    assert.ok(restricted, 'demo MSC with Restricted Accept');
    step(`PIO role (IA-01) sees ${quarantined.length} quarantined MSCs hidden from editors (IA-04)`);

    // release one, publisher-reject needs a note
    assert.strictEqual((await call('POST', `/api/pio/mscs/${quarantined[0].id}/publisher-reject`, { note: '' })).status, 400);
    assert.strictEqual((await call('POST', `/api/pio/mscs/${quarantined[0].id}/release`, { note: 'Device match was a shared lab PC.' })).status, 200);

    // watch-list: this test client's device → the next submission is quarantined (IA-02)
    device = '3b2f1c4d-8e9a-4b7c-9d1e-2f3a4b5c6d7e';
    assert.strictEqual((await call('POST', '/api/pio/watchlist', { kind: 'devices', value: 'not-a-uuid' })).status, 400);
    assert.strictEqual((await call('POST', '/api/pio/watchlist', { kind: 'devices', value: device, reason: 'smoke test' })).status, 200);
    await call('POST', '/api/logout');
    await login('Author');
    const held = await upload('seed/ja6c20962.docx', 'JACS');
    assert.ok(held.body.report.passed, `seed MSC passes (${held.body.report.score})`);
    assert.ok(held.body.screening && held.body.screening.deviceRecorded && held.body.screening.deviceId === device, 'device ID recorded at upload');
    assert.strictEqual(held.body.screening.hold, true, 'author told the MSC will get an integrity review');
    const heldSub = await call('POST', '/api/author/submit', { checkId: held.body.checkId });
    assert.strictEqual(heldSub.body.held, true);
    const heldId = heldSub.body.mscId;
    let ownSubs = (await call('GET', '/api/author/submissions')).body;
    assert.strictEqual(ownSubs.find(m => m.id === heldId).reviewStatus, 'Integrity screening');
    assert.ok(ownSubs.every(m => !m.decision || !('decidedBy' in m.decision)), 'authors never see who reviewed (IA-06)');
    step(`Device ID (UUID v4) recorded; submission from a watch-listed device quarantined as ${heldId} (IA-02, IA-04)`);

    await call('POST', '/api/logout');
    await login('Editor');
    device = '';
    assert.ok(!(await call('GET', '/api/editor/mscs')).body.mscs.some(m => m.id === heldId), 'held MSC not on the dashboard');
    assert.strictEqual((await call('GET', `/api/mscs/${heldId}`)).status, 404, 'held MSC not readable by editors');
    assert.ok((await call('GET', '/api/editor/mscs')).body.mscs.some(m => m.id === quarantined[0].id), 'released MSC is back on the dashboard');
    // Restricted Accept (IA-05)
    const ra = await call('GET', `/api/mscs/${restricted.id}`);
    assert.ok(ra.body.pio.restrictedAccept, 'review payload carries Restricted Accept');
    const raDec = await call('POST', `/api/mscs/${restricted.id}/decision`, { type: 'Accept', summary: 'ok' });
    assert.strictEqual(raDec.status, 409, 'Accept blocked by Restricted Accept');
    assert.strictEqual((await call('POST', `/api/mscs/${restricted.id}/decision`, { type: 'Assign to PE', publishingEditorId: 'PE-1', summary: 'ok' })).status, 409);
    assert.ok(!ra.body.pio.messages.some(x => x.pioOnly), 'PIO-only notes hidden from editors');
    step('Restricted Accept blocks Accept and Assign to PE; PIO-only notes hidden from editors (IA-05, IA-09)');

    // flag + message with a file (IA-09)
    assert.strictEqual((await call('POST', `/api/mscs/${row.id}/pio/flag`, { category: 'Image concern', text: '' })).status, 400);
    const fl = await call('POST', `/api/mscs/${row.id}/pio/flag`, { category: 'Image concern', text: 'Figure 3 looks reused.' });
    assert.strictEqual(fl.status, 200);
    const mfd = new FormData();
    mfd.append('text', 'Attaching the comparison.');
    mfd.append('file', new Blob(['comparison']), 'compare.txt');
    const msg = await call('POST', `/api/mscs/${row.id}/pio/messages`, mfd, true);
    assert.strictEqual(msg.status, 200);
    const fileId = msg.body.messages[msg.body.messages.length - 1].files[0].id;
    assert.strictEqual((await call('GET', `/api/pio/files/${fileId}`)).status, 200);
    step('Editor flags an MSC for PIO review and records a message with a file (IA-09)');

    // COI / sanctions resolution on an MSC that has a signal (IA-07, IA-08)
    let withSignal = null; let sigs = [];
    for (const m of (await call('GET', '/api/editor/mscs')).body.mscs.filter(x => x.integrityFlags && (x.integrityFlags.fail || x.integrityFlags.flag))) {
      const got = (await call('GET', `/api/mscs/${m.id}/pio`)).body.signals;
      if (got.length) { withSignal = m; sigs = got; break; }
    }
    if (sigs.length) {
      assert.strictEqual((await call('POST', `/api/mscs/${withSignal.id}/pio/resolution`, { clauseId: sigs[0].id, decision: 'Escalated', rationale: '' })).status, 400);
      const rs = await call('POST', `/api/mscs/${withSignal.id}/pio/resolution`, { clauseId: sigs[0].id, decision: 'Escalated', rationale: 'Needs PIO view' });
      assert.strictEqual(rs.body.resolutions[sigs[0].id].decision, 'Escalated');
      assert.ok(rs.body.flags.some(f => f.text.startsWith(sigs[0].id)), 'escalation opens a PIO flag');
    }
    step(`Conflict / sanctions signals can be confirmed, dismissed or escalated with a rationale (IA-07, IA-08)${sigs.length ? '' : ' (no signal in data)'}`);

    // PIO: publisher reject, tools, visibility, post-publication, linked, NERDS
    await call('POST', '/api/logout');
    await login('PIO');
    assert.strictEqual((await call('POST', `/api/pio/mscs/${heldId}/publisher-reject`, { note: 'Paper-mill device.' })).status, 200);
    ov = (await call('GET', '/api/pio/overview')).body;
    const accepted = ov.mscs.find(m => m.decisionType === 'Accept' || m.decisionType === 'Assign to PE');
    const run = await call('POST', `/api/pio/mscs/${accepted.id}/run-tools`, { tools: ['ithenticate'] });
    assert.ok(run.body.record.toolRuns.some(t => /final decision/.test(t.trigger)), 'tools run on an MSC with a final decision');
    const re = await call('POST', `/api/pio/mscs/${accepted.id}/reactivate`, { reason: 'Reader report' });
    assert.strictEqual(re.body.row.reviewStatus, 'Open');
    const lk = await call('POST', `/api/pio/mscs/${accepted.id}/linked`, { type: 'Expression of Concern', note: 'pending review' });
    assert.ok(lk.body.record.linked.some(l => l.type === 'Expression of Concern'));
    const tools = ov.config.tools.map(t => (t.id === 'sanctions' ? { id: t.id, visibility: 'pio' } : { id: t.id }));
    assert.strictEqual((await call('PUT', '/api/pio/config', { tools })).status, 200);
    const nerdsCsv = await call('GET', '/api/pio/export/nerds?format=csv');
    assert.strictEqual(nerdsCsv.status, 200);
    assert.ok(Buffer.from(nerdsCsv.body).toString().startsWith('msc_id,'), 'NERDS CSV');
    const note = new FormData(); note.append('text', 'internal'); note.append('pioOnly', 'true');
    await call('POST', `/api/mscs/${row.id}/pio/messages`, note, true);
    step('PIO: Publisher Reject, tools on demand (incl. final decisions), post-publication re-activation, linked EoC, NERDS feed (IA-03, IA-10)');

    await call('POST', '/api/logout');
    await login('Author');
    ownSubs = (await call('GET', '/api/author/submissions')).body;
    assert.ok(ownSubs.find(m => m.id === heldId).decision.publisherReject, 'author sees the Publisher Reject');
    await call('POST', '/api/logout');
    await login('Editor');
    const back = (await call('GET', '/api/editor/mscs')).body.mscs.find(m => m.id === accepted.id);
    assert.ok(back && back.reviewStatus === 'Open' && back.pio.postPublication, 're-activated MSC back in the editor queue');
    const pioAn = await call('GET', `/api/mscs/${row.id}/analysis`);
    assert.ok(pioAn.body.integrity.results.find(r => r.id === 'I-17').restricted, 'PIO-only tool results are restricted for editors');
    assert.ok(!(await call('GET', `/api/mscs/${row.id}/pio`)).body.messages.some(x => x.pioOnly), 'PIO-only note not shown to the editor');
    step('Editors see the re-activated MSC, and PIO-only tool results and notes stay hidden (IA-03, IA-09, IA-10)');

    // Editorial Assistant chatbot: Editors only, answers the six sample questions from live data.
    for (const role of ['Author', 'PIO']) {
      await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role });
      assert.strictEqual((await call('POST', '/api/assistant/ask', { q: 'Which Editor is overloaded?' })).status, 403, `${role} cannot use the assistant`);
      assert.strictEqual((await call('GET', '/api/assistant/kb')).status, 403);
    }
    await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Reviewer', reviewerId: profiles[0].id });
    assert.strictEqual((await call('POST', '/api/assistant/ask', { q: 'hi' })).status, 403, 'Reviewer cannot use the assistant');
    await call('POST', '/api/login', { username: 'Admin', password: 'Admin', role: 'Editor' });
    const kbRes = await call('GET', '/api/assistant/kb');
    assert.strictEqual(kbRes.body.samples.length, 6);
    const samples = {
      "How many MSC's have been received today?": 'received_today',
      'How may are review complete and Review in Progress': 'review_status',
      'What is the current throughput of the system': 'throughput',
      'Which Editor is overloaded': 'overloaded',
      'Which Editor is underloaded': 'underloaded',
      'What is the area of Potential delay in the critical path that needs to be addressed': 'critical_path',
      'who has spare capacity among editors': 'underloaded',
      'where is the bottleneck': 'critical_path'
    };
    for (const [q, intent] of Object.entries(samples)) {
      const r = await call('POST', '/api/assistant/ask', { q, tzOffset: 0 });
      assert.strictEqual(r.status, 200);
      assert.strictEqual(r.body.intent, intent, `"${q}" -> ${r.body.intent}`);
      assert.ok(r.body.text && r.body.title);
    }
    const look = await call('POST', '/api/assistant/ask', { q: `status of ${row.id}` });
    assert.strictEqual(look.body.intent, 'msc_lookup');
    assert.ok(look.body.title.startsWith(row.id));
    step(`Editorial Assistant (Editors only) answers the 6 sample questions from a ${kbRes.body.entries.length}-entry knowledge base; Author, Reviewer and PIO get 403`);

    console.log('\nAll smoke tests passed.');
  } catch (e) {
    console.error('\n✗ Smoke test failed:', e.message);
    process.exitCode = 1;
  } finally {
    server.close();
    fs.rmSync(process.env.UEP_DATA_DIR, { recursive: true, force: true });
  }
})();
