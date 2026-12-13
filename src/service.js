'use strict';

/**
 * Editorial workflow logic shared by the API and the seeding script.
 */
const store = require('./store');
const { getJournal, proposeAlternates, JOURNALS } = require('./journals');
const clauses = require('./clauses');
const pio = require('./pio');

const ACTIVE = s => s !== 'Complete';

// Final decisions. Transfer to another journal is a separate action, not a final decision.
const DECISIONS = ['Accept', 'Reject', 'Revise', 'Assign to PE'];
const { archiveRound } = require('./feedback-rounds');

// Publishing Editors (PE) who take over an MSC on an "Assign to PE" decision.
const PUBLISHING_EDITORS = [
  { id: 'PE-1', name: 'Margaret Ellis', team: 'Production — Organic & Medicinal' },
  { id: 'PE-2', name: 'Tobias Kern', team: 'Production — Materials & Physical' },
  { id: 'PE-3', name: 'Nadia Farouk', team: 'Production — Environmental & Analytical' }
];

function publishingEditors() {
  const db = store.get();
  return db.publishingEditors && db.publishingEditors.length ? db.publishingEditors : PUBLISHING_EDITORS;
}

function peName(id) {
  const pe = publishingEditors().find(p => p.id === id);
  return pe ? pe.name : null;
}

/** Reviewer e-mail (seeded reviewers carry one; otherwise derived for the prototype). */
function reviewerEmail(r) {
  if (!r) return '';
  if (r.email) return r.email;
  const parts = r.name.replace(/^(prof|dr)\.?\s+/i, '').toLowerCase().normalize('NFD').replace(/[^a-z\s]/g, '').trim().split(/\s+/);
  return `${parts[0]}.${parts[parts.length - 1]}@reviewers.example`;
}

/**
 * Reviewer invitation state for an MSC: null (no reviewer), Pending, Accepted
 * or Declined. Records assigned before invitations existed count as Accepted.
 */
function invitationStatus(m) {
  if (!m.assignedReviewer) return null;
  return m.invitation ? m.invitation.status : 'Accepted';
}

/** Review & annotate is allowed only for open/in-progress MSCs whose reviewer accepted the invitation. */
function canReview(m) {
  return ACTIVE(m.reviewStatus) && !!m.assignedReviewer && invitationStatus(m) === 'Accepted';
}

/**
 * Invites a reviewer: records a pending invitation with a secret token and
 * puts the invitation e-mail in the outbox (simulated delivery). The review
 * stays locked until the reviewer accepts through the link in the e-mail.
 */
function inviteReviewer(msc, reviewer, { baseUrl, invitedBy }) {
  const db = store.get();
  const crypto = require('crypto');
  const now = new Date().toISOString();
  if (msc.invitation && msc.invitation.status === 'Pending') msc.invitation.status = 'Withdrawn';
  if (msc.invitation) msc.invitationHistory = (msc.invitationHistory || []).concat(msc.invitation);
  const token = crypto.randomBytes(18).toString('hex');
  const journal = getJournal(msc.journalId);
  const link = `${baseUrl}/invite/${token}`;
  const email = {
    id: store.nextId('EM'),
    to: `${reviewer.name} <${reviewerEmail(reviewer)}>`,
    from: 'Unified Editorial Platform <editorial-office@uep.example>',
    subject: `Invitation to review ${msc.id}: ${msc.title}`,
    sentAt: now,
    mscId: msc.id,
    delivery: 'Simulated (prototype outbox — no real e-mail is sent)',
    link,
    body: [
      `Dear ${reviewer.name},`,
      '',
      `On behalf of ${journal ? journal.name : msc.journalId}, you are invited to review the manuscript:`,
      '',
      `  ${msc.id} — ${msc.title}`,
      `  Authors: ${(msc.authors || []).join(', ')}`,
      '',
      `Abstract: ${(msc.abstract || '').slice(0, 600)}${(msc.abstract || '').length > 600 ? '…' : ''}`,
      '',
      'Please accept or decline the invitation using this link:',
      link,
      '',
      'The manuscript becomes available for review and annotation once you accept.',
      '',
      `Kind regards,`,
      `${invitedBy || 'Editorial Office'}`
    ].join('\n')
  };
  msc.assignedReviewer = reviewer.id;
  msc.assignedAt = now;
  msc.invitation = { id: store.nextId('INV'), token, reviewerId: reviewer.id, status: 'Pending', sentAt: now, respondedAt: null, emailId: email.id, sentCount: 1 };
  db.outbox = (db.outbox || []).concat(email).slice(-300);
  return email;
}

function findInvitation(token) {
  if (!/^[a-f0-9]{36}$/.test(token || '')) return null;
  const msc = store.get().mscs.find(m => m.invitation && m.invitation.token === token);
  return msc ? { msc, invitation: msc.invitation } : null;
}

/** Reviewer accepts or declines. Declining frees the MSC for another reviewer. */
function respondInvitation(token, accept) {
  const found = findInvitation(token);
  if (!found) return { error: 'This invitation link is not valid or has been replaced by a newer invitation.', status: 404 };
  const { msc, invitation } = found;
  if (invitation.status !== 'Pending') return { error: `This invitation was already ${invitation.status.toLowerCase()}.`, status: 409, msc, invitation };
  if (!ACTIVE(msc.reviewStatus)) return { error: 'The review of this MSC is already complete.', status: 409, msc, invitation };
  invitation.status = accept ? 'Accepted' : 'Declined';
  invitation.respondedAt = new Date().toISOString();
  if (!accept) {
    msc.invitationHistory = (msc.invitationHistory || []).concat({ ...invitation });
    msc.invitation = null;
    msc.assignedReviewer = null;
    msc.assignedAt = null;
  }
  return { msc, invitation };
}

function latestInvitationEmail(msc) {
  const db = store.get();
  const id = msc.invitation && msc.invitation.emailId;
  return id ? (db.outbox || []).find(e => e.id === id) || null : null;
}

/**
 * Manuscript bodies (rendered HTML + text) are stored once per file in
 * data/contents/, keyed by the SHA-256 of the uploaded .docx, so identical
 * files (e.g. seeded demo MSCs) are not duplicated in the database.
 */
