"""Builds the storage-format fragments for the Confluence page
'Unified Editorial Platform - Working Prototype' (update of 2 Dec 2026)."""
import json, re
from xml.sax.saxutils import escape as E

def st(colour, title):
    return (f'<ac:structured-macro ac:name="status" ac:schema-version="1">'
            f'<ac:parameter ac:name="colour">{colour}</ac:parameter>'
            f'<ac:parameter ac:name="title">{title}</ac:parameter></ac:structured-macro>')
BUILT, PARTIAL, NEXT = st('Green','BUILT'), st('Yellow','PARTIAL'), st('Grey','NEXT')

def md(s):
    """Tiny markup: **bold**, `code`; escapes the rest."""
    s = E(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'`(.+?)`', r'<code>\1</code>', s)
    return s
def p(s): return f'<p>{md(s)}</p>'
def li(s, sub=None):
    return f'<li><p>{md(s)}</p>' + (ol(sub) if sub else '') + '</li>'
def ol(items): return '<ol>' + ''.join(i if i.startswith('<li') else li(i) for i in items) + '</ol>'
def ul(items): return '<ul>' + ''.join(li(i) for i in items) + '</ul>'
def a(url, text): return f'<a href="{url}">{E(text)}</a>'
def cell(x, th=False):
    t = 'th' if th else 'td'
    if isinstance(x, list): body = ''.join(x if isinstance(x, str) and x.startswith('<') else p(i) for i in x) if not all(isinstance(i,str) and i.startswith('<') for i in x) else ''.join(x)
    else: body = f'<p>{x}</p>' if x.startswith('<ac:') else (x if x.startswith('<') else p(x))
    return f'<{t}>{body}</{t}>'
def table(head, rows):
    h = '<tr>' + ''.join(f'<th><p><strong>{E(c)}</strong></p></th>' for c in head) + '</tr>'
    b = ''.join('<tr>' + ''.join(cell(c) for c in r) + '</tr>' for r in rows)
    return f'<table data-layout="full-width"><tbody>{h}{b}</tbody></table>'

F = {}

# ---------- Info panel ----------
F['info'] = ('<ac:structured-macro ac:name="info" ac:schema-version="1"><ac:rich-text-body>'
 + p('**Updated 2 Dec 2026** to match the working prototype as built (PRs #3 to #14). The main additions since 24 Nov are:')
 + ul([
   '**Reviewer role:** a Reviewer tile on the login page (with role logos for Author, Editor and Reviewer), a **My assigned MSCs** dashboard limited to the reviewer\'s own MSCs, and a private **Outline Tool** for review notes (PRs #5, #7, #14).',
   '**Dashboard upgrades:** journal selector with the journal homepage icon, a **Today\'s MSC processing status** panel with clickable numbers and a decisions legend, and an **Analyse** button per MSC that opens the MSC Analysis modal (PRs #5, #6).',
   '**MSC validation on integrity clauses:** the 1-10 score now comes from the 21 integrity clauses I-01 to I-21 of the Integrity Assurance requirements, grouped in areas V-1 to V-9, and the workflow clauses are re-evaluated live on the dashboard and review page (PRs #8, #9).',
   '**MSC Upload & Validation page:** parameter icons, a validation spinner, % per integrity area, a green **Submit MSC for review** button at the top that is enabled only on PASS, and a **Journal fit** card that names the best alternative journal (PRs #10, #11).',
   '**Look and feel:** chemistry journals background on the login page (a light shade on the other pages), an MSC upload favicon and a simpler annotation filter (PRs #3, #4, #12, #13).',
   'Two new sections after the specifications: **Alignment to Business Use Cases** (TR POC use cases and Editorial Strategy modules) and **Prototype Screens**.',
 ])
 + p('Earlier update (24 Nov 2026): MSC Analysis on the Review and Feedback page, the processing spinner and invitation refresh icon, reviewer invitation e-mails, Assign to PE, dashboard tabs and paging, the KPIs & Metrics panel, Usage Metrics with an audit trail, journal cover thumbnails, the organized MSC preview and the ACS Publications theme.')
 + '</ac:rich-text-body></ac:structured-macro>')

