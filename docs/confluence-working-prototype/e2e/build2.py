"""Fragments for the 6 Dec 2026 update of 'Unified Editorial Platform - Working Prototype':
end-to-end workflow for Author, Editor and Reviewer, and the changes from PRs 15 to 26."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from helpers import *

F = {}
F['info_body'] = (p('**Updated 6 Dec 2026** to match the working prototype as built (PRs #15 to #26). The main changes since 3 Dec are:')
 + ul([
   '**The Editor takes every decision.** The Reviewer only annotates and submits feedback. The Editor reads it in one consolidated 🗂 Feedback view and decides Accept, Reject, Revise (minor or major) or Assign to PE (PRs #21, #24).',
   '**Transfer is its own action, at any stage.** A ⇄ Transfer decision tab in the Check Fitment dialog moves the MSC to another journal before a reviewer is assigned, during the review or after it. It is never a final decision and never completes the MSC (PRs #21 to #24).',
   '**Status rules:** Open (no reviewer, or review not started), In Progress (reviewing, or feedback submitted with the decision pending, shown with ★), Complete (the Editor took the final decision) (PRs #21, #23).',
   '**Dashboard:** MSC ID search as the first filter, ★ Decision pending and ⇄ Transferred legend, 14 consolidated columns that fit without horizontal scroll, journal acronyms that follow transfers, coloured decision badges with icons, the Check Fitment button, 🕘 History (versions, workflow timeline and audit log), and Review & annotate for Reviewers only (PRs #21 to #26).',
   '**Editor tools:** Editorial Team page (A-Z editor directory, MSCs by status, team charts, journal filter, Feedback control) and the Editorial Assistant chatbot (PRs #17, #20, #24).',
   '**Reviewer:** everything auto-saves, Submit feedback to the editor locks it read-only, and the Reviewer Outline Tool gains Export PDF and pasting of MathJax / MathML equations (PRs #15, #16, #21).',
   '**Feedback is never lost:** earlier review rounds are kept when the Author uploads a revision or the MSC is transferred (PR #24). Illustrated avatars with role logos appear across the prototype (PR #18).',
   'A new section, **End-to-End Workflow by Persona**, follows one MSC from upload to decision with fresh screens (Figures W-1 to W-22). They replace the earlier Figures P-1 to P-11.',
 ]))

F['intro_editor'] = p("**Editor scope:** the Editor works from a dashboard that lists every MSC sent for review or in review, with its validation result and score, journal, revision status, assigned Editor and Reviewer, status with time elapsed, review progress, reviewer feedback and decision. An MSC ID search, a journal selector, today's processing status, a ★ Decision pending and ⇄ Transferred legend, filters and KPI graphs help Editors prioritize. Check Fitment opens the journal fitment, MSC summary and integrity check for any MSC, and from there the Editor can transfer it to a better-fit journal at any stage. Editors assign Reviewers through an availability-based selection model with conflict-of-interest screening, read the reviewer's consolidated feedback, and take the final decision: ACCEPT, REJECT, REVISE (minor or major, returned to the Author) or ASSIGN TO PE. History, the Editorial Team page and the Editorial Assistant support the Editor with an audit trail, team workload and quick answers from live data.")
F['intro_reviewer'] = p("**Reviewer scope:** the Reviewer signs in with their reviewer profile and sees only the MSCs assigned to them. They accept or decline invitations, read the immutable MSC on the Review & Feedback page, add highlights, notes and underlines and general feedback (all auto-saved), and submit the feedback to the Editor, after which it is read-only. The Reviewer does not take the decision. The Reviewer Outline Tool gives a private, date-wise notebook for review notes, with tables, figures, charts and equations, and exports to HTML or PDF.")
F['intro_next'] = p('The detailed specifications are below. After them, the End-to-End Workflow by Persona section follows one MSC from upload to the final decision across the Author, Editor and Reviewer, the Alignment to Business Use Cases section maps each capability to the Triage and Routing POC use cases and the Editorial Strategy modules, and the Prototype Screens section shows the Integrity Office screens.')

F['views_p'] = p('In the working prototype a third view, the **Reviewer View** (item 5 below), and a fourth, the **Integrity Office View** (item 6 below), are added.')

F['author_add'] = ''.join([
 li('My submissions shows each decision as a coloured badge with an icon (Accept green, Reject red, Revise amber, Assign to PE teal, Pending grey). After a transfer the MSC shows ⇄ Transferred from the earlier journal'),
 li('When the Author uploads a revision, the earlier review round (reviewer, highlights, notes, underlines, general feedback and decision) is kept as a closed round, and every uploaded version stays in the MSC history'),
])

F['dash_check'] = li('A **🎯 Check Fitment** button per MSC opens the analysis dialog with four tabs: Journal Fitment, MSC Summary, MSC Integrity Check and ⇄ Transfer decision (Editors only). The Transfer tab shows the context (summary, integrity score, fitment, recommended journal, workflow stage) and the covers of the current and the selected journal side by side')
F['dash_journal'] = li('A **Journal selector** at the top left lists each journal as acronym and full name (for example JACS — Journal of the American Chemical Society) and shows only the MSCs of the chosen journal, with a link to the journal homepage on pubs.acs.org')
F['dash_add'] = ''.join([
 li('**Search by MSC ID** is the first filter: a search box with a clear (×) button that filters as you type, also by title and author'),
 li('The MSC table has **14 columns** so it fits without a horizontal scroll: MSC ID, title, Submitted (author and date), Check Fitment, Validation (PASS / FAIL and score), Journal, Revisions (with version and 🕘 History), Editor, Reviewer (with look-up), Status (with time elapsed), Review (progress and start date), Feedback, Decision and Annotate. Journals show as acronyms (JACS, OL, IC, JMC, ACS Nano, JPCC, ES&T, AC) with the full name on hover. Below about 1340 px the action buttons become icon-only'),
 li('**Status rules:** Open when no reviewer is assigned or the review has not started; In Progress while the reviewer is reviewing, and after the feedback is submitted until the Editor decides; Complete only when the Editor has taken the final decision. A transfer never sets Complete'),
 li('**★ Decision pending:** MSCs whose feedback is submitted but whose decision is pending carry a ★, counted in a top-right legend and a KPI tile; clicking the legend filters the table. The same legend counts **⇄ Transferred** MSCs, whose rows show a violet marker and a tag such as JACS → OL'),
 li('**🗂 Feedback** per MSC opens the reviewer\'s consolidated feedback: all highlights, notes and underlines and the general feedback, filterable by type, with a read-only link to the manuscript. It is disabled until a reviewer is assigned and has submitted the feedback. From it the Editor takes the **final decision: Accept, Reject, Revise (Minor or Major) or Assign to PE** (with a Publishing Editor picker), with a decision summary for the Author. Decisions are shown as coloured badges with icons everywhere'),
 li('**⇄ Transfer** (from the Transfer decision tab, or the link in the Feedback view) moves the MSC to the selected journal and its least-loaded editor and keeps the status as it is. A pending invitation is withdrawn; an accepted review and any submitted feedback move with the MSC, so the new journal\'s editor takes the final decision. Each transfer is logged with the from and to journals, the stage and a note'),
 li('**🕘 History** per MSC shows every uploaded version (file, score, SHA-256 fingerprint, feedback and decision on that version), a workflow timeline (submitted, invited, accepted, review started, feedback submitted, decisions, transfers, revisions) and the system audit-log entries for the MSC. Review rounds are never dropped: they are kept on a revision, a transfer or a re-activation'),
 li('**Review & annotate is for Reviewers only.** Editors see a disabled 🔒 Reviewer only button and the MSC ID is not a link; they read the reviewer\'s work through 🗂 Feedback. The /review page redirects Editors'),
 li('**Editorial Assistant** (Editors only): a chatbot on the dashboard that answers from live data, for example MSCs received today, Review Complete vs In Progress, throughput, overloaded or underloaded editors and potential delays, plus look-ups by MSC ID, editor or journal. Each answer ends with a suggested next step and buttons that filter the table, open an MSC or open the editor on Editorial Team. It uses a built-in knowledge base, with no external AI service'),
])
F['modal_add'] = li('The reviewer cannot be changed after the feedback has been submitted')
F['review_add'] = ''.join([
 li('In the working prototype the Review & Feedback page is for the **Reviewer only**: highlight, note and underline, and general feedback. There is no Decision tab, and the decision API is refused for Reviewers'),
 li('Everything **auto-saves**: annotations when they are created, general feedback as it is typed, a flush on leaving the page, and unfinished note drafts in the browser. Coming back restores the reading position (Continuing where you left off)'),
 li('**Submit feedback to the editor** asks for a confirmation. After it, the feedback is read-only and the MSC shows ★ Decision pending on the Editor\'s dashboard'),
])
F['decision_add'] = li('In the working prototype the **Editor** takes the final decision from the 🗂 Feedback view, once the Reviewer has submitted the feedback: ACCEPT, REJECT, REVISE (Minor or Major) or ASSIGN TO PE. TRANSFER is a separate action, not a final decision (see the Transfer use case below)')
F['transfer_add'] = ''.join([
 li('In the working prototype the **Editor** transfers the MSC from the ⇄ Transfer decision tab of Check Fitment, before a reviewer is assigned, during the review or after it, with the system-proposed journal pre-selected'),
 li('A transfer is not a final decision and does not complete the MSC: it moves to the new journal and its least-loaded editor, keeps Open or In Progress, and carries an accepted review and submitted feedback with it'),
])
F['team'] = ('<li><p><strong>Editorial Team page</strong> (a menu tab for Editors only; Authors and Reviewers are redirected)</p>' + ol([
 'A-Z directory of all editors with search by name or e-mail, an A-Z letter panel and a team wall of avatars',
 'Per editor: avatar, e-mail, affiliation, journals, decision doughnut (Accept, Reject, Revise, Assign to PE), statistics and Open / In Progress / Completed tabs of their MSCs',
 'Charts of MSCs received vs processed and decisions taken by editor; clicking a bar opens that editor',
 'A **journal filter** shows only that journal\'s MSCs and editors; KPIs and charts follow it',
 'Each MSC has the 🗂 Feedback control (★ when the decision is pending) and 🕘 History, so Editors can decide from this page too. There are no links to the Review & Feedback page',
]) + '</li>')

F['reviewer_view'] = ('<li><p><strong>Reviewer View (Login Page, My assigned MSCs, Review &amp; Feedback Page, Reviewer Outline Tool)</strong></p>' + ol([
 'The Reviewer chooses the Reviewer tile on the login page and picks their reviewer profile (shown with their avatar). For POC purposes the login stays Admin/Admin',
 '**My assigned MSCs:** the dashboard lists only the MSCs assigned to the signed-in reviewer. Unassigned MSCs and other reviewers\' MSCs are hidden, also at API level',
 'The reviewer keeps the KPI tiles, Today\'s MSC processing status, the journal selector (limited to the journals with MSCs in their queue), the filters and Check Fitment (without the Transfer tab). The KPIs & Metrics panel, the reviewer look-up, History and the Editorial Assistant are Editor-only',
 'A pending invitation is accepted or declined from the dashboard. Once it is accepted, Review → opens the Review & Feedback page; after the feedback is submitted it becomes View →',
 'On the Review & Feedback page the Reviewer highlights (6 colours), adds notes and underlines and writes general feedback, all auto-saved, and then submits the feedback to the Editor. The Reviewer does not take the decision',
 li('**Reviewer Outline Tool** (a menu tab for Reviewers only; Authors and Editors are redirected to their home page): a OneNote-style notebook for private review notes', [
   'Notes are date-wise, each with a title, a date (today by default) and an optional link to one of the reviewer\'s assigned MSCs. The left pane groups notes by date (Today, Yesterday, …) and can filter by MSC',
   'Rich-text editor: headings, quote, code, bold, italic, underline, strike, superscript and subscript, text colour, highlight, bulleted and numbered lists, to-do checkboxes, indent, alignment, links and dividers, with undo and redo',
   'Tables with add and remove row and column; figures by upload, paste or drag-and-drop, with captions (pictures pasted from the web are copied into the note); charts (column, bar, line, pie, doughnut, radar) built from typed data and editable later; LaTeX equations rendered with KaTeX, and equations pasted from journal pages (MathJax v2 / v3, MathML, KaTeX, TeX) become editable equations',
   'Search across titles, body text, equations, chart labels, MSC IDs and dates, with the matches highlighted in the list and in the open note',
   'Notes are private: they autosave in the browser under the reviewer\'s profile and nothing is sent to the server. A note can be exported as HTML or as an A4 PDF with a header (title, date, MSC, reviewer) and page numbers',
 ]),
]) + '</li>')

F['common_demo'] = p('**Demo data:** about 110 seeded MSCs built from sample manuscripts (about 50 Open / In Progress with on-track, attention and delayed times, about 60 review-complete over six months), 20 editors, 15 reviewers and 3 Publishing Editors, with some reviews already submitted and waiting for the Editor (★) and some transferred MSCs')
F['common_add'] = li('**Illustrated avatars:** every person has an original illustrated face (the same on every page), with a role ring and badge: pen nib for Author, clipboard tick for Editor, magnifier for Reviewer')

# ---------- End-to-end workflow ----------
def fig(n, fn, cap, w=1100):
    return (f'<p><ac:image ac:align="center" ac:layout="center" ac:width="{w}"><ri:attachment ri:filename="{fn}"/></ac:image></p>'
            f'<p><em>Figure W-{n}: {E(cap)}</em></p>')
def step(code, title, persona_status, bullets, figs):
    return (f'<h4>{E(code)}. {E(title)}</h4>' + f'<p><em>Status after this step: {E(persona_status)}</em></p>' + ul(bullets) + ''.join(fig(*f) for f in figs))

FILES = {}
def f(n, fn, cap, w=1100):
    FILES[n] = fn; return (n, fn, cap, w)

E2E = ('<h2>End-to-End Workflow by Persona</h2>'
 + p('This section follows one manuscript, MSC-2026-1114 (the JACS sample MSC), through the working prototype from upload to the final decision, as the Author, the Editor and the Reviewer see it. The screens were captured on 6 Dec 2026 from the current build (the same code as unified-editorial-platform.onrender.com). Step codes match Figure W-1.')
 + fig(*f(1, 'UEP-E2E-W01-Workflow-Swimlane.png', 'End-to-end workflow by persona, with the MSC status at each stage', 1400))
 + table(['Step', 'Persona', 'What happens', 'MSC status after the step', 'Business use case'], [
   ['A1-A2', 'Author', 'Sign in, choose the journal, upload the .docx, run the MSC validation (21 clauses, Journal fit)', 'Not yet submitted', 'GR; IA; POC 2, POC 3'],
   ['A3', 'Author', 'Submit MSC for review (only on PASS)', 'Open', 'GR'],
   ['S1-S2', 'System and Integrity Office', 'Quarantine screening; auto-assign the least-loaded Editor of the journal', 'Open (or held in quarantine)', 'IA; POC 5'],
   ['E1-E2', 'Editor', 'Triage on the dashboard; Check Fitment; optionally ⇄ Transfer', 'Open (a transfer keeps the status)', 'TR; OI; POC 1, POC 2, POC 4'],
   ['E3', 'Editor', 'Look up a reviewer and send the invitation', 'Open, reviewer Invited', 'RD; WC; POC 6'],
   ['R1', 'Reviewer', 'Accept the invitation in My assigned MSCs', 'Open, reviewer Accepted', 'RD; WC'],
   ['R2', 'Reviewer', 'Open Review →, annotate (auto-saved), submit feedback to the Editor', 'In Progress, then ★ In Progress (decision pending)', 'CW; WC'],
   ['E4', 'Editor', '🗂 Feedback: read the consolidated feedback and take the final decision', 'Complete', 'TR'],
   ['E5', 'Editor', '🕘 History, Editorial Team and the Editorial Assistant', 'Complete', 'SIC; OI'],
   ['A4', 'Author', 'See the decision and the feedback in My submissions; upload a revision after Revise', 'Complete (a revision re-opens it)', 'GR; SIC'],
 ])
 + '<h3>Author: prepare, validate and submit</h3>'
 + step('A1', 'Sign in and choose the journal', 'not yet submitted', [
   'Log in with Admin / Admin and choose the Author tile (the other tiles are Editor, Reviewer and Integrity Office).',
   'Choose the journal (for example JACS), download its MSC template with the guidelines, and upload the manuscript as .docx. The MSC is shown read-only in an organized preview before any check runs.'],
   [f(2, 'UEP-E2E-W02-Author-Login.png', 'Login page with the four role tiles')])
 + step('A2', 'Run the MSC validation', 'not yet submitted', [
   'Run MSC validation scores the MSC from 1 to 10 on the 21 integrity clauses I-01 to I-21 in areas V-1 to V-9. Above 6 is a PASS.',
   'The Journal fit card in the left pane shows the fit with the chosen journal and, for a poor fit, the most appropriate journal with Switch and re-run validation.',
   'Score by integrity area, the clause breakdown with evidence, Readiness feedback, Journal fit, MSC details and Integrity pre-screening are shown in tabs.'],
   [f(3, 'UEP-E2E-W03-Author-Validation-Journal-Fit.png', 'MSC Upload & Validation: green Submit MSC for review (enabled on PASS) and the Journal fit card (91% for JACS)'),
    f(4, 'UEP-E2E-W04-Author-Integrity-Areas.png', 'MSC validation 10/10 PASS: score by integrity area V-1 to V-9 and the clause breakdown')])
 + step('A3', 'Submit the MSC', 'Open', [
   'Submit MSC for review sends the MSC to the editorial office. It is screened against the Integrity Office watch-lists and quarantine rules (S1) and assigned to the least-loaded Editor of the journal (S2).',
   'My submissions lists it as Open. Peer review is blinded: the Author never sees reviewer identities.'],
   [f(5, 'UEP-E2E-W05-Author-Submitted.png', 'My submissions: the new MSC-2026-1114 is Open; an older MSC shows a Revise (Minor) decision with Upload revision')])
 + p('If screening holds the MSC in quarantine, the Author sees only the status Integrity screening, and the MSC reaches the Editors once the Integrity Office releases it (see Figures P-12 to P-18).')
 + '<h3>Editor: triage and route</h3>'
 + step('E1', 'Triage on the dashboard', 'Open', [
   'The dashboard opens with the journal selector, Today\'s MSC processing status, the ★ Decision pending and ⇄ Transferred legend, the KPI tiles and the collapsible KPIs & Metrics panel. The Editorial Assistant sits at the bottom right.',
   'Search by MSC ID (the first filter) finds the new MSC. The table shows Open with a green time elapsed, PASS 8.5/10 and the auto-assigned Editor.'],
   [f(6, 'UEP-E2E-W06-Editor-Dashboard.png', 'Editor dashboard: journal selector, Today\'s status, ★ / ⇄ legend and KPI tiles'),
    f(7, 'UEP-E2E-W07-Editor-MSC-Table.png', 'MSC table with 14 columns, journal acronyms, Check Fitment, Feedback and coloured decisions')])
 + step('E2', 'Check Fitment and, if needed, transfer', 'Open (a transfer keeps the status)', [
   '🎯 Check Fitment opens Journal Fitment (fit %, fitment profile, fit across the portfolio), MSC Summary and MSC Integrity Check.',
   'If the MSC belongs elsewhere, the ⇄ Transfer decision tab moves it to the selected journal now, or at any later stage. The current and target journal covers are shown side by side.'],
   [f(8, 'UEP-E2E-W08-Editor-Check-Fitment.png', 'Check Fitment, Journal Fitment tab: 91% strong fit with JACS'),
    f(9, 'UEP-E2E-W09-Editor-Transfer-Decision.png', 'Check Fitment, ⇄ Transfer decision tab: context, current and target journal, transfer note')])
 + step('E3', 'Look up a reviewer and invite', 'Open, reviewer Invited', [
   'Look up lists reviewers ranked by availability, expertise and turnaround, with the top one Recommended and conflicts of interest flagged.',
   'Send invitation e-mail records the e-mail with a secret accept / decline link. The Reviewer column shows ✉ Invited with a ⟳ refresh icon.'],
   [f(10, 'UEP-E2E-W10-Editor-Reviewer-Lookup.png', 'Reviewer look-up: ranked reviewers with availability, Recommended badge and COI notes'),
    f(11, 'UEP-E2E-W11-Editor-Invitation-Sent.png', 'Invitation e-mail sent to the reviewer, awaiting acceptance')])
 + '<h3>Reviewer: accept, review and submit feedback</h3>'
 + step('R1', 'Accept the invitation', 'Open, reviewer Accepted', [
   'The Reviewer signs in with the Reviewer tile and their profile. My assigned MSCs shows only their MSCs.',
   '✓ Accept on the row accepts the invitation and enables Review →.'],
   [f(12, 'UEP-E2E-W12-Reviewer-Accepts-Invitation.png', 'My assigned MSCs: invitation accepted, Review → enabled')])
 + step('R2', 'Annotate and submit the feedback', 'In Progress, then ★ In Progress (decision pending)', [
   'Opening the Review & Feedback page starts the review (In Progress). The Reviewer highlights, underlines and adds notes on the immutable MSC and writes general feedback. Everything auto-saves.',
   'Submit feedback to the editor asks for a confirmation and then locks the feedback read-only. The Reviewer does not take the decision.',
   'Private notes for the review can be kept in the Reviewer Outline Tool, with tables, figures, charts and equations, and exported as PDF.'],
   [f(13, 'UEP-E2E-W13-Reviewer-Annotate-Submit.png', 'Review & Feedback page: a highlight, an underline and a note, with the submit confirmation'),
    f(14, 'UEP-E2E-W14-Reviewer-Feedback-Submitted.png', 'Feedback submitted to the Editor and now read-only'),
    f(15, 'UEP-E2E-W15-Reviewer-Outline-Tool.png', 'Reviewer Outline Tool: private date-wise notes')])
 + '<h3>Editor: decide and follow up</h3>'
 + step('E4', 'Read the feedback and take the final decision', 'Complete', [
   'The MSC now shows ★ on the dashboard and the 🗂 Feedback control is active.',
   'Feedback opens the consolidated view: the reviewer, counts and list of highlights, notes and underlines, and the general feedback. The Editor chooses Accept, Reject, Revise (Minor or Major) or Assign to PE and writes the decision summary for the Author. Better suited to another journal? links to ⇄ Transfer instead.'],
   [f(16, 'UEP-E2E-W16-Editor-Decision-Pending.png', 'Dashboard row with ★ decision pending and the active Feedback control'),
    f(17, 'UEP-E2E-W17-Editor-Consolidated-Feedback.png', 'Consolidated reviewer feedback with the four decision buttons'),
    f(18, 'UEP-E2E-W18-Editor-Final-Decision.png', 'Final decision ACCEPT with the decision summary for the Author')])
 + step('E5', 'History, Editorial Team and the Editorial Assistant', 'Complete', [
   '🕘 History shows the versions, the workflow timeline from submission to decision and the audit log of the MSC.',
   'The Editorial Team page shows every editor\'s MSCs and decisions, filterable by journal, with the same Feedback control.',
   'The Editorial Assistant answers questions such as MSCs received today, overloaded editors or potential delays from live data.'],
   [f(19, 'UEP-E2E-W19-Editor-MSC-History.png', 'MSC History: version 1, workflow timeline and audit log'),
    f(20, 'UEP-E2E-W20-Editor-Editorial-Team.png', 'Editorial Team: team wall, journal filter, KPIs and the editor detail'),
    f(21, 'UEP-E2E-W21-Editor-Editorial-Assistant.png', 'Editorial Assistant on the dashboard with its sample questions')])
 + '<h3>Author: close the loop</h3>'
 + step('A4', 'See the decision', 'Complete', [
   'My submissions shows the decision badge, the Editor\'s summary and the reviewer\'s comments (blinded).',
   'After Revise, Upload revision runs the same validation and re-submits the MSC. It returns to Open, the earlier review round is kept, and the cycle repeats from E1.'],
   [f(22, 'UEP-E2E-W22-Author-Decision.png', 'My submissions: Accept for MSC-2026-1114 with the decision summary and reviewer comments; Revise (Minor) with Upload revision on another MSC')])
)
F['e2e'] = E2E

# ---------- Alignment (regenerated) ----------
POC = 'https://acsit.atlassian.net/wiki/x/M4Af0Q'
ES = 'https://acsit.atlassian.net/wiki/x/FoCZ0g'
F['alignment'] = (
 '<h2>Alignment to Business Use Cases</h2>'
 + f'<p>The working prototype is the hands-on reference for two sets of business use cases: the six AI-based POC use cases of Triage and Routing ({a(POC, "TR Use Cases for POC (AI Based)")}) and the eight modules of the Editorial Strategy ({a(ES, "Editorial Strategy - All Modules (Use Cases)")}). The tables below show what the prototype does today for each of them, with the steps of the end-to-end workflow where they show.</p>'
 + f'<p>{BUILT} working in the prototype   {PARTIAL} a rule-based or early version works; the full or AI version is planned   {NEXT} not in the prototype yet</p>'
 + p('The prototype runs offline: AI services and integrity providers are simulated with deterministic rules and local reference data, so each capability below shows the business flow and the screens, while the AI POC replaces the engine behind it.')
 + '<h3>Triage and Routing: POC use cases</h3>'
 + table(['POC', 'Business use case', 'What the working prototype does', 'Where to see it', 'Status', 'Next (AI POC / MVP)'], [
   ['POC 1', 'MSC Summary', 'MSC Summary tab of Check Fitment (dashboard) and MSC Analysis (review page): a one-sentence summary and a structured summary (overview, background and objective, approach, key findings, conclusions) from the MSC\'s own sections, composition tiles, words per section, keywords and key terms. The summary is also shown as context in the Transfer decision tab', 'Step E2 (Figures W-8, W-9)', BUILT, 'Generative summary from the LLM pipeline in the POC 1 design, with the same tab layout'],
   ['POC 2', 'MSC fitment for a Journal', 'Journal fitment index (0-100) for every journal from subject-term matching. Author: Journal fit card with the best alternative journal. Editor: Check Fitment opens on Journal Fitment, with the fitment profile, journal requirements and fit across the portfolio', 'Steps A2, E2 (Figures W-3, W-8)', BUILT, 'Semantic (embedding) scope match against each journal\'s published content'],
   ['POC 3', 'MSC validation and Integrity Check', '21 integrity clauses I-01 to I-21 in areas V-1 to V-9, deductions and caps, PASS above 6, % per area and a clause breakdown with evidence; Submit gated on PASS; workflow clauses re-checked live. IA v1: device ID, Integrity pre-screening, quarantine, Restricted Accept, COI and sanctions confirm / dismiss / escalate, PIO flags and the Integrity Office view', 'Steps A2, S1 (Figures W-3, W-4); Integrity Office (Figures P-12 to P-18)', BUILT, 'Live provider integrations: iThenticate, Proofig / ImageTwin, Crossref and Retraction Watch, ORCID and ROR, sanctions feeds'],
   ['POC 4', 'MSC Transfer', 'At upload, a transfer path when another journal fits clearly better. On the dashboard, the ⇄ Transfer decision tab transfers before reviewer assignment, during or after the review, with the proposed journal and both covers. The MSC moves to the new journal and its least-loaded editor, keeps its status and carries the accepted review and feedback; every transfer is logged and shown as ⇄ JACS → OL', 'Steps A2, E2 (Figures W-3, W-9); History (Figure W-19)', BUILT, 'Author consent and hand-over of files and identity to the receiving journal\'s system'],
   ['POC 5', 'Editor auto-assignment when an MSC appears on the Dashboard', 'On submission, and again on a transfer, the MSC is assigned automatically to the least-loaded Editor who handles the journal (rule-based). Editor load shows in KPIs & Metrics, on the Editorial Team page and in the Editorial Assistant (overloaded / underloaded editor)', 'Steps S2, E5 (Figures W-7, W-20, W-21)', PARTIAL, 'AI assignment on expertise, capacity, availability and COI, with the reason shown and an editor override'],
   ['POC 6', 'Reviewer look-up and proposal', 'Reviewers ranked by availability, expertise in the journal\'s scope and turnaround; the top one Recommended; conflicts of interest flagged and ranked down. Invitation e-mail with accept / decline and status refresh; the Reviewer\'s own My assigned MSCs; the reviewer is locked once feedback is submitted', 'Steps E3, R1 (Figures W-10 to W-12)', BUILT, 'Weighted scoring from the POC 6 design (availability, journal applicability, capacity, past experience with similar MSCs) and a content-based match on past reviews'],
 ])
 + '<h3>Editorial Strategy: modules</h3>'
 + p('Numbers refer to the Sl. No. of the use case table on the Editorial Strategy page.')
 + table(['Module', 'Use cases supported', 'What the working prototype does', 'Status'], [
   ['Guidance & Readiness (GR)', '1, 2, 3, 4, 5, 8, 9, 13', 'Journal-specific MSC template and guidelines; format and required-details validation with an organized preview; readiness feedback before submission; ORCID checksum and affiliation checks; every finding ranked with How to fix; re-run after a fix; best-fit journal suggestion; the validation result is shown to Editors on the dashboard', PARTIAL],
   ['Structured Information & Continuity (SIC)', '18, 19, 20, 21, 25', 'One MSC ID across versions, revisions and transfers; the MSC is immutable and fingerprinted (SHA-256), with annotations stored separately; every uploaded version, review round, decision and transfer is kept and shown in 🕘 History; a transfer carries the identity, review and feedback to the new journal', PARTIAL],
   ['Integrity Assurance (IA)', '32, 34 to 43, 46.1 to 46.15', 'Screening at upload and re-screening of the workflow clauses as the review moves on (I-01 to I-21) in one consolidated, evidence-linked report; the IA v1 use cases: Publishing Integrity Office role, device and IP identification, tool auto-run and visibility, tools on demand, NERDS export, quarantine with watch-lists, Restricted Accept, author blinding, PIO flags and communications, post-publication review and linked submissions', BUILT],
   ['Triage & Routing (TR)', '47, 48, 49, 50, 52, 54, 56, 59, 61, 64', 'Prioritized queue with time elapsed, ★ decision pending and ⇄ transferred markers; decision-ready context in Check Fitment and the consolidated feedback; scope and fit evidence; editor load on the dashboard, Editorial Team and Editorial Assistant; rule-based editor assignment; transfer at any stage that keeps the MSC identity and context; the Editor takes every final decision; a full audit trail in History', PARTIAL],
   ['Reviewer Discovery (RD)', '73, 74, 75, 77, 78, 79', 'Ranked reviewer proposals with the reason for each; COI blocks; workload, availability and invitation status; the editor can choose or change the reviewer until feedback is submitted; a decline frees the MSC for another reviewer', PARTIAL],
   ['Contextual Workspaces (CW)', 'Requirements TBD', 'Role-based workspaces: Author (MSC Upload & Validation, My submissions), Editor (dashboard, Check Fitment, consolidated Feedback, History, Editorial Team, Editorial Assistant), Reviewer (My assigned MSCs, Review & Feedback, Reviewer Outline Tool) and Integrity Office', PARTIAL],
   ['Workflow Coordination (WC)', 'Requirements TBD', 'Status rules Open → In Progress → ★ decision pending → Complete; invitation workflow (invite, accept, decline, refresh); review locked until accepted; auto-saved feedback and the submit hand-off to the Editor; the Revise loop back to the Author; Transfer that keeps the status; the Assign to PE hand-off', PARTIAL],
   ['Operational Intelligence (OI)', '84, 85, 86, 91, 94, 100', 'KPI tiles, ★ Decision pending tile, KPIs & Metrics charts, today\'s status and the processing outcome by week or month; Editorial Team charts of received vs processed and decisions by editor; Editorial Assistant answers on throughput, workload and delays; Usage Metrics with an append-only audit trail', PARTIAL],
 ])
 + '<h3>Gaps carried to the MVP</h3>'
 + ul([
   'Replace the deterministic engines with the AI POC services: generative MSC summary (POC 1), semantic journal fit (POC 2), AI editor assignment (POC 5) and weighted reviewer scoring with past experience (POC 6).',
   'Connect the real integrity providers behind clauses I-01 to I-21 (POC 3) and hand a transferred MSC over to the receiving journal\'s system with author consent (POC 4).',
   'Real users and roles with SSO, a database instead of the JSON file store, and real e-mail through a transactional e-mail service.',
   'SLAs, reminders and timeouts (WC) and configurable rules by journal and manuscript type (GR, IA, TR, RD).',
 ]))

F['screens_intro'] = p('The Author, Editor and Reviewer screens are in the End-to-End Workflow by Persona section above (Figures W-1 to W-22, captured on 6 Dec 2026). The Integrity Office screens below were captured on 3 Dec 2026. Each caption names the TR POC use case and the Editorial Strategy modules it supports.')

json.dump(F, open(os.path.join(os.path.dirname(__file__), 'fragments.json'), 'w'), ensure_ascii=False, indent=1)
json.dump([FILES[k] for k in sorted(FILES)], open(os.path.join(os.path.dirname(__file__), 'figures.json'), 'w'))
print({k: len(v) for k, v in F.items()}, len(FILES))