function putContent(report) {
  store.putContent(report.contentHash, { html: report.html || '', text: report.text || '' });
}

function getContent(m) {
  if (m.html !== undefined) return { html: m.html, text: m.text || '' }; // legacy records
  return store.getContent(m.contentHash) || { html: '', text: '' };
}

/** Strips the bulky html/text fields from an integrity report. */
function compactReport(report) {
  const { html, text, ...rest } = report;
  return rest;
}

function briefIntro(report) {
  const src = (report.meta && report.meta.abstract) || '';
  if (src.length <= 220) return src;
  return `${src.slice(0, 217).replace(/\s+\S*$/, '')}…`;
}

/** Text used for similarity checks against later submissions. */
function corpusFor(excludeMscId) {
  const db = store.get();
  return db.mscs
    .filter(m => m.id !== excludeMscId)
    .map(m => ({
      id: m.id,
      seed: !!m.seed,
      contentHash: m.contentHash,
      source: `Prior submission ${m.id}: "${m.title}"`,
      journalId: m.journalId,
      active: m.reviewStatus !== 'Complete',
      text: m.seed ? `${m.title}. ${m.abstract || ''}` : getContent(m).text
    }));
}

// ---------- MSC validation on the integrity clauses I-01 … I-23 ----------

/** Image hashes of other (non-demo) submissions, for the figure-reuse check (I-04). */
function imageIndexFor(excludeMscId) {
  return store.get().mscs
    .filter(m => !m.seed && m.id !== excludeMscId && m.integrity && m.integrity.evidence)
    .flatMap(m => clauses.imageHashes(m.integrity.evidence).map(hash => ({ mscId: m.id, hash })));
}

function personRecord(p, role) {
  return p ? { id: p.id, name: p.name, affiliation: p.affiliation || '', email: (p.email || (role === 'Reviewer' ? reviewerEmail(p) : '')).toLowerCase(), declaredConflicts: p.declaredConflicts || [], role } : null;
}

function accountsFor(excludeMscId) {
  const db = store.get();
  const out = [];
  const seen = new Set();
  const add = (name, email, role) => {
    const key = `${(name || '').toLowerCase()}|${(email || '').toLowerCase()}`;
    if (!name || seen.has(key)) return;
    seen.add(key);
    out.push({ name, email: (email || '').toLowerCase(), role });
  };
  db.editors.forEach(e => add(e.name, e.email, 'Editor'));
  db.reviewers.forEach(r => add(r.name, reviewerEmail(r), 'Reviewer'));
  db.mscs.filter(m => m.id !== excludeMscId).forEach(m => add(m.authorName, m.authorEmail, 'Author'));
  return out;
}

/**
 * Workflow context for the participant clauses (I-12 … I-23). Before a
 * reviewer is assigned, conflicts are screened against the journal's
 * candidate reviewers and the editor who would handle the MSC.
 */
/**
 * I-23 (UC-32): review rings. The assigned reviewer authored another platform
 * submission that is (or was) reviewed by one of this MSC's authors.
 */
function reciprocalReviews(msc, reviewer) {
  const db = store.get();
  const authors = ((msc.integrity && msc.integrity.evidence && msc.integrity.evidence.identity) || {}).authors || msc.authors || [];
  const out = [];
  db.mscs.filter(o => o.id !== msc.id && o.assignedReviewer).forEach(o => {
    const oAuthors = ((o.integrity && o.integrity.evidence && o.integrity.evidence.identity) || {}).authors || o.authors || [];
    if (!oAuthors.some(a => clauses.samePerson(a, reviewer.name))) return;
    const back = db.reviewers.find(r => r.id === o.assignedReviewer);
    const author = back && authors.find(a => clauses.samePerson(a, back.name));
    if (author) out.push({ mscId: o.id, text: `reviewer ${reviewer.name} is an author of ${o.id}, which is reviewed by ${author}, an author of this MSC` });
  });
  return out;
}

function screeningEnv({ msc, journalId, owner, telemetry }) {
  const db = store.get();
  const jid = msc ? msc.journalId : journalId;
  const editorId = msc && msc.assignedEditor ? msc.assignedEditor : pickEditor(jid);
  const editor = personRecord(db.editors.find(e => e.id === editorId), 'Editor');
  const assigned = msc && msc.assignedReviewer && invitationStatus(msc) !== 'Declined' ? db.reviewers.find(r => r.id === msc.assignedReviewer) : null;
  const reviewers = assigned ? [personRecord(assigned, 'Reviewer')] : db.reviewers.filter(r => r.journals.includes(jid)).map(r => personRecord(r, 'Reviewer'));
  const own = msc ? msc.owner : owner;
  const ownerSeed = !own || own === 'seed';
  const ownerSubmissions = ownerSeed ? [] : db.mscs.filter(m => m.owner === own && !m.seed).map(m => m.submittedAt).concat(msc ? [] : [new Date().toISOString()]);
  const done = msc && msc.reviewStatus === 'Complete' && msc.completedAt && msc.reviewStartAt && msc.reviewStartAt !== msc.completedAt;
  return {
    journalId: jid,
    reciprocal: assigned ? reciprocalReviews(msc, assigned) : [],
    platformMscs: db.mscs.length,
    stage: !msc ? 'upload' : assigned ? (msc.reviewStatus === 'Complete' ? 'review complete' : 'reviewer assigned') : 'awaiting reviewer',
    editor,
    editorMode: msc && msc.assignedEditor ? 'assigned' : 'proposed',
    reviewers,
    reviewerMode: assigned ? 'assigned' : 'pool',
    allReviewers: db.reviewers,
    opposed: (msc && msc.opposedReviewers) || [],
    accounts: accountsFor(msc ? msc.id : null),
    telemetry: msc ? (msc.telemetry || {}) : { author: telemetry || null, reviewers: {} },
    timing: done ? { reviewStartAt: msc.reviewStartAt, acceptedAt: msc.invitation ? msc.invitation.respondedAt : null, completedAt: msc.completedAt } : {},
    ownerSubmissions,
    ownerSeed
  };
}

