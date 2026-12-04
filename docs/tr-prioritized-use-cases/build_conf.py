"""Storage-format body for 'Triage and Routing - Prioritized Use Cases' (page 3553230887).
Table keeps the columns of the TR table on page 3533275158; icons are page attachments."""
import uuid, re
from content import UC, STAGES

PRI = {"Must Have": "Red", "Should Have": "Yellow", "Could Have": "Blue"}
CPX = {"High": "Red", "Medium": "Yellow", "Low": "Green"}
MVP = {"YES": "Green", "NO": "Grey"}
MODS = ["GR", "SIC", "IA", "TR", "RD", "CW", "WC", "OI"]
STAGE_LOZ = {"SET": "Green", "TRI": "Blue", "ASG": "Purple", "TRF": "Red", "GOV": "Green"}


def loz(title, colour, subtle=False):
    sub = '<ac:parameter ac:name="subtle">true</ac:parameter>' if subtle else ''
    return (f'<ac:structured-macro ac:name="status" ac:schema-version="1" ac:macro-id="{uuid.uuid4()}">{sub}'
            f'<ac:parameter ac:name="colour">{colour}</ac:parameter><ac:parameter ac:name="title">{title.replace("&", "&amp;")}</ac:parameter></ac:structured-macro>')


def img(fn, h, alt=''):
    return f'<ac:image ac:height="{h}" ac:alt="{alt}"><ri:attachment ri:filename="{fn}" /></ac:image>'


esc = lambda t: t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def dep_cell(dep):
    codes = sorted([m for m in MODS if re.search(rf'\b{m}\b', dep)], key=lambda m: re.search(rf'\b{m}\b', dep).start())
    icons = ' '.join(img(f'UEP-Icon-{m}.png', 18, m) for m in codes)
    return (icons + ' ' if icons else '') + esc(dep)


def panel(kind, body, title=None):
    t = f'<ac:parameter ac:name="title">{title}</ac:parameter>' if title else ''
    return f'<ac:structured-macro ac:name="{kind}" ac:schema-version="1" ac:macro-id="{uuid.uuid4()}">{t}<ac:rich-text-body>{body}</ac:rich-text-body></ac:structured-macro>'


