'use strict';

/**
 * Publishing Integrity Office (PIO) — the IA v1 (Dec 2026) requirements
 * IA-01 … IA-10 that sit on top of the 23 integrity clauses (src/clauses.js).
 *
 *   IA-01  PIO role: access to reports, quarantined MSCs, PIO-only notes and files
 *   IA-02  Device (UUID v4, same method as S1) and IP recorded per action and
 *          matched against the known paper-mill device / IP watch-list
 *   IA-03  Modular integrity tools: auto-run by journal / article type, run on
 *          demand by PIO (also on MSCs with final decisions), results exposed to
 *          the editorial office or kept PIO-only, feed to Snowflake (NERDS)
 *   IA-04  Quarantine status: submissions held from editors on tool results or
 *          watch-list matches (persons, devices, IPs, institutions); PIO releases
 *          or Publisher Rejects; PIO can move an active MSC into quarantine
 *   IA-05  Restricted Accept: editors keep managing reviewers but cannot accept
 *   IA-06  Author blinding: authors never see the peer review process
 *   IA-07  Conflict-of-interest basis with confirm / dismiss / escalate
 *   IA-08  Sanctions (OFAC) screening with documented resolution and re-screening
 *   IA-09  PIO communications: editorial office flags MSCs for PIO review, a
 *          recorded thread with files (no e-mail), PIO-only notes
 *   IA-10  Post-publication review: re-activate an accepted MSC into editor
 *          queues and create linked submissions (A&C, Retraction, Editor
 *          Retraction, Expression of Concern)
 *
 * Everything here is additive: an MSC without a `pio` record behaves exactly as
 * before, and the default tool configuration exposes every result to editors.
 */
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const store = require('./store');
const clauses = require('./clauses');

const UUID_V4 = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const ARTICLE_TYPES = ['Research article', 'Communication', 'Review', 'Editorial', 'Front matter'];
const LINKED_TYPES = ['Additions & Corrections', 'Retraction', 'Editor Retraction', 'Expression of Concern'];
const RESOLUTIONS = ['Confirmed', 'Dismissed', 'Escalated'];
const FLAG_CATEGORIES = ['Image concern', 'Text / plagiarism concern', 'Paper-mill suspicion', 'Peer-review manipulation', 'Authorship / identity', 'Conflict of interest', 'Sanctions / compliance', 'Other'];
const COI_CLAUSES = ['I-14', 'I-15', 'I-16'];
const SANCTION_CLAUSES = ['I-17'];

// IA-03: integrity tools behind defined interfaces. "status" follows the IA doc
// (existing tools, near-term additions, possibilities).
const DEFAULT_TOOLS = [
  { id: 'ithenticate', name: 'iThenticate', vendor: 'Crossref Similarity Check', status: 'Existing', clauses: ['I-01', 'I-02'] },
  { id: 'stm-hub', name: 'STM Integrity Hub', vendor: 'STM Solutions (duplicate submission, paper-mill checker)', status: 'Existing', clauses: ['I-13', 'I-18', 'I-23'] },
  { id: 'signals', name: 'Signals', vendor: 'Research Signals (reference & author signals)', status: 'Near term', clauses: ['I-07', 'I-08', 'I-09'] },
  { id: 'pangram', name: 'Pangram', vendor: 'Pangram Labs (AI-text detection)', status: 'Near term', clauses: ['I-11'] },
  { id: 'image-data', name: 'Image & data checks', vendor: 'Proofig / ImageTwin (possible)', status: 'Possible', clauses: ['I-03', 'I-04', 'I-05', 'I-06', 'I-10', 'I-22'] },
  { id: 'identity-coi', name: 'Identity & COI screening', vendor: 'ORCID · ROR · OpenAlex', status: 'Existing', clauses: ['I-12', 'I-14', 'I-15', 'I-16'] },
  { id: 'sanctions', name: 'OFAC / restricted-party screening', vendor: 'OFAC SDN · EU · UN · UK · BIS feeds', status: 'Existing', clauses: ['I-17'] },
  { id: 'device-ip', name: 'Device & IP correlation', vendor: 'Platform telemetry (UUID v4, S1-compatible)', status: 'Existing', clauses: ['I-19', 'I-20', 'I-21'] }
].map(t => ({
  ...t,
  autoRun: true,
  // IA-03: tools are not run automatically on editorial and front matter.
  articleTypes: Object.fromEntries(ARTICLE_TYPES.map(a => [a, !['Editorial', 'Front matter'].includes(a)])),
  visibility: 'editorial'
}));