const validationCache = new Map();

/** Re-evaluates the clauses for an MSC in its current workflow state. */
function liveValidation(m) {
  const ev = m.integrity && m.integrity.evidence;
  if (!ev) return null;
  const db = store.get();
  const key = [m.id, m.contentHash, m.assignedEditor, m.assignedReviewer, invitationStatus(m), m.reviewStatus, m.reviewStartAt, m.completedAt,
    JSON.stringify(m.telemetry || {}), JSON.stringify(m.opposedReviewers || []), db.mscs.length].join('|');
  const hit = validationCache.get(m.id);
  if (hit && hit.key === key) return hit.value;
  const value = clauses.evaluateClauses(ev, screeningEnv({ msc: m }));
  validationCache.set(m.id, { key, value });
  return value;
}

function validationSummary(v, journalId) {
  const j = getJournal(journalId);
  const name = j ? j.shortName : journalId;
  const open = v.results.filter(r => r.status !== 'pass').length;
  return v.passed
    ? `PASS — MSC validation score ${v.score}/10 for ${name} on the ${v.clauseCount} integrity clauses (I-01 to I-${String(v.clauseCount).padStart(2, '0')}). ${open ? `${open} clause(s) flagged for attention, but the MSC may proceed to submission.` : 'All clauses passed.'}`
    : `FAIL — MSC validation score ${v.score}/10 for ${name}. ${v.counts.fail} clause(s) failed and ${v.counts.flag} flagged: address them and re-submit the MSC.`;
}

/**
 * Clause set v2 (UEP-UC-32 … 40): upgrades stored evidence from the saved MSC
 * text and re-runs the upload-stage validation on every MSC and author check,
 * so stored scores reflect the revised parameters. Runs once per record.
 */
function migrateClauseSet() {
  const db = store.get();
  let changed = 0;
  const redo = (rep, text, env, journalId) => {
    if (!rep || !rep.evidence || rep.evidence.clauseSet === clauses.CLAUSE_SET_VERSION) return false;
    if (rep.previousScore === undefined) rep.previousScore = { score: rep.score, passed: rep.passed, clauseSet: rep.evidence.clauseSet || 1 };
    rep.evidence = clauses.upgradeEvidence(rep.evidence, text);
    const v = clauses.evaluateClauses(rep.evidence, env);
    Object.assign(rep, { validation: v, score: v.score, passed: v.passed, caps: v.caps, summary: validationSummary(v, journalId) });
    return true;
  };
  db.mscs.forEach(m => {
    if (redo(m.integrity, getContent(m).text, screeningEnv({ journalId: m.journalId, owner: m.owner }), m.journalId)) { validationCache.delete(m.id); changed++; }
  });
  // Integrity tool configuration (IA-03): new clauses join their provider
  if (db.pio && Array.isArray(db.pio.tools)) {
    const add = (toolId, id) => { const t = db.pio.tools.find(x => x.id === toolId); if (t && !t.clauses.includes(id)) { t.clauses.push(id); changed++; } };
    add('image-data', 'I-22');
    add('stm-hub', 'I-23');
  }
  (db.checks || []).forEach(c => {
    if (c.report && redo(c.report, c.report.text || '', screeningEnv({ journalId: c.journalId, owner: c.owner }), c.journalId)) changed++;
  });
  return changed;
}

/** The MSC's integrity report with the live clause results (evidence stripped). */
function integrityView(m) {
  const { evidence, ...rest } = m.integrity || {};
  const v = liveValidation(m);
  if (!v) return rest;
  return {
    ...rest,
    score: v.score,
    passed: v.passed,
    caps: v.caps,
    validation: v,
    uploadScore: rest.score,
    counts: { ...(rest.counts || {}), critical: v.counts.critical, major: v.counts.major, minor: v.counts.minor, fail: v.counts.fail, flag: v.counts.flag }
  };
}

/** Logs the IP and device of a reviewer action on an MSC (I-20). */
function recordReviewerTelemetry(msc, reviewerId, tel) {
  if (!msc || !reviewerId || !tel) return;
  msc.telemetry = msc.telemetry || { author: null, reviewers: {} };
  msc.telemetry.reviewers = msc.telemetry.reviewers || {};
  const prev = msc.telemetry.reviewers[reviewerId];
  if (prev && prev.device === tel.device && prev.ipHash === tel.ipHash) return;
  msc.telemetry.reviewers[reviewerId] = tel;
}

/** Conflict-of-interest notes for a candidate reviewer (I-14, I-15, I-16). */
function reviewerConflicts(msc, r) {
  const ev = msc.integrity && msc.integrity.evidence;
  if (!ev) return [];
  const v = clauses.evaluateClauses(ev, { ...screeningEnv({ msc }), reviewers: [personRecord(r, 'Reviewer')], reviewerMode: 'assigned' });
  return v.results.filter(x => ['I-14', 'I-15', 'I-16'].includes(x.id) && x.status !== 'pass').map(x => `${x.id}: ${x.finding}`);
}

function editorLoad(editorId) {
  return store.get().mscs.filter(m => m.assignedEditor === editorId && ACTIVE(m.reviewStatus)).length;
}

function reviewerLoad(reviewerId) {
  // Pending invitations count towards a reviewer's load.
  return store.get().mscs.filter(m => m.assignedReviewer === reviewerId && ACTIVE(m.reviewStatus)).length;
}

/** Picks the least-loaded editor who handles the journal. */
function pickEditor(journalId) {
  const editors = store.get().editors;
  const handling = editors.filter(e => e.journals.includes(journalId));
  const pool = handling.length ? handling : editors;
  return pool.map(e => ({ e, load: editorLoad(e.id) })).sort((a, b) => a.load - b.load)[0].e.id;
}

/**
 * Reviewer proposals for an MSC, ranked by availability:
 * free capacity, not on leave, expertise match with the journal, turnaround.
 */