# ---------- Introduction ----------
F['intro'] = (
 p('The Unified Editorial Platform brings manuscript (MSC) submission and editorial review together in a single web application, built as a working Node.js prototype. Behind a common login, the platform serves three groups of users through role-based views: Authors, who prepare, validate and submit their manuscripts; Editors, who triage, route, assign and decide on those manuscripts; and Reviewers, who review the MSCs assigned to them.')
 + p('**Author scope:** the Author selects the target journal, downloads a journal-specific MSC template with its guidelines (for example JACS) and uploads the MSC in Word format. The platform validates the format and required details, shows an organized preview and runs the MSC validation on 21 integrity clauses (I-01 to I-21) in nine areas: V-1 Text similarity and plagiarism, V-2 Image and figure integrity, V-3 Citation and reference integrity, V-4 Data and supporting materials, V-5 AI-use disclosure and content signals, V-6 Identity and affiliation, V-7 Conflict of interest, V-8 Sanctions and restricted parties, and V-9 Suspicious behaviour. The Author receives a score from 1 to 10 with actionable feedback, plus a journal fit % that names a better-fit journal when there is one. A score above 6 is a PASS and enables Submit MSC for review; a score of 6 and below requires the Author to apply the feedback and re-run the validation.')
 + p('**Editor scope:** the Editor works from a dashboard that lists every MSC sent for review or in review, with its validation result and score, journal fitment index, revision status, assigned Editor and Reviewer, review status and progress, and a color-coded time elapsed indicator. A journal selector, today\'s processing status, filters and KPI graphs help Editors prioritize and speed up review, and MSC Analysis (summary, integrity and journal fitment) can be opened for any MSC straight from the dashboard. Editors assign Reviewers through an availability-based selection model with conflict-of-interest screening, and track each invitation until it is accepted.')
 + p('**Reviewer scope:** the Reviewer signs in with their reviewer profile and sees only the MSCs assigned to them. They accept or decline invitations, analyse an MSC, read the immutable MSC on the annotation and feedback page, add comments, underlines and highlights, and record the final decision: ACCEPT, REJECT, TRANSFER (to an alternate journal proposed from the journal mapping), REVISE (minor or major, returned to the Author) or ASSIGN TO PE. The Outline Tool gives the Reviewer a private, date-wise notebook for review notes.')
 + p('The detailed specifications are below. After them, the Alignment to Business Use Cases section maps each capability to the Triage and Routing POC use cases and to the Editorial Strategy modules, and the Prototype Screens section shows the current screens.'))

# ---------- Spec list additions ----------
F['login_add'] = ol([
 'The login page offers three role tiles: **Author** (upload and check MSC), **Editor** (dashboard and review) and **Reviewer** (assigned MSCs). Each tile carries a role logo (green with a pen, blue with a clipboard tick, violet with a magnifier) that is also shown beside Signed in as',
 'Choosing Reviewer shows a Sign in as reviewer picker, with the reviewers who have the most active MSCs first',
 'The login page background is an original illustration of chemistry structures, journals and an MSC under peer review; all other pages use a light shade of it',
])
F['views_add'] = p('In the working prototype a third view, the **Reviewer View**, is added (item 5 below).')

