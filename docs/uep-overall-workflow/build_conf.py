"""Confluence storage body for "UEP: Overall Workflow Definition" (page 3579445419, /wiki/x/qwBa1Q).
Keeps the two existing h2 labels (Flowchart, High Level Process Flow) and fills the content under each.
Writes storage.xml."""
from lib import PERSONA, MOD

PAGES = {  # module -> prioritized use cases page title
    'GR': '1. Guidance and Readiness [GR] - Prioritized Use Cases',
    'SIC': '2. Structured Information & Continuity [SIC] - Prioritized Use Cases',
    'IA': '3. Integrity Assurance [IA] - Prioritized Use Cases',
    'TR': '4. Triage and Routing [TR] - Prioritized Use Cases',
    'RD': '5. Reviewer Discovery [RD] - Prioritized Use Cases',
    'CW': '6. Contextual Workspaces [CW] - Prioritized Use Cases',
    'WC': '7. Workflow Coordination [WC] - Prioritized Use Cases',
    'OI': '8. Operational Intelligence [OI] - Prioritized Use Cases',
}


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def img(fn, h, alt):
    return f'<ac:image ac:height="{h}" ac:alt="{alt}"><ri:attachment ri:filename="{fn}" /></ac:image>'


def lozenge(t, colour, subtle=False):
    s = '<ac:parameter ac:name="subtle">true</ac:parameter>' if subtle else ''
    return (f'<ac:structured-macro ac:name="status"><ac:parameter ac:name="colour">{colour}</ac:parameter>'
            f'<ac:parameter ac:name="title">{esc(t)}</ac:parameter>{s}</ac:structured-macro>')


def link(m, text=None):
    return (f'<ac:link><ri:page ri:content-title="{esc(PAGES[m])}" ri:space-key="GTS" />'
            f'<ac:plain-text-link-body><![CDATA[{text or m}]]></ac:plain-text-link-body></ac:link>')


def table(cols, hdr, rows):
    return ('<table data-layout="full-width"><colgroup>' + ''.join(f'<col style="width: {c}.0px;" />' for c in cols) + '</colgroup><tbody>'
            + '<tr>' + ''.join(f'<th><p><strong>{h}</strong></p></th>' for h in hdr) + '</tr>'
            + ''.join('<tr>' + ''.join(f'<td><p>{c}</p></td>' for c in r) + '</tr>' for r in rows) + '</tbody></table>')


mod = lambda *cs: '<br />'.join(f'{img(f"UEP-Icon-{c}.png", 20, c)} {c}' for c in cs)


def ucs(refs):
    """'GR 2, 4; CW 1' -> linked module codes with use case numbers"""
    out = []
    for part in refs.split(';'):
        m, nums = part.strip().split(' ', 1)
        out.append(f'{link(m)} {nums}')
    return '<br />'.join(out)


P = lambda k: PERSONA[k][0]
o = []

# ---------------- Flowchart ----------------
o.append('<h2>Flowchart</h2>')
o.append('<p>End-to-end TO-BE flow of one manuscript through the Unified Editorial Platform, drawn from the use cases on the eight module pages: '
         + ', '.join(link(m, f'{m}') for m in PAGES) + '. Each lane is a persona; each step carries the UEP modules that support it. '
         'The dark arrows are the primary path (submitted, reviewed and accepted at the journal submitted to); '
         'the coloured arrows A1 to A7 are the alternate paths.</p>')
o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="UEP overall TO-BE end-to-end flowchart">'
         '<ri:attachment ri:filename="UEP-TO-BE-Flowchart.png" /></ac:image>')
o.append('<p style="text-align: center;"><em>Figure UEP-1: UEP overall workflow, TO-BE end-to-end flowchart (primary and alternate paths)</em></p>')