function suggestReviewers(msc) {
  const now = Date.now();
  const journal = getJournal(msc.journalId);
  return store.get().reviewers.map(r => {
    const load = reviewerLoad(r.id);
    const free = Math.max(0, r.capacity - load);
    const onLeave = r.unavailableUntil && new Date(r.unavailableUntil).getTime() > now;
    const expertiseMatch = r.journals.includes(msc.journalId);
    const available = !onLeave && free > 0;
    let score = 0;
    if (available) {
      score = free * 15 + (expertiseMatch ? 40 : 0) + Math.max(0, 20 - r.avgTurnaroundDays * 2);
    }
    let reason;
    if (onLeave) reason = `Unavailable until ${new Date(r.unavailableUntil).toLocaleDateString('en-GB')}`;
    else if (!free) reason = `At capacity (${load}/${r.capacity} active reviews)`;
    else reason = `${free} free slot(s)${expertiseMatch ? ` · expert in ${journal ? journal.shortName : msc.journalId} scope` : ''} · avg turnaround ${r.avgTurnaroundDays} d`;
    const conflicts = reviewerConflicts(msc, r);
    if (conflicts.length) { score = Math.max(0, score - 100); reason += ` · ⚠ Conflict of interest — ${conflicts.join('; ')}`; }
    return {
      conflicts,
      id: r.id, name: r.name, email: reviewerEmail(r), affiliation: r.affiliation, expertise: r.expertise,
      capacity: r.capacity, activeReviews: load, freeSlots: free, onLeave: !!onLeave,
      available, expertiseMatch, avgTurnaroundDays: r.avgTurnaroundDays, score, reason,
      current: msc.assignedReviewer === r.id,
      invitationStatus: msc.assignedReviewer === r.id ? invitationStatus(msc) : null
    };
  }).sort((a, b) => b.score - a.score || a.name.localeCompare(b.name))
    .map((r, i) => ({ ...r, recommended: i === 0 && r.available }));
}

function createMsc({ report, fileName, owner, seed, submittedAt, telemetry }) {
  const db = store.get();
  const now = submittedAt || new Date().toISOString();
  const msc = {
    id: store.nextMscId(),
    seed: !!seed,
    owner: owner || 'Admin',
    title: report.meta.title || fileName,
    abstract: report.meta.abstract,
    intro: briefIntro(report),
    authorName: report.meta.correspondingAuthor || (report.meta.authors || [])[0] || 'Unknown author',
    authors: report.meta.authors || [],
    authorEmail: report.meta.correspondingEmail || '',
    journalId: report.journalId,
    fileName,
    submittedAt: now,
    contentHash: report.contentHash,
    integrity: compactReport(report),
    versions: [{ version: 1, submittedAt: now, fileName, score: report.score, contentHash: report.contentHash }],
    revisions: 0,
    assignedEditor: pickEditor(report.journalId),
    assignedReviewer: null,
    assignedAt: null,
    reviewStatus: 'Open',
    reviewStartAt: null,
    reviewProgress: 0,
    annotations: [],
    generalFeedback: '',
    decision: null,
    decisionHistory: [],
    feedbackStatus: null,
    reviewSubmittedAt: null,
    completedAt: null,
    telemetry: { author: telemetry || null, reviewers: {} }
  };
  putContent(report);
  db.mscs.push(msc);
  return msc;
}

/** Author re-submits a revised MSC after a "Revise" decision. */
function reviseMsc(msc, { report, fileName, telemetry }) {
  const now = new Date().toISOString();
  // keep the feedback that led to this revision (never discarded)
  const rv = store.get().reviewers.find(r => r.id === msc.assignedReviewer);
  archiveRound(msc, { reason: 'Revised MSC uploaded by the author', reviewerName: rv ? rv.name : null });
  msc.versions.push({ version: msc.versions.length + 1, submittedAt: now, fileName, score: report.score, contentHash: report.contentHash });
  msc.revisions += 1;
  msc.title = report.meta.title || msc.title;
  msc.abstract = report.meta.abstract;
  msc.intro = briefIntro(report);
  putContent(report);
  msc.contentHash = report.contentHash;
  msc.fileName = fileName;
  msc.integrity = compactReport(report);
  if (telemetry) msc.telemetry = { author: telemetry, reviewers: {} };
  msc.submittedAt = now;
  msc.reviewStatus = 'Open';
  msc.reviewStartAt = null;
  msc.reviewProgress = 0;
  if (msc.annotations.length) {
    msc.archivedAnnotations = (msc.archivedAnnotations || []).concat(msc.annotations.map(a => ({ ...a, version: msc.versions.length - 1 })));
  }
  msc.annotations = [];
  msc.generalFeedback = '';
  msc.reviewSubmittedAt = null;
  msc.feedbackSavedAt = null;
  msc.decision = null;
  msc.feedbackStatus = 'Complete';
  msc.completedAt = null;
  return msc;
}

/** Where the MSC was in the workflow when it was transferred. */
function transferStage(m) {
  if (m.reviewSubmittedAt) return 'After the review';
  if (!m.assignedReviewer) return 'Before reviewer assignment';
  if (invitationStatus(m) === 'Pending') return 'Reviewer invited, review not started';
  return m.reviewStatus === 'In Progress' ? 'During the review' : 'Reviewer assigned, review not started';
}

function feedbackCounts(m) {
  const n = t => m.annotations.filter(a => a.type === t).length;
  return { highlight: n('highlight'), underline: n('underline'), comment: n('comment'), general: String(m.generalFeedback || '').trim() ? 1 : 0, total: m.annotations.length };
}

/**
 * The reviewer's feedback in one place for the editor: every highlight,
 * note and underline in manuscript order, plus the general feedback.
 */