F['author_add'] = ''.join([
 li('The MSC validation score is computed from the **21 integrity clauses I-01 to I-21** of the Integrity Assurance requirements (IA-04 to IA-12), grouped in nine areas V-1 to V-9. Each clause passes, is flagged (half deduction) or fails (critical 3, major 1.5, minor 0.75 points). The score is 10 minus the deductions (minimum 1), capped at 4 for similarity above 25% or a duplicate submission, and at 5 for two or more critical failures. External services (iThenticate, Proofig / ImageTwin, Crossref, ORCID, ROR, OpenAlex, sanctions feeds) are simulated with local data. The earlier category checks remain as non-scored Readiness feedback'),
 li('The Evaluation parameters card lists V-1 to V-9, each with an icon. Score by integrity area shows a bar with the % match for each area, followed by the clause breakdown (all 21 clauses, or only the flagged and failed ones) with the evidence for each'),
 li('While the validation runs, a Running MSC validation… card with a spinner is shown and the Run buttons are disabled'),
 li('**Submit MSC for review** is a green button at the top right. It stays disabled until the MSC passes the validation with a score above 6, with a hint underneath that says why, and resets when a new file is chosen or the validation is re-run'),
 li('After the validation, a **Journal fit** card in the left pane shows the fit % for the chosen journal: good fit at 60% and above, moderate at 35-59%, and not a good fit below 35% or when another journal scores at least 15 points higher. For a poor fit it names the most appropriate journal with its cover, fit % and scope, and offers Switch and re-run validation'),
])

F['dash_add'] = ''.join([
 li('A **Journal selector** at the top left (full journal names) shows only the MSCs of the chosen journal. Beside it, the journal cover links to the journal homepage on pubs.acs.org (an ACS Publications tile when All journals is selected)'),
 li('A **Today\'s MSC processing status** panel at the top right shows the MSCs received today, pending (Open and In Progress) and complete. Each number is clickable and filters the table, and a Decisions today legend counts the MSCs Accepted, Rejected, Transferred and Revised (and Assigned to PE when there are any)'),
 li('An **MSC analysis** column with an Analyse button per MSC opens the MSC Analysis modal (MSC Summary, MSC Integrity Check, Journal Fitment) straight from the dashboard'),
 li('The validation score is re-evaluated live: the workflow clauses I-13 to I-21 (identity, conflict of interest, sanctions, suspicious behaviour) are re-checked when the editor, reviewer or review activity changes, so the dashboard score can differ from the score at upload'),
 li('On submission, the MSC is assigned automatically to the least-loaded Editor who handles the journal (rule-based), shown in the Assigned Editor column'),
])
F['modal_add'] = li('Each candidate reviewer is screened for conflicts of interest with the authors (clauses I-14 shared affiliation, I-15 co-authorship, I-16 opposed or conflicted reviewers). A conflicted reviewer is flagged with the reason and ranked down')
F['palette_p'] = p('Offer a highlight colour palette with 6 colours (yellow, green, sky blue, pink, orange, lavender). The colour is stored per annotation, remembered for the next highlight and can be changed from the annotation list. The Annotations & comments list can be filtered by Highlight (all colours), Comment or Underline')
F['integrity_p'] = p('**MSC Integrity Check:** the same MSC validation as the Author upload (21 integrity clauses in areas V-1 to V-9, PASS above 6), showing the 1-10 score with PASS / FAIL, a radar chart and the deductions by integrity area with the % per area, the clause breakdown and reviewer guidance')

F['reviewer_view'] = ('<li><p><strong>Reviewer View (Login Page, My assigned MSCs, MSC Annotation and Feedback Page, Outline Tool)</strong></p>' + ol([
 'The Reviewer chooses the Reviewer tile on the login page and picks their reviewer profile. For POC purposes the login stays Admin/Admin',
 '**My assigned MSCs:** the dashboard lists only the MSCs assigned to the signed-in reviewer. Unassigned MSCs and other reviewers\' MSCs are hidden, also at API level',
 'The reviewer keeps the KPI tiles, Today\'s MSC processing status, the journal selector (limited to the journals with MSCs in their queue, with counts), the filters and the Analyse button. The KPIs & Metrics panel and the reviewer look-up are Editor-only',
 'A pending invitation can be accepted or declined from the dashboard. Once it is accepted, Review opens the MSC Annotation and Feedback page with the same annotation, MSC Analysis, feedback and decision flow as described above',
 li('**Outline Tool** (a menu tab for Reviewers only; Authors and Editors are redirected to their home page): a OneNote-style notebook for private review notes', [
   'Notes are date-wise, each with a title, a date (today by default) and an optional link to one of the reviewer\'s assigned MSCs. The left pane groups notes by date (Today, Yesterday, …) and can filter by MSC',
   'Rich-text editor: headings, quote, code, bold, italic, underline, strike, superscript and subscript, text colour, highlight, bulleted and numbered lists, to-do checkboxes, indent, alignment, links and dividers, with undo and redo',
   'Tables with add and remove row and column; figures by upload, paste or drag-and-drop, with captions; charts (column, bar, line, pie, doughnut, radar) built from typed data and editable later; LaTeX equations rendered with KaTeX',
   'Search across titles, body text, equations, chart labels, MSC IDs and dates, with the matches highlighted in the list and in the open note',
   'Notes are private: they autosave in the browser under the reviewer\'s profile, nothing is sent to the server, and a note can be exported as HTML',
 ]),
]) + '</li>')