// IA-02 / IA-04: demo watch-lists (fictitious values). The device UUIDs stand in
// for the S1 knowledge base of paper-mill devices.
const DEMO_DEVICE = '7d3f9c2e-5b1a-4e8f-9a6d-2c4b8e1f0a37';
const DEFAULT_WATCHLIST = {
  devices: [
    { value: DEMO_DEVICE, reason: 'Known paper-mill device (S1 knowledge base)', addedBy: 'PIO (seed)' },
    { value: 'c1e8a4b2-9f3d-4a7c-8e21-5d6b0f9a3c14', reason: 'Device shared by 14 unrelated submitting accounts (S1)', addedBy: 'PIO (seed)' }
  ],
  ips: [
    { value: '203.0.113.x', reason: 'IP range linked to a paper-mill investigation (demo range)', addedBy: 'PIO (seed)' }
  ],
  persons: [
    { value: 'Dr. Viktor Hallander', reason: 'Author under PIO investigation (demo)', addedBy: 'PIO (seed)' }
  ],
  institutions: [
    { value: 'Global Academic Writing Services', reason: 'Paper-mill company (demo)', addedBy: 'PIO (seed)' }
  ]
};
const DEFAULT_RULES = { watchlist: true, sanctions: true, similarityOver: 40, duplicateSubmission: true };

const FILE_DIR = path.join(process.env.UEP_DATA_DIR || path.join(__dirname, '..', 'data'), 'pio-files');

// ---------- state ----------

function cfg() {
  const db = store.get();
  if (!db.pio) db.pio = { tools: JSON.parse(JSON.stringify(DEFAULT_TOOLS)), watchlist: JSON.parse(JSON.stringify(DEFAULT_WATCHLIST)), rules: { ...DEFAULT_RULES }, exports: [] };
  return db.pio;
}

function rec(msc) {
  if (!msc.pio) msc.pio = { state: null, history: [], flags: [], messages: [], resolutions: {}, toolRuns: [], linked: [], restrictedAccept: null, postPublication: null, quarantine: null };
  return msc.pio;
}

function log(msc, by, action, detail) {
  rec(msc).history.push({ at: new Date().toISOString(), by, action, detail: detail || '' });
}

const isQuarantined = m => !!(m && m.pio && m.pio.state === 'Quarantined');
const isPublisherRejected = m => !!(m && m.pio && m.pio.state === 'Publisher Rejected');
/** IA-04: quarantined and Publisher Rejected MSCs are not visible to the editorial office. */
const hiddenFromEditors = m => isQuarantined(m) || isPublisherRejected(m);
const restrictedAccept = m => !!(m && m.pio && m.pio.restrictedAccept);

/** Maps the article type found in the MSC to the tool-configuration types (IA-03). */
function articleTypeOf(mOrMeta) {
  const raw = String((mOrMeta && (mOrMeta.articleType || (mOrMeta.integrity && mOrMeta.integrity.meta && mOrMeta.integrity.meta.articleType))) || '');
  if (/communication|letter/i.test(raw)) return 'Communication';
  if (/review/i.test(raw)) return 'Review';
  if (/editorial|viewpoint|perspective/i.test(raw)) return 'Editorial';
  if (/front matter|masthead|cover/i.test(raw)) return 'Front matter';
  return 'Research article';
}

// ---------- IA-03: tool visibility ----------