function consolidatedFeedback(m) {
  const db = store.get();
  const reviewer = db.reviewers.find(r => r.id === m.assignedReviewer);
  const order = a => (Number.isInteger(a.start) ? a.start : Number.MAX_SAFE_INTEGER);
  const list = m.annotations.slice().sort((a, b) => order(a) - order(b) || String(a.createdAt).localeCompare(String(b.createdAt)))
    .map(a => ({ id: a.id, type: a.type, quote: a.quote, comment: a.comment || '', color: a.color || null, createdAt: a.createdAt, updatedAt: a.updatedAt || null }));
  return {
    mscId: m.id,
    title: m.title,
    journalId: m.journalId,
    reviewer: reviewer ? { id: reviewer.id, name: reviewer.name, email: reviewerEmail(reviewer), affiliation: reviewer.affiliation } : null,
    submittedAt: m.reviewSubmittedAt || null,
    counts: feedbackCounts(m),
    all: list,
    highlights: list.filter(a => a.type === 'highlight'),
    notes: list.filter(a => a.type === 'comment' || (a.type !== 'comment' && a.comment)),
    underlines: list.filter(a => a.type === 'underline'),
    generalFeedback: m.generalFeedback || '',
    decision: m.decision,
    restrictedAccept: !!pio.restrictedAccept(m),
    publishingEditors: publishingEditors(),
    // earlier rounds (previous versions, re-activation) — feedback is retained
    previousRounds: feedbackRounds(m)
  };
}

function reviewerNameOf(id) {
  const r = store.get().reviewers.find(x => x.id === id);
  return r ? r.name : null;
}

/** Closed feedback rounds of the MSC (legacy archived annotations grouped by version). */
function feedbackRounds(m) {
  const rounds = (m.feedbackRounds || []).map(r => ({ ...r, reviewerName: r.reviewerName || reviewerNameOf(r.reviewerId) }));
  const covered = new Set(rounds.map(r => r.version));
  const legacy = {};
  (m.archivedAnnotations || []).forEach(a => { if (!covered.has(a.version)) (legacy[a.version] = legacy[a.version] || []).push(a); });
  Object.keys(legacy).forEach(v => {
    const d = (m.decisionHistory || []).find(x => x.version === Number(v));
    rounds.push({ round: null, version: Number(v), journalId: null, reviewerId: null, reviewerName: legacy[v][0].author || null, submittedAt: null, annotations: legacy[v], generalFeedback: '', decision: d ? { type: d.type, revisionType: d.revisionType || null, summary: d.summary, decidedAt: d.decidedAt } : null, closedAt: null, reason: 'Earlier version' });
  });
  return rounds.sort((a, b) => a.version - b.version).map((r, i) => ({ ...r, round: i + 1,
    counts: { highlight: r.annotations.filter(a => a.type === 'highlight').length, comment: r.annotations.filter(a => a.type === 'comment').length, underline: r.annotations.filter(a => a.type === 'underline').length } }));
}

/**
 * Audit trail and versioning of one MSC: every version uploaded, the feedback
 * round and decision on each version, and the workflow events in time order.
 */
function mscHistory(m, auditEntries = []) {
  const db = store.get();
  const jn = id => { const j = getJournal(id); return j ? j.shortName : id; };
  const rounds = feedbackRounds(m);
  const events = [];
  const add = (at, kind, label, detail, actor) => { if (at) events.push({ at, kind, label, detail: detail || '', actor: actor || '' }); };
  m.versions.forEach((v, i) => add(v.submittedAt, 'version', i === 0 ? `MSC submitted (version ${v.version})` : `Revised MSC uploaded (version ${v.version})`, `${v.fileName || ''} · validation score ${v.score}/10`, m.authorName));
  const invs = (m.invitationHistory || []).concat(m.invitation ? [m.invitation] : []);
  const seen = new Set();
  invs.forEach(inv => {
    if (seen.has(inv.id)) return; seen.add(inv.id);
    const name = reviewerNameOf(inv.reviewerId) || inv.reviewerId;
    add(inv.sentAt, 'reviewer', `Reviewer invited: ${name}`, '', 'Editor');
    if (inv.respondedAt && inv.status !== 'Pending') add(inv.respondedAt, 'reviewer', `Invitation ${inv.status.toLowerCase()}: ${name}`, '', inv.status === 'Withdrawn' ? 'Editor' : name);
  });
  rounds.forEach(r => add(r.submittedAt, 'feedback', `Reviewer feedback submitted (version ${r.version})`, `${r.counts.highlight} highlights · ${r.counts.comment} notes · ${r.counts.underline} underlines`, r.reviewerName));
  add(m.reviewStartAt, 'review', `Review started (version ${m.versions.length})`, '', reviewerNameOf(m.assignedReviewer));
  if (m.reviewSubmittedAt) {
    const c = feedbackCounts(m);
    add(m.reviewSubmittedAt, 'feedback', `Reviewer feedback submitted (version ${m.versions.length})`, `${c.highlight} highlights · ${c.comment} notes · ${c.underline} underlines`, reviewerNameOf(m.assignedReviewer));
  }
  (m.transfers || []).forEach(t => add(t.at, 'transfer', `Transferred ${jn(t.from)} → ${jn(t.to)}`, `${t.stage || ''}${t.summary ? ` · ${t.summary}` : ''}`, t.by || 'Editor'));
  (m.transferRequests || []).forEach(r => {
    add(r.at, 'transfer', `Transfer proposed ${jn(r.from)} → ${jn(r.to)} · Author notified`, `${r.stage || ''}${r.summary ? ` · ${r.summary}` : ''}`, r.by || 'Editor');
    if (r.respondedAt) add(r.respondedAt, 'transfer', `Author ${r.status === 'Approved' ? 'approved' : 'rejected'} the transfer to ${jn(r.to)}`, r.status === 'Rejected' ? `MSC closed: Transfer-Rejected${r.authorComment ? ` · ${r.authorComment}` : ''}` : r.authorComment, m.authorName || 'Author');
  });
  (m.decisionHistory || []).filter(d => d.type !== 'Transfer').forEach(d => add(d.decidedAt, 'decision', `Final decision: ${d.type}${d.revisionType ? ` (${d.revisionType})` : ''}${d.screeningReject ? ' at the fitment check (MSC validation / integrity)' : ''} on version ${d.version}`, d.summary, (db.editors.find(e => e.id === d.decidedBy) || {}).name || d.decidedBy || 'Editor'));
  const versions = m.versions.map(v => {
    const r = rounds.find(x => x.version === v.version);
    const current = v.version === m.versions.length;
    const dec = (m.decisionHistory || []).filter(d => d.version === v.version && d.type !== 'Transfer').pop();
    return {
      ...v,
      current,
      feedback: current ? (m.reviewSubmittedAt || m.annotations.length ? { submitted: !!m.reviewSubmittedAt, counts: feedbackCounts(m) } : null) : (r ? { submitted: true, counts: r.counts } : null),
      decision: dec ? { type: dec.type, revisionType: dec.revisionType || null, decidedAt: dec.decidedAt } : null
    };
  });
  return {
    mscId: m.id,
    title: m.title,
    journalId: m.journalId,
    transfers: m.transfers || [],
    versions,
    rounds,
    events: events.sort((a, b) => new Date(b.at) - new Date(a.at)),
    audit: auditEntries.map(e => ({ at: e.at, event: e.event, user: e.user, role: e.role, details: e.details }))
  };
}