F['common_add'] = li('**Favicon:** every page shows an MSC upload icon (a manuscript with an upload arrow) in the browser tab')

# ---------- Alignment to business use cases ----------
POC = 'https://acsit.atlassian.net/wiki/x/M4Af0Q'
ES = 'https://acsit.atlassian.net/wiki/x/FoCZ0g'
F['alignment'] = (
 '<h2>Alignment to Business Use Cases</h2>'
 + f'<p>The working prototype is the hands-on reference for two sets of business use cases: the six AI-based POC use cases of Triage and Routing ({a(POC, "TR Use Cases for POC (AI Based)")}) and the eight modules of the Editorial Strategy ({a(ES, "Editorial Strategy - All Modules (Use Cases)")}). The tables below show what the prototype does today for each of them.</p>'
 + f'<p>{BUILT} working in the prototype   {PARTIAL} a rule-based or early version works; the full or AI version is planned   {NEXT} not in the prototype yet</p>'
 + p('The prototype runs offline: AI services and integrity providers are simulated with deterministic rules and local reference data, so each capability below shows the business flow and the screens, while the AI POC replaces the engine behind it.')
 + '<h3>Triage and Routing: POC use cases</h3>'
 + table(['POC', 'Business use case', 'What the working prototype does', 'Where to see it', 'Status', 'Next (AI POC / MVP)'], [
   ['POC 1', 'MSC Summary', 'MSC Analysis, MSC Summary tab: a one-sentence summary and a structured summary (overview, background and objective, approach, key findings, conclusions) taken from the MSC\'s own sections, with composition tiles, words per section, author keywords and key terms. Opened from the dashboard (Analyse) and the review page', 'Dashboard and Review page, MSC Analysis (Figure P-6)', BUILT, 'Generative summary from the LLM pipeline in the POC 1 design, with the same tab layout'],
   ['POC 2', 'MSC fitment for a Journal', 'Journal fitment index (0-100) for every journal in the portfolio from subject-term matching. Author: Journal fit card with good / moderate / not a good fit and the best alternative journal. Editor and Reviewer: Journal Fitment tab with the fitment profile, journal requirements and a chart of the fit across the portfolio', 'MSC Upload & Validation (Figure P-3); MSC Analysis (Figure P-8)', BUILT, 'Semantic (embedding) scope match against each journal\'s published content'],
   ['POC 3', 'MSC validation and Integrity Check', '21 integrity clauses I-01 to I-21 in areas V-1 to V-9, severity-based deductions and caps, PASS above 6, % per area and a clause breakdown with evidence. Submit is gated on PASS. Workflow clauses are re-checked live on the dashboard and review page', 'MSC Upload & Validation (Figure P-2); MSC Analysis (Figure P-7)', BUILT, 'Live provider integrations: iThenticate, Proofig / ImageTwin, Crossref and Retraction Watch, ORCID and ROR, sanctions feeds'],
   ['POC 4', 'MSC Transfer', 'At upload, a transfer path when another journal fits clearly better (Switch and re-run validation). At decision, TRANSFER proposes an alternate journal from the backend journal mapping (genre, context, subject terms); the alternate journal can only be chosen for Transfer. Transfers are counted in Decisions today', 'MSC Upload & Validation (Figure P-3); Review page Decision tab (Figure P-9)', BUILT, 'Transfer that carries the MSC identity, files and review history to the receiving journal, with author consent'],
   ['POC 5', 'Editor auto-assignment when an MSC appears on the Dashboard', 'On submission the MSC is assigned automatically to the least-loaded Editor who handles the journal (rule-based). The handling editor is used in the conflict-of-interest clauses, and editor load is charted in KPIs & Metrics', 'Dashboard, Assigned Editor column (Figure P-4)', PARTIAL, 'AI assignment on expertise, capacity, availability and COI, with the reason shown and an editor override'],
   ['POC 6', 'Reviewer look-up and proposal', 'Reviewers ranked by availability (free capacity, active reviews, leave), expertise in the journal\'s scope and average turnaround; the top one is marked Recommended. Conflicts of interest (I-14 to I-16) flag and rank down a reviewer. Invitation e-mail with accept / decline, refresh of the status, and a Reviewer view of the assigned MSCs', 'Reviewer look-up modal (Figure P-5); My assigned MSCs (Figure P-10)', BUILT, 'Weighted scoring from the POC 6 design (availability, journal applicability, capacity, past experience with similar MSCs) and a content-based match on past reviews'],
 ])
 + '<h3>Editorial Strategy: modules</h3>'
 + p('Numbers refer to the Sl. No. of the use case table on the Editorial Strategy page.')
 + table(['Module', 'Use cases supported', 'What the working prototype does', 'Status'], [
   ['Guidance & Readiness (GR)', '1, 2, 3, 4, 5, 8, 9, 13', 'Journal-specific MSC template and guidelines; format and required-details validation with an organized preview; readiness feedback before submission; ORCID checksum and affiliation checks; every finding ranked with How to fix; re-run after a fix; best-fit journal suggestion; the validation result is shown to Editors on the dashboard', PARTIAL],
   ['Structured Information & Continuity (SIC)', '18, 19, 20', 'One MSC ID across revisions; the MSC is immutable and fingerprinted (SHA-256), with annotations stored separately; revisions, version and decision history are linked to the MSC', PARTIAL],
   ['Integrity Assurance (IA)', '32, 34 to 43', 'Screening at upload and re-screening of the workflow clauses as the review moves on; similarity and duplicate submission, image and figure integrity, retracted and suspicious citations, data availability, AI-use signals, identity and affiliation, conflict of interest, sanctions and suspicious behaviour (I-01 to I-21), in one consolidated, evidence-linked report on the upload, dashboard and review pages', BUILT],
   ['Triage & Routing (TR)', '47, 48, 49, 54, 56, 59, 64', 'Prioritized queue with color-coded time elapsed, today\'s status and delayed counts; decision-ready context in MSC Analysis; scope and fit evidence; editor load chart; rule-based editor assignment; alternative journals for Transfer; an audit trail of every action', PARTIAL],
   ['Reviewer Discovery (RD)', '73, 74, 75, 77, 78, 79', 'Ranked reviewer proposals with the reason for each; COI blocks; workload, availability and invitation status; the editor can choose or change the reviewer; a decline frees the MSC for another reviewer', PARTIAL],
   ['Contextual Workspaces (CW)', 'Requirements TBD', 'Role-based workspaces for Author (MSC Upload & Validation, My submissions), Editor (dashboard, review page) and Reviewer (My assigned MSCs, private Outline Tool notes)', PARTIAL],
   ['Workflow Coordination (WC)', 'Requirements TBD', 'Invitation workflow (invite, accept, decline, refresh), review locked until accepted, the Revise loop back to the Author, and the Assign to PE hand-off', PARTIAL],
   ['Operational Intelligence (OI)', '84, 85, 86, 91, 94, 100', 'KPI tiles, KPIs & Metrics charts (time elapsed, decisions, journals, assigned, editor load, fulfilment time), today\'s status and the processing outcome by week or month; reviewer invitation status; Usage Metrics with an append-only audit trail', PARTIAL],
 ])
 + '<h3>Gaps carried to the MVP</h3>'
 + ul([
   'Replace the deterministic engines with the AI POC services: generative MSC summary (POC 1), semantic journal fit (POC 2), AI editor assignment (POC 5) and weighted reviewer scoring with past experience (POC 6).',
   'Connect the real integrity providers behind clauses I-01 to I-21 (POC 3) and carry identity and history across a transfer (POC 4).',
   'Real users and roles with SSO, a database instead of the JSON file store, and real e-mail through a transactional e-mail service.',
   'SLAs, reminders and timeouts (WC) and configurable rules by journal and manuscript type (GR, IA, TR, RD).',
 ]))

