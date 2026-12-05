'use strict';

/**
 * Knowledge base of the Editor Assistant (dashboard chatbot, Editor role only).
 *
 * Built from the six sample questions the editorial office asked for and the
 * questions that naturally follow them. Each entry is one intent:
 *   id        stable key, returned with every answer
 *   category  groups the entries in the Knowledge base tab of the chat
 *   icon      shown next to the question in the chat
 *   question  the canonical wording (shown as a suggestion chip)
 *   examples  other ways editors ask the same thing; used by the matcher
 *   keywords  words that strongly signal this intent (after synonym mapping)
 *   answer    what the answer covers, shown in the Knowledge base tab
 *   followUps entry ids suggested after the answer
 *   sample    true for the six questions in the original request
 *
 * Answers are computed live from the same data as the dashboard by
 * src/assistant.js, so the knowledge base never holds stale numbers.
 */

const CATEGORIES = [
  { id: 'intake', label: 'Intake & status', icon: '📥' },
  { id: 'flow', label: 'Throughput & turnaround', icon: '⚡' },
  { id: 'team', label: 'Editor & reviewer workload', icon: '👥' },
  { id: 'risk', label: 'Delays & critical path', icon: '⏱' },
  { id: 'quality', label: 'Validation & integrity', icon: '🛡' },
  { id: 'lookup', label: 'Look up an MSC or editor', icon: '🔎' },
  { id: 'help', label: 'Using the assistant', icon: '💬' }
];