/**
 * One-off update of stored records for the editor-led workflow: reviews that
 * were completed carry a submission time, and part of the demo reviews in
 * progress (with annotations) are shown as submitted and awaiting the editor.
 */
function migrateFeedbackWorkflow() {
  const db = store.get();
  db.meta = db.meta || {};
  if (db.meta.feedbackWorkflow) return false;
  let k = 0;
  db.mscs.forEach(m => {
    if (m.reviewSubmittedAt) return;
    m.reviewSubmittedAt = null;
    if (m.reviewStatus === 'Complete' && m.decision && m.assignedReviewer && m.decision.type !== 'Transfer') {
      m.reviewSubmittedAt = m.completedAt || m.decision.decidedAt || null;
    } else if (m.seed && m.reviewStatus === 'In Progress' && m.assignedReviewer && invitationStatus(m) === 'Accepted' && m.annotations.length) {
      if (k++ % 2 === 0) {
        const last = m.annotations.map(a => new Date(a.createdAt).getTime()).sort().pop();
        m.reviewSubmittedAt = new Date(Math.min(Date.now() - 60e3, last + 45 * 60e3)).toISOString();
        m.reviewProgress = Math.max(m.reviewProgress, 95);
        if (!m.generalFeedback) m.generalFeedback = 'The study is well motivated and the conclusions are mostly supported. Please address the highlighted statements and the notes on the experimental section before publication.';
      }
    }
    if (m.decision && m.decision.type === 'Transfer' && !m.decision.transferStage) {
      m.decision.transferStage = m.assignedReviewer ? 'After the review' : 'Before reviewer assignment';
      m.transferredFrom = m.transferredFrom || m.journalId;
    }
  });
  db.meta.feedbackWorkflow = true;
  return true;
}

/**
 * Transfers the MSC to another journal. The MSC stays in the workflow (its
 * status does not change): it moves to the new journal and its editor. A
 * pending reviewer invitation is withdrawn; an accepted review carries on.
 */
function transferMsc(msc, { to, summary, by, at }) {
  const now = at || new Date().toISOString();
  const entry = { from: msc.journalId, to, at: now, by: by || null, stage: transferStage(msc), summary: String(summary || '').slice(0, 8000) };
  withdrawInvitation(msc, now);
  msc.transfers = (msc.transfers || []).concat(entry);
  msc.transferredFrom = msc.transferredFrom || entry.from;
  msc.journalId = to;
  msc.assignedEditor = pickEditor(to);
  return entry;
}

/** Withdraws a pending reviewer invitation (transfer, rejection). */
function withdrawInvitation(msc, now) {
  if (msc.invitation && msc.invitation.status === 'Pending') {
    msc.invitation.status = 'Withdrawn';
    msc.invitation.respondedAt = now;
    msc.invitationHistory = (msc.invitationHistory || []).concat({ ...msc.invitation });
    msc.invitation = null;
    msc.assignedReviewer = null;
    msc.assignedAt = null;
  }
}

/**
 * The Editor proposes a transfer to another journal. The Author is notified and
 * approves or rejects it; until then the MSC stays with the current journal.
 */
function proposeTransfer(msc, { to, summary, by, at }) {
  const now = at || new Date().toISOString();
  const req = { id: `TR-${Date.now().toString(36)}`, from: msc.journalId, to, at: now, by: by || null, editorId: msc.assignedEditor || null, stage: transferStage(msc), summary: String(summary || '').slice(0, 8000), status: 'Awaiting author' };
  msc.pendingTransfer = req;
  msc.transferRequests = (msc.transferRequests || []).concat({ ...req });
  return req;
}

/**
 * The Author's response to a proposed transfer.
 * Approve: the MSC moves to the proposed journal and its Editor/Reviewer workflow.
 * Reject: end of the cycle for the MSC; its status becomes Transfer-Rejected.
 */
function respondTransfer(msc, { approve, comment, by, at }) {
  const now = at || new Date().toISOString();
  const req = msc.pendingTransfer;
  if (!req) return null;
  const outcome = { status: approve ? 'Approved' : 'Rejected', respondedAt: now, respondedBy: by || 'Author', authorComment: String(comment || '').slice(0, 4000) };
  msc.transferRequests = (msc.transferRequests || []).map(r => r.id === req.id ? { ...r, ...outcome } : r);
  msc.pendingTransfer = null;
  if (approve) {
    const entry = transferMsc(msc, { to: req.to, summary: req.summary, by: req.by, at: now });
    entry.proposedAt = req.at;
    entry.authorApprovedAt = now;
    return { ...req, ...outcome, entry };
  }
  withdrawInvitation(msc, now);
  msc.closedAs = 'Transfer-Rejected';
  msc.transferRejected = { ...req, ...outcome };
  msc.decision = null;
  msc.reviewStatus = 'Complete';
  msc.completedAt = now;
  return { ...req, ...outcome };
}

/**
 * Final rejection by the Editor from the Check Fitment modal, when the MSC
 * validation and integrity check results are not satisfactory. No reviewer
 * feedback is needed; the decision is final and completes the MSC.
 */