def build():
    mvp_n = sum(1 for u in UC if u[4] == 'YES')
    must = sum(1 for u in UC if u[2] == 'Must Have')
    o = []
    o.append(panel('info',
        f'<p><strong>Scope:</strong> the {len(UC)} Triage and Routing (TR) use cases from '
        f'<a href="https://acsit.atlassian.net/wiki/x/FoCZ0g">Editorial Strategy - All Modules (Use Cases)</a>, '
        f'with the same columns and ratings, numbered 1 to {len(UC)} in workflow order, followed by a high-level end-to-end '
        f'TO-BE workflow that walks through the same {len(UC)} use cases. Updated 4 Dec 2026.</p>'))
    # at-a-glance stage summary
    o.append('<h2>' + img('UEP-Icon-TR.png', 36, 'TR icon') + ' <strong><span style="color: rgb(0,82,204);">1. Prioritized TR use cases</span></strong></h2>')
    o.append(f'<p><em>{len(UC)} use cases: {must} Must Have, {len(UC)-must} Should Have; {mvp_n} needed for MVP. '
             'Each use case carries an icon and a stage tag, and the stage tags match the workflow in section 2.</em></p>')
    head = '<tr>' + ''.join(f'<th><p><strong>{h}</strong></p></th>' for h in
                            ["Stage", "Use cases", "What it covers"]) + '</tr>'
    blurbs = {"SET": "Per-journal rules that drive every later stage",
              "TRI": "Prioritised queue and decision-ready context for the editor",
              "ASG": "Choosing, handing over to and reassigning the right editor",
              "TRF": "Moving a manuscript to another ACS journal without losing context",
              "GOV": "Correction, audit and evidence across the whole flow"}
    rows = ''
    for k, (lab, col) in STAGES.items():
        ids = [u for u in UC if u[6] == k]
        ic = ' '.join(img(f'TR-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows += (f'<tr><td><p>{loz(lab, STAGE_LOZ[k])}</p></td><td><p>{ic}</p><p>{", ".join(str(u[0]) for u in ids)}</p></td>'
                 f'<td><p>{blurbs[k]}</p></td></tr>')
    o.append('<table data-layout="default"><colgroup><col style="width: 190.0px;" /><col style="width: 260.0px;" /><col style="width: 420.0px;" /></colgroup>'
             f'<tbody>{head}{rows}</tbody></table>')
    o.append('<p />')
    cols = [60, 150, 330, 110, 100, 90, 220, 330]
    hdr = ["Sl. No#", "Module Name", "Use Case Title", "Priority", "Complexity", "Needed for MVP", "Dependency", "Notes"]
    t = ['<table data-layout="full-width"><colgroup>' + ''.join(f'<col style="width: {c}.0px;" />' for c in cols) + '</colgroup><tbody>']
    t.append('<tr>' + ''.join(f'<th><p><strong>{h}</strong></p></th>' for h in hdr) + '</tr>')
    for sl, title, pri, cpx, mvp, dep, st, _ in UC:
        t.append('<tr>'
                 f'<td><p><strong>{sl}</strong></p></td>'
                 f'<td><p>{img("UEP-Icon-TR.png", 20, "TR")} Triage &amp; Routing (TR)</p></td>'
                 f'<td><p>{img(f"TR-UseCase-{sl}.png", 24, "icon")} {esc(title)}</p><p>{loz(STAGES[st][0], STAGE_LOZ[st], True)}</p></td>'
                 f'<td><p>{loz(pri, PRI[pri])}</p></td>'
                 f'<td><p>{loz(cpx, CPX[cpx], True)}</p></td>'
                 f'<td><p>{loz(mvp, MVP[mvp])}</p></td>'
                 f'<td><p>{dep_cell(dep)}</p></td>'
                 '<td><p /></td></tr>')
    t.append('</tbody></table>')
    o.append(''.join(t))
    o.append('<p><em>Priority, Complexity and MVP ratings are carried over from the module-wise page (proposals, not owner-approved). '
             'Notes are left blank for the owner to fill in. Dependency icons: '
             + ', '.join(f'{img(f"UEP-Icon-{m}.png", 16, m)} {m}' for m in MODS) + '.</em></p>')

    o.append('<h2>' + img('TR-UseCase-Workflow.png', 36, 'workflow icon') + ' <strong><span style="color: rgb(0,82,204);">2. High-level end-to-end TO-BE workflow</span></strong></h2>')
    o.append('<p>The workflow follows a manuscript through the 19 use cases in the table. Each numbered box in the figure is the '
             'use case with the same number. Journal setup (1) comes first; triage (2 to 5) decides whether the manuscript is in the right journal; '
             'if so, assignment (6 to 11) gives it to the right editor, and if not, transfer (12 to 16) moves it to another ACS journal, where it '
             're-enters triage. Governance (17 to 19) applies across every stage.</p>')
    o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="TR TO-BE end-to-end workflow"><ri:attachment ri:filename="TR-TO-BE-E2E-Workflow.png" /></ac:image>')
    o.append('<p style="text-align: center;"><em>Figure TB-1: Triage and Routing, high-level end-to-end TO-BE workflow</em></p>')
    steps = [
        ("Setup", "1", "Each journal's stages, roles, permissions and decision rights are configured once; these rules drive every later stage."),
        ("Triage", "2 to 5", "A manuscript ready for triage is flagged with its status (invited, resubmitted, transferred, special issue) (2), placed in a prioritised queue with the reason for each priority (3), and shown to the editor with decision-ready context (4) and scope, fit and related-research evidence (5)."),
        ("Decision", "Right journal?", "Yes: the manuscript moves to assignment. No, it is a better fit elsewhere: it moves to transfer."),
        ("Assignment", "6 to 11", "Editor expertise profiles (6), real capacity and availability (7) and eligibility, COI and workload rules (8) feed the assignment, which runs manually, with recommendations or automatically (9). Responsibility is handed over explicitly (10). If the editor declines or is unavailable, the manuscript is reassigned with full context (11) and goes back to 9. Once accepted, the editor owns the manuscript and it moves on to peer review."),
        ("Transfer", "12 to 16", "Author intent and allowed journals are kept (12), alternative ACS journals are assessed (13), a routing model is chosen (14), the manuscript keeps its identity and context (15), and the receiving journal keeps its editorial authority (16). The manuscript then re-enters triage at the receiving journal."),
        ("Governance", "17 to 19", "Across every stage, a wrong assignment or route can be corrected or undone (17), the full routing history is audited (18), and evidence on routing time, quality and transfers is produced (19)."),
    ]
    LZ = {"Setup": "Green", "Triage": "Blue", "Decision": "Grey", "Assignment": "Purple", "Transfer": "Red", "Governance": "Green"}
    st = ''.join(f'<tr><td><p>{loz(a, LZ[a])}</p></td><td><p><strong>{b}</strong></p></td><td><p>{esc(c)}</p></td></tr>' for a, b, c in steps)
    o.append('<table data-layout="full-width"><colgroup><col style="width: 150.0px;" /><col style="width: 150.0px;" /><col style="width: 900.0px;" /></colgroup><tbody>'
             '<tr><th><p><strong>Stage</strong></p></th><th><p><strong>Use cases</strong></p></th><th><p><strong>What happens</strong></p></th></tr>' + st + '</tbody></table>')
    o.append(panel('note', '<p>The TO-BE flow is proposed for discussion. An authorized editor still makes every scientific and editorial decision, '
                   'and AI on manuscript content needs security, legal and privacy approval before any pilot.</p>'))
    return ''.join(o)


if __name__ == '__main__':
    open('storage.xml', 'w').write(build())
    print(len(build()))
