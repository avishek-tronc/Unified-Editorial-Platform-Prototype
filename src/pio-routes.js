'use strict';

/**
 * API for the Publishing Integrity Office (IA v1, IA-01 … IA-10) and the
 * editorial office's side of it (flags, messages, COI / sanctions resolutions).
 *
 *   PIO only     /api/pio/...            queue, MSC detail, quarantine, release,
 *                                        Publisher Reject, Restricted Accept,
 *                                        run tools, post-publication, linked
 *                                        submissions, tool config, watch-lists,
 *                                        NERDS export
 *   Editor + PIO /api/mscs/:id/pio/...   flag for PIO review, messages & files,
 *                                        confirm / dismiss / escalate signals
 */
const fs = require('fs');

module.exports = function pioRoutes({ app, requireRole, upload, store, service, pio, usage, canAccessMsc, telemetryOf }) {
  const who = req => req.session.user.displayName;
  const fail = (res, out) => res.status(out.status || 400).json({ error: out.error });

  function mscOr404(req, res) {
    const msc = store.get().mscs.find(m => m.id === req.params.id);
    if (!msc || !canAccessMsc(req, msc)) { res.status(404).json({ error: 'MSC not found' }); return null; }
    return msc;
  }

  function pioRow(m) {
    const row = service.dashboardRow(m);
    const r = m.pio || {};
    return {
      ...row,
      pioState: r.state || null,
      quarantine: r.quarantine || null,
      restrictedAccept: r.restrictedAccept || null,
      postPublication: r.postPublication || null,
      openFlags: (r.flags || []).filter(f => f.status !== 'Closed').length,
      flags: (r.flags || []).length,
      messages: (r.messages || []).length,
      linked: r.linked || [],
      deviceUuid: m.telemetry && m.telemetry.author ? m.telemetry.author.deviceUuid || null : null,
      authorIp: m.telemetry && m.telemetry.author ? m.telemetry.author.ip || null : null,
      decisionType: m.decision ? m.decision.type : null,
      signals: pio.signals(service.integrityView(m).validation).length
    };
  }

  function detail(m) {
    const iv = service.integrityView(m);
    return {
      row: pioRow(m),
      authors: m.authors,
      authorEmail: m.authorEmail,
      abstract: m.abstract,
      integrity: iv,
      pioOnlyClauses: [...pio.pioOnlyClauses()],
      signals: pio.signals(iv.validation),
      screening: pio.screen({ report: { stats: m.integrity.stats, meta: { authors: m.authors } }, telemetry: m.telemetry && m.telemetry.author, authors: m.authors, affiliations: (m.integrity.meta || {}).affiliations, validation: iv.validation }),
      record: pio.rec(m),
      decisionHistory: m.decisionHistory,
      versions: m.versions
    };
  }

  // ----- PIO: overview, queue and MSC detail -----

  app.get('/api/pio/overview', requireRole('PIO'), (req, res) => {
    const db = store.get();
    const rows = db.mscs.map(pioRow).sort((a, b) => new Date(b.submittedAt) - new Date(a.submittedAt));
    const c = pio.cfg();
    res.json({
      now: new Date().toISOString(),
      counts: {
        quarantined: rows.filter(r => r.pioState === 'Quarantined').length,
        restricted: rows.filter(r => r.restrictedAccept).length,
        openFlags: rows.reduce((s, r) => s + r.openFlags, 0),
        postPublication: rows.filter(r => r.postPublication).length,
        publisherRejected: rows.filter(r => r.pioState === 'Publisher Rejected').length
      },
      mscs: rows,
      config: { tools: c.tools, rules: c.rules, watchlist: c.watchlist, articleTypes: pio.ARTICLE_TYPES },
      options: { linkedTypes: pio.LINKED_TYPES, flagCategories: pio.FLAG_CATEGORIES, resolutions: pio.RESOLUTIONS },
      thisDevice: telemetryOf(req).deviceUuid
    });
  });

  app.get('/api/pio/mscs/:id', requireRole('PIO'), (req, res) => {
    const m = mscOr404(req, res);
    if (m) res.json(detail(m));
  });

  const action = (name, fn) => app.post(`/api/pio/mscs/:id/${name}`, requireRole('PIO'), (req, res) => {
    const m = mscOr404(req, res);
    if (!m) return;
    const out = fn(m, req.body || {}, req);
    if (out && out.error) return fail(res, out);
    store.save();
    usage.audit(req, `pio.${name}`, { mscId: m.id });
    res.json(detail(m));
  });
  action('quarantine', (m, b, req) => pio.quarantine(m, who(req), b.reason));
  action('release', (m, b, req) => pio.release(m, who(req), b.note));
  action('publisher-reject', (m, b, req) => pio.publisherReject(m, who(req), b.note));
  action('restrict-accept', (m, b, req) => pio.setRestrictedAccept(m, who(req), !!b.on, b.reason));
  action('run-tools', (m, b, req) => { pio.recordToolRun(m, who(req), Array.isArray(b.tools) ? b.tools : [], service.integrityView(m).score); return { ok: true }; });
  action('reactivate', (m, b, req) => pio.reactivate(m, who(req), b.reason));
  action('linked', (m, b, req) => pio.addLinked(m, who(req), b.type, b.note));
  action('flag-status', (m, b, req) => pio.setFlagStatus(m, who(req), b.flagId, b.status));

  // ----- PIO: configuration (IA-03, IA-04) -----

  app.put('/api/pio/config', requireRole('PIO'), (req, res) => {
    const c = pio.cfg();
    const b = req.body || {};
    (b.tools || []).forEach(t => {
      const tool = c.tools.find(x => x.id === t.id);
      if (!tool) return;
      if (typeof t.autoRun === 'boolean') tool.autoRun = t.autoRun;
      if (['editorial', 'pio'].includes(t.visibility)) tool.visibility = t.visibility;
      if (t.articleTypes) pio.ARTICLE_TYPES.forEach(a => { if (typeof t.articleTypes[a] === 'boolean') tool.articleTypes[a] = t.articleTypes[a]; });
    });
    if (b.rules) {
      ['watchlist', 'sanctions', 'duplicateSubmission'].forEach(k => { if (typeof b.rules[k] === 'boolean') c.rules[k] = b.rules[k]; });
      const n = Number(b.rules.similarityOver);
      if (Number.isFinite(n) && n >= 0 && n <= 100) c.rules.similarityOver = Math.round(n);
    }
    store.save();
    usage.audit(req, 'pio.config', {});
    res.json({ tools: c.tools, rules: c.rules });
  });

  const KINDS = ['devices', 'ips', 'persons', 'institutions'];
  app.post('/api/pio/watchlist', requireRole('PIO'), (req, res) => {
    const { kind, value, reason } = req.body || {};
    if (!KINDS.includes(kind)) return res.status(400).json({ error: 'Choose a watch-list: devices, IPs, persons or institutions.' });
    const v = String(value || '').trim();
    if (!v) return res.status(400).json({ error: 'Enter the value to add.' });
    if (kind === 'devices' && !pio.UUID_V4.test(v)) return res.status(400).json({ error: 'A device ID must be a UUID v4 (the S1 method).' });
    const list = pio.cfg().watchlist[kind];
    if (list.some(x => x.value.toLowerCase() === v.toLowerCase())) return res.status(409).json({ error: 'Already on the watch-list.' });
    list.push({ value: v.slice(0, 200), reason: String(reason || '').slice(0, 300) || 'Added by PIO', addedBy: who(req), at: new Date().toISOString() });
    store.save();
    usage.audit(req, 'pio.watchlist.add', { kind });
    res.json(pio.cfg().watchlist);
  });

  app.delete('/api/pio/watchlist/:kind/:index', requireRole('PIO'), (req, res) => {
    const list = pio.cfg().watchlist[req.params.kind];
    const i = Number(req.params.index);
    if (!list || !Number.isInteger(i) || !list[i]) return res.status(404).json({ error: 'Entry not found' });
    list.splice(i, 1);
    store.save();
    usage.audit(req, 'pio.watchlist.remove', { kind: req.params.kind });
    res.json(pio.cfg().watchlist);
  });

  // IA-03: downstream feed of integrity tool results (Snowflake / NERDS)
  app.get('/api/pio/export/nerds', requireRole('PIO'), (req, res) => {
    const rows = pio.nerdsRows(service.integrityView);
    usage.audit(req, 'pio.export.nerds', { rows: rows.length, format: req.query.format || 'json' });
    if (req.query.format === 'csv') {
      const head = Object.keys(rows[0] || { msc_id: '' });
      const esc = v => { const s = String(v == null ? '' : v); return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
      res.setHeader('Content-Type', 'text/csv; charset=utf-8');
      res.setHeader('Content-Disposition', 'attachment; filename="nerds-integrity-results.csv"');
      return res.send([head.join(',')].concat(rows.map(r => head.map(h => esc(r[h])).join(','))).join('\n'));
    }
    res.setHeader('Content-Disposition', 'attachment; filename="nerds-integrity-results.json"');
    res.json({ target: 'Snowflake (NERDS)', generatedAt: new Date().toISOString(), rows });
  });

  // ----- editorial office + PIO: flags, messages, resolutions (IA-07, IA-08, IA-09) -----

  app.get('/api/mscs/:id/pio', requireRole('Editor', 'PIO'), (req, res) => {
    const m = mscOr404(req, res);
    if (!m) return;
    const iv = service.integrityView(m);
    res.json({ ...pio.editorialView(m), signals: pio.signals(iv.validation), options: { flagCategories: pio.FLAG_CATEGORIES, resolutions: pio.RESOLUTIONS } });
  });

  app.post('/api/mscs/:id/pio/flag', requireRole('Editor'), (req, res) => {
    const m = mscOr404(req, res);
    if (!m) return;
    const out = pio.flag(m, who(req), 'Editor', (req.body || {}).category, (req.body || {}).text);
    if (out.error) return fail(res, out);
    store.save();
    usage.audit(req, 'pio.flag', { mscId: m.id, category: out.item.category });
    res.json(pio.editorialView(m));
  });

  app.post('/api/mscs/:id/pio/resolution', requireRole('Editor', 'PIO'), (req, res) => {
    const m = mscOr404(req, res);
    if (!m) return;
    const { clauseId, decision, rationale } = req.body || {};
    const sig = pio.signals(service.integrityView(m).validation).find(s => s.id === clauseId);
    const out = pio.resolve(m, who(req), req.session.user.role, clauseId, decision, rationale, sig ? `${sig.finding} ${sig.basis}` : '');
    if (out.error) return fail(res, out);
    store.save();
    usage.audit(req, 'pio.resolution', { mscId: m.id, clauseId, decision });
    res.json(pio.editorialView(m));
  });

  app.post('/api/mscs/:id/pio/messages', requireRole('Editor', 'PIO'), (req, res, next) => {
    upload.single('file')(req, res, err => {
      if (err) return res.status(400).json({ error: err.code === 'LIMIT_FILE_SIZE' ? 'The file is larger than the 15 MB limit.' : err.message });
      next();
    });
  }, (req, res) => {
    const m = mscOr404(req, res);
    if (!m) return;
    const role = req.session.user.role;
    const pioOnly = role === 'PIO' && String((req.body || {}).pioOnly) === 'true';
    const out = pio.message(m, who(req), role, (req.body || {}).text, req.file, pioOnly);
    if (out.error) return fail(res, out);
    store.save();
    usage.audit(req, pioOnly ? 'pio.note' : 'pio.message', { mscId: m.id, file: !!req.file });
    res.json(role === 'PIO' ? detail(m) : pio.editorialView(m));
  });

  app.get('/api/pio/files/:fileId', requireRole('Editor', 'PIO'), (req, res) => {
    const f = pio.findFile(req.params.fileId);
    // PIO-only files are never served to the editorial office.
    if (!f || !canAccessMsc(req, f.msc) || (f.msg.pioOnly && req.session.user.role !== 'PIO') || !fs.existsSync(f.path)) return res.status(404).json({ error: 'File not found' });
    res.setHeader('Content-Type', 'application/octet-stream');
    res.setHeader('Content-Disposition', `attachment; filename="${f.file.name.replace(/["\\\r\n]/g, '_')}"`);
    res.sendFile(f.path);
  });
};