/** Clause ids whose results are kept PIO-only by the tool configuration. */
function pioOnlyClauses() {
  const set = new Set();
  cfg().tools.filter(t => t.visibility === 'pio').forEach(t => t.clauses.forEach(c => set.add(c)));
  return set;
}

function redactResult(r) {
  return { ...r, restricted: true, finding: 'Result restricted to the Publishing Integrity Office (tool visibility setting).', evidence: [], fix: '' };
}

/**
 * Hides PIO-only tool results from the editorial office (Editor / Reviewer).
 * Works on any object that carries clause results (integrity view or analysis).
 */
function redactForEditorial(obj) {
  const hidden = pioOnlyClauses();
  if (!hidden.size || !obj) return obj;
  const walk = o => {
    if (!o || typeof o !== 'object') return o;
    if (Array.isArray(o)) return o.map(walk);
    const out = {};
    Object.entries(o).forEach(([k, v]) => {
      if (k === 'results' && Array.isArray(v)) out[k] = v.map(r => (r && hidden.has(r.id) ? redactResult(r) : walk(r)));
      else if (k === 'suggestions' && Array.isArray(v)) out[k] = v.filter(s => !(s && hidden.has(s.id)));
      else out[k] = walk(v);
    });
    return out;
  };
  return walk(obj);
}

// ---------- IA-02 / IA-04: watch-list screening and quarantine rules ----------

function norm(s) { return String(s || '').toLowerCase().replace(/\s+/g, ' ').trim(); }

/**
 * Screens a submission (or MSC) against the PIO watch-lists and quarantine rules.
 * Returns { hold, reasons[], device, checks[] } — checks list every screen run.
 */
function screen({ report, telemetry, authors, affiliations, validation }) {
  const c = cfg();
  const rules = c.rules;
  const reasons = [];
  const checks = [];
  const t = telemetry || {};
  const deviceUuid = t.deviceUuid && UUID_V4.test(t.deviceUuid) ? t.deviceUuid.toLowerCase() : null;

  // IA-02: device (UUID v4) and IP
  const devHit = deviceUuid && c.watchlist.devices.find(d => d.value.toLowerCase() === deviceUuid);
  const ipHit = t.ip && c.watchlist.ips.find(d => norm(d.value) === norm(t.ip));
  checks.push({ id: 'device', label: 'Device ID (UUID v4) vs known paper-mill devices', status: devHit ? 'hit' : deviceUuid ? 'clear' : 'not recorded', detail: deviceUuid ? `Device ${deviceUuid.slice(0, 8)}…` : 'No device ID sent by the browser' });
  checks.push({ id: 'ip', label: 'IP address vs PIO IP watch-list', status: ipHit ? 'hit' : t.ip ? 'clear' : 'not recorded', detail: t.ip ? `IP ${t.ip}` : '' });
  if (rules.watchlist && devHit) reasons.push(`Device ${deviceUuid} matches the watch-list: ${devHit.reason}`);
  if (rules.watchlist && ipHit) reasons.push(`IP ${t.ip} matches the watch-list: ${ipHit.reason}`);

  // IA-04: persons and institutions
  const people = (authors || (report && report.meta && report.meta.authors) || []).filter(Boolean);
  const affs = (affiliations || (report && report.meta && report.meta.affiliations) || []).filter(Boolean);
  const personHits = [];
  people.forEach(p => c.watchlist.persons.forEach(w => { if (clauses.samePerson(p, w.value)) personHits.push(`${p} (${w.reason})`); }));
  const instHits = [];
  affs.forEach(a => c.watchlist.institutions.forEach(w => { if (norm(a).includes(norm(w.value))) instHits.push(`${w.value} (${w.reason})`); }));
  checks.push({ id: 'persons', label: 'Authors vs PIO person watch-list', status: personHits.length ? 'hit' : 'clear', detail: `${people.length} author(s) screened` });
  checks.push({ id: 'institutions', label: 'Affiliations vs PIO institution watch-list', status: instHits.length ? 'hit' : 'clear', detail: `${affs.length} affiliation(s) screened` });
  if (rules.watchlist) {
    personHits.forEach(h => reasons.push(`Author on the watch-list: ${h}`));
    instHits.forEach(h => reasons.push(`Institution on the watch-list: ${h}`));
  }

  // IA-08 and RI tool results (IA-04)
  const v = validation || (report && report.validation);
  const res = id => (v && v.results || []).find(r => r.id === id);
  const sanc = res('I-17');
  checks.push({ id: 'sanctions', label: 'OFAC / restricted-party screening (I-17)', status: sanc && sanc.status === 'fail' ? 'hit' : sanc && sanc.status === 'flag' ? 'review' : 'clear', detail: sanc ? sanc.finding : '' });
  if (rules.sanctions && sanc && sanc.status === 'fail') reasons.push(`Sanctions screening: ${sanc.finding}`);
  const sim = report && report.stats ? Number(report.stats.similarity) || 0 : 0;
  if (rules.similarityOver && sim > rules.similarityOver) reasons.push(`Similarity ${sim}% is above the quarantine threshold of ${rules.similarityOver}%`);
  const dup = res('I-02');
  if (rules.duplicateSubmission && dup && dup.status === 'fail') reasons.push(`Duplicate submission: ${dup.finding}`);

  return { hold: reasons.length > 0, reasons, checks, deviceUuid };
}