o.append('<h3>Primary path</h3>')
steps = [
    ('Prepare and confirm the submission, seeing only the requirements that apply now (invited work starts from the invitation)', 'AU', ('GR', 'CW', 'WC'), 'GR 2, 3, 4; CW 1, 5, 6, 7, 8; WC 3, 4'),
    ('Readiness checks: completeness, technical, metadata and policy readiness, proportionate to the activity', 'PL', ('GR',), 'GR 5, 6, 7, 8, 9, 17, 19'),
    ('Submitted: one persistent manuscript record with components, metadata, identity and provenance', 'PL', ('SIC',), 'SIC 1, 2, 3, 4, 5, 15'),
    ('Integrity screening: similarity, images, references, data, AI use, COI, sanctions, watch-lists, device and IP', 'PL', ('IA',), 'IA 2, 3, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18'),
    ('Triage: status flags, prioritised queue with reasons, decision-ready context', 'PL', ('TR', 'SIC'), 'TR 2, 3, 4, 5; SIC 7'),
    ('Assign the handling editor on expertise, real capacity and COI (manual, recommended or by rule)', 'EO', ('TR', 'OI'), 'TR 6, 7, 8, 9; OI 13'),
    ('Initial decision: send to review here, desk reject or transfer', 'ED', ('TR',), 'TR 4, 5, 10'),
    ('Compare ranked, explained, conflict-checked candidates and select primary and alternate reviewers', 'ED', ('RD', 'IA'), 'RD 2-18; IA 17'),
    ('Invite reviewers, track every status, apply deadlines and reminders', 'PL', ('WC',), 'WC 12, 14, 15'),
    ('Review in the workspace; report with confidential comments kept separate', 'RV', ('CW',), 'CW 10, 11, 13, 14, 20, 21, 22, 23'),
    ('Count completed reviews and chase overdue work', 'PL', ('WC', 'OI'), 'WC 9, 13, 20; OI 17'),
    ('Weigh reports and evidence in one place; consult colleagues if needed', 'ED', ('CW',), 'CW 15, 16, 17, 19, 26'),
    ('Editorial decision: accept, revise or reject', 'ED', ('CW',), 'CW 26'),
    ('Send the decision from templates; close tasks and reminders', 'PL', ('WC', 'CW'), 'WC 15, 18; CW 24, 25, 27'),
    ('Hand content, metadata, identifiers and history to production', 'PL', ('SIC', 'WC'), 'SIC 12, 20; WC 19'),
]
o.append(table([50, 520, 190, 130, 270], ['#', 'Step', 'Persona', 'Modules', 'Module use cases'],
               [[str(i + 1), s, P(p), mod(*m), ucs(u)] for i, (s, p, m, u) in enumerate(steps)]))

o.append('<h3>Alternate paths</h3>')
alts = [
    ('A1', 'Teal', 'Readiness correction', 'Readiness checks find a blocking item for this activity.',
     'Author fixes only the flagged items, reuses stored information or challenges a finding &rarr; only affected checks rerun', 'Back to readiness checks', 'GR 10, 11, 12, 13, 14; CW 33'),
    ('A2', 'Yellow', 'Integrity hold (PIO)', 'Screening raises an integrity concern, or the editorial office flags one.',
     'Quarantine, hidden from editors &rarr; PIO reviews the consolidated report, confirms, dismisses or escalates &rarr; release to triage (or Restricted Accept while review continues)',
     'Triage, or reject / escalate to integrity, legal or compliance owners', 'IA 19, 20, 21, 22, 23, 24, 25, 26, 27, 28; WC 6'),
    ('A3', 'Blue', 'Transfer to another ACS journal', 'The editor (or later decision) finds a better-fit ACS journal.',
     'Plausible journals suggested from Author intent and fit &rarr; Author accepts the offer &rarr; receiving editor takes over with record, history and reviews',
     'Triage at the receiving journal, or withdrawn', 'TR 12, 13, 14, 15, 16; GR 15, 16; SIC 10, 11; CW 29; WC 17'),
    ('A4', 'Red', 'Editor reassignment', 'The editor declines, is unavailable, or the assignment was wrong.',
     'Reassign with full context; correct or undo the assignment without unsubmission', 'Back to editor assignment', 'TR 11, 17; CW 18; WC 10'),
    ('A5', 'Purple', 'Reviewer replenishment', 'A reviewer declines, does not respond or becomes ineligible.',
     'Reassess candidates and invite the next approved alternate automatically', 'Back to invitations', 'RD 19; WC 13'),
    ('A6', 'Teal', 'Revision loop', 'The decision is revise.',
     'Author reads feedback, responds and submits the revision &rarr; only what changed is reassessed and the new version is linked', 'Back to the editor (re-review if needed)', 'CW 12, 28; GR 14; SIC 6, 8; WC 16'),
    ('A7', 'Red', 'Post-publication integrity', 'A concern is raised after publication.',
     'PIO re-activates the manuscript and creates linked corrections, retraction or expression of concern', 'Linked record on the manuscript', 'IA 24, 29, 30'),
]
o.append(table([70, 170, 230, 380, 190, 250], ['Path', 'Name', 'When it happens', 'Route', 'Ends at', 'Module use cases'],
               [[lozenge(k, c), f'<strong>{n}</strong>', w, r, e, ucs(u)] for k, c, n, w, r, e, u in alts]))
