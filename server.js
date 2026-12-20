'use strict';

/**
 * Unified Editorial Platform — working prototype.
 *
 *   Author view : login → MSC upload & integrity check → submit / re-submit
 *   Editor view : login → MSC dashboard (table, filters, KPIs, reviewer modal)
 *                 → MSC review & annotation page (comments, highlight, decision)
 *   Reviewer    : login as one of the reviewers → dashboard of the MSCs assigned
 *                 to that reviewer (no KPIs & Metrics) → same review & decision flow
 *   PIO         : Publishing Integrity Office (IA v1, IA-01 … IA-10) → quarantine
 *                 queue, Restricted Accept, tools, communications, post-publication
 */
const path = require('path');
const express = require('express');
const session = require('express-session');
const multer = require('multer');

const store = require('./src/store');
const { buildSeed, SEED_VERSION } = require('./src/seed');
const { analyzeManuscript, parseForPreview } = require('./src/integrity');
const { buildTemplate } = require('./src/template');
const { JOURNALS, getJournal } = require('./src/journals');
const service = require('./src/service');
const clauses = require('./src/clauses');
const { buildOutline } = require('./src/outline');
const mscExport = require('./src/msc-export');
const assistant = require('./src/assistant');
const { startAstroChat } = require('./src/astro-chat');
const editorDirectory = require('./src/editor-directory');
const usage = require('./src/usage');
const analysis = require('./src/analysis');
const { fetchImage } = require('./src/image-fetch');
const pio = require('./src/pio');
const crypto = require('crypto');

/** IP and device fingerprint of the current request, logged for the I-20 integrity clause. */
function telemetryOf(req) {
  const ip = usage.clientIp(req);
  const ua = req.get('user-agent') || '';
  const h = s => crypto.createHash('sha256').update(s).digest('hex').slice(0, 16);
  const masked = /^\d+\.\d+\.\d+\.\d+$/.test(ip) ? ip.replace(/\.\d+$/, '.x') : ip.replace(/:[^:]*$/, ':x');
  // IA-02: the browser's device ID (UUID v4, same method as S1), sent with every API call.
  const uuid = String(req.get('x-uep-device') || '').toLowerCase();
  return { ip: masked, ipHash: h(ip), device: h(`${ip}|${ua}`), deviceUuid: pio.UUID_V4.test(uuid) ? uuid : null, at: new Date().toISOString() };
}

/** Logs a reviewer's IP/device against the MSC when the reviewer acts on it. */
function logReviewer(req, msc) {
  if (req.session && req.session.user && req.session.user.role === 'Reviewer' && msc && msc.assignedReviewer === req.session.user.reviewerId) {
    service.recordReviewerTelemetry(msc, req.session.user.reviewerId, telemetryOf(req));
  }
}

const PORT = Number(process.env.PORT) || 3000;
const POC_USER = 'Admin';
const POC_PASS = 'Admin';

const app = express();
// Behind Render's (or any) HTTPS proxy: trust X-Forwarded-* so secure cookies work.
app.set('trust proxy', 1);
const IS_PROD = process.env.NODE_ENV === 'production';
const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 15 * 1024 * 1024 } });

app.use(express.json({ limit: '1mb' }));
app.use(session({
  secret: process.env.SESSION_SECRET || 'uep-prototype-secret',
  resave: false,
  saveUninitialized: false,
  proxy: true,
  cookie: { httpOnly: true, sameSite: 'lax', secure: IS_PROD, maxAge: 8 * 3600 * 1000 }
}));

// Health check for hosting platforms (Render, load balancers)
app.get('/healthz', (req, res) => res.json({ ok: true, mscs: store.load() ? store.get().mscs.length : 0 }));

// ---------- auth ----------

const ROLES = ['Author', 'Editor', 'Reviewer', 'PIO'];
const homeFor = u => (u.role === 'Author' ? '/author' : u.role === 'PIO' ? '/integrity' : '/dashboard');
const DISPLAY = { Editor: 'Admin (Editor)', Author: 'Admin (Author)', PIO: 'Admin (Publishing Integrity Office)' };
const isReviewer = req => req.session.user && req.session.user.role === 'Reviewer';
/** A reviewer only sees and works on the MSCs assigned to them. */
function canAccessMsc(req, msc) {
  // IA-04: quarantined / Publisher Rejected MSCs are not visible to the editorial office.
  if (msc && pio.hiddenFromEditors(msc) && req.session.user && req.session.user.role !== 'PIO') return false;
  return !isReviewer(req) || (!!msc && msc.assignedReviewer === req.session.user.reviewerId);
}

/** Reviewer profiles offered on the login page (the reviewer with most active MSCs first). */
function reviewerProfiles() {
  const db = store.get();
  return db.reviewers.map(r => {
    const mine = db.mscs.filter(m => m.assignedReviewer === r.id);
    return { id: r.id, name: r.name, affiliation: r.affiliation, assigned: mine.length, active: mine.filter(m => m.reviewStatus !== 'Complete').length };
  }).sort((a, b) => b.active - a.active || b.assigned - a.assigned || a.name.localeCompare(b.name));
}

function requireRole(...roles) {
  return (req, res, next) => {
    const u = req.session.user;
    if (!u) return req.path.startsWith('/api') || req.originalUrl.startsWith('/api') ? res.status(401).json({ error: 'Not logged in' }) : res.redirect('/login');
    if (roles.length && !roles.includes(u.role)) {
      return req.originalUrl.startsWith('/api') ? res.status(403).json({ error: 'Not permitted for this role' }) : res.redirect(homeFor(u));
    }
    next();
  };
}

app.post('/api/login', (req, res) => {
  const { username, password, role, client } = req.body || {};
  if (username !== POC_USER || password !== POC_PASS) {
    usage.audit(req, 'login.failed', { attemptedUser: String(username || '').slice(0, 60) });
    return res.status(401).json({ error: 'Invalid username or password.' });
  }
  if (!ROLES.includes(role)) {
    return res.status(400).json({ error: 'Choose the Author, Editor, Reviewer or Integrity Office view.' });
  }
  let reviewer = null;
  if (role === 'Reviewer') {
    const db = store.get();
    const wanted = (req.body || {}).reviewerId || (reviewerProfiles()[0] || {}).id;
    reviewer = db.reviewers.find(r => r.id === wanted);
    if (!reviewer) return res.status(400).json({ error: 'Choose the reviewer to sign in as.' });
  }
  req.session.regenerate(err => {
    if (err) return res.status(500).json({ error: 'Could not start a session.' });
    req.session.user = reviewer
      ? { username, role, reviewerId: reviewer.id, displayName: `${reviewer.name} (Reviewer)` }
      : { username, role, displayName: DISPLAY[role] };
    const s = usage.startSession(req, client || {});
    usage.audit(req, 'login', { footprint: s.footprint, location: s.location.label, browser: s.browser, device: s.device });
    res.json({ ok: true, redirect: homeFor(req.session.user) });
  });
});