/** Which tools run automatically for a journal / article type (IA-03). */
function autoRunTools(articleType) {
  const type = articleType || 'Research article';
  return cfg().tools.map(t => ({ id: t.id, name: t.name, status: t.status, runs: !!(t.autoRun && t.articleTypes[type]), visibility: t.visibility, clauses: t.clauses }));
}

/** Author-facing pre-screen shown with the MSC validation (no watch-list detail). */
function authorPreScreen(report, telemetry) {
  const articleType = articleTypeOf(report.meta);
  const s = screen({ report, telemetry });
  return {
    deviceRecorded: !!s.deviceUuid,
    deviceId: s.deviceUuid,
    articleType,
    tools: autoRunTools(articleType).map(t => ({ name: t.name, runs: t.runs })),
    screens: s.checks.map(c => ({ label: c.label, done: c.status !== 'not recorded' })),
    // Authors are told the MSC goes to an integrity review, never why.
    hold: s.hold
  };
}

/** Called when an MSC is submitted or re-submitted: quarantines it if a rule hits. */
function onSubmitted(msc, report) {
  const s = screen({ report, telemetry: msc.telemetry && msc.telemetry.author, authors: msc.authors, affiliations: report.meta && report.meta.affiliations });
  const r = rec(msc);
  r.toolRuns.push({ at: new Date().toISOString(), by: 'System', trigger: `Auto-run on ${msc.revisions ? 'revision' : 'submission'}`, tools: autoRunTools(articleTypeOf(msc)).filter(t => t.runs).map(t => t.name), score: report.score });
  if (s.hold) {
    r.state = 'Quarantined';
    r.quarantine = { at: new Date().toISOString(), by: 'System (automatic screening)', source: 'auto', reasons: s.reasons };
    log(msc, 'System', 'Quarantined', s.reasons.join(' · '));
  }
  return s;
}

// ---------- PIO actions ----------

function quarantine(msc, by, reason) {
  if (isQuarantined(msc)) return { error: 'The MSC is already in quarantine.', status: 409 };
  if (!String(reason || '').trim()) return { error: 'Give the reason for the quarantine.', status: 400 };
  const r = rec(msc);
  r.state = 'Quarantined';
  r.quarantine = { at: new Date().toISOString(), by, source: 'manual', reasons: [String(reason).slice(0, 1000)] };
  log(msc, by, 'Moved to quarantine', reason);
  return { ok: true };
}