function rejectOnScreening(msc, { summary, reasons, by, at }) {
  const now = at || new Date().toISOString();
  const iv = integrityView(msc);
  withdrawInvitation(msc, now);
  msc.pendingTransfer = null;
  msc.decision = {
    type: 'Reject',
    revisionType: null,
    alternateJournalId: null,
    publishingEditorId: null,
    screeningReject: true,
    reasons: (reasons || []).slice(0, 10),
    basis: { score: iv.score, passed: iv.passed, failed: iv.validation ? iv.validation.counts.fail : null, flagged: iv.validation ? iv.validation.counts.flag : null },
    summary: String(summary || '').slice(0, 8000),
    decidedAt: now,
    decidedBy: msc.assignedEditor || by || 'Editor'
  };
  msc.decisionHistory = (msc.decisionHistory || []).concat({ ...msc.decision, version: msc.versions.length });
  msc.reviewStatus = 'Complete';
  msc.completedAt = now;
  return msc.decision;
}

/** A transfer proposal as shown on the dashboard and to the Author. */
function transferRequestView(r) {
  if (!r) return null;
  const jf = getJournal(r.from); const jt = getJournal(r.to);
  return { id: r.id, from: r.from, to: r.to, fromName: jf ? jf.name : r.from, toName: jt ? jt.name : r.to, toAcronym: jt ? (jt.acronym || jt.shortName) : r.to, at: r.at, by: r.by, stage: r.stage, summary: r.summary, status: r.status, respondedAt: r.respondedAt || null, authorComment: r.authorComment || '' };
}

/** Demo: one open seeded MSC carries a transfer proposal awaiting the Author (added once). */
function ensureTransferApprovalDemo() {
  const db = store.get();
  db.meta = db.meta || {};
  if (db.meta.transferApprovalDemo) return false;
  const m = db.mscs.find(x => x.seed && x.reviewStatus === 'Open' && !x.assignedReviewer && !(x.transfers || []).length && !x.pendingTransfer && !(x.pio && x.pio.state));
  if (m) {
    const fit = m.integrity.fitment || {};
    const scores = fit.scores || {};
    const alt = proposeAlternates(m.journalId, scores)[0];
    if (alt) {
      const editor = db.editors.find(e => e.id === m.assignedEditor);
      const j = getJournal(alt.id || alt.journalId);
      if (j) proposeTransfer(m, { to: j.id, by: editor ? editor.name : 'Editor', summary: `Following the editorial assessment of the MSC validation, integrity check and journal fitment, this manuscript is better suited to ${j.name}. We propose to transfer it for consideration there. Please approve or reject the transfer.`, at: new Date(Date.now() - 50 * 60e3).toISOString() });
    }
  }
  db.meta.transferApprovalDemo = true;
  return true;
}

/** Earlier data recorded Transfer as a final decision (Complete); move those MSCs to the new journal instead. */
function migrateTransfers() {
  const db = store.get();
  db.meta = db.meta || {};
  if (db.meta.transferWorkflow) return false;
  db.mscs.forEach(m => {
    if (!m.decision || m.decision.type !== 'Transfer') return;
    const d = m.decision;
    const from = m.transferredFrom || m.journalId;
    m.transfers = (m.transfers || []).concat({ from, to: d.alternateJournalId, at: d.decidedAt, by: null, stage: d.transferStage || (m.assignedReviewer ? 'After the review' : 'Before reviewer assignment'), summary: d.summary });
    m.transferredFrom = from;
    m.journalId = d.alternateJournalId;
    m.decision = null;
    m.decisionHistory = (m.decisionHistory || []).filter(x => x.type !== 'Transfer');
    m.completedAt = null;
    if (m.assignedReviewer && invitationStatus(m) === 'Accepted') {
      // the reviewer's feedback travels with the MSC; the new journal's editor takes the decision
      m.reviewStatus = 'In Progress';
      m.reviewSubmittedAt = m.reviewSubmittedAt || d.decidedAt;
      m.reviewProgress = 95;
    } else {
      m.reviewStatus = 'Open';
      m.reviewProgress = 0;
    }
  });
  db.mscs.filter(m => m.transfers && m.transfers.length && m.reviewStatus !== 'Complete').forEach(m => { m.assignedEditor = pickEditor(m.journalId); });
  db.meta.transferWorkflow = true;
  return true;
}