// Reviewer profiles for the login page's "Sign in as reviewer" picker (names only).
app.get('/api/login/reviewers', (req, res) => res.json(reviewerProfiles()));

app.post('/api/logout', (req, res) => {
  const s = usage.endSession(req, 'Logged out');
  if (req.session.user) usage.audit(req, 'logout', s ? { durationSeconds: Math.round((new Date(s.endedAt) - new Date(s.startedAt)) / 1000), pageViews: s.pages.length } : {});
  req.session.destroy(() => res.json({ ok: true }));
});

app.get('/api/me', requireRole(), (req, res) => res.json(req.session.user));

// ---------- pages ----------

const page = name => (req, res) => res.sendFile(path.join(__dirname, 'public', `${name}.html`));
app.get('/', (req, res) => {
  const u = req.session.user;
  res.redirect(!u ? '/login' : homeFor(u));
});
app.get('/login', page('login'));
app.get('/author', requireRole('Author'), page('author'));
app.get('/dashboard', requireRole('Editor', 'Reviewer'), page('dashboard'));
// Review & Feedback page: the reviewer only. Editors read the feedback from the dashboard / Editorial Team.
app.get('/review/:id', requireRole('Reviewer'), page('review'));
app.get('/metrics', requireRole(), page('metrics'));
app.get('/outline', requireRole('Reviewer'), page('outline'));
// Editorial Team directory: Editors only. Authors and Reviewers who open the link are sent to their home page.
app.get('/editors', requireRole('Editor'), page('editors'));
// Integrity Office: Publishing Integrity Office staff only (IA-01).
app.get('/integrity', requireRole('PIO'), page('integrity'));
// Documentation: requirements (use cases, swimlane, process flow) and release notes. Every signed-in role.
app.get('/documentation', requireRole(), page('documentation'));
const DOCS_DIR = path.join(__dirname, 'src', 'docs');
app.get('/api/docs/requirements', requireRole(), (req, res) => res.sendFile(path.join(DOCS_DIR, 'use-cases.json')));
app.get('/api/docs/release-notes', requireRole(), (req, res) => res.sendFile(path.join(DOCS_DIR, 'release-notes.json')));
const DOC_DIAGRAMS = { swimlane: 'swimlane-e2e.svg', 'process-flow': 'process-flow.svg' };
app.get('/api/docs/diagram/:name', requireRole(), (req, res) => {
  const file = DOC_DIAGRAMS[req.params.name];
  if (!file) return res.status(404).json({ error: 'Unknown diagram' });
  res.set({ 'Content-Type': 'image/svg+xml', 'X-Content-Type-Options': 'nosniff' });
  res.sendFile(path.join(DOCS_DIR, file));
});
// Outline Tool: fetch a web image pasted into a note (other sites block cross-site reads), so the
// browser can keep it inside the note and draw it into the PDF export. Reviewers only.
app.get('/api/outline/image', requireRole('Reviewer'), async (req, res) => {
  try {
    const img = await fetchImage(req.query.url);
    res.set({ 'Content-Type': img.type, 'Cache-Control': 'private, max-age=600', 'X-Content-Type-Options': 'nosniff', 'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'", 'Content-Disposition': 'inline' });
    res.send(img.buffer);
  } catch (e) {
    res.status(e.status || 502).json({ error: e.message || 'The image could not be downloaded.' });
  }
});
// Reviewer-facing invitation page: reached from the invitation e-mail, no login needed.
app.get('/invite/:token', page('invite'));

app.use('/vendor/fonts', express.static(path.join(__dirname, 'node_modules', '@fontsource', 'roboto', 'files'), { maxAge: '30d' }));
app.use('/vendor/katex', express.static(path.join(__dirname, 'node_modules', 'katex', 'dist'), { maxAge: '30d' }));
app.use('/vendor/jspdf', express.static(path.join(__dirname, 'node_modules', 'jspdf', 'dist'), { maxAge: '30d' }));
app.use('/vendor/html2canvas', express.static(path.join(__dirname, 'node_modules', 'html2canvas', 'dist'), { maxAge: '30d' }));
app.use('/vendor/chart.js', express.static(path.join(__dirname, 'node_modules', 'chart.js', 'dist')));
app.use(express.static(path.join(__dirname, 'public'), { index: false }));
app.use('/samples', requireRole(), express.static(path.join(__dirname, 'samples')));

// ---------- shared ----------

app.get('/api/journals', requireRole(), (req, res) => {
  res.json(JOURNALS.map(j => ({ id: j.id, name: j.name, shortName: j.shortName, acronym: j.acronym, genre: j.genre, context: j.context, limits: j.limits, coden: j.coden, cover: j.cover, homepage: `https://pubs.acs.org/journal/${j.coden}` })));
});

app.get('/api/template/:journalId', requireRole(), async (req, res, next) => {
  try {
    const j = getJournal(req.params.journalId);
    if (!j) return res.status(404).json({ error: 'Unknown journal' });
    const buf = await buildTemplate(j.id);
    res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document');
    res.setHeader('Content-Disposition', `attachment; filename="${j.id}-MSC-Template.docx"`);
    res.send(buf);
  } catch (e) { next(e); }
});

// ---------- usage tracking & metrics ----------

app.post('/api/track/page', requireRole(), (req, res) => {
  const { path: p, title } = req.body || {};
  const s = usage.trackPage(req, { path: p, title });
  if (s) usage.audit(req, 'page.view', { path: String(p || '').slice(0, 160) });
  res.json({ ok: !!s });
});

app.post('/api/track/heartbeat', requireRole(), (req, res) => {
  res.json({ ok: !!usage.heartbeat(req) });
});

// sendBeacon on page hide/unload (text/plain or JSON body; either is fine)
app.post('/api/track/leave', express.text({ type: '*/*', limit: '2kb' }), (req, res) => {
  if (req.session.user) usage.heartbeat(req, { leaving: true });
  res.status(204).end();
});

app.get('/api/metrics', requireRole(), (req, res) => {
  const days = Math.min(365, Math.max(1, Number(req.query.days) || 30));
  res.json({ ...usage.metrics({ days }), currentSessionId: req.session.usageId || null });
});

app.get('/api/metrics/audit', requireRole(), (req, res) => {
  const { event, user, q } = req.query;
  res.json(usage.readAudit({ limit: Math.min(5000, Number(req.query.limit) || 500), event, user, q }));
});

app.get('/api/metrics/export/:kind', requireRole(), (req, res) => {
  let csv;
  if (req.params.kind === 'audit') csv = usage.auditCsv(usage.readAudit({ limit: 1e6 }).entries);
  else if (req.params.kind === 'sessions') csv = usage.sessionsCsv(usage.metrics({ days: 365 }).sessions);
  else return res.status(404).json({ error: 'Unknown export' });
  usage.audit(req, 'metrics.export', { kind: req.params.kind });
  res.setHeader('Content-Type', 'text/csv; charset=utf-8');
  res.setHeader('Content-Disposition', `attachment; filename="uep-${req.params.kind}-${new Date().toISOString().slice(0, 10)}.csv"`);
  res.send(csv);
});

// ---------- reviewer invitation (public, token-protected) ----------

function invitationView(found) {
  const { msc, invitation } = found;
  const db = store.get();
  const reviewer = db.reviewers.find(r => r.id === invitation.reviewerId);
  const journal = getJournal(msc.journalId);
  return {
    status: invitation.status,
    sentAt: invitation.sentAt,
    respondedAt: invitation.respondedAt,
    reviewer: reviewer ? { name: reviewer.name, email: service.reviewerEmail(reviewer), affiliation: reviewer.affiliation } : null,
    msc: { id: msc.id, title: msc.title, authors: msc.authors, abstract: msc.abstract, journal: journal ? journal.name : msc.journalId, reviewStatus: msc.reviewStatus }
  };
}

app.get('/api/invitations/:token', (req, res) => {
  const found = service.findInvitation(req.params.token);
  if (!found) return res.status(404).json({ error: 'This invitation link is not valid or has been replaced by a newer invitation.' });
  usage.audit(req, 'invitation.viewed', { mscId: found.msc.id, reviewerId: found.invitation.reviewerId, status: found.invitation.status });
  res.json(invitationView(found));
});

app.post('/api/invitations/:token/respond', (req, res) => {
  const accept = !!(req.body || {}).accept;
  const out = service.respondInvitation(req.params.token, accept);
  if (out.error) return res.status(out.status).json({ error: out.error });
  if (accept) service.recordReviewerTelemetry(out.msc, out.invitation.reviewerId, telemetryOf(req));
  store.save();
  usage.audit(req, accept ? 'invitation.accepted' : 'invitation.declined', { mscId: out.msc.id, reviewerId: out.invitation.reviewerId });
  res.json(invitationView(out));
});

// ---------- author ----------

// MSC XML / JSON download (UEP MSC Exchange 1.0). The uploaded .docx is kept in
// memory for an hour so the Author can download both formats after the preview;
// the export itself is built on first download and reused.
const EXPORT_TTL_MS = 60 * 60 * 1000;
const EXPORT_MAX = 12;
const exportCache = new Map();
function rememberUpload(username, file) {
  const now = Date.now();
  for (const [k, v] of exportCache) if (now - v.at > EXPORT_TTL_MS) exportCache.delete(k);
  while (exportCache.size >= EXPORT_MAX) exportCache.delete(exportCache.keys().next().value);
  const id = crypto.randomBytes(12).toString('hex');
  exportCache.set(id, { owner: username, at: now, buffer: file.buffer, fileName: file.originalname, doc: null });
  return id;
}
function exportFileName(fileName, format) {
  const base = String(fileName || 'msc').replace(/\.docx$/i, '').replace(/[^A-Za-z0-9._-]+/g, '_').slice(0, 80) || 'msc';
  return `${base}.uep-msc.${format}`;
}
async function sendExport(req, res, entry, format) {
  if (!entry.doc) entry.doc = mscExport.buildExport(entry.buffer, entry.fileName, { exportedBy: req.session.user.username });
  let doc;
  try { doc = await entry.doc; } catch (e) { entry.doc = null; throw e; }
  const body = format === 'xml' ? mscExport.toXml(doc) : mscExport.toJson(doc);
  usage.audit(req, 'msc.export', { file: entry.fileName, format, figures: doc.statistics.figures, tables: doc.statistics.tables, graphs: doc.statistics.graphs, equations: doc.statistics.equations });
  res.set('Content-Type', format === 'xml' ? 'application/xml; charset=utf-8' : 'application/json; charset=utf-8');
  res.set('Content-Disposition', `attachment; filename="${exportFileName(entry.fileName, format)}"`);
  res.send(body);
}

app.get('/api/author/export/:id/:format', requireRole('Author'), async (req, res, next) => {
  try {
    const format = String(req.params.format).toLowerCase();
    if (!['xml', 'json'].includes(format)) return res.status(400).json({ error: 'Format must be xml or json.' });
    const entry = exportCache.get(req.params.id);
    if (!entry || entry.owner !== req.session.user.username || Date.now() - entry.at > EXPORT_TTL_MS) {
      return res.status(404).json({ error: 'The uploaded MSC is no longer available for download. Upload the MSC again.' });
    }
    await sendExport(req, res, entry, format);
  } catch (e) {
    if (e.status === 422) return res.status(422).json({ error: e.message });
    next(e);
  }
});

// One-step API: upload a .docx and get the export back (?format=xml|json).
app.post('/api/author/export', requireRole('Author'), (req, res, next) => {
  upload.single('msc')(req, res, err => {
    if (err) return res.status(400).json({ error: err.code === 'LIMIT_FILE_SIZE' ? 'The file is larger than the 15 MB limit.' : err.message });
    next();
  });
}, async (req, res, next) => {
  try {
    const format = String(req.query.format || (req.body || {}).format || 'json').toLowerCase();
    if (!['xml', 'json'].includes(format)) return res.status(400).json({ error: 'Format must be xml or json.' });
    if (!req.file) return res.status(400).json({ error: 'Choose an MSC file (.docx) to upload.' });
    await sendExport(req, res, { buffer: req.file.buffer, fileName: req.file.originalname, doc: null }, format);
  } catch (e) {
    if (e.status === 422) return res.status(422).json({ error: e.message });
    next(e);
  }
});

app.post('/api/author/check', requireRole('Author'), (req, res, next) => {
  upload.single('msc')(req, res, err => {
    if (err) {
      const msg = err.code === 'LIMIT_FILE_SIZE' ? 'The file is larger than the 15 MB limit.' : err.message;
      return res.status(400).json({ error: msg });
    }
    next();
  });
}, async (req, res, next) => {
  try {
    const { journalId, mscId } = req.body;
    if (!getJournal(journalId)) return res.status(400).json({ error: 'Select a journal for the MSC.' });
    if (!req.file) return res.status(400).json({ error: 'Choose an MSC file (.docx) to upload.' });
    const db = store.get();
    let revising = null;
    if (mscId) {
      revising = db.mscs.find(m => m.id === mscId && m.owner === req.session.user.username);
      if (!revising) return res.status(404).json({ error: 'MSC not found.' });
      if (!(revising.decision && revising.decision.type === 'Revise' && revising.feedbackStatus === 'In Progress')) {
        return res.status(409).json({ error: 'This MSC is not awaiting a revision.' });
      }
    }
    const telemetry = telemetryOf(req);
    const env = revising
      ? { ...service.screeningEnv({ msc: revising }), stage: 'revision upload', timing: {}, telemetry: { author: telemetry, reviewers: {} } }
      : service.screeningEnv({ journalId, owner: req.session.user.username, telemetry });
    const report = await analyzeManuscript({
      buffer: req.file.buffer,
      originalName: req.file.originalname,
      journalId,
      corpus: service.corpusFor(revising ? revising.id : null),
      imageIndex: service.imageIndexFor(revising ? revising.id : null),
      env
    });
    const previous = db.checks.filter(c => c.owner === req.session.user.username && c.fileTitle === (report.meta.title || req.file.originalname)).length;
    const check = {
      id: store.nextId('CHK'),
      owner: req.session.user.username,
      createdAt: new Date().toISOString(),
      fileName: req.file.originalname,
      fileTitle: report.meta.title || req.file.originalname,
      journalId,
      revisingMscId: revising ? revising.id : null,
      attempt: previous + 1,
      telemetry,
      report
    };
    // IA-02 / IA-03 / IA-04: device ID recorded, tools that auto-run, pre-screen outcome
    check.screening = report.valid ? pio.authorPreScreen(report, telemetry) : null;
    db.checks.push(check);
    // keep only the latest 50 checks to bound file size
    if (db.checks.length > 50) db.checks.splice(0, db.checks.length - 50);
    store.save();
    usage.audit(req, 'msc.integrity-check', { checkId: check.id, file: check.fileName, journalId, score: report.score, passed: report.passed, revising: check.revisingMscId });
    res.json({
      checkId: check.id,
      attempt: check.attempt,
      revisingMscId: check.revisingMscId,
      fileName: req.file.originalname,
      // UC-30: author blinding — no editor / reviewer detail in the Author's validation view
      report: { ...service.compactReport(report), validation: clauses.forAuthor(report.validation) },
      screening: check.screening,
      preview: report.html ? buildOutline(report.html, report) : null,
      exportId: report.valid ? rememberUpload(req.session.user.username, req.file) : null
    });
  } catch (e) { next(e); }
});

// Organized, read-only preview of an uploaded MSC — shown before the integrity check.
app.post('/api/author/preview', requireRole('Author'), (req, res, next) => {
  upload.single('msc')(req, res, err => {
    if (err) return res.status(400).json({ error: err.code === 'LIMIT_FILE_SIZE' ? 'The file is larger than the 15 MB limit.' : err.message });
    next();
  });
}, async (req, res, next) => {
  try {
    if (!req.file) return res.status(400).json({ error: 'Choose an MSC file (.docx) to upload.' });
    const parsed = await parseForPreview(req.file.buffer, req.file.originalname);
    if (!parsed.valid) return res.status(422).json({ error: parsed.formatErrors.map(e => `${e.message} ${e.remediation}`).join(' ') });
    res.json({ fileName: req.file.originalname, preview: buildOutline(parsed.html, parsed), exportId: rememberUpload(req.session.user.username, req.file) });
  } catch (e) { next(e); }
});

app.post('/api/author/submit', requireRole('Author'), (req, res) => {
  const db = store.get();
  const check = db.checks.find(c => c.id === (req.body || {}).checkId && c.owner === req.session.user.username);
  if (!check) return res.status(404).json({ error: 'MSC validation not found. Upload the MSC again.' });
  if (check.submittedMscId) return res.status(409).json({ error: `Already submitted as ${check.submittedMscId}.` });
  if (!check.report.passed) {
    return res.status(422).json({ error: `MSC validation score ${check.report.score}/10 is not above 6. Incorporate the feedback and re-submit the MSC.` });
  }
  let msc;
  if (check.revisingMscId) {
    msc = db.mscs.find(m => m.id === check.revisingMscId);
    service.reviseMsc(msc, { report: check.report, fileName: check.fileName, telemetry: check.telemetry });
  } else {
    msc = service.createMsc({ report: check.report, fileName: check.fileName, owner: check.owner, telemetry: check.telemetry });
  }
  // IA-04: automatic screening; a hit holds the MSC in quarantine for the PIO
  const screened = pio.onSubmitted(msc, check.report);
  check.submittedMscId = msc.id;
  delete check.report.html;
  delete check.report.text;
  store.save();
  usage.audit(req, check.revisingMscId ? 'msc.resubmitted' : 'msc.submitted', { mscId: msc.id, journalId: msc.journalId, score: check.report.score });
  if (screened.hold) usage.audit(req, 'msc.quarantined', { mscId: msc.id, reasons: screened.reasons.length });
  res.json({ ok: true, mscId: msc.id, revision: !!check.revisingMscId, held: screened.hold });
});

app.get('/api/author/submissions', requireRole('Author'), (req, res) => {
  const db = store.get();
  res.json(db.mscs.filter(m => m.owner === req.session.user.username)
    .sort((a, b) => new Date(b.submittedAt) - new Date(a.submittedAt))
    .map(service.authorView));
});

// Transfer proposals awaiting the Author. In this single-author prototype the
// Author account also answers for the seeded demo MSCs (owner 'seed').
const authorOwns = (req, m) => m.owner === req.session.user.username || m.owner === 'seed';

app.get('/api/author/notifications', requireRole('Author'), (req, res) => {
  const db = store.get();
  res.json(db.mscs.filter(m => m.pendingTransfer && authorOwns(req, m))
    .sort((a, b) => new Date(b.pendingTransfer.at) - new Date(a.pendingTransfer.at))
    .map(m => ({ kind: 'transfer', mscId: m.id, title: m.title, authorName: m.authorName, demo: m.owner === 'seed', ...service.transferRequestView(m.pendingTransfer) })));
});

app.post('/api/author/mscs/:id/transfer-response', requireRole('Author'), (req, res) => {
  const msc = store.get().mscs.find(m => m.id === req.params.id && authorOwns(req, m));
  if (!msc) return res.status(404).json({ error: 'MSC not found' });
  if (!msc.pendingTransfer) return res.status(409).json({ error: 'There is no transfer awaiting your response for this MSC.' });
  const { approve, comment } = req.body || {};
  if (typeof approve !== 'boolean') return res.status(400).json({ error: 'Approve or reject the transfer.' });
  const out = service.respondTransfer(msc, { approve, comment, by: req.session.user.displayName });
  store.save();
  usage.audit(req, approve ? 'msc.transfer.approved' : 'msc.transfer.rejected', { mscId: msc.id, from: out.from, to: out.to });
  if (approve) usage.audit(req, 'msc.transferred', { mscId: msc.id, from: out.from, to: out.to, stage: out.stage });
  res.json({ ok: true, status: out.status, msc: service.authorView(msc) });
});

// ---------- editor ----------

// Editors see every MSC; a reviewer sees only the MSCs assigned to them.
app.get('/api/editor/mscs', requireRole('Editor', 'Reviewer'), (req, res) => {
  const db = store.get();
  const reviewerId = isReviewer(req) ? req.session.user.reviewerId : null;
  res.json({
    now: new Date().toISOString(),
    role: req.session.user.role,
    reviewerId,
    editors: db.editors.map(e => ({ id: e.id, name: e.name, activeLoad: service.editorLoad(e.id) })),
    reviewers: db.reviewers.filter(r => !reviewerId || r.id === reviewerId).map(r => ({ id: r.id, name: r.name })),
    mscs: db.mscs.filter(m => !pio.hiddenFromEditors(m) && (!reviewerId || m.assignedReviewer === reviewerId))
      .map(service.dashboardRow).sort((a, b) => new Date(b.submittedAt) - new Date(a.submittedAt))
  });
});

// Editor Assistant (dashboard chatbot): Editors only. Authors, Reviewers and the Integrity Office get 403.
app.get('/api/assistant/kb', requireRole('Editor'), (req, res) => res.json(assistant.kb()));
app.post('/api/assistant/ask', requireRole('Editor'), (req, res) => {
  const { q, tzOffset } = req.body || {};
  if (!String(q || '').trim()) return res.status(400).json({ error: 'Type a question.' });
  res.json(assistant.ask({ q, tzOffset: Number(tzOffset) }));
});

// Editorial Team directory data (Editors only).
app.get('/api/editors/directory', requireRole('Editor'), (req, res) => {
  const j = String(req.query.journal || '');
  if (j && !getJournal(j)) return res.status(400).json({ error: 'Unknown journal' });
  res.json(editorDirectory.directory({ journalId: j || null }));
});

// The signed-in reviewer accepts or declines the invitation for an MSC from the dashboard.
app.post('/api/reviewer/mscs/:id/respond', requireRole('Reviewer'), (req, res) => {
  const msc = store.get().mscs.find(m => m.id === req.params.id);
  if (!msc || !canAccessMsc(req, msc)) return res.status(404).json({ error: 'MSC not found' });
  if (!msc.invitation || msc.invitation.status !== 'Pending') return res.status(409).json({ error: 'There is no pending invitation for this MSC.' });
  const accept = !!(req.body || {}).accept;
  const out = service.respondInvitation(msc.invitation.token, accept);
  if (out.error) return res.status(out.status).json({ error: out.error });
  if (accept) logReviewer(req, msc);
  store.save();
  usage.audit(req, accept ? 'invitation.accepted' : 'invitation.declined', { mscId: msc.id, reviewerId: req.session.user.reviewerId, via: 'dashboard' });
  res.json({ ok: true, accepted: accept, row: accept ? service.dashboardRow(msc) : null });
});

// Current dashboard row of one MSC: used by the refresh icon beside a pending
// reviewer to check whether the invitation has been accepted.
app.get('/api/editor/mscs/:id', requireRole('Editor', 'Reviewer'), (req, res) => {
  const msc = store.get().mscs.find(m => m.id === req.params.id);
  if (!msc || !canAccessMsc(req, msc)) return res.status(404).json({ error: 'MSC not found' });
  res.json(service.dashboardRow(msc));
});

app.get('/api/editor/mscs/:id/reviewers', requireRole('Editor'), (req, res) => {
  const msc = store.get().mscs.find(m => m.id === req.params.id);
  if (!msc) return res.status(404).json({ error: 'MSC not found' });
  res.json({ msc: service.dashboardRow(msc), reviewers: service.suggestReviewers(msc) });
});

app.post('/api/editor/mscs/:id/assign', requireRole('Editor'), (req, res) => {
  const db = store.get();
  const msc = db.mscs.find(m => m.id === req.params.id);
  if (!msc) return res.status(404).json({ error: 'MSC not found' });
  if (msc.reviewStatus === 'Complete') return res.status(409).json({ error: 'Review is complete; the reviewer can no longer be changed.' });
  if (msc.reviewSubmittedAt) return res.status(409).json({ error: 'The reviewer has submitted the feedback; the reviewer can no longer be changed.' });
  const option = service.suggestReviewers(msc).find(r => r.id === (req.body || {}).reviewerId);
  if (!option) return res.status(404).json({ error: 'Reviewer not found' });
  if (!option.available && !option.current) return res.status(409).json({ error: `${option.name} is not available: ${option.reason}.` });
  if (option.current && service.invitationStatus(msc) === 'Accepted') return res.status(409).json({ error: `${option.name} has already accepted this review.` });
  if (msc.reviewStatus === 'In Progress' && msc.assignedReviewer && msc.assignedReviewer !== option.id && service.invitationStatus(msc) === 'Accepted') {
    return res.status(409).json({ error: 'The review is in progress with the current reviewer; it can no longer be reassigned.' });
  }
  const reviewer = db.reviewers.find(r => r.id === option.id);
  const previous = msc.assignedReviewer;
  const email = service.inviteReviewer(msc, reviewer, { baseUrl: `${req.protocol}://${req.get('host')}`, invitedBy: req.session.user.displayName });
  store.save();
  usage.audit(req, option.current ? 'invitation.resent' : 'invitation.sent', { mscId: msc.id, reviewerId: reviewer.id, to: email.to, replacedReviewer: previous && previous !== reviewer.id ? previous : undefined });
  res.json({ ok: true, row: service.dashboardRow(msc), email });
});

// Seeded invitation e-mails store a relative link; serve it against this host.
function absoluteLinks(email, req) {
  if (!email.link.startsWith('/')) return email;
  const link = `${req.protocol}://${req.get('host')}${email.link}`;
  return { ...email, link, body: email.body.split(email.link).join(link) };
}

app.get('/api/editor/mscs/:id/invitation', requireRole('Editor'), (req, res) => {
  const msc = store.get().mscs.find(m => m.id === req.params.id);
  if (!msc) return res.status(404).json({ error: 'MSC not found' });
  const email = service.latestInvitationEmail(msc);
  if (!email) return res.status(404).json({ error: 'No invitation e-mail has been sent for this MSC.' });
  res.json({ email: absoluteLinks(email, req), status: service.invitationStatus(msc), respondedAt: msc.invitation.respondedAt, history: msc.invitationHistory || [] });
});

// ---------- review & annotation ----------

// Highlight palette offered to reviewers (see public/js/review.js).
const HIGHLIGHT_COLORS = ['yellow', 'green', 'blue', 'pink', 'orange', 'purple'];

function findMsc(req, res) {
  const msc = store.get().mscs.find(m => m.id === req.params.id);
  if (!msc || !canAccessMsc(req, msc)) { res.status(404).json({ error: 'MSC not found' }); return null; }
  if (req.method !== 'GET') logReviewer(req, msc);
  return msc;
}

function requireReviewable(msc, res) {
  if (msc.reviewStatus === 'Complete') {
    res.status(409).json({ error: 'The review of this MSC is complete; it is read-only.' });
    return false;
  }
  if (!msc.assignedReviewer) {
    res.status(409).json({ error: 'Assign a reviewer to this MSC (Look up reviewer on the dashboard) before it can be reviewed and annotated.' });
    return false;
  }
  if (service.invitationStatus(msc) !== 'Accepted') {
    res.status(409).json({ error: 'The reviewer has not accepted the invitation yet. The review starts once the invitation is accepted.' });
    return false;
  }
  return true;
}

/** Annotation and feedback changes: the assigned reviewer only, until the feedback is submitted. */
function requireEditableFeedback(msc, res) {
  if (!requireReviewable(msc, res)) return false;
  if (msc.reviewSubmittedAt) {
    res.status(409).json({ error: 'The reviewer feedback for this MSC has been submitted; it is read-only.' });
    return false;
  }
  return true;
}

function reviewerName(msc, req) {
  const r = store.get().reviewers.find(x => x.id === msc.assignedReviewer);
  return r ? r.name : req.session.user.displayName;
}

/**
 * Review payload for the signed-in role: PIO-only tool results are hidden
 * (IA-03), and reviewers don't get the editorial office ↔ PIO record (IA-09).
 */
function payloadFor(req, msc) {
  const p = pio.redactForEditorial(service.reviewPayload(msc));
  if (isReviewer(req)) p.pio = { state: p.pio.state, restrictedAccept: p.pio.restrictedAccept, postPublication: p.pio.postPublication, flags: [], messages: [], resolutions: {}, linked: [] };
  return p;
}

app.get('/api/mscs/:id', requireRole('Editor', 'Reviewer'), (req, res) => {
  const msc = findMsc(req, res);
  if (msc) res.json(payloadFor(req, msc));
});

// MSC analysis for the reviewer: summary, integrity check (same rules as the
// Author upload check) and fitment with the journal chosen by the author.
app.get('/api/mscs/:id/analysis', requireRole('Editor', 'Reviewer'), (req, res, next) => {
  try {
    const msc = findMsc(req, res);
    if (!msc) return;
    const out = pio.redactForEditorial(analysis.analyze(msc, service.getContent(msc)));
    usage.audit(req, 'review.msc-analysis', { mscId: msc.id, score: out.integrity.score, fitment: out.fitment.index });
    res.json(out);
  } catch (e) { next(e); }
});

// The review starts when the reviewer opens the MSC (Open → In Progress).
app.post('/api/mscs/:id/start', requireRole('Reviewer'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc || !requireReviewable(msc, res)) return;
  if (msc.reviewStatus === 'Open' && !msc.reviewSubmittedAt) {
    msc.reviewStatus = 'In Progress';
    msc.reviewStartAt = msc.reviewStartAt || new Date().toISOString();
    msc.reviewProgress = Math.max(msc.reviewProgress, 5);
    store.save();
    usage.audit(req, 'review.started', { mscId: msc.id, reviewerId: msc.assignedReviewer });
  }
  res.json(payloadFor(req, msc));
});

app.post('/api/mscs/:id/progress', requireRole('Reviewer'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc || !requireEditableFeedback(msc, res)) return;
  const pct = Math.round(Number((req.body || {}).percent));
  if (Number.isFinite(pct)) {
    // reading progress counts up to 90%; the decision completes the review
    msc.reviewProgress = Math.max(msc.reviewProgress, Math.min(90, pct));
    store.save();
  }
  res.json({ reviewProgress: msc.reviewProgress });
});