function release(msc, by, note) {
  if (!isQuarantined(msc)) return { error: 'The MSC is not in quarantine.', status: 409 };
  const r = rec(msc);
  r.state = 'Released';
  r.quarantine = { ...r.quarantine, releasedAt: new Date().toISOString(), releasedBy: by, note: String(note || '').slice(0, 1000) };
  log(msc, by, 'Released to the journal', note);
  return { ok: true };
}

function publisherReject(msc, by, note) {
  if (!isQuarantined(msc)) return { error: 'Only a quarantined MSC can be Publisher Rejected.', status: 409 };
  if (!String(note || '').trim()) return { error: 'Give the reason for the Publisher Reject.', status: 400 };
  const r = rec(msc);
  const now = new Date().toISOString();
  r.state = 'Publisher Rejected';
  r.quarantine = { ...r.quarantine, rejectedAt: now, rejectedBy: by, note: String(note).slice(0, 1000) };
  msc.decision = { type: 'Reject', revisionType: null, alternateJournalId: null, publishingEditorId: null, summary: 'Publisher Rejected after integrity review.', decidedAt: now, decidedBy: 'Publishing Integrity Office', publisherReject: true };
  msc.decisionHistory.push({ ...msc.decision, version: msc.versions.length });
  msc.reviewStatus = 'Complete';
  msc.reviewProgress = 100;
  msc.completedAt = now;
  log(msc, by, 'Publisher Rejected', note);
  return { ok: true };
}

function setRestrictedAccept(msc, by, on, reason) {
  const r = rec(msc);
  if (on) {
    if (!String(reason || '').trim()) return { error: 'Give the reason for restricting Accept.', status: 400 };
    r.restrictedAccept = { at: new Date().toISOString(), by, reason: String(reason).slice(0, 1000) };
    log(msc, by, 'Restricted Accept set', reason);
  } else {
    if (!r.restrictedAccept) return { error: 'Accept is not restricted on this MSC.', status: 409 };
    r.restrictedAccept = null;
    log(msc, by, 'Restricted Accept lifted', reason);
  }
  return { ok: true };
}

function recordToolRun(msc, by, tools, score) {
  const r = rec(msc);
  const names = cfg().tools.filter(t => !tools || !tools.length || tools.includes(t.id)).map(t => t.name);
  r.toolRuns.push({ at: new Date().toISOString(), by, trigger: msc.decision ? `Run by PIO on an MSC with a final decision (${msc.decision.type})` : 'Run on demand by PIO', tools: names, score });
  log(msc, by, 'Integrity tools run', names.join(', '));
  return names;
}

/** IA-10: re-activates an accepted MSC so it gets more peer review and shows in editor queues. */
function reactivate(msc, by, reason) {
  if (!msc.decision || !['Accept', 'Assign to PE'].includes(msc.decision.type)) return { error: 'Only an accepted MSC (Accept or Assign to PE) can be re-activated for post-publication review.', status: 409 };
  if (!String(reason || '').trim()) return { error: 'Give the reason for the post-publication review.', status: 400 };
  const r = rec(msc);
  r.postPublication = { at: new Date().toISOString(), by, reason: String(reason).slice(0, 1000), previousDecision: msc.decision.type };
  require('./feedback-rounds').archiveRound(msc, { reason: 'Re-activated for post-publication review' });
  msc.decision = null;
  msc.reviewStatus = 'Open';
  msc.reviewStartAt = null;
  msc.reviewProgress = 0;
  msc.completedAt = null;
  msc.feedbackStatus = null;
  msc.reviewSubmittedAt = null;
  if (msc.annotations && msc.annotations.length) {
    msc.archivedAnnotations = (msc.archivedAnnotations || []).concat(msc.annotations.map(a => ({ ...a, version: msc.versions.length })));
  }
  msc.annotations = [];
  msc.generalFeedback = '';
  msc.assignedReviewer = null;
  msc.assignedAt = null;
  msc.invitation = null;
  log(msc, by, 'Re-activated for post-publication review', reason);
  return { ok: true };
}

