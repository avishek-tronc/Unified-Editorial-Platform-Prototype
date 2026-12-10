"""Confluence storage body for "Editorial Triage Platform - Envisioned Process Flow" (page 3568893972, /wiki/x/FAC51).
Keeps the two existing h2 labels (Flowchart, High Level Process Flow) and fills the content under each.
Writes storage.xml."""
from lib import PERSONA

SRC_ID = '3567321128'          # [DRAFT] MVP Future-State Workflow: Family Journals (/wiki/x/KACh1)
BLUE = '#1D4ED8'


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def img(fn, h, alt):
    return f'<ac:image ac:height="{h}" ac:alt="{alt}"><ri:attachment ri:filename="{fn}" /></ac:image>'


def lozenge(t, colour):
    return (f'<ac:structured-macro ac:name="status"><ac:parameter ac:name="colour">{colour}</ac:parameter>'
            f'<ac:parameter ac:name="title">{esc(t)}</ac:parameter></ac:structured-macro>')


def table(cols, hdr, rows):
    return ('<table data-layout="full-width"><colgroup>' + ''.join(f'<col style="width: {c}.0px;" />' for c in cols) + '</colgroup><tbody>'
            + '<tr>' + ''.join(f'<th><p><strong>{h}</strong></p></th>' for h in hdr) + '</tr>'
            + ''.join('<tr>' + ''.join(f'<td><p>{c}</p></td>' for c in r) + '</tr>' for r in rows) + '</tbody></table>')


src = (f'<ac:link><ri:page ri:content-title="[DRAFT] MVP Future-State Workflow: Family Journals" ri:space-key="GTS" />'
       f'<ac:plain-text-link-body><![CDATA[[DRAFT] MVP Future-State Workflow: Family Journals]]></ac:plain-text-link-body></ac:link>')
o = []

# ---------------- Flowchart ----------------
o.append('<h2>Flowchart</h2>')
o.append(f'<p>End-to-end TO-BE flow for the Family Journals MVP, drawn from {src} and laid out by persona. '
         'The dark arrows are the primary path; the coloured arrows A1 to A4 are the alternate paths. '
         'Orange Q markers point at the open questions still listed in the draft.</p>')
o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="Family Journals TO-BE end-to-end flowchart">'
         '<ri:attachment ri:filename="FJ-TO-BE-Flowchart.png" /></ac:image>')
o.append('<p style="text-align: center;"><em>Figure FJ-1: Family Journals MVP, TO-BE end-to-end flowchart (primary and alternate paths)</em></p>')
o.append('<h3>Paths covered</h3>')
o.append(table([110, 260, 560, 230], ['Path', 'When it happens', 'Route', 'Ends at'], [
    [lozenge('Primary', 'Blue'), 'Required elements are present and the assigned editor decides to review the paper at the journal it was submitted to.',
     'Author uploads (and can opt in to family journals) &rarr; platform extracts and screens (integrity, tech checks, OFAC) &rarr; '
     'integrity issues and non-required items recorded &rarr; officially Submitted &rarr; editor assigned &rarr; initial decision: review here &rarr; '
     'editor picks reviewers &rarr; reviewers invited &rarr; reviewers review and report &rarr; platform chases and obtains reports &rarr; '
     'AE final decision &rarr; revise / accept', 'Move to publication'],
    [lozenge('A1 Resubmission', 'Yellow'), 'Screening finds required elements missing.',
     'Author makes the required revisions and re-uploads; screening runs again.', 'Rejoins the primary path at screening'],
    [lozenge('A2 Family journals', 'Green'), 'The assigned editor decides not to review the paper here (the author opted in to family journals).',
     'Platform offers the paper to family journals and assigns an editor at each &rarr; one or more editors champion it &rarr; '
     'the championing editor picks reviewers (editor-picked track).', 'Rejoins review, then AE final decision'],
    [lozenge('A3 PE safety net', 'Purple'), 'No family journal editor champions the paper.',
     'PE decides whether to provide peer review to entice journals. Yes: PE picks reviewers (verify with AE?), reviewers report, '
     'PE sends a recommendation, then the AE decides. No: the paper stops.', 'AE final decision, or Reject / transfer'],
    [lozenge('A4 Re-offer', 'Red'), 'The AE decision is reject, transfer or (possibly) major revision.',
     'The paper loops back to be offered to family journals again (A2).', 'Back to A2'],
]))
o.append('<p>A manuscript follows one review track only: editor-picked reviewers when an editor reviews or champions it, '
         'PE-picked reviewers when no editor is interested and the PE steps in.</p>')