app.post('/api/mscs/:id/annotations', requireRole('Reviewer'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc || !requireEditableFeedback(msc, res)) return;
  const { type, start, end, quote, comment, color } = req.body || {};
  if (!['highlight', 'underline', 'comment'].includes(type)) return res.status(400).json({ error: 'Invalid annotation type' });
  if (!quote || typeof quote !== 'string') return res.status(400).json({ error: 'Select some text to annotate' });
  if (type === 'comment' && !(comment || '').trim()) return res.status(400).json({ error: 'Enter a comment' });
  const a = {
    id: store.nextId('AN'),
    type,
    start: Number.isInteger(start) ? start : null,
    end: Number.isInteger(end) ? end : null,
    quote: quote.slice(0, 2000),
    comment: (comment || '').slice(0, 4000),
    color: type === 'highlight' ? (HIGHLIGHT_COLORS.includes(color) ? color : 'yellow') : undefined,
    author: reviewerName(msc, req),
    createdAt: new Date().toISOString()
  };
  msc.annotations.push(a);
  msc.feedbackSavedAt = a.createdAt;
  usage.audit(req, 'review.annotation', { mscId: msc.id, type, annotationId: a.id });
  if (msc.reviewStatus === 'Open') {
    msc.reviewStatus = 'In Progress';
    msc.reviewStartAt = msc.reviewStartAt || a.createdAt;
  }
  store.save();
  res.json(a);
});