o.append('<p>Endpoints outside the primary path: desk reject at the initial decision (WC 18 closes the open tasks) and reject at the editorial decision. '
         'Withdrawal can happen at any point and closes tasks the same way.</p>')

o.append('<h3>Cross-cutting capabilities</h3>')
o.append(table([220, 640, 300], ['Capability', 'What it does across the flow', 'Module use cases'], [
    [f'{img("UEP-Icon-SIC.png", 20, "SIC")} <strong>One manuscript record</strong>', 'Identity, components, versions, provenance and history reused by every step, through revision, transfer and handoff; confidentiality and blinding respected.', ucs('SIC 3, 5, 6, 13, 14, 16, 17, 18, 19, 21')],
    [f'{img("UEP-Icon-WC.png", 20, "WC")} <strong>Orchestration</strong>', 'Tasks start when prerequisites are met, handoffs are explicit, exceptions reach whoever can fix them, bypasses need recorded approval, every event is audited.', ucs('WC 1, 2, 5, 7, 8, 11, 20, 21, 22, 23, 24, 25')],
    [f'{img("UEP-Icon-OI.png", 20, "OI")} <strong>Operational intelligence</strong>', 'Flow, backlog, SLA risk, capacity, reviewer funnel and automation effects for analysts and owners; signals go to the owner and WC intervenes.', ucs('OI 1-27')],
    [f'{img("UEP-Icon-IA.png", 20, "IA")} <strong>Integrity governance</strong>', 'PIO role and access, re-screening when content or participants change, integrity history kept and fed downstream.', ucs('IA 1, 4, 5, 6, 7, 31, 32')],
    [f'{img("UEP-Icon-GR.png", 20, "GR")} <strong>Readiness configuration and evidence</strong>', 'Rules configured once per journal and type; readiness status reusable by other modules; evidence on correction loops and guidance.', ucs('GR 1, 18, 20, 21, 22, 23, 24')],
    [f'{img("UEP-Icon-CW.png", 20, "CW")} <strong>Workspaces and assistance</strong>', 'Role-appropriate workspaces, multi-role users, transparent assistance, accessibility and recovery.', ucs('CW 2, 3, 4, 9, 30, 31, 32, 33')],
    [f'{img("UEP-Icon-TR.png", 20, "TR")} <strong>Routing governance</strong>', 'Configured stages and decision rights, routing audit history and evidence on routing quality.', ucs('TR 1, 18, 19')],
    [f'{img("UEP-Icon-RD.png", 20, "RD")} <strong>Reviewer selection evidence</strong>', 'Selection criteria by journal; selection evidence and reviewer history kept across revisions, transfers and provider changes.', ucs('RD 1, 20, 21')],
]))

# ---------------- High Level Process Flow ----------------
o.append('<h2>High Level Process Flow</h2>')
o.append('<p>The end-to-end storyline of one manuscript across all nine personas in scope and the eight UEP modules. The figure is animated: '
         'the navy token carries the manuscript along the primary storyline, each chapter lights up as the manuscript reaches it, and the '
         'dashed boxes show where the alternate paths A1 to A7 branch off (same codes as the flowchart above).</p>')
o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="UEP overall high-level TO-BE storyline (animated)">'
         '<ri:attachment ri:filename="UEP_TO_BE_Storyline_animated.svg" /></ac:image>')
o.append('<p style="text-align: center;"><em>Figure UEP-2: UEP overall workflow, high-level TO-BE storyline (animated). '
         'A static copy is attached as UEP-TO-BE-Storyline.png for slides and PDF export.</em></p>')