function addLinked(msc, by, type, note) {
  if (!LINKED_TYPES.includes(type)) return { error: `Choose a linked submission type: ${LINKED_TYPES.join(', ')}.`, status: 400 };
  const r = rec(msc);
  const code = { 'Additions & Corrections': 'AC', Retraction: 'RET', 'Editor Retraction': 'ERET', 'Expression of Concern': 'EOC' }[type];
  const n = r.linked.filter(l => l.type === type).length + 1;
  const item = { id: `${msc.id}-${code}${n}`, type, note: String(note || '').slice(0, 1000), at: new Date().toISOString(), by, status: 'Invited' };
  r.linked.push(item);
  log(msc, by, `Linked submission created: ${type}`, item.id);
  return { ok: true, item };
}

// ---------- IA-07 / IA-08: resolutions ----------

function resolve(msc, by, role, clauseId, decision, rationale, basis) {
  if (![...COI_CLAUSES, ...SANCTION_CLAUSES].includes(clauseId)) return { error: 'Only conflict-of-interest (I-14 to I-16) and sanctions (I-17) signals are resolved here.', status: 400 };
  if (!RESOLUTIONS.includes(decision)) return { error: 'Choose Confirm, Dismiss or Escalate.', status: 400 };
  if (!String(rationale || '').trim()) return { error: 'Add the rationale for the decision.', status: 400 };
  const r = rec(msc);
  r.resolutions[clauseId] = { decision, rationale: String(rationale).slice(0, 2000), by, role, at: new Date().toISOString(), basis: String(basis || '').slice(0, 2000) };
  log(msc, by, `${clauseId} ${decision.toLowerCase()}`, rationale);
  if (decision === 'Escalated') {
    r.flags.push({ id: store.nextId('FLG'), at: new Date().toISOString(), by, role, category: clauseId === 'I-17' ? 'Sanctions / compliance' : 'Conflict of interest', text: `${clauseId} escalated: ${rationale}`, status: 'Open' });
  }
  return { ok: true };
}

// ---------- IA-09: communications ----------

function flag(msc, by, role, category, text) {
  if (!FLAG_CATEGORIES.includes(category)) return { error: 'Choose a concern category.', status: 400 };
  if (!String(text || '').trim()) return { error: 'Describe the concern for the Publishing Integrity Office.', status: 400 };
  const item = { id: store.nextId('FLG'), at: new Date().toISOString(), by, role, category, text: String(text).slice(0, 4000), status: 'Open' };
  rec(msc).flags.push(item);
  log(msc, by, 'Flagged for PIO review', `${category}: ${text}`);
  return { ok: true, item };
}

function setFlagStatus(msc, by, flagId, status) {
  const f = rec(msc).flags.find(x => x.id === flagId);
  if (!f) return { error: 'Flag not found.', status: 404 };
  if (!['Open', 'In review', 'Closed'].includes(status)) return { error: 'Invalid status.', status: 400 };
  f.status = status;
  f.updatedAt = new Date().toISOString();
  f.updatedBy = by;
  log(msc, by, `PIO flag ${status.toLowerCase()}`, f.category);
  return { ok: true };
}

function saveFile(file) {
  if (!file) return null;
  fs.mkdirSync(FILE_DIR, { recursive: true });
  const id = crypto.randomBytes(12).toString('hex');
  fs.writeFileSync(path.join(FILE_DIR, id), file.buffer);
  return { id, name: String(file.originalname || 'file').slice(0, 200), size: file.size, type: file.mimetype || 'application/octet-stream' };
}

function message(msc, by, role, text, file, pioOnly) {
  if (!String(text || '').trim() && !file) return { error: 'Write a message or attach a file.', status: 400 };
  const item = { id: store.nextId('MSG'), at: new Date().toISOString(), by, role, text: String(text || '').slice(0, 8000), files: file ? [saveFile(file)] : [], pioOnly: !!pioOnly && role === 'PIO' };
  rec(msc).messages.push(item);
  log(msc, by, item.pioOnly ? 'PIO-only note added' : 'Message on the MSC record', item.files.length ? `with file ${item.files[0].name}` : '');
  return { ok: true, item };
}