app.put('/api/mscs/:id/annotations/:aid', requireRole('Reviewer'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc || !requireEditableFeedback(msc, res)) return;
  const a = msc.annotations.find(x => x.id === req.params.aid);
  if (!a) return res.status(404).json({ error: 'Annotation not found' });
  const body = req.body || {};
  if (body.comment !== undefined) a.comment = String(body.comment || '').slice(0, 4000);
  if (body.color !== undefined) {
    if (a.type !== 'highlight' || !HIGHLIGHT_COLORS.includes(body.color)) return res.status(400).json({ error: 'Invalid highlight colour' });
    a.color = body.color;
  }
  a.updatedAt = new Date().toISOString();
  msc.feedbackSavedAt = a.updatedAt;
  store.save();
  res.json(a);
});

app.delete('/api/mscs/:id/annotations/:aid', requireRole('Reviewer'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc || !requireEditableFeedback(msc, res)) return;
  const before = msc.annotations.length;
  msc.annotations = msc.annotations.filter(x => x.id !== req.params.aid);
  if (msc.annotations.length === before) return res.status(404).json({ error: 'Annotation not found' });
  msc.feedbackSavedAt = new Date().toISOString();
  store.save();
  res.json({ ok: true });
});

app.put('/api/mscs/:id/feedback', requireRole('Reviewer'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc || !requireEditableFeedback(msc, res)) return;
  const body = req.body || {};
  // append: points added from the dashboard's MSC analysis overlay
  const text = String(body.generalFeedback || '');
  msc.generalFeedback = (body.append && msc.generalFeedback ? `${msc.generalFeedback.replace(/\s+$/, '')}\n\n${text}` : text).slice(0, 20000);
  msc.feedbackSavedAt = new Date().toISOString();
  if (msc.reviewStatus === 'Open' && msc.generalFeedback.trim()) {
    msc.reviewStatus = 'In Progress';
    msc.reviewStartAt = msc.reviewStartAt || msc.feedbackSavedAt;
  }
  store.save();
  res.json({ ok: true, savedAt: msc.feedbackSavedAt });
});