# ---------- Screens ----------
FIGS = [
 ('UEP-Proto-P1-Login-Roles.png', 'Login page with the Author, Editor and Reviewer tiles on the chemistry journals background'),
 ('UEP-Proto-P2-MSC-Validation-Areas.png', 'MSC Upload & Validation: 10/10 PASS, score by integrity area V-1 to V-9 and the clause breakdown (POC 3; GR, IA)'),
 ('UEP-Proto-P3-Journal-Fit-Transfer.png', 'MSC Upload & Validation: green Submit MSC for review at the top and the Journal fit card recommending a better-fit journal (POC 2, POC 4; GR, TR)'),
 ('UEP-Proto-P4-Editor-Dashboard.png', 'Editor dashboard: journal selector, Today\'s MSC processing status, KPI tiles and the Open & In Progress / Complete tabs (TR, OI)'),
 ('UEP-Proto-P5-Reviewer-Lookup.png', 'Reviewer look-up modal: reviewers ranked by availability and expertise, Recommended badge and invitation status (POC 6; RD, WC)'),
 ('UEP-Proto-P6-MSC-Analysis-Summary.png', 'MSC Analysis, MSC Summary tab (POC 1; TR)'),
 ('UEP-Proto-P7-MSC-Analysis-Integrity.png', 'MSC Analysis, MSC Integrity Check tab: score, radar and deductions by integrity area (POC 3; IA)'),
 ('UEP-Proto-P8-MSC-Analysis-Fitment.png', 'MSC Analysis, Journal Fitment tab: fitment profile and fit across the portfolio (POC 2; TR)'),
 ('UEP-Proto-P9-Review-Decision-Transfer.png', 'MSC Annotation and Feedback page, Decision tab with journal applicability and the system-proposed alternate journal (POC 4; TR)'),
 ('UEP-Proto-P10-Reviewer-My-Assigned-MSCs.png', 'Reviewer view: My assigned MSCs (POC 6; RD, CW)'),
 ('UEP-Proto-P11-Reviewer-Outline-Tool.png', 'Reviewer Outline Tool: private date-wise notes with tables, equations and charts (CW)'),
]
F['screens'] = ('<h2>Prototype Screens</h2>'
 + p('Screens captured from the current build on 2 Dec 2026 (also live at unified-editorial-platform.onrender.com). Each caption names the TR POC use case and the Editorial Strategy modules it supports.')
 + ''.join(f'<p><ac:image ac:align="center" ac:layout="center" ac:width="1100"><ri:attachment ri:filename="{fn}"/></ac:image></p>'
           f'<p><em>Figure P-{i+1}: {E(cap)}</em></p>' for i, (fn, cap) in enumerate(FIGS)))

# ---------- Story map tweaks ----------
F['sm_reviewer_p'] = f'<p>{BUILT} Reviewer role: My assigned MSCs and private Outline Tool notes</p>'

json.dump(F, open('docs/confluence-working-prototype/fragments.json', 'w'), ensure_ascii=False, indent=1)
json.dump([f for f, _ in FIGS], open('docs/confluence-working-prototype/figures.json', 'w'))
print({k: len(v) for k, v in F.items()})
