'use strict';

/**
 * Editorial Team directory (Editor role only): every editor with the MSCs
 * assigned to them, split into Open / In Progress / Completed, plus the
 * per-editor totals behind the two charts (received vs processed, and the
 * final decisions taken: Accept, Reject, Revise, Assign to PE). Optionally
 * limited to one journal: its MSCs and the editors associated with it.
 */
const store = require('./store');
const service = require('./service');

const HONORIFIC = /^(prof\.?|dr\.?|mr\.?|mrs\.?|ms\.?)\s+/i;

/** "Prof. Amelia Brooks" -> { title: 'Prof.', plain: 'Amelia Brooks' } */
function splitName(name) {
  const m = String(name || '').match(HONORIFIC);
  return m ? { title: m[1].replace(/\.?$/, '.'), plain: name.slice(m[0].length) } : { title: '', plain: String(name || '') };
}

// The four final decisions (Transfer is a move between journals, not a decision).
const DECISION_GROUP = { Accept: 'Accept', Reject: 'Reject', Revise: 'Revise', 'Assign to PE': 'Assign to PE', 'Transfer-Rejected': 'Transfer-Rejected' };
const BUCKET = { Open: 'open', 'In Progress': 'inProgress', Complete: 'completed' };

function mscCard(row) {
  return {
    id: row.id,
    title: row.title,
    authorName: row.authorName,
    journalId: row.journalId,
    journalName: row.journalName,
    journalAcronym: row.journalAcronym,
    submittedAt: row.submittedAt,
    reviewStatus: row.reviewStatus,
    assignedReviewer: row.assignedReviewer,
    invitationStatus: row.invitationStatus,
    reviewProgress: row.reviewProgress,
    elapsedHours: row.elapsedHours,
    elapsedBand: row.elapsedBand,
    integrityScore: row.integrityScore,
    integrityPassed: row.integrityPassed,
    finalDecision: row.finalDecision,
    decisionGroup: row.finalDecision ? DECISION_GROUP[row.finalDecision] || row.finalDecision : null,
    revisionType: row.revisionType,
    transferredTo: row.transferredTo,
    transferred: row.transferred,
    transferredFrom: row.transferredFrom,
    completedAt: row.completedAt,
    feedbackSubmitted: row.feedbackSubmitted,
    decisionPending: row.decisionPending,
    feedbackCounts: row.feedbackCounts,
    assignedReviewerId: row.assignedReviewerId
  };
}

function directory({ journalId = null } = {}) {
  const db = store.get();
  const rows = db.mscs.filter(m => !(m.pio && ['Quarantined', 'Publisher Rejected'].includes(m.pio.state)))
    .filter(m => !journalId || m.journalId === journalId).map(service.dashboardRow);
  const pool = journalId ? db.editors.filter(e => e.journals.includes(journalId) || rows.some(r => r.assignedEditorId === e.id)) : db.editors;
  const editors = pool.map(e => {
    const { title, plain } = splitName(e.name);
    const mine = rows.filter(r => r.assignedEditorId === e.id)
      .sort((a, b) => new Date(b.submittedAt) - new Date(a.submittedAt))
      .map(mscCard);
    const msc = { open: [], inProgress: [], completed: [] };
    mine.forEach(m => msc[BUCKET[m.reviewStatus] || 'open'].push(m));
    msc.completed.sort((a, b) => new Date(b.completedAt || b.submittedAt) - new Date(a.completedAt || a.submittedAt));
    const decisions = { Accept: 0, Reject: 0, Revise: 0, 'Assign to PE': 0, 'Transfer-Rejected': 0 };
    msc.completed.forEach(m => { if (decisions[m.decisionGroup] != null) decisions[m.decisionGroup] += 1; });
    const fulfil = msc.completed.filter(m => m.elapsedHours != null);
    return {
      id: e.id,
      name: e.name,
      title,
      displayName: plain,
      initial: (plain[0] || '#').toUpperCase(),
      email: e.email,
      affiliation: e.affiliation,
      journals: e.journals,
      counts: { open: msc.open.length, inProgress: msc.inProgress.length, completed: msc.completed.length, received: mine.length, processed: msc.completed.length },
      decisions,
      avgDecisionHours: fulfil.length ? Math.round(fulfil.reduce((s, m) => s + m.elapsedHours, 0) / fulfil.length) : null,
      msc
    };
  }).sort((a, b) => a.displayName.localeCompare(b.displayName, undefined, { sensitivity: 'base' }));
  return { now: new Date().toISOString(), journalId, editors };
}

module.exports = { directory, splitName, DECISION_GROUP };