function findFile(fileId) {
  if (!/^[a-f0-9]{24}$/.test(fileId || '')) return null;
  for (const m of store.get().mscs) {
    for (const msg of (m.pio && m.pio.messages) || []) {
      const f = (msg.files || []).find(x => x && x.id === fileId);
      if (f) return { msc: m, msg, file: f, path: path.join(FILE_DIR, fileId) };
    }
  }
  return null;
}

// ---------- views ----------

/** What the editorial office sees of the PIO record (no PIO-only notes or history). */
function editorialView(m) {
  const r = m.pio || {};
  return {
    state: r.state || null,
    restrictedAccept: r.restrictedAccept ? { at: r.restrictedAccept.at, reason: r.restrictedAccept.reason } : null,
    postPublication: r.postPublication || null,
    flags: r.flags || [],
    messages: (r.messages || []).filter(x => !x.pioOnly),
    resolutions: r.resolutions || {},
    linked: r.linked || []
  };
}

/** Badges for dashboard rows. */
function rowBadges(m) {
  const r = m.pio;
  if (!r) return null;
  return {
    restrictedAccept: !!r.restrictedAccept,
    postPublication: !!r.postPublication,
    openFlags: (r.flags || []).filter(f => f.status !== 'Closed').length,
    linked: (r.linked || []).length,
    released: r.state === 'Released'
  };
}

/** Conflict-of-interest and sanctions signals with their basis (IA-07 / IA-08). */
function signals(validation) {
  return ((validation && validation.results) || []).filter(r => [...COI_CLAUSES, ...SANCTION_CLAUSES].includes(r.id) && r.status !== 'pass')
    .map(r => ({ id: r.id, kind: r.id === 'I-17' ? 'Sanctions' : 'Conflict of interest', status: r.status, check: r.check, finding: r.finding, basis: (r.evidence || []).join(' · ') }));
}

// ---------- IA-03: downstream feed (Snowflake / NERDS) ----------

function nerdsRows(integrityViewFn) {
  const rows = [];
  store.get().mscs.forEach(m => {
    const iv = integrityViewFn(m);
    const v = iv.validation;
    const pioState = (m.pio && m.pio.state) || 'None';
    ((v && v.results) || []).forEach(r => rows.push({
      msc_id: m.id, journal_id: m.journalId, submitted_at: m.submittedAt, clause_id: r.id, ia_area: r.clause, status: r.status, severity: r.severity,
      tool: (cfg().tools.find(t => t.clauses.includes(r.id)) || {}).name || '', visibility: pioOnlyClauses().has(r.id) ? 'PIO only' : 'Editorial office',
      msc_score: iv.score, pio_state: pioState, restricted_accept: restrictedAccept(m) ? 'Y' : 'N', decision: m.decision ? m.decision.type : ''
    }));
  });
  return rows;
}

// ---------- demo data (added once, without changing the existing MSCs' workflow) ----------

/**
 * Adds the PIO configuration and a few demo cases the first time the app runs
 * on a database without them: two quarantined submissions (copies of seed
 * MSCs, so no existing record is hidden), one MSC with Restricted Accept and a
 * PIO conversation, and one accepted MSC ready for post-publication review.
 */