// The reviewer submits the feedback (highlights, notes, underlines, general feedback) to the editor.
// The reviewer takes no decision: the editor reviews the feedback and decides.
app.post('/api/mscs/:id/submit-feedback', requireRole('Reviewer'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc || !requireEditableFeedback(msc, res)) return;
  if (!msc.annotations.length && !String(msc.generalFeedback || '').trim()) {
    return res.status(400).json({ error: 'Add at least one highlight, note, underline or general feedback before submitting.' });
  }
  const now = new Date().toISOString();
  msc.reviewSubmittedAt = now;
  msc.reviewStatus = 'In Progress';
  msc.reviewStartAt = msc.reviewStartAt || now;
  msc.reviewProgress = Math.max(msc.reviewProgress, 95);
  store.save();
  usage.audit(req, 'review.feedback-submitted', { mscId: msc.id, reviewerId: msc.assignedReviewer, annotations: msc.annotations.length });
  res.json(payloadFor(req, msc));
});

// Consolidated reviewer feedback for the editor (dashboard control): highlights, notes, underlines.
app.get('/api/editor/mscs/:id/feedback', requireRole('Editor'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc) return;
  if (!msc.reviewSubmittedAt) return res.status(409).json({ error: !msc.assignedReviewer ? 'No reviewer has been assigned to this MSC.' : 'The reviewer has not submitted the feedback yet.' });
  res.json(service.consolidatedFeedback(msc));
});