o.append('<ac:structured-macro ac:name="expand"><ac:parameter ac:name="title">Static version of Figure UEP-2</ac:parameter><ac:rich-text-body>'
         '<ac:image ac:align="center" ac:layout="full-width" ac:alt="UEP overall high-level TO-BE storyline (static)">'
         '<ri:attachment ri:filename="UEP-TO-BE-Storyline.png" /></ac:image></ac:rich-text-body></ac:structured-macro>')

o.append('<h3>Storyline chapters</h3>')
chap = [
    ('Prepare with guidance', 'Author', 'The Author prepares in one workspace, sees only the requirements that apply now and gets readiness feedback before submitting.', ('GR', 'CW'), 'A1 not ready yet'),
    ('Submit once', 'Author, UEP Platform', 'Readiness checks pass and one persistent manuscript record is created, reused by every later step.', ('SIC', 'GR'), ''),
    ('Screen for integrity', 'UEP Platform, PIO', 'Similarity, image, reference, COI and sanctions checks run; concerns go to the PIO before editors see the paper.', ('IA',), 'A2 integrity hold'),
    ('Triage and assign', 'Handling Editor, Editorial Office', 'A prioritised queue with reasons; the editor is assigned on expertise, real capacity and COI.', ('TR', 'OI'), 'A4 reassignment'),
    ('Choose the route', 'Handling Editor, Receiving Journal Editor', 'Send to review here, desk reject, or transfer to a better-fit ACS journal with nothing re-entered.', ('TR',), 'A3 transfer'),
    ('Find reviewers', 'UEP Platform, Handling Editor', 'Ranked, explained, conflict-checked candidates; the editor selects primary and alternate reviewers.', ('RD', 'IA'), ''),
    ('Invite and coordinate', 'UEP Platform, Reviewers', 'Invitations, deadlines and reminders run by rule; stalled work is flagged to whoever can fix it.', ('WC',), 'A5 replenishment'),
    ('Review in context', 'Reviewers, Handling Editor', 'Reviewers and editors read, annotate, consult and report in role-aware workspaces.', ('CW',), ''),
    ('Decide and communicate', 'Handling Editor, Author', 'Accept, revise or reject from one view of reports and evidence; the decision is sent from templates.', ('CW', 'WC'), 'A6 revision'),
    ('Publish and learn', 'Production, Analyst', 'Content and history go to production without re-entry; OI shows flow, backlog and capacity end to end.', ('SIC', 'OI'), 'A7 post-publication'),
]
o.append(table([50, 190, 220, 460, 130, 150], ['#', 'Chapter', 'Personas', 'What happens', 'Modules', 'Branches'],
               [[str(i + 1), f'<strong>{t}</strong>', p, w, mod(*m), b] for i, (t, p, w, m, b) in enumerate(chap)]))

o.append('<h3>Personas in scope</h3>')
roles = {
    'AU': ('Prepares and submits, fixes readiness findings, responds to transfer offers, revises.', '1, 2, 9 (A1, A3, A6)'),
    'PL': ('Automated services: readiness and integrity checks, the manuscript record, triage, reviewer discovery, invitations, reminders, decision letters, handoff.', '2, 3, 6, 7'),
    'PIO': ('Reviews quarantined manuscripts and integrity reports, releases or escalates, handles post-publication cases.', '3 (A2, A7)'),
    'EO': ('Journal office (JOA and staff): assigns and reassigns editors, handles exceptions and administration.', '4 (A4)'),
    'ED': ('Triages, makes the initial decision, selects reviewers, weighs reports and makes the editorial decision.', '4, 5, 6, 8, 9'),
    'RV': ('Accept or decline invitations, review in the workspace and report.', '7, 8 (A5)'),
    'RJ': ('Takes over a transferred manuscript with its record, history and reviews.', '5 (A3)'),
    'PR': ('Receives accepted content, metadata, identifiers and history without re-entry.', '10'),
    'AN': ('Builds dashboards and reports on flow, backlog, capacity and experiments across all modules.', '10'),
}
o.append(table([260, 720, 180], ['Persona', 'Role in the flow', 'Chapters'],
               [[f'<strong>{PERSONA[k][0]}</strong>', r, s] for k, (r, s) in roles.items()]))
o.append('<p><em>Sources: the eight module "Prioritized Use Cases" pages (use case numbers above refer to those pages). '
         'Generated 13 Dec 2026.</em></p>')
open('storage.xml', 'w').write(''.join(o))
print(len(''.join(o)))
