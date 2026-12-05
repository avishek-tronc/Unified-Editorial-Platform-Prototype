'use strict';

/**
 * Reviewer feedback is never discarded. When an MSC goes back to the author
 * (Revise → new version) or is re-activated, the current round of feedback —
 * highlights, notes, underlines, general feedback, the reviewer and the
 * decision taken on it — is kept as a closed round on the MSC.
 */
function archiveRound(msc, { reason, reviewerName, version } = {}) {
  const hasFeedback = (msc.annotations && msc.annotations.length) || String(msc.generalFeedback || '').trim();
  if (!hasFeedback && !msc.reviewSubmittedAt) return null;
  const round = {
    round: (msc.feedbackRounds || []).length + 1,
    version: version || msc.versions.length,
    journalId: msc.journalId,
    reviewerId: msc.assignedReviewer || null,
    reviewerName: reviewerName || null,
    submittedAt: msc.reviewSubmittedAt || null,
    annotations: (msc.annotations || []).map(a => ({ ...a })),
    generalFeedback: msc.generalFeedback || '',
    decision: msc.decision ? { type: msc.decision.type, revisionType: msc.decision.revisionType || null, summary: msc.decision.summary, decidedAt: msc.decision.decidedAt } : null,
    closedAt: new Date().toISOString(),
    reason: reason || null
  };
  msc.feedbackRounds = (msc.feedbackRounds || []).concat(round);
  return round;
}

module.exports = { archiveRound };