/**
 * Editor decisions. Transfer to another journal can be made at any stage
 * (before reviewer assignment, during the review or after it); it moves the MSC
 * to the new journal and does NOT complete it. The MSC becomes Complete only
 * when the Editor takes the final decision (Accept, Reject, Revise or Assign to
 * PE), which needs an assigned reviewer whose feedback has been submitted.
 */
app.post('/api/mscs/:id/decision', requireRole('Editor'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc) return;
  const { type, revisionType, alternateJournalId, publishingEditorId, summary } = req.body || {};
  if (type === 'Transfer') return res.status(400).json({ error: 'Transfer is not a final decision. Use Transfer to another journal (POST /api/editor/mscs/:id/transfer).' });
  if (msc.reviewStatus === 'Complete') return res.status(409).json({ error: 'The review of this MSC is complete; a decision has already been taken.' });
  if (!service.DECISIONS.includes(type)) return res.status(400).json({ error: 'Choose a final decision: Accept, Reject, Revise or Assign to PE.' });
  if (msc.pendingTransfer) return res.status(409).json({ error: 'A transfer of this MSC is awaiting the author\u2019s approval. The final decision can be taken once the author has responded.' });
  // IA-05: Restricted Accept — the MSC can't be accepted while the PIO review runs.
  if (['Accept', 'Assign to PE'].includes(type) && pio.restrictedAccept(msc)) {
    return res.status(409).json({ error: 'Accept is restricted on this MSC while the Publishing Integrity Office reviews it. You can keep working with the reviewers, or choose another decision.' });
  }
  if (type !== 'Transfer' && !msc.reviewSubmittedAt) {
    return res.status(409).json({ error: !msc.assignedReviewer ? 'Assign a reviewer first: the final decision is taken on the reviewer’s feedback. A transfer to another journal can be made at any time.' : 'The reviewer has not submitted the feedback yet. The final decision is taken once the feedback is submitted; a transfer to another journal can be made at any time.' });
  }
  if (type === 'Assign to PE') {
    if (!service.peName(publishingEditorId)) return res.status(400).json({ error: 'Select the Publishing Editor (PE) to assign the MSC to.' });
  } else if (publishingEditorId) {
    return res.status(400).json({ error: 'A Publishing Editor can only be selected when the decision is Assign to PE.' });
  }
  if (!String(summary || '').trim()) return res.status(400).json({ error: 'Add a decision summary for the author.' });
  if (type === 'Revise' && !['Minor', 'Major'].includes(revisionType)) return res.status(400).json({ error: 'Choose Minor or Major revision.' });
  if (alternateJournalId) return res.status(400).json({ error: 'An alternate journal belongs to a transfer, not to a final decision.' });
  const now = new Date().toISOString();
  msc.decision = {
    type,
    revisionType: type === 'Revise' ? revisionType : null,
    alternateJournalId: null,
    publishingEditorId: type === 'Assign to PE' ? publishingEditorId : null,
    summary: String(summary).slice(0, 8000),
    decidedAt: now,
    decidedBy: msc.assignedEditor || req.session.user.displayName
  };
  msc.decisionHistory.push({ ...msc.decision, version: msc.versions.length });
  msc.reviewStatus = 'Complete';
  msc.reviewProgress = 100;
  msc.reviewStartAt = msc.reviewStartAt || now;
  msc.completedAt = now;
  msc.feedbackStatus = type === 'Revise' ? 'In Progress' : msc.feedbackStatus;
  store.save();
  usage.audit(req, 'review.decision', { mscId: msc.id, decision: type, revisionType: msc.decision.revisionType, publishingEditorId: msc.decision.publishingEditorId });
  res.json(payloadFor(req, msc));
});

