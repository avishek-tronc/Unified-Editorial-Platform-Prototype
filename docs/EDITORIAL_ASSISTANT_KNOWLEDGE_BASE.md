# Editorial Assistant knowledge base

The dashboard chatbot (Editors only) matches a question to one of these entries and computes the answer from the live dashboard data, so no numbers are stored here. Source: `src/assistant-kb.js` (regenerate this file from it). Entries marked ★ are the six sample questions from the request.

## 📥 Intake & status

### 📥 How many MSCs have been received today? ★

Count of MSCs received today (your local date), split into pending and complete, by journal, and how many still need a reviewer. Opens today's MSCs on the dashboard.

Also understands: "how many mscs received today", "how many manuscripts came in today", "new submissions today", "what did we receive today", "todays intake", "how many papers were submitted today", "msc count today", "number of manuscripts received today".

Suggested next: How many are Review Complete and Review In Progress? · Which MSCs have no reviewer assigned? · What is the area of potential delay in the critical path that needs to be addressed?

### 📊 How many are Review Complete and Review In Progress? ★

Open, In Progress and Complete counts for all MSCs on the dashboard, with today's share, average review progress and how many reviews are close to done.

Also understands: "how many are review complete and review in progress", "how many reviews are complete", "how many in progress", "review status breakdown", "how many open in progress complete", "status of all mscs", "how many mscs are under review", "how many reviews are done", "count by review status", "pipeline status".

Suggested next: What is the current throughput of the system? · What decisions have been made? · What is the area of potential delay in the critical path that needs to be addressed?

### 📚 How are MSCs spread across journals?

Active and completed MSCs per journal, and the journal with the most delayed MSCs.

Also understands: "mscs by journal", "journal breakdown", "which journal has the most mscs", "journal wise count", "how many mscs for jacs", "journal specific mscs".

Suggested next: How many MSCs have been received today? · What is the area of potential delay in the critical path that needs to be addressed?

## ⚡ Throughput & turnaround

### ⚡ What is the current throughput of the system? ★

Decisions per day over the last 7 and 30 days, MSCs received in the same window, net flow, work in progress, average receipt-to-decision time and how long the current backlog takes to clear at that rate.

Also understands: "what is the current throughput", "throughput of the system", "how many mscs do we process per day", "processing rate", "how fast are we processing manuscripts", "velocity of the pipeline", "received versus processed", "how productive is the team", "flow rate", "how long to clear the backlog".

Suggested next: What is the average turnaround time? · What is the area of potential delay in the critical path that needs to be addressed? · Which Editor is overloaded?

### ⏳ What is the average turnaround time?

Average and median receipt-to-decision time for completed MSCs, the fastest and slowest journal, and the share of active MSCs already past 24 h.

Also understands: "average turnaround time", "avg time of fulfillment", "how long does a review take", "time to decision", "average time from receipt to decision", "mean review time", "how long does it take to decide".

Suggested next: What is the current throughput of the system? · Which MSCs are delayed more than 24 hours?

### ⚖ What decisions have been made?

Accept, Reject, Transfer, Revise and Assign to PE counts for completed MSCs, overall and in the last 30 days, with the acceptance rate.

Also understands: "what decisions have been made", "how many accepted", "how many rejected", "decision breakdown", "acceptance rate", "how many transfers", "rejection rate", "final verdicts", "how many revisions requested".

Suggested next: What is the current throughput of the system? · How many are Review Complete and Review In Progress?

## 👥 Editor & reviewer workload

### 🔥 Which Editor is overloaded? ★

Editors whose active MSCs (Open + In Progress) are above the team average and at or over the desk limit, how many of those are delayed, and which MSCs to hand to an editor with spare capacity on the same journal.

Also understands: "which editor is overloaded", "who is the busiest editor", "which editor has the most mscs", "most loaded editor", "which editors are overworked", "editor with highest workload", "who has too many manuscripts", "heaviest editor load".

Suggested next: Which Editor is underloaded? · What is the area of potential delay in the critical path that needs to be addressed? · What is on Dr. Helen Carter's desk?

### 🌱 Which Editor is underloaded? ★

Editors with the lightest active load, the journals they handle and how many more MSCs each can take before reaching the team average, so new or reassigned MSCs can go to them.

Also understands: "which editor is underloaded", "who has spare capacity", "least busy editor", "which editor has the fewest mscs", "which editors are free", "who can take more manuscripts", "editor with lowest workload", "who is idle", "editor with capacity".

Suggested next: Which Editor is overloaded? · Which MSCs have no reviewer assigned?

### 🧑‍🔬 Which reviewers have free capacity?