const ENTRIES = [
  {
    id: 'received_today', category: 'intake', icon: '📥', sample: true,
    question: "How many MSCs have been received today?",
    examples: [
      'how many mscs received today', 'how many manuscripts came in today', 'new submissions today',
      'what did we receive today', 'todays intake', 'how many papers were submitted today', 'msc count today',
      'number of manuscripts received today'
    ],
    keywords: ['today', 'receive'],
    answer: "Count of MSCs received today (your local date), split into pending and complete, by journal, and how many still need a reviewer. Opens today's MSCs on the dashboard.",
    followUps: ['review_status', 'unassigned', 'critical_path']
  },
  {
    id: 'review_status', category: 'intake', icon: '📊', sample: true,
    question: 'How many are Review Complete and Review In Progress?',
    examples: [
      'how many are review complete and review in progress', 'how many reviews are complete', 'how many in progress',
      'review status breakdown', 'how many open in progress complete', 'status of all mscs', 'how many mscs are under review',
      'how many reviews are done', 'count by review status', 'pipeline status'
    ],
    keywords: ['complete', 'progress', 'status'],
    answer: 'Open, In Progress and Complete counts for all MSCs on the dashboard, with today\'s share, average review progress and how many reviews are close to done.',
    followUps: ['throughput', 'decisions', 'critical_path']
  },
  {
    id: 'throughput', category: 'flow', icon: '⚡', sample: true,
    question: 'What is the current throughput of the system?',
    examples: [
      'what is the current throughput', 'throughput of the system', 'how many mscs do we process per day', 'processing rate',
      'how fast are we processing manuscripts', 'velocity of the pipeline', 'received versus processed', 'how productive is the team',
      'flow rate', 'how long to clear the backlog'
    ],
    keywords: ['throughput'],
    answer: 'Decisions per day over the last 7 and 30 days, MSCs received in the same window, net flow, work in progress, average receipt-to-decision time and how long the current backlog takes to clear at that rate.',
    followUps: ['turnaround', 'critical_path', 'overloaded']
  },
  {
    id: 'turnaround', category: 'flow', icon: '⏳',
    question: 'What is the average turnaround time?',
    examples: [
      'average turnaround time', 'avg time of fulfillment', 'how long does a review take', 'time to decision',
      'average time from receipt to decision', 'mean review time', 'how long does it take to decide'
    ],
    keywords: ['turnaround', 'fulfil'],
    answer: 'Average and median receipt-to-decision time for completed MSCs, the fastest and slowest journal, and the share of active MSCs already past 24 h.',
    followUps: ['throughput', 'delayed']
  },
  {
    id: 'decisions', category: 'flow', icon: '⚖',
    question: 'What decisions have been made?',
    examples: [
      'what decisions have been made', 'how many accepted', 'how many rejected', 'decision breakdown', 'acceptance rate',
      'how many transfers', 'rejection rate', 'final verdicts', 'how many revisions requested'
    ],
    keywords: ['decision', 'accept', 'reject', 'transfer', 'revise'],
    answer: 'Accept, Reject, Revise and Assign to PE counts (the four final decisions) for completed MSCs, overall and in the last 30 days, with the acceptance rate.',
    followUps: ['throughput', 'review_status']
  },
  {
    id: 'overloaded', category: 'team', icon: '🔥', sample: true,
    question: 'Which Editor is overloaded?',
    examples: [
      'which editor is overloaded', 'who is the busiest editor', 'which editor has the most mscs', 'most loaded editor',
      'which editors are overworked', 'editor with highest workload', 'who has too many manuscripts', 'heaviest editor load'
    ],
    keywords: ['overload'],
    answer: 'Editors whose active MSCs (Open + In Progress) are above the team average and at or over the desk limit, how many of those are delayed, and which MSCs to hand to an editor with spare capacity on the same journal.',
    followUps: ['underloaded', 'critical_path', 'editor_lookup']
  },
  {
    id: 'underloaded', category: 'team', icon: '🌱', sample: true,
    question: 'Which Editor is underloaded?',
    examples: [
      'which editor is underloaded', 'who has spare capacity', 'least busy editor', 'which editor has the fewest mscs',
      'which editors are free', 'who can take more manuscripts', 'editor with lowest workload', 'who is idle', 'editor with capacity'
    ],
    keywords: ['underload'],
    answer: 'Editors with the lightest active load, the journals they handle and how many more MSCs each can take before reaching the team average, so new or reassigned MSCs can go to them.',
    followUps: ['overloaded', 'unassigned']
  },
  {
    id: 'reviewer_capacity', category: 'team', icon: '🧑‍🔬',
    question: 'Which reviewers have free capacity?',
    examples: [
      'which reviewers are available', 'reviewer capacity', 'free reviewers', 'which reviewer is overloaded',
      'reviewers on leave', 'reviewer workload', 'who can review more', 'busiest reviewer'
    ],
    keywords: ['reviewer'],
    answer: 'Reviewers with free slots (capacity minus active MSCs), reviewers at capacity and reviewers on leave, so the next invitation goes to someone who can take it.',
    followUps: ['unassigned', 'pending_invitations']
  },
  {
    id: 'critical_path', category: 'risk', icon: '🚧', sample: true,
    question: 'What is the area of potential delay in the critical path that needs to be addressed?',
    examples: [
      'what is the area of potential delay in the critical path', 'where is the bottleneck', 'critical path delay',
      'what is slowing us down', 'where are mscs getting stuck', 'which stage is delayed', 'potential delays',
      'what needs attention', 'biggest risk in the workflow', 'what should i fix first'
    ],
    keywords: ['critical', 'bottleneck', 'delay', 'stuck'],
    answer: 'Splits active MSCs by workflow stage (reviewer assignment, invitation response, review start, review in progress), finds the stage holding the most delayed MSCs, lists the oldest ones and says what to do next.',
    followUps: ['delayed', 'unassigned', 'pending_invitations']
  },
  {
    id: 'delayed', category: 'risk', icon: '⏰',
    question: 'Which MSCs are delayed more than 24 hours?',
    examples: [
      'which mscs are delayed', 'overdue manuscripts', 'mscs over 24 hours', 'late reviews', 'red mscs',
      'how many are delayed', 'list delayed mscs', 'what is overdue', 'at risk mscs'
    ],
    keywords: ['delay', 'overdue', 'late'],
    answer: 'Active MSCs past 24 h (red) and those between 8 and 24 h (amber, at risk), oldest first, with the editor and reviewer on each.',
    followUps: ['critical_path', 'overloaded']
  },
  {
    id: 'unassigned', category: 'risk', icon: '📭',
    question: 'Which MSCs have no reviewer assigned?',
    examples: [
      'which mscs are unassigned', 'mscs without reviewer', 'no reviewer assigned', 'how many unassigned',
      'who needs a reviewer', 'unassigned manuscripts', 'pending reviewer assignment'
    ],
    keywords: ['unassigned'],
    answer: 'Active MSCs still waiting for a reviewer, oldest first. Use Reviewer lookup on the dashboard row to invite one.',
    followUps: ['reviewer_capacity', 'critical_path']
  },
  {
    id: 'pending_invitations', category: 'risk', icon: '✉',
    question: 'Which reviewer invitations are still pending?',
    examples: [
      'pending invitations', 'which reviewers have not responded', 'invitation not accepted', 'awaiting reviewer response',
      'how many invitations are pending', 'unanswered invitations'
    ],
    keywords: ['invitation'],
    answer: 'Invitations sent but not yet accepted, with how long each has waited, so the editor can chase or re-invite.',
    followUps: ['reviewer_capacity', 'critical_path']
  },
  {
    id: 'validation', category: 'quality', icon: '🛡',
    question: 'Which MSCs failed validation or have integrity flags?',
    examples: [
      'which mscs failed validation', 'integrity issues', 'low validation score', 'integrity flags', 'restricted accept',
      'mscs with integrity concerns', 'failed integrity check', 'publishing integrity office flags'
    ],
    keywords: ['validation', 'integrity', 'flag'],
    answer: 'Active MSCs with a failed MSC validation (score 6 or below), open Integrity Office flags or Restricted Accept, and the average validation score.',
    followUps: ['delayed', 'review_status']
  },
  {
    id: 'journals', category: 'intake', icon: '📚',
    question: 'How are MSCs spread across journals?',
    examples: [
      'mscs by journal', 'journal breakdown', 'which journal has the most mscs', 'journal wise count',
      'how many mscs for jacs', 'journal specific mscs'
    ],
    keywords: ['journal'],
    answer: 'Active and completed MSCs per journal, and the journal with the most delayed MSCs.',
    followUps: ['received_today', 'critical_path']
  },
  {
    id: 'msc_lookup', category: 'lookup', icon: '🔎',
    question: 'What is the status of MSC-2026-1105?',
    examples: ['what is the status of msc', 'where is msc', 'tell me about msc', 'show msc', 'find manuscript'],
    keywords: [],
    answer: 'Status, editor, reviewer, invitation, progress, time elapsed, validation score and decision of one MSC, with a link to review & annotate it. Type the MSC ID or its last digits.',
    followUps: ['critical_path']
  },
  {
    id: 'editor_lookup', category: 'lookup', icon: '🪪',
    question: "What is on Dr. Helen Carter's desk?",
    examples: ['what is on editor desk', 'show editor workload', 'how many mscs does editor have', 'editor details'],
    keywords: [],
    answer: 'Active, delayed and completed MSCs of one editor and their journals, with a link to the editor on the Editorial Team tab. Type the editor\'s name.',
    followUps: ['overloaded', 'underloaded']
  },
  {
    id: 'help', category: 'help', icon: '💬',
    question: 'What can you help me with?',
    examples: ['help', 'what can you do', 'what can i ask', 'how do i use this', 'menu', 'options', 'show questions'],
    keywords: ['help'],
    answer: 'What the assistant can answer, grouped by topic.',
    followUps: ['received_today', 'critical_path']
  },
  {
    id: 'greeting', category: 'help', icon: '👋',
    question: 'Hello',
    examples: ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening'],
    keywords: ['hello'],
    answer: 'A short greeting with today\'s headline numbers.',
    followUps: ['received_today', 'critical_path', 'overloaded']
  },
  {
    id: 'thanks', category: 'help', icon: '🙏',
    question: 'Thanks',
    examples: ['thanks', 'thank you', 'great', 'cool', 'ok thanks', 'perfect'],
    keywords: ['thank'],
    answer: 'Acknowledges and offers next questions.',
    followUps: ['throughput', 'critical_path']
  }
];

module.exports = { CATEGORIES, ENTRIES };