/**
 * Transfer to another journal (Editor): any stage — before reviewer assignment,
 * during the review or after it. Not a final decision. The Editor proposes the
 * transfer and the Author is notified: the MSC moves to the new journal (and
 * its Editor/Reviewer workflow) only when the Author approves. If the Author
 * rejects it, the cycle ends and the MSC's status becomes Transfer-Rejected.
 */
app.post('/api/editor/mscs/:id/transfer', requireRole('Editor'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc) return;
  if (msc.reviewStatus === 'Complete') return res.status(409).json({ error: 'The final decision has been taken on this MSC; it can no longer be transferred.' });
  if (msc.pendingTransfer) return res.status(409).json({ error: 'A transfer of this MSC is already awaiting the author\u2019s approval.' });
  const { journalId, summary } = req.body || {};
  if (!getJournal(journalId) || journalId === msc.journalId) return res.status(400).json({ error: 'Select another journal for the transfer.' });
  if (!String(summary || '').trim()) return res.status(400).json({ error: 'Add a transfer note for the author.' });
  const t = service.proposeTransfer(msc, { to: journalId, summary, by: req.session.user.displayName });
  store.save();
  usage.audit(req, 'msc.transfer.proposed', { mscId: msc.id, from: t.from, to: t.to, stage: t.stage });
  usage.audit(req, 'author.notified', { mscId: msc.id, kind: 'transfer', to: t.to });
  res.json(payloadFor(req, msc));
});