Reviewers with free slots (capacity minus active MSCs), reviewers at capacity and reviewers on leave, so the next invitation goes to someone who can take it.

Also understands: "which reviewers are available", "reviewer capacity", "free reviewers", "which reviewer is overloaded", "reviewers on leave", "reviewer workload", "who can review more", "busiest reviewer".

Suggested next: Which MSCs have no reviewer assigned? · Which reviewer invitations are still pending?

## ⏱ Delays & critical path

### 🚧 What is the area of potential delay in the critical path that needs to be addressed? ★

Splits active MSCs by workflow stage (reviewer assignment, invitation response, review start, review in progress), finds the stage holding the most delayed MSCs, lists the oldest ones and says what to do next.

Also understands: "what is the area of potential delay in the critical path", "where is the bottleneck", "critical path delay", "what is slowing us down", "where are mscs getting stuck", "which stage is delayed", "potential delays", "what needs attention", "biggest risk in the workflow", "what should i fix first".

Suggested next: Which MSCs are delayed more than 24 hours? · Which MSCs have no reviewer assigned? · Which reviewer invitations are still pending?

### ⏰ Which MSCs are delayed more than 24 hours?

Active MSCs past 24 h (red) and those between 8 and 24 h (amber, at risk), oldest first, with the editor and reviewer on each.

Also understands: "which mscs are delayed", "overdue manuscripts", "mscs over 24 hours", "late reviews", "red mscs", "how many are delayed", "list delayed mscs", "what is overdue", "at risk mscs".

Suggested next: What is the area of potential delay in the critical path that needs to be addressed? · Which Editor is overloaded?

### 📭 Which MSCs have no reviewer assigned?

Active MSCs still waiting for a reviewer, oldest first. Use Reviewer lookup on the dashboard row to invite one.

Also understands: "which mscs are unassigned", "mscs without reviewer", "no reviewer assigned", "how many unassigned", "who needs a reviewer", "unassigned manuscripts", "pending reviewer assignment".

Suggested next: Which reviewers have free capacity? · What is the area of potential delay in the critical path that needs to be addressed?

### ✉ Which reviewer invitations are still pending?

Invitations sent but not yet accepted, with how long each has waited, so the editor can chase or re-invite.

Also understands: "pending invitations", "which reviewers have not responded", "invitation not accepted", "awaiting reviewer response", "how many invitations are pending", "unanswered invitations".

Suggested next: Which reviewers have free capacity? · What is the area of potential delay in the critical path that needs to be addressed?

## 🛡 Validation & integrity

### 🛡 Which MSCs failed validation or have integrity flags?

Active MSCs with a failed MSC validation (score 6 or below), open Integrity Office flags or Restricted Accept, and the average validation score.

Also understands: "which mscs failed validation", "integrity issues", "low validation score", "integrity flags", "restricted accept", "mscs with integrity concerns", "failed integrity check", "publishing integrity office flags".

Suggested next: Which MSCs are delayed more than 24 hours? · How many are Review Complete and Review In Progress?

## 🔎 Look up an MSC or editor

### 🔎 What is the status of MSC-2026-1105?

Status, editor, reviewer, invitation, progress, time elapsed, validation score and decision of one MSC, with a link to review & annotate it. Type the MSC ID or its last digits.

Also understands: "what is the status of msc", "where is msc", "tell me about msc", "show msc", "find manuscript".

Suggested next: What is the area of potential delay in the critical path that needs to be addressed?

### 🪪 What is on Dr. Helen Carter's desk?

Active, delayed and completed MSCs of one editor and their journals, with a link to the editor on the Editorial Team tab. Type the editor's name.

Also understands: "what is on editor desk", "show editor workload", "how many mscs does editor have", "editor details".

Suggested next: Which Editor is overloaded? · Which Editor is underloaded?

## 💬 Using the assistant

### 💬 What can you help me with?

What the assistant can answer, grouped by topic.

Also understands: "help", "what can you do", "what can i ask", "how do i use this", "menu", "options", "show questions".

Suggested next: How many MSCs have been received today? · What is the area of potential delay in the critical path that needs to be addressed?

### 👋 Hello

A short greeting with today's headline numbers.

Also understands: "hi", "hello", "hey", "good morning", "good afternoon", "good evening".

Suggested next: How many MSCs have been received today? · What is the area of potential delay in the critical path that needs to be addressed? · Which Editor is overloaded?

### 🙏 Thanks

Acknowledges and offers next questions.

Also understands: "thanks", "thank you", "great", "cool", "ok thanks", "perfect".

Suggested next: What is the current throughput of the system? · What is the area of potential delay in the critical path that needs to be addressed?