o.append('<h3>Open questions from the draft</h3>')
o.append(table([70, 620, 470], ['Ref', 'Question', 'Where it sits in the flow'], [
    ['Q1', 'Does the two-tier EE / AE decision tree continue?', 'Initial decision and AE final decision'],
    ['Q2', 'Who receives the PE recommendation, and should the PE verify reviewers with the AE?', 'A3, PE recommendation'],
    ['Q3', 'How are several interested editors handled?', 'A2, "one or more editors champion it?"'],
    ['Q4', 'Which path applies if no journal wants the paper (PE review vs reject / transfer)?', 'A3, PE decision'],
    ['Q5', 'Are family editors asked in priority order, and how long does each have (48 hours?)', 'A2, offer to family journals'],
]))

# ---------------- High Level Process Flow ----------------
o.append('<h2>High Level Process Flow</h2>')
o.append('<p>The end-to-end storyline of one manuscript across the seven personas in scope. The figure is animated: the navy token follows '
         'the primary path, the teal token follows the family journal path (A2), and each step lights up as the manuscript reaches it.</p>')
o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="Family Journals TO-BE high-level storyline (animated)">'
         '<ri:attachment ri:filename="FJ_TO_BE_Storyline_animated.svg" /></ac:image>')
o.append('<p style="text-align: center;"><em>Figure FJ-2: Family Journals MVP, high-level TO-BE storyline (animated). '
         'A static copy is attached as FJ-TO-BE-Storyline.png for slides and PDF export.</em></p>')
o.append('<h3>Storyline steps</h3>')
mod = lambda *cs: ' '.join(f'{img(f"UEP-Icon-{c}.png", 22, c)} {c}' for c in cs)
o.append(table([60, 200, 250, 470, 200], ['Step', 'Stage', 'Personas', 'What happens', 'UEP module'], [
    ['1', '<strong>Submit once</strong>', 'Author', 'Author uploads to the journal\'s submission page and can opt in to be considered by family journals.', mod('GR')],
    ['2', '<strong>Screen and record</strong>', 'Platform', 'Manuscript extracted; integrity, tech and OFAC checks run; issues and non-required items recorded. The manuscript is officially Submitted. '
     'If required elements are missing, the author revises and re-uploads (A1).', mod('SIC', 'IA')],
    ['3', '<strong>Assign and decide</strong>', 'Platform, Assigned Editor', 'An editor is assigned automatically and decides: review here (primary) or offer to family journals (A2).', mod('TR')],
    ['4', '<strong>Find the right home</strong>', 'Platform, Family Journal Editors, PE',
     'An editor at each family journal sees the paper, time-boxed. One or more champion it. If no one does, the PE provides peer review to entice journals, or the paper is rejected / transferred (A3).', mod('TR')],
    ['5', '<strong>Pick reviewers</strong>', 'Assigned or championing Editor, or PE', 'The editor (or, on the PE track, the PE) picks reviewers. One track per manuscript.', mod('RD')],
    ['6', '<strong>Invite and chase</strong>', 'Platform, Reviewers', 'The platform invites reviewers, chases them and obtains the reports.', mod('WC')],
    ['7', '<strong>Decide</strong>', 'Associate Editor, PE', 'The AE makes the final decision. On the PE track, the PE first sends a recommendation. '
     'Reject, transfer or major revision sends the paper back to family journals (A4).', mod('CW')],
    ['8', '<strong>Publish</strong>', 'Associate Editor, Author', 'Accept or revise, then the paper moves to publication.', mod('OI')],
]))
o.append('<h3>Personas in scope</h3>')
roles = {
    'AU': ('Uploads the manuscript, opts in to family journals, makes required revisions.', '1, 2 (A1), 8'),
    'PL': ('Extracts and screens the manuscript, records issues, assigns editors, invites and chases reviewers.', '2, 3, 4, 6'),
    'ED': ('Makes the initial decision; on the primary path, picks reviewers.', '3, 5'),
    'FE': ('Consider the paper for their journal; a championing editor picks reviewers.', '4, 5'),
    'PE': ('When no editor is interested, decides whether to provide peer review, picks reviewers and recommends.', '4 (A3), 5, 7'),
    'RV': ('Accept the invitation, review and submit a report.', '6'),
    'AE': ('Makes the final decision, covering all decision types.', '7, 8'),
}
o.append(table([260, 720, 180], ['Persona', 'Role in the flow', 'Steps'],
               [[f'<strong>{PERSONA[k][0]}</strong>', r, s] for k, (r, s) in roles.items()]))
open('storage.xml', 'w').write(''.join(o))
print(len(''.join(o)))