/**
 * Final rejection from the Check Fitment modal (Editor): the Editor is not
 * satisfied with the MSC validation and the integrity check. No reviewer
 * feedback is needed and the decision is final (the MSC is Complete).
 */
const SCREENING_REASONS = ['MSC validation', 'Integrity check', 'Journal fitment'];
app.post('/api/editor/mscs/:id/reject', requireRole('Editor'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc) return;
  if (msc.reviewStatus === 'Complete') return res.status(409).json({ error: 'The final decision has been taken on this MSC.' });
  if (msc.pendingTransfer) return res.status(409).json({ error: 'A transfer of this MSC is awaiting the author\u2019s approval. Wait for the author\u2019s response before rejecting it.' });
  const { summary, reasons } = req.body || {};
  const picked = (Array.isArray(reasons) ? reasons : []).filter(r => SCREENING_REASONS.includes(r));
  if (!picked.some(r => r !== 'Journal fitment')) return res.status(400).json({ error: 'Select what the rejection is based on (MSC validation and/or integrity check).' });
  if (!String(summary || '').trim()) return res.status(400).json({ error: 'Add a rejection summary for the author.' });
  const d = service.rejectOnScreening(msc, { summary, reasons: picked, by: req.session.user.displayName });
  store.save();
  usage.audit(req, 'review.decision', { mscId: msc.id, decision: 'Reject', stage: 'fitment check', reasons: picked, score: d.basis.score });
  res.json(payloadFor(req, msc));
});

// Audit trail and versioning of one MSC (Editor): versions, feedback rounds, workflow events, audit log.
app.get('/api/editor/mscs/:id/history', requireRole('Editor'), (req, res) => {
  const msc = findMsc(req, res);
  if (!msc) return;
  const audit = usage.readAudit({ limit: 1e5 }).entries.filter(e => e.details && e.details.mscId === msc.id).slice(0, 300);
  res.json(service.mscHistory(msc, audit));
});

// ---------- Integrity Office (IA v1: IA-01 … IA-10) ----------
require('./src/pio-routes')({ app, requireRole, upload, store, service, pio, usage, canAccessMsc, telemetryOf });

// ---------- errors ----------

app.use('/api', (req, res) => res.status(404).json({ error: 'Not found' }));
app.use((err, req, res, next) => { // eslint-disable-line no-unused-vars
  console.error(err);
  res.status(500).json({ error: 'Unexpected server error', detail: err.message });
});

async function init() {
  const existing = store.load();
  if (!existing) {
    console.log('No data found — seeding the prototype database…');
    await buildSeed();
  } else if (!existing.meta || (existing.meta.version || 0) < SEED_VERSION) {
    console.log('Data is from an older prototype version — re-seeding for the clause-based MSC validation…');
    if (store.clearContents) store.clearContents();
    await buildSeed();
  }
  // IA v1 Integrity Office configuration and demo cases (added once; existing MSCs keep their workflow)
  if (pio.ensureDemo()) store.save();
  // Editor-led decisions: reviewer feedback submission on existing records (added once)
  if (service.migrateFeedbackWorkflow()) store.save();
  // Transfer no longer completes an MSC: earlier transfers move to the new journal (added once)
  if (service.migrateTransfers()) store.save();
  // MSC validation clause set v2 (consolidated use cases UEP-UC-32 … 40): re-validate stored MSCs once
  if (service.migrateClauseSet()) store.save();
  // Author approval of journal transfers: one demo proposal awaiting the Author (added once)
  if (service.ensureTransferApprovalDemo()) store.save();
}

if (require.main === module) {
  init().then(() => {
    app.listen(PORT, '0.0.0.0', () => console.log(`Unified Editorial Platform running at http://localhost:${PORT}  (login: Admin / Admin)`));
    startAstroChat().catch(e => console.error('Astropods chat could not start:', e && e.message ? e.message : e));
  }).catch(e => { console.error(e); process.exit(1); });
}

module.exports = { app, init };
