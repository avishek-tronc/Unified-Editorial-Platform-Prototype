'use strict';

/**
 * Editorial Team directory (Editor role only): every editor with the MSCs
 * assigned to them, split into Open / In Progress / Completed, plus the
 * per-editor totals behind the two charts (received vs processed, and the
 * decisions taken: Approve, Reject, Transfer, Revise).
 */
const store = require('./store');
const service = require('./service');

const HONORIFIC = /^(prof\.?|dr\.?|mr\.?|mrs\.?|ms\.?)\s+/i;

/** "Prof. Amelia Brooks" -> { title: 'Prof.', plain: 'Amelia Brooks' } */
function splitName(name) {
  const m = String(name || '').match(HONORIFIC);
  return m ? { title: m[1].replace(/\.?$/, '.'), plain: name.slice(m[0].length) } : { title: '', plain: String(name || '') };
}

// Accept and "Assign to PE" (accepted, handed to production) both count as Approve.
const DECISION_GROUP = { Accept: 'Approve', 'Assign to PE': 'Approve', Reject: 'Reject', Transfer: 'Transfer', Revise: 'Revise' };
const BUCKET = { Open: 'open', 'In Progress': 'inProgress', Complete: 'completed' };

function mscCard(row) {
  return {
    id: row.id,
    title: row.title,
    authorName: row.authorName,
    journalId: row.journalId,
    journalName: row.journalName,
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
    completedAt: row.completedAt
  };
}

function directory() {
  const db = store.get();
  const rows = db.mscs.filter(m => !(m.pio && ['Quarantined', 'Publisher Rejected'].includes(m.pio.state))).map(service.dashboardRow);
  const editors = db.editors.map(e => {
    const { title, plain } = splitName(e.name);
    const mine = rows.filter(r => r.assignedEditorId === e.id)
      .sort((a, b) => new Date(b.submittedAt) - new Date(a.submittedAt))
      .map(mscCard);
    const msc = { open: [], inProgress: [], completed: [] };
    mine.forEach(m => msc[BUCKET[m.reviewStatus] || 'open'].push(m));
    msc.completed.sort((a, b) => new Date(b.completedAt || b.submittedAt) - new Date(a.completedAt || a.submittedAt));
    const decisions = { Approve: 0, Reject: 0, Transfer: 0, Revise: 0 };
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
  return { now: new Date().toISOString(), editors };
}

module.exports = { directory, splitName, DECISION_GROUP };
