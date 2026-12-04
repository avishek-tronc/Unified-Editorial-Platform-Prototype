'use strict';

/**
 * Editor Assistant: the conversational chatbot on the MSC Dashboard (Editor
 * role only). Matches a free-text question to an entry of the knowledge base
 * (src/assistant-kb.js) and answers it from the live dashboard data, with
 * next-step actions that drive the dashboard (filters, MSC lists, links).
 *
 * No external AI service: matching is a small synonym + token-overlap model
 * with typo tolerance and entity detection (MSC ID, editor name, journal).
 */
const store = require('./store');
const service = require('./service');
const pio = require('./pio');
const { CATEGORIES, ENTRIES } = require('./assistant-kb');

const H = 36e5;
// An editor at or above this many active MSCs is at the desk limit.
const EDITOR_DESK_LIMIT = 4;

// ---------------------------------------------------------------- matching

const STOP = new Set(('a an the is are was were be been being of to in on for and or how what whats which who whom many much do does did ' +
  'we our us have has had it its this that these those there me my i you your current currently right now system please can could ' +
  'would should will with by at from any all tell give show me list let know about get some there s so just is up').split(' '));

const SYN = {
  manuscript: 'msc', manuscripts: 'msc', paper: 'msc', papers: 'msc', submission: 'msc', submissions: 'msc', article: 'msc',
  articles: 'msc', mscs: 'msc', msc: 'msc', "msc's": 'msc',
  received: 'receive', receive: 'receive', came: 'receive', come: 'receive', arrived: 'receive', arrive: 'receive', incoming: 'receive',
  intake: 'receive', submitted: 'receive', inflow: 'receive', new: 'receive', got: 'receive',
  today: 'today', todays: 'today', "today's": 'today', tonight: 'today',
  complete: 'complete', completed: 'complete', completion: 'complete', done: 'complete', finished: 'complete', decided: 'complete', closed: 'complete',
  progress: 'progress', ongoing: 'progress', underway: 'progress', active: 'progress', pending: 'pending',
  overloaded: 'overload', overload: 'overload', overworked: 'overload', swamped: 'overload', overburdened: 'overload', stretched: 'overload',
  busiest: 'most', busy: 'most', heaviest: 'most', highest: 'most', most: 'most', maximum: 'most', max: 'most',
  underloaded: 'underload', underload: 'underload', idle: 'underload', underutilised: 'underload', underutilized: 'underload', underused: 'underload',
  least: 'least', fewest: 'least', lowest: 'least', lightest: 'least', minimum: 'least', min: 'least',
  free: 'capacity', spare: 'capacity', available: 'capacity', availability: 'capacity', capacity: 'capacity', bandwidth: 'capacity',
  throughput: 'throughput', velocity: 'throughput', productivity: 'throughput', productive: 'throughput', output: 'throughput',
  delay: 'delay', delayed: 'delay', delays: 'delay', late: 'delay', overdue: 'delay', behind: 'delay', lagging: 'delay',
  stuck: 'stuck', stalled: 'stuck', slow: 'stuck', slowing: 'stuck', blocked: 'stuck', blocker: 'stuck', blockers: 'stuck',
  bottleneck: 'bottleneck', bottlenecks: 'bottleneck', constraint: 'bottleneck',
  critical: 'critical', path: 'path', risk: 'risk', risks: 'risk', attention: 'risk',
  turnaround: 'turnaround', tat: 'turnaround', fulfillment: 'fulfil', fulfilment: 'fulfil',
  editor: 'editor', editors: 'editor', handling: 'editor',
  reviewer: 'reviewer', reviewers: 'reviewer', referee: 'reviewer', referees: 'reviewer',
  invitation: 'invitation', invitations: 'invitation', invite: 'invitation', invites: 'invitation', invited: 'invitation',
  unassigned: 'unassigned', unallocated: 'unassigned',
  accepted: 'accept', acceptance: 'accept', accepts: 'accept', rejected: 'reject', rejection: 'reject', rejects: 'reject',
  transferred: 'transfer', transfers: 'transfer', revision: 'revise', revisions: 'revise', revised: 'revise',
  decision: 'decision', decisions: 'decision', verdict: 'decision', verdicts: 'decision', outcome: 'decision', outcomes: 'decision',
  validation: 'validation', validated: 'validation', integrity: 'integrity', flags: 'flag', flagged: 'flag', flag: 'flag',
  journal: 'journal', journals: 'journal',
  hi: 'hello', hey: 'hello', hello: 'hello', morning: 'hello', afternoon: 'hello', evening: 'hello', greetings: 'hello',
  thanks: 'thank', thank: 'thank', thx: 'thank', cheers: 'thank', great: 'thank', perfect: 'thank', cool: 'thank',
  help: 'help', menu: 'help', options: 'help', commands: 'help'
};