function ensureDemo() {
  const db = store.get();
  if (db.pio && db.pio.demoSeeded) return false;
  const c = cfg();
  const now = Date.now();
  const iso = h => new Date(now - h * 36e5).toISOString();
  const seeds = db.mscs.filter(m => m.seed);
  const open = seeds.filter(m => m.reviewStatus === 'Open' && !m.assignedReviewer);
  const copy = (src, hoursAgo, reasons, device) => {
    const m = JSON.parse(JSON.stringify(src));
    m.id = store.nextMscId();
    m.submittedAt = iso(hoursAgo);
    m.versions = [{ ...m.versions[0], submittedAt: m.submittedAt }];
    m.telemetry = { author: { ...(m.telemetry && m.telemetry.author || {}), ip: '203.0.113.x', deviceUuid: device, at: m.submittedAt }, reviewers: {} };
    m.pio = null;
    rec(m).state = 'Quarantined';
    m.pio.quarantine = { at: m.submittedAt, by: 'System (automatic screening)', source: 'auto', reasons };
    m.pio.toolRuns.push({ at: m.submittedAt, by: 'System', trigger: 'Auto-run on submission', tools: c.tools.map(t => t.name), score: m.integrity.score });
    m.pio.history.push({ at: m.submittedAt, by: 'System', action: 'Quarantined', detail: reasons.join(' · ') });
    db.mscs.push(m);
    return m;
  };
  if (open[0]) copy(open[0], 5, [`Device ${DEMO_DEVICE} matches the watch-list: Known paper-mill device (S1 knowledge base)`, 'IP 203.0.113.x matches the watch-list: IP range linked to a paper-mill investigation (demo range)'], DEMO_DEVICE);
  if (open[1]) copy(open[1], 26, ['Author on the watch-list: Dr. Viktor Hallander (Author under PIO investigation (demo))', 'Similarity 43% is above the quarantine threshold of 40%'], crypto.randomUUID());

  const inProg = seeds.find(m => m.reviewStatus === 'In Progress' && m.assignedReviewer);
  if (inProg) {
    const r = rec(inProg);
    r.restrictedAccept = { at: iso(30), by: 'PIO (demo)', reason: 'Image duplication concern under PIO review; peer review may continue.' };
    r.flags.push({ id: store.nextId('FLG'), at: iso(34), by: 'Editorial office (demo)', role: 'Editor', category: 'Image concern', text: 'Panels in Figure 2 look similar to a figure in an earlier submission. Please check before we decide.', status: 'In review', updatedAt: iso(30), updatedBy: 'PIO (demo)' });
    r.messages.push({ id: store.nextId('MSG'), at: iso(29), by: 'PIO (demo)', role: 'PIO', text: 'We have started an image review and set Restricted Accept. You can keep working with the reviewers; please do not accept until we report back.', files: [], pioOnly: false });
    r.messages.push({ id: store.nextId('MSG'), at: iso(28), by: 'PIO (demo)', role: 'PIO', text: 'Internal: compare with the 2025 submission from the same group; request raw images if needed.', files: [], pioOnly: true });
    r.history.push({ at: iso(34), by: 'Editorial office (demo)', action: 'Flagged for PIO review', detail: 'Image concern' }, { at: iso(30), by: 'PIO (demo)', action: 'Restricted Accept set', detail: r.restrictedAccept.reason });
  }
  const accepted = seeds.find(m => m.decision && ['Accept', 'Assign to PE'].includes(m.decision.type));
  if (accepted) {
    const r = rec(accepted);
    r.flags.push({ id: store.nextId('FLG'), at: iso(48), by: 'Reader report (demo)', role: 'PIO', category: 'Image concern', text: 'A reader reported a possible duplicated spectrum after publication. Candidate for post-publication review.', status: 'Open' });
    r.history.push({ at: iso(48), by: 'PIO (demo)', action: 'Post-publication concern logged', detail: 'Reader report' });
  }
  c.demoSeeded = true;
  return true;
}

module.exports = {
  ARTICLE_TYPES, LINKED_TYPES, RESOLUTIONS, FLAG_CATEGORIES, UUID_V4, DEMO_DEVICE,
  cfg, rec, isQuarantined, isPublisherRejected, hiddenFromEditors, restrictedAccept, articleTypeOf,
  pioOnlyClauses, redactForEditorial, screen, autoRunTools, authorPreScreen, onSubmitted,
  quarantine, release, publisherReject, setRestrictedAccept, recordToolRun, reactivate, addLinked,
  resolve, flag, setFlagStatus, message, findFile, editorialView, rowBadges, signals, nerdsRows, ensureDemo
};