/** Shape of a row on the editor dashboard (no manuscript body). */
function dashboardRow(m) {
  const db = store.get();
  const iv = integrityView(m);
  const editor = db.editors.find(e => e.id === m.assignedEditor);
  const reviewer = db.reviewers.find(r => r.id === m.assignedReviewer);
  const journal = getJournal(m.journalId);
  const end = m.reviewStatus === 'Complete' && m.completedAt ? new Date(m.completedAt) : new Date();
  const elapsedHours = (end - new Date(m.submittedAt)) / 36e5;
  return {
    id: m.id,
    title: m.title,
    intro: m.intro,
    authorName: m.authorName,
    submittedAt: m.submittedAt,
    journalId: m.journalId,
    journalName: journal ? journal.shortName : m.journalId,
    journalAcronym: journal ? (journal.acronym || journal.shortName) : m.journalId,
    integrityPassed: iv.passed,
    integrityScore: iv.score,
    integrityFlags: iv.validation ? { fail: iv.validation.counts.fail, flag: iv.validation.counts.flag } : null,
    fitmentIndex: m.integrity.fitment ? (Number.isFinite((m.integrity.fitment.scores || {})[m.journalId]) ? m.integrity.fitment.scores[m.journalId] : m.integrity.fitment.index) : null,
    recommendedJournal: m.integrity.fitment ? m.integrity.fitment.recommended : null,
    revisions: m.revisions,
    assignedEditorId: m.assignedEditor,
    assignedEditor: editor ? editor.name : null,
    assignedReviewerId: m.assignedReviewer,
    assignedReviewer: reviewer ? reviewer.name : null,
    assignedReviewerEmail: reviewer ? reviewerEmail(reviewer) : null,
    invitationStatus: invitationStatus(m),
    invitationSentAt: m.invitation ? m.invitation.sentAt : null,
    reviewStatus: m.reviewStatus,
    elapsedHours: Math.round(elapsedHours * 10) / 10,
    elapsedBand: elapsedHours < 8 ? 'green' : elapsedHours <= 24 ? 'amber' : 'red',
    reviewStartAt: m.reviewStartAt,
    reviewProgress: m.reviewProgress,
    feedbackStatus: m.feedbackStatus,
    finalDecision: m.decision ? m.decision.type : m.closedAs || null,
    // Display status: Transfer-Rejected closes the MSC (stored as Complete)
    statusLabel: m.closedAs || m.reviewStatus,
    screeningReject: !!(m.decision && m.decision.screeningReject),
    transferPending: transferRequestView(m.pendingTransfer),
    transferRejected: transferRequestView(m.transferRejected),
    revisionType: m.decision ? m.decision.revisionType || null : null,
    transferredTo: m.transfers && m.transfers.length ? m.journalId : null,
    publishingEditor: m.decision && m.decision.publishingEditorId ? peName(m.decision.publishingEditorId) : null,
    // Transfer moves the MSC to another journal without completing it
    transferred: !!(m.transfers && m.transfers.length),
    transferredFrom: m.transfers && m.transfers.length ? m.transfers[0].from : null,
    transferredAt: m.transfers && m.transfers.length ? m.transfers[m.transfers.length - 1].at : null,
    transferStage: m.transfers && m.transfers.length ? m.transfers[m.transfers.length - 1].stage : null,
    transfers: m.transfers || [],
    canReview: canReview(m),
    completedAt: m.completedAt,
    annotationCount: m.annotations.length,
    // Reviewer feedback: submitted to the editor (★ while the editor's decision is pending)
    feedbackSubmitted: !!m.reviewSubmittedAt,
    feedbackSubmittedAt: m.reviewSubmittedAt || null,
    feedbackSavedAt: m.feedbackSavedAt || null,
    feedbackCounts: feedbackCounts(m),
    decisionPending: !!m.reviewSubmittedAt && !m.decision && m.reviewStatus !== 'Complete' && !m.pendingTransfer,
    versionCount: m.versions.length,
    feedbackRoundCount: (m.feedbackRounds || []).length,
    // IA v1: Restricted Accept, PIO flags, post-publication review, linked submissions
    pio: pio.rowBadges(m)
  };
}

/** Full MSC payload for the review & annotation page. */
function reviewPayload(m) {
  const db = store.get();
  const fitScores = m.integrity.fitment ? m.integrity.fitment.scores : {};
  return {
    ...dashboardRow(m),
    abstract: m.abstract,
    authors: m.authors,
    authorEmail: m.authorEmail,
    html: getContent(m).html,
    contentHash: m.contentHash,
    fileName: m.fileName,
    versions: m.versions,
    integrity: integrityView(m),
    annotations: m.annotations,
    generalFeedback: m.generalFeedback,
    decision: m.decision,
    decisionHistory: m.decisionHistory,
    alternates: proposeAlternates(m.journalId, fitScores),
    publishingEditors: publishingEditors(),
    reviewerDetails: db.reviewers.find(r => r.id === m.assignedReviewer) || null,
    // IA v1: the editorial office's view of the Integrity Office record (no PIO-only notes)
    pio: pio.editorialView(m),
    integritySignals: pio.signals(integrityView(m).validation)
  };
}

/** Shape returned to the author for their own submissions. */
function authorView(m) {
  const journal = getJournal(m.journalId);
  return {
    id: m.id,
    title: m.title,
    journalId: m.journalId,
    journalName: journal ? journal.name : m.journalId,
    submittedAt: m.submittedAt,
    integrityScore: integrityView(m).score,
    integrityPassed: integrityView(m).passed,
    revisions: m.revisions,
    // IA-04: a quarantined MSC shows as being screened; the author is never told why.
    reviewStatus: pio.isQuarantined(m) ? 'Integrity screening' : m.closedAs || m.reviewStatus,
    // Transfer proposed by the Editor: the Author approves or rejects it
    transferPending: transferRequestView(m.pendingTransfer),
    transferRejected: transferRequestView(m.transferRejected),
    integrityScreening: pio.isQuarantined(m),
    // Journal transfers (no reviewer identity, IA-06)
    transfers: (m.transfers || []).map(t => ({ from: t.from, to: t.to, at: t.at, summary: t.summary })),
    // IA-06: authors have no visibility of the peer review process — no reviewer identity.
    decision: m.decision ? { type: m.decision.type, screeningReject: !!m.decision.screeningReject, revisionType: m.decision.revisionType, alternateJournalId: m.decision.alternateJournalId, summary: m.decision.summary, decidedAt: m.decision.decidedAt, publisherReject: !!m.decision.publisherReject, publishingEditor: m.decision.publishingEditorId ? peName(m.decision.publishingEditorId) : null } : null,
    feedbackStatus: m.feedbackStatus,
    canRevise: !!(m.decision && m.decision.type === 'Revise' && m.feedbackStatus === 'In Progress'),
    reviewerFeedback: m.decision ? {
      summary: m.decision.summary,
      general: m.generalFeedback,
      comments: m.annotations.filter(a => a.comment).map(a => ({ quote: a.quote, comment: a.comment }))
    } : null
  };
}

module.exports = {
  reviewerEmail, invitationStatus, inviteReviewer, findInvitation, respondInvitation, latestInvitationEmail,
  DECISIONS, PUBLISHING_EDITORS, publishingEditors, peName, canReview,
  compactReport, corpusFor, imageIndexFor, screeningEnv, liveValidation, migrateClauseSet, validationSummary, integrityView, recordReviewerTelemetry, reviewerConflicts, pickEditor, suggestReviewers, createMsc, reviseMsc,
  dashboardRow, reviewPayload, authorView, feedbackRounds, mscHistory, transferStage, transferMsc, proposeTransfer, respondTransfer, rejectOnScreening, ensureTransferApprovalDemo, transferRequestView, migrateTransfers, consolidatedFeedback, migrateFeedbackWorkflow, feedbackCounts, getContent, reviewerLoad, editorLoad, JOURNALS
};