function stem(w) {
  if (SYN[w]) return SYN[w];
  let s = w.replace(/'s$/, '');
  if (s.length > 4 && s.endsWith('s') && !s.endsWith('ss')) s = s.slice(0, -1);
  if (SYN[s]) return SYN[s];
  if (s.length > 6 && s.endsWith('ing')) s = s.slice(0, -3);
  else if (s.length > 5 && s.endsWith('ed')) s = s.slice(0, -2);
  return SYN[s] || s;
}

function tokens(text) {
  return String(text || '').toLowerCase().replace(/msc-?\d{4}-?\d{3,5}/g, ' ')
    .split(/[^a-z0-9']+/).filter(Boolean).filter(w => !STOP.has(w)).map(stem).filter(w => w && !STOP.has(w));
}

function lev(a, b) {
  if (Math.abs(a.length - b.length) > 2) return 9;
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++) {
    for (let j = 1; j <= b.length; j++) {
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1);
    }
  }
  return d[a.length][b.length];
}

// Pre-tokenised knowledge base and vocabulary (for typo correction).
// MSC and editor look-ups need an entity (ID or name), so they are reached through entity detection only.
const ENTITY_ONLY = new Set(['msc_lookup', 'editor_lookup']);
const INDEX = ENTRIES.filter(e => !ENTITY_ONLY.has(e.id)).map(e => ({
  e,
  sets: [e.question, ...e.examples].map(x => new Set(tokens(x))),
  keys: new Set(e.keywords)
}));
const VOCAB = new Set([...INDEX.flatMap(x => x.sets.flatMap(s => [...s])), ...Object.values(SYN)]);

function correct(tok) {
  if (VOCAB.has(tok) || tok.length < 4 || /\d/.test(tok)) return tok;
  let best = tok; let bestD = tok.length >= 7 ? 2 : 1;
  for (const v of VOCAB) {
    const d = lev(tok, v);
    if (d < bestD || (d === bestD && best === tok && d <= (tok.length >= 7 ? 2 : 1))) { best = v; bestD = d; }
    if (d === 1 && tok.length < 7) break;
  }
  return best;
}

function rank(q) {
  const qt = [...new Set(tokens(q).map(correct))];
  if (!qt.length) return [];
  const qs = new Set(qt);
  return INDEX.map(({ e, sets, keys }) => {
    let sim = 0;
    for (const s of sets) {
      if (!s.size) continue;
      let hit = 0; s.forEach(t => { if (qs.has(t)) hit += 1; });
      sim = Math.max(sim, hit / Math.sqrt(qs.size * s.size));
    }
    let bonus = 0; keys.forEach(k => { if (qs.has(k)) bonus += 0.2; });
    return { e, score: sim + Math.min(bonus, 0.4) };
  }).sort((a, b) => b.score - a.score);
}

// ---------------------------------------------------------------- entities

function findMsc(q, rows) {
  const full = String(q).match(/msc-?(\d{4})-?(\d{3,5})/i);
  if (full) return rows.find(r => r.id.toUpperCase() === `MSC-${full[1]}-${full[2]}`) || { missing: `MSC-${full[1]}-${full[2]}` };
  const bare = String(q).match(/\b(\d{4})\b/g) || [];
  for (const n of bare) {
    const r = rows.find(x => x.id.endsWith(`-${n}`));
    if (r) return r;
  }
  return null;
}

function findEditor(q, editors) {
  const t = ` ${String(q).toLowerCase().replace(/[^a-z\s'-]/g, ' ')} `;
  for (const e of editors) {
    const plain = e.name.replace(/^(prof\.?|dr\.?)\s+/i, '').toLowerCase();
    const parts = plain.split(/\s+/);
    const last = parts[parts.length - 1];
    if (t.includes(` ${plain} `) || (last.length >= 3 && t.includes(` ${last} `)) || (last.length >= 3 && t.includes(` ${last}'s `))) return e;
  }
  return null;
}

function findJournal(q) {
  const t = String(q).toLowerCase();
  return service.JOURNALS.find(j => {
    const names = [j.id, j.shortName, j.name].map(x => String(x).toLowerCase());
    return names.some(n => n.length >= 4 && new RegExp(`(^|[^a-z])${n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}([^a-z]|$)`).test(t));
  }) || null;
}

// ---------------------------------------------------------------- helpers

const fmtH = h => h == null ? '—' : h < 1 ? '< 1 h' : h < 48 ? `${Math.round(h)} h` : `${(h / 24).toFixed(1)} days`;
const plural = (n, one, many) => `${n} ${n === 1 ? one : (many || `${one}s`)}`;
const pct = (a, b) => b ? Math.round((a / b) * 100) : 0;
const ACTIVE = r => r.reviewStatus !== 'Complete';
const short = name => String(name || '').replace(/^(prof\.?|dr\.?)\s+/i, '');

function context(tzOffset, journal) {
  const db = store.get();
  const now = Date.now();
  let rows = db.mscs.filter(m => !pio.hiddenFromEditors(m)).map(service.dashboardRow);
  const allRows = rows;
  if (journal) rows = rows.filter(r => r.journalId === journal.id);
  const off = Number.isFinite(tzOffset) ? tzOffset : 0;
  const localDay = iso => new Date(Date.parse(iso) - off * 60000).toISOString().slice(0, 10);
  const today = localDay(new Date(now).toISOString());
  return { db, now, rows, allRows, journal, localDay, today, isToday: r => localDay(r.submittedAt) === today };
}

const scopeLabel = c => c.journal ? ` for ${c.journal.shortName}` : '';
const view = (label, rows, extra = {}) => ({ kind: 'view', label, view: { label, ids: rows.map(r => r.id), ...extra } });
const link = (label, href, icon) => ({ kind: 'link', label, href, icon });
const mscItem = (r, extra) => ({ id: r.id, text: `${r.id} · ${r.title.slice(0, 64)}${r.title.length > 64 ? '…' : ''}`, sub: extra, href: `/review/${encodeURIComponent(r.id)}`, band: r.elapsedBand });

function editorStats(c) {
  const active = c.allRows.filter(ACTIVE);
  const list = c.db.editors.map(e => {
    const mine = active.filter(r => r.assignedEditorId === e.id);
    return {
      id: e.id, name: e.name, journals: e.journals,
      active: mine.length,
      delayed: mine.filter(r => r.elapsedBand === 'red').length,
      open: mine.filter(r => r.reviewStatus === 'Open').length,
      inProgress: mine.filter(r => r.reviewStatus === 'In Progress').length,
      unassigned: mine.filter(r => !r.assignedReviewerId).length,
      completed: c.allRows.filter(r => r.assignedEditorId === e.id && r.reviewStatus === 'Complete').length,
      rows: mine
    };
  });
  const avg = list.reduce((s, x) => s + x.active, 0) / (list.length || 1);
  return { list, avg };
}

// ---------------------------------------------------------------- answers

const A = {};

A.greeting = c => {
  const t = c.rows.filter(c.isToday);
  const delayed = c.rows.filter(r => ACTIVE(r) && r.elapsedBand === 'red').length;
  return {
    title: 'Hello! I am your Editorial Assistant',
    text: `Today so far: **${plural(t.length, 'MSC')} received**, **${c.rows.filter(ACTIVE).length} active** on the dashboard and **${delayed} delayed** past 24 h. Ask me anything about intake, throughput, editor load or delays.`
  };
};

A.thanks = () => ({ title: 'Happy to help', text: 'Anything else? Here are a few things editors often ask next.' });

A.help = () => ({
  title: 'Here is what I can answer',
  text: 'I answer from the live dashboard data and point you to the next step. Pick a topic or type your own question.',
  bullets: CATEGORIES.filter(k => k.id !== 'help').map(k => `${k.icon} **${k.label}**: ${ENTRIES.filter(e => e.category === k.id).map(e => e.question).join(' · ')}`)
});

A.received_today = c => {
  const t = c.rows.filter(c.isToday);
  const pending = t.filter(ACTIVE);
  const done = t.filter(r => r.reviewStatus === 'Complete');
  const byJ = {};
  t.forEach(r => { byJ[r.journalName] = (byJ[r.journalName] || 0) + 1; });
  const top = Object.entries(byJ).sort((a, b) => b[1] - a[1]);
  const noRev = pending.filter(r => !r.assignedReviewerId);
  const yesterday = c.rows.filter(r => c.localDay(r.submittedAt) === c.localDay(new Date(c.now - 24 * H).toISOString())).length;
  const out = {
    title: `${plural(t.length, 'MSC')} received today${scopeLabel(c)}`,
    text: t.length
      ? `**${t.length}** ${t.length === 1 ? 'MSC has' : 'MSCs have'} been received today${scopeLabel(c)} (${yesterday} yesterday). **${pending.length}** ${pending.length === 1 ? 'is' : 'are'} pending (Open or In Progress) and **${done.length}** ${done.length === 1 ? 'is' : 'are'} complete.`
      : `No MSCs have been received today${scopeLabel(c)} yet (${yesterday} yesterday).`,
    stats: [
      { label: 'Received today', value: t.length, tone: 'blue', icon: '📥' },
      { label: 'Pending', value: pending.length, tone: 'amber', icon: '⏳' },
      { label: 'Complete', value: done.length, tone: 'green', icon: '✅' },
      { label: 'No reviewer yet', value: noRev.length, tone: noRev.length ? 'red' : 'grey', icon: '📭' }
    ],
    bars: top.slice(0, 6).map(([k, v]) => ({ label: k, value: v, max: top[0][1], tone: 'blue' })),
    actions: [{ kind: 'view', label: "Show today's MSCs", view: { label: 'received today', day: 'total' } }]
  };
  if (noRev.length) {
    out.direction = `Next step: ${plural(noRev.length, 'MSC')} received today ${noRev.length === 1 ? 'has' : 'have'} no reviewer yet. Invite reviewers early so they do not slip past 24 h.`;
    out.actions.push(view("Today's MSCs without a reviewer", noRev, { tab: 'active' }));
  }
  return out;
};

A.review_status = c => {
  const open = c.rows.filter(r => r.reviewStatus === 'Open');
  const prog = c.rows.filter(r => r.reviewStatus === 'In Progress');
  const done = c.rows.filter(r => r.reviewStatus === 'Complete');
  const t = c.rows.filter(c.isToday);
  const avgProg = prog.length ? Math.round(prog.reduce((s, r) => s + (r.reviewProgress || 0), 0) / prog.length) : 0;
  const nearDone = prog.filter(r => (r.reviewProgress || 0) >= 70);
  return {
    title: `Review status${scopeLabel(c)}`,
    text: `**${done.length}** ${done.length === 1 ? 'MSC is' : 'MSCs are'} **Review Complete** and **${prog.length}** ${prog.length === 1 ? 'is' : 'are'} **Review In Progress**. Another **${open.length}** ${open.length === 1 ? 'is' : 'are'} Open (review not started). Of today's ${t.length}, ${t.filter(r => r.reviewStatus === 'In Progress').length} in progress and ${t.filter(r => r.reviewStatus === 'Complete').length} complete.`,
    stats: [
      { label: 'Review Complete', value: done.length, tone: 'green', icon: '✅' },
      { label: 'Review In Progress', value: prog.length, tone: 'amber', icon: '🔄' },
      { label: 'Open', value: open.length, tone: 'blue', icon: '📂' },
      { label: 'Avg progress', value: `${avgProg}%`, tone: 'violet', icon: '📈' }
    ],
    bars: [
      { label: 'Complete', value: done.length, max: c.rows.length, tone: 'green' },
      { label: 'In Progress', value: prog.length, max: c.rows.length, tone: 'amber' },
      { label: 'Open', value: open.length, max: c.rows.length, tone: 'blue' }
    ],
    direction: nearDone.length ? `${plural(nearDone.length, 'review')} in progress ${nearDone.length === 1 ? 'is' : 'are'} 70% or more done. A nudge to those reviewers would add quick completions.` : null,
    actions: [
      { kind: 'view', label: 'Show Review In Progress', view: { label: 'Review In Progress', filters: { fStatus: 'In Progress' }, tab: 'active' } },
      { kind: 'view', label: 'Show Review Complete', view: { label: 'Review Complete', filters: { fStatus: 'Complete' }, tab: 'complete' } },
      ...(nearDone.length ? [view('Reviews 70%+ done', nearDone, { tab: 'active' })] : [])
    ]
  };
};

function flowNumbers(c) {
  const done = c.rows.filter(r => r.reviewStatus === 'Complete' && r.completedAt);
  const since = d => r => c.now - Date.parse(r.completedAt) <= d * 24 * H;
  const recv = d => c.rows.filter(r => c.now - Date.parse(r.submittedAt) <= d * 24 * H).length;
  const d7 = done.filter(since(7)).length; const d30 = done.filter(since(30)).length;
  const wip = c.rows.filter(ACTIVE).length;
  const tat = done.filter(since(90)).map(r => r.elapsedHours).sort((a, b) => a - b);
  const tatAll = done.map(r => r.elapsedHours).sort((a, b) => a - b);
  const use = tat.length >= 5 ? tat : tatAll;
  return {
    done, d7, d30, r7: recv(7), r30: recv(30), wip,
    rate7: d7 / 7, rate30: d30 / 30,
    avgTat: use.length ? use.reduce((s, x) => s + x, 0) / use.length : null,
    medTat: use.length ? use[Math.floor(use.length / 2)] : null,
    tatWindow: use === tat ? 'last 90 days' : 'all time'
  };
}

A.throughput = c => {
  const f = flowNumbers(c);
  const rate = f.rate30 || f.rate7;
  const clear = rate ? f.wip / rate : null;
  const net7 = f.r7 - f.d7;
  return {
    title: `Current throughput${scopeLabel(c)}`,
    text: `Over the last 7 days the system **received ${f.r7}** MSCs and **completed ${f.d7}** (${f.rate7.toFixed(1)} decisions/day; 30-day average ${f.rate30.toFixed(2)}/day). Work in progress is **${f.wip}** active MSCs and the average receipt-to-decision time is **${fmtH(f.avgTat)}** (${f.tatWindow}).`,
    stats: [
      { label: 'Decisions / day (7 d)', value: f.rate7.toFixed(1), tone: 'green', icon: '⚡' },
      { label: 'Received (7 d)', value: f.r7, tone: 'blue', icon: '📥' },
      { label: 'Work in progress', value: f.wip, tone: 'amber', icon: '🗂' },
      { label: 'Avg time to decision', value: fmtH(f.avgTat), tone: 'violet', icon: '⏳' }
    ],
    bars: [
      { label: 'Received, last 7 d', value: f.r7, max: Math.max(f.r7, f.d7, 1), tone: 'blue' },
      { label: 'Completed, last 7 d', value: f.d7, max: Math.max(f.r7, f.d7, 1), tone: 'green' }
    ],
    direction: net7 > 0
      ? `Intake is outpacing decisions by ${net7} MSCs this week, so the backlog is growing${clear ? ` (about ${Math.round(clear)} days to clear at the current rate)` : ''}. Push in-progress reviews to a decision and rebalance editor load.`
      : 'Decisions are keeping pace with intake this week. Keep an eye on delayed MSCs so the rate holds.',
    actions: [
      { kind: 'ask', label: 'Where is the bottleneck?', q: 'What is the area of potential delay in the critical path that needs to be addressed?' },
      { kind: 'ask', label: 'Which editor is overloaded?', q: 'Which Editor is overloaded?' },
      link('Open Usage Metrics', '/metrics', '📈')
    ]
  };
};

A.turnaround = c => {
  const f = flowNumbers(c);
  const byJ = {};
  f.done.forEach(r => { (byJ[r.journalName] = byJ[r.journalName] || []).push(r.elapsedHours); });
  const js = Object.entries(byJ).map(([k, v]) => [k, v.reduce((s, x) => s + x, 0) / v.length]).sort((a, b) => a[1] - b[1]);
  const active = c.rows.filter(ACTIVE);
  const red = active.filter(r => r.elapsedBand === 'red');
  return {
    title: `Turnaround time${scopeLabel(c)}`,
    text: `Average receipt-to-decision time is **${fmtH(f.avgTat)}** (median ${fmtH(f.medTat)}, ${f.tatWindow}).${js.length > 1 ? ` Fastest journal: **${js[0][0]}** (${fmtH(js[0][1])}); slowest: **${js[js.length - 1][0]}** (${fmtH(js[js.length - 1][1])}).` : ''} ${pct(red.length, active.length)}% of active MSCs are already past 24 h.`,
    bars: js.map(([k, v]) => ({ label: k, value: Math.round(v), max: Math.round(js[js.length - 1][1]) || 1, tone: 'violet', sub: fmtH(v) })),
    actions: [{ kind: 'view', label: 'Show delayed MSCs', view: { label: 'delayed > 24 h', filters: { fElapsed: 'red' }, tab: 'active' } }]
  };
};

A.decisions = c => {
  const done = c.rows.filter(r => r.reviewStatus === 'Complete' && r.finalDecision);
  const recent = done.filter(r => r.completedAt && c.now - Date.parse(r.completedAt) <= 30 * 24 * H);
  const count = (list, d) => list.filter(r => r.finalDecision === d).length;
  const D = [['Accept', 'green', '✅'], ['Assign to PE', 'teal', '🏭'], ['Revise', 'amber', '✏'], ['Transfer', 'violet', '🔀'], ['Reject', 'red', '⛔']];
  const accepted = count(done, 'Accept') + count(done, 'Assign to PE');
  return {
    title: `Decisions${scopeLabel(c)}`,
    text: `**${done.length}** MSCs have a final decision (${recent.length} in the last 30 days). Acceptance rate (Accept + Assign to PE) is **${pct(accepted, done.length)}%**.`,
    bars: D.map(([d, tone]) => ({ label: d, value: count(done, d), max: done.length || 1, tone, sub: `${count(recent, d)} in 30 d` })),
    actions: D.slice(0, 5).map(([d]) => ({ kind: 'view', label: `Show ${d}`, view: { label: `decision ${d}`, filters: { fDecision: d }, tab: 'complete' } })).slice(0, 3)
  };
};

function rebalance(c, over, under) {
  const moves = [];
  const taken = {};
  over.forEach(o => {
    const cands = o.rows.filter(r => r.reviewStatus === 'Open').sort((a, b) => b.elapsedHours - a.elapsedHours);
    for (const r of cands) {
      const to = under.filter(u => u.journals.includes(r.journalId) && (u.active + (taken[u.id] || 0)) < Math.ceil(c.avg))
        .sort((a, b) => (a.active + (taken[a.id] || 0)) - (b.active + (taken[b.id] || 0)))[0];
      if (to) { taken[to.id] = (taken[to.id] || 0) + 1; moves.push({ r, from: o, to }); break; }
    }
  });
  return moves;
}

A.overloaded = c => {
  const s = editorStats(c);
  // Load index: active MSCs, with each delayed (> 24 h) MSC weighing 50% more.
  const idx = x => x.active + 0.5 * x.delayed;
  const avgIdx = s.list.reduce((t, x) => t + idx(x), 0) / (s.list.length || 1);
  const sorted = s.list.slice().sort((a, b) => idx(b) - idx(a) || b.active - a.active);
  const over = sorted.filter(x => x.active >= EDITOR_DESK_LIMIT || (idx(x) >= avgIdx * 1.25 && x.active > s.avg)).slice(0, 3);
  const under = s.list.filter(x => x.active < s.avg).sort((a, b) => a.active - b.active || a.delayed - b.delayed);
  const moves = rebalance({ ...c, avg: s.avg }, over, under);
  const max = Math.max(...s.list.map(x => x.active), 1);
  const desc = o => `**${o.name}** (${o.active} active, ${o.delayed} delayed)`;
  return {
    title: over.length ? (over.length === 1 ? `${over[0].name} is overloaded` : `${over.length} editors overloaded`) : 'No editor is overloaded',
    text: over.length
      ? `${over.map(desc).join(over.length === 2 ? ' and ' : ', ')} ${over.length === 1 ? 'is' : 'are'} carrying the heaviest load. The team average is **${s.avg.toFixed(1)}** active MSCs per editor (load index ${avgIdx.toFixed(1)}, where a delayed MSC counts 1.5).`
      : `Load is fairly even: the team average is ${s.avg.toFixed(1)} active MSCs per editor. Closest to overload: ${desc(sorted[0])}.`,
    bars: sorted.slice(0, 6).map(x => ({ label: x.name, value: x.active, max, tone: over.includes(x) ? 'red' : x.active > s.avg ? 'amber' : 'green', sub: `${x.active} active · ${x.delayed} delayed · ${x.unassigned} without reviewer`, avatar: x.name })),
    direction: moves.length
      ? `Suggested rebalancing: ${moves.map(m => `move **${m.r.id}** (${m.r.journalName}, Open ${fmtH(m.r.elapsedHours)}) from ${short(m.from.name)} to **${m.to.name}** (${m.to.active} active, handles ${m.r.journalName})`).join('; ')}.`
      : over.length ? `Clear ${short(over[0].name)}'s delayed MSCs first and route the next MSCs for their journals to an editor below the team average.` : null,
    actions: [
      ...(over.length ? over : sorted).slice(0, 2).map(o => view(`${short(o.name)}'s active MSCs`, o.rows, { tab: 'active' })),
      ...(over.length ? over : sorted).slice(0, 1).map(o => link(`Open ${short(o.name)} on Editorial Team`, `/editors?editor=${encodeURIComponent(o.id)}`, '👥')),
      { kind: 'ask', label: 'Who has spare capacity?', q: 'Which Editor is underloaded?' }
    ]
  };
};

A.underloaded = c => {
  const s = editorStats(c);
  const min = Math.min(...s.list.map(x => x.active));
  const under = s.list.filter(x => x.active < s.avg).sort((a, b) => a.active - b.active || a.delayed - b.delayed || b.completed - a.completed);
  const lightest = under.filter(x => x.active === min);
  const jName = id => (service.JOURNALS.find(j => j.id === id) || {}).shortName || id;
  return {
    title: under.length ? `${plural(under.length, 'editor')} below the team average` : 'Load is evenly spread',
    text: under.length
      ? `The lightest load is **${min} active MSC${min === 1 ? '' : 's'}**, held by ${lightest.slice(0, 4).map(x => `**${x.name}**`).join(', ')}${lightest.length > 4 ? ` and ${lightest.length - 4} more` : ''}. In total ${under.length} of ${s.list.length} editors are below the team average of ${s.avg.toFixed(1)} and can take new MSCs.`
      : `Every editor is at the team average of ${s.avg.toFixed(1)} active MSCs.`,
    bars: under.slice(0, 6).map(x => ({ label: x.name, value: x.active, max: Math.max(Math.ceil(s.avg) + 1, 1), tone: 'green', sub: `${x.active} active · can take ${Math.max(Math.ceil(s.avg) - x.active, 1)} · ${x.journals.map(jName).join(', ')}`, avatar: x.name })),
    direction: under.length ? `Assign new or reassigned MSCs to these editors first, matching the journals they handle. ${short(under[0].name)} is the best next pick (${under[0].active} active, ${under[0].delayed} delayed).` : null,
    actions: [
      ...under.slice(0, 1).map(o => link(`Open ${short(o.name)} on Editorial Team`, `/editors?editor=${encodeURIComponent(o.id)}`, '👥')),
      { kind: 'ask', label: 'Which editor is overloaded?', q: 'Which Editor is overloaded?' },
      { kind: 'view', label: 'Show unassigned MSCs', view: { label: 'without a reviewer', filters: { fAssigned: 'Unassigned' }, tab: 'active' } }
    ]
  };
};

A.reviewer_capacity = c => {
  const active = c.allRows.filter(ACTIVE);
  const list = c.db.reviewers.map(r => {
    const load = active.filter(x => x.assignedReviewerId === r.id).length;
    const onLeave = r.unavailableUntil && Date.parse(r.unavailableUntil) > c.now;
    return { r, load, free: Math.max(r.capacity - load, 0), onLeave };
  });
  const free = list.filter(x => !x.onLeave && x.free > 0).sort((a, b) => b.free - a.free || a.r.avgTurnaroundDays - b.r.avgTurnaroundDays);
  const full = list.filter(x => x.load >= x.r.capacity);
  const leave = list.filter(x => x.onLeave);
  return {
    title: `${plural(free.length, 'reviewer')} with free capacity`,
    text: `**${free.reduce((s, x) => s + x.free, 0)}** free review slots across ${plural(free.length, 'reviewer')}. ${plural(full.length, 'reviewer')} ${full.length === 1 ? 'is' : 'are'} at capacity${leave.length ? ` and ${leave.length} on leave (${leave.map(x => x.r.name).join(', ')})` : ''}.`,
    bars: free.slice(0, 6).map(x => ({ label: x.r.name, value: x.free, max: Math.max(...free.map(y => y.free), 1), tone: 'green', sub: `${x.free} free of ${x.r.capacity} · ~${x.r.avgTurnaroundDays} d turnaround`, avatar: x.r.name, role: 'Reviewer' })),
    direction: free.length ? `Fastest available reviewer: **${free.slice().sort((a, b) => a.r.avgTurnaroundDays - b.r.avgTurnaroundDays)[0].r.name}**. Use Reviewer lookup on an unassigned MSC to invite them.` : 'All reviewers are at capacity; consider extending the reviewer pool.',
    actions: [{ kind: 'view', label: 'Show unassigned MSCs', view: { label: 'without a reviewer', filters: { fAssigned: 'Unassigned' }, tab: 'active' } }]
  };
};

function stages(c) {
  const active = c.rows.filter(ACTIVE);
  const S = [
    { key: 'assign', label: 'Reviewer assignment', icon: '📭', fix: 'invite a reviewer from Reviewer lookup', test: r => !r.assignedReviewerId },
    { key: 'invite', label: 'Reviewer invitation response', icon: '✉', fix: 'chase the reviewer or invite another one', test: r => r.assignedReviewerId && r.invitationStatus !== 'Accepted' },
    { key: 'start', label: 'Review start (accepted, not started)', icon: '▶', fix: 'ask the reviewer to start, or start the review', test: r => r.assignedReviewerId && r.invitationStatus === 'Accepted' && r.reviewStatus === 'Open' },
    { key: 'review', label: 'Review in progress', icon: '🔄', fix: 'push stalled reviews to a decision', test: r => r.reviewStatus === 'In Progress' }
  ];
  return S.map(s => {
    const rows = active.filter(s.test).sort((a, b) => b.elapsedHours - a.elapsedHours);
    const red = rows.filter(r => r.elapsedBand === 'red');
    return { ...s, rows, red, amber: rows.filter(r => r.elapsedBand === 'amber'), avg: rows.length ? rows.reduce((t, r) => t + r.elapsedHours, 0) / rows.length : 0 };
  });
}

A.critical_path = c => {
  const st = stages(c);
  const worst = st.slice().sort((a, b) => b.red.length - a.red.length || b.avg - a.avg)[0];
  const stalled = c.rows.filter(r => r.reviewStatus === 'In Progress' && r.elapsedHours > 48 && (r.reviewProgress || 0) < 40);
  const restricted = c.rows.filter(r => ACTIVE(r) && r.pio && (r.pio.restrictedAccept || r.pio.openFlags));
  const totalRed = st.reduce((s, x) => s + x.red.length, 0);
  const atRisk = st.reduce((s, x) => s + x.amber.length, 0);
  if (!worst || !worst.rows.length) return { title: 'No active MSCs', text: `There are no active MSCs${scopeLabel(c)}, so nothing is on the critical path.` };
  return {
    title: `Bottleneck: ${worst.label}`,
    text: `The biggest potential delay on the critical path${scopeLabel(c)} is **${worst.label}**: **${worst.rows.length}** MSCs wait at this stage, **${worst.red.length}** of them already past 24 h (average age ${fmtH(worst.avg)}). Across the workflow ${totalRed} active MSCs are delayed and ${atRisk} more will cross 24 h soon.`,
    bars: st.map(s => ({ label: `${s.icon} ${s.label}`, value: s.red.length, max: Math.max(...st.map(x => x.red.length), 1), tone: s === worst ? 'red' : s.red.length ? 'amber' : 'green', sub: `${s.rows.length} waiting · ${s.red.length} delayed · avg ${fmtH(s.avg)}` })),
    items: worst.rows.slice(0, 4).map(r => mscItem(r, `${fmtH(r.elapsedHours)} · ${r.journalName} · editor ${short(r.assignedEditor) || '—'}${r.assignedReviewer ? ` · reviewer ${short(r.assignedReviewer)}` : ''}`)),
    direction: `Address first: ${worst.fix} for the ${Math.min(worst.rows.length, 4)} oldest MSCs below.${stalled.length ? ` Also, ${plural(stalled.length, 'review')} ${stalled.length === 1 ? 'has' : 'have'} been in progress over 48 h with under 40% done.` : ''}${restricted.length ? ` ${plural(restricted.length, 'MSC')} ${restricted.length === 1 ? 'has' : 'have'} open Integrity Office flags or Restricted Accept, which can block the decision.` : ''}`,
    actions: [
      view(`All MSCs at "${worst.label}"`, worst.rows, { tab: 'active' }),
      ...(stalled.length ? [view('Stalled reviews', stalled, { tab: 'active' })] : []),
      { kind: 'view', label: 'All delayed MSCs', view: { label: 'delayed > 24 h', filters: { fElapsed: 'red' }, tab: 'active' } }
    ]
  };
};

A.delayed = c => {
  const active = c.rows.filter(ACTIVE);
  const red = active.filter(r => r.elapsedBand === 'red').sort((a, b) => b.elapsedHours - a.elapsedHours);
  const amber = active.filter(r => r.elapsedBand === 'amber');
  return {
    title: `${plural(red.length, 'MSC')} delayed past 24 h${scopeLabel(c)}`,
    text: `**${red.length}** of ${active.length} active MSCs are past 24 h and **${amber.length}** are at risk (8 to 24 h).${red.length ? ` The oldest is **${red[0].id}** at ${fmtH(red[0].elapsedHours)}.` : ''}`,
    stats: [
      { label: 'Delayed > 24 h', value: red.length, tone: 'red', icon: '⏰' },
      { label: 'At risk 8–24 h', value: amber.length, tone: 'amber', icon: '⚠' },
      { label: 'On track < 8 h', value: active.length - red.length - amber.length, tone: 'green', icon: '✅' }
    ],
    items: red.slice(0, 5).map(r => mscItem(r, `${fmtH(r.elapsedHours)} · ${r.reviewStatus} · editor ${short(r.assignedEditor) || '—'}`)),
    actions: [
      { kind: 'view', label: 'Show delayed MSCs', view: { label: 'delayed > 24 h', filters: { fElapsed: 'red' }, tab: 'active' } },
      { kind: 'view', label: 'Show at-risk MSCs', view: { label: 'at risk (8–24 h)', filters: { fElapsed: 'amber' }, tab: 'active' } }
    ]
  };
};

A.unassigned = c => {
  const rows = c.rows.filter(r => ACTIVE(r) && !r.assignedReviewerId).sort((a, b) => b.elapsedHours - a.elapsedHours);
  return {
    title: `${plural(rows.length, 'MSC')} without a reviewer${scopeLabel(c)}`,
    text: rows.length ? `**${rows.length}** active MSCs have no reviewer yet; ${rows.filter(r => r.elapsedBand === 'red').length} of them are past 24 h. Use **Reviewer lookup** on each row to invite one.` : 'Every active MSC has a reviewer.',
    items: rows.slice(0, 5).map(r => mscItem(r, `${fmtH(r.elapsedHours)} · ${r.journalName}`)),
    actions: rows.length ? [{ kind: 'view', label: 'Show unassigned MSCs', view: { label: 'without a reviewer', filters: { fAssigned: 'Unassigned' }, tab: 'active' } },
      { kind: 'ask', label: 'Which reviewers are free?', q: 'Which reviewers have free capacity?' }] : []
  };
};

A.pending_invitations = c => {
  const rows = c.rows.filter(r => ACTIVE(r) && r.assignedReviewerId && r.invitationStatus !== 'Accepted')
    .map(r => ({ r, wait: r.invitationSentAt ? (c.now - Date.parse(r.invitationSentAt)) / H : r.elapsedHours })).sort((a, b) => b.wait - a.wait);
  return {
    title: `${plural(rows.length, 'invitation')} awaiting a response`,
    text: rows.length ? `**${rows.length}** reviewer invitations are not yet accepted; ${rows.filter(x => x.wait > 24).length} have waited over 24 h. Chase those reviewers or invite another one.` : 'No invitations are waiting for a response.',
    items: rows.slice(0, 5).map(({ r, wait }) => mscItem(r, `${short(r.assignedReviewer)} · waiting ${fmtH(wait)}`)),
    actions: rows.length ? [view('Show pending invitations', rows.map(x => x.r), { tab: 'active' })] : []
  };
};

A.validation = c => {
  const active = c.rows.filter(ACTIVE);
  const failed = active.filter(r => !r.integrityPassed);
  const flags = active.filter(r => r.pio && (r.pio.openFlags || r.pio.restrictedAccept));
  const avg = c.rows.length ? c.rows.reduce((s, r) => s + (r.integrityScore || 0), 0) / c.rows.length : 0;
  return {
    title: 'Validation & integrity',
    text: `**${failed.length}** active MSCs failed MSC validation (score 6 or below) and **${flags.length}** carry open Integrity Office flags or Restricted Accept. The average validation score is **${avg.toFixed(1)}**/10.`,
    items: [...flags, ...failed.filter(r => !flags.includes(r))].slice(0, 5).map(r => mscItem(r, `score ${Number(r.integrityScore).toFixed(1)}${r.pio && r.pio.restrictedAccept ? ' · Restricted Accept' : ''}${r.pio && r.pio.openFlags ? ` · ${r.pio.openFlags} PIO flag(s)` : ''}`)),
    actions: [
      ...(failed.length ? [view('Failed validation', failed, { tab: 'active' })] : []),
      ...(flags.length ? [view('Integrity Office flags', flags, { tab: 'active' })] : [])
    ]
  };
};

A.journals = c => {
  const rows = c.allRows;
  const by = {};
  rows.forEach(r => {
    const x = by[r.journalId] = by[r.journalId] || { name: r.journalName, active: 0, done: 0, red: 0 };
    if (ACTIVE(r)) x.active += 1; else x.done += 1;
    if (ACTIVE(r) && r.elapsedBand === 'red') x.red += 1;
  });
  const list = Object.entries(by).sort((a, b) => b[1].active - a[1].active);
  const worst = list.slice().sort((a, b) => b[1].red - a[1].red)[0];
  return {
    title: 'MSCs by journal',
    text: `**${list[0][1].name}** has the most active MSCs (${list[0][1].active}).${worst && worst[1].red ? ` **${worst[1].name}** has the most delayed (${worst[1].red}).` : ''}`,
    bars: list.map(([, x]) => ({ label: x.name, value: x.active, max: list[0][1].active || 1, tone: 'blue', sub: `${x.active} active · ${x.done} complete · ${x.red} delayed` })),
    actions: worst && worst[1].red ? [{ kind: 'view', label: `Show ${worst[1].name}`, view: { label: worst[1].name, filters: { fJournal: worst[0] }, tab: 'active' } }] : []
  };
};

A.msc_lookup = (c, ent) => {
  const r = ent.msc;
  if (!r) return { title: 'Which MSC?', text: 'Type the MSC ID, for example **MSC-2026-1105**, or just its last four digits.' };
  if (r.missing) return { title: `${r.missing} not found`, text: `I could not find **${r.missing}** on the dashboard. It may not exist, or it may be held by the Integrity Office.` };
  const band = { green: 'on track', amber: 'needs attention', red: 'delayed' }[r.elapsedBand];
  return {
    title: `${r.id} · ${r.reviewStatus}`,
    text: `**${r.title}** (${r.journalName}), submitted by ${r.authorName}. Status **${r.reviewStatus}**${r.reviewStatus === 'In Progress' ? ` at ${r.reviewProgress || 0}%` : ''}, ${fmtH(r.elapsedHours)} elapsed (${ACTIVE(r) ? band : 'closed'}).`,
    stats: [
      { label: 'Validation score', value: Number(r.integrityScore).toFixed(1), tone: r.integrityPassed ? 'green' : 'red', icon: '🛡' },
      { label: 'Fitment index', value: r.fitmentIndex == null ? '—' : r.fitmentIndex, tone: 'blue', icon: '🎯' },
      { label: 'Annotations', value: r.annotationCount, tone: 'violet', icon: '✏' }
    ],
    bullets: [
      `Editor: **${r.assignedEditor || 'not assigned'}**`,
      `Reviewer: **${r.assignedReviewer || 'not assigned'}**${r.invitationStatus ? ` (invitation ${r.invitationStatus})` : ''}`,
      `Decision: **${r.finalDecision || 'pending'}**${r.transferredTo ? ` → ${r.transferredTo}` : ''}${r.revisionType ? ` (${r.revisionType})` : ''}`
    ],
    direction: !ACTIVE(r) ? null : !r.assignedReviewerId ? 'Next step: invite a reviewer from Reviewer lookup.' : r.invitationStatus !== 'Accepted' ? 'Next step: the reviewer has not accepted yet; chase or re-invite.' : r.reviewStatus === 'Open' ? 'Next step: the review can start now.' : 'Next step: follow up the review towards a decision.',
    actions: [
      link('Open review & annotate', `/review/${encodeURIComponent(r.id)}`, '📝'),
      view(`Show ${r.id} on the dashboard`, [r], { tab: ACTIVE(r) ? 'active' : 'complete' })
    ]
  };
};

A.editor_lookup = (c, ent) => {
  const e = ent.editor;
  if (!e) return { title: 'Which editor?', text: 'Type the editor\'s name, for example **Helen Carter**.' };
  const s = editorStats(c);
  const x = s.list.find(y => y.id === e.id);
  const verdict = x.active >= EDITOR_DESK_LIMIT ? 'overloaded' : x.active > s.avg ? 'above the team average' : x.active < s.avg ? 'below the team average and can take more' : 'at the team average';
  const jName = id => (service.JOURNALS.find(j => j.id === id) || {}).shortName || id;
  return {
    title: e.name,
    text: `**${e.name}** handles ${x.journals.map(jName).join(', ')}. ${x.active} active MSCs (${x.open} Open, ${x.inProgress} In Progress), ${x.delayed} delayed, ${x.completed} completed. That is **${verdict}** (team average ${s.avg.toFixed(1)}).`,
    stats: [
      { label: 'Active', value: x.active, tone: 'blue', icon: '🗂' },
      { label: 'Delayed', value: x.delayed, tone: x.delayed ? 'red' : 'grey', icon: '⏰' },
      { label: 'No reviewer', value: x.unassigned, tone: x.unassigned ? 'amber' : 'grey', icon: '📭' },
      { label: 'Completed', value: x.completed, tone: 'green', icon: '✅' }
    ],
    items: x.rows.sort((a, b) => b.elapsedHours - a.elapsedHours).slice(0, 4).map(r => mscItem(r, `${r.reviewStatus} · ${fmtH(r.elapsedHours)}`)),
    actions: [
      link(`Open on Editorial Team`, `/editors?editor=${encodeURIComponent(e.id)}`, '👥'),
      ...(x.rows.length ? [view(`${short(e.name)}'s active MSCs`, x.rows, { tab: 'active' })] : [])
    ],
    avatar: e.name
  };
};

// ---------------------------------------------------------------- entry points

function kb() {
  return {
    categories: CATEGORIES,
    entries: ENTRIES.map(({ id, category, icon, question, examples, answer, sample }) => ({ id, category, icon, question, examples, answer, sample: !!sample })),
    samples: ENTRIES.filter(e => e.sample).map(e => ({ id: e.id, icon: e.icon, question: e.question }))
  };
}

function ask({ q, tzOffset } = {}) {
  const text = String(q || '').trim().slice(0, 400);
  const db = store.get();
  const allRows = db.mscs.filter(m => !pio.hiddenFromEditors(m)).map(service.dashboardRow);
  const ent = { msc: findMsc(text, allRows), editor: findEditor(text, db.editors), journal: findJournal(text) };
  const ranked = rank(text);
  let best = ranked[0];
  let id = best && best.score >= 0.3 ? best.e.id : null;
  if (ent.msc) id = 'msc_lookup';
  else if (ent.editor) id = 'editor_lookup';
  else if (!id && ent.journal) id = 'journals';
  const entry = ENTRIES.find(e => e.id === id);
  const c = context(Number(tzOffset), ['received_today', 'review_status', 'throughput', 'turnaround', 'decisions', 'critical_path', 'delayed', 'unassigned', 'pending_invitations', 'validation'].includes(id) ? ent.journal : null);
  const suggestion = e => ({ id: e.id, icon: e.icon, question: e.question });
  if (!entry) {
    return {
      intent: null, confidence: best ? Math.round(best.score * 100) / 100 : 0,
      title: 'I am not sure I understood',
      text: 'I could not match that to my knowledge base. Did you mean one of these?',
      followUps: ranked.slice(0, 3).filter(x => x.score > 0).map(x => suggestion(x.e)).concat(ranked.slice(0, 3).some(x => x.score > 0) ? [] : ENTRIES.filter(e => e.sample).slice(0, 3).map(suggestion))
    };
  }
  const out = A[entry.id](c, ent);
  return {
    intent: entry.id,
    category: entry.category,
    icon: entry.icon,
    confidence: ent.msc || ent.editor ? 1 : Math.min(1, Math.round(best.score * 100) / 100),
    scope: c.journal ? c.journal.shortName : null,
    at: new Date(c.now).toISOString(),
    ...out,
    followUps: (entry.followUps || []).map(f => ENTRIES.find(e => e.id === f)).filter(Boolean).map(suggestion)
  };
}

module.exports = { ask, kb, rank, tokens };
