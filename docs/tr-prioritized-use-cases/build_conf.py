"""Storage-format body for 'Triage and Routing - Prioritized Use Cases' (page 3553230887).
Table keeps the columns of the TR table on page 3533275158; icons are page attachments."""
import uuid, re
from content import UC, STAGES

PRI = {"Must Have": "Red", "Should Have": "Yellow", "Could Have": "Blue"}
CPX = {"High": "Red", "Medium": "Yellow", "Low": "Green"}
MVP = {"YES": "Green", "NO": "Grey"}
MODS = ["GR", "SIC", "IA", "TR", "RD", "CW", "WC", "OI"]
STAGE_LOZ = {"TRI": "Blue", "ASG": "Purple", "TRF": "Red", "GOV": "Green"}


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
        f'<p><strong>Scope:</strong> the {len(UC)} Triage and Routing (TR) use cases, Sl. No# 47 to 65 of '
        f'<a href="https://acsit.atlassian.net/wiki/x/FoCZ0g">Editorial Strategy - All Modules (Use Cases)</a>, '
        f'with the same columns and ratings, followed by a high-level end-to-end TO-BE workflow derived from the '
        f'<a href="https://acsit.atlassian.net/wiki/x/D4BZ0g">TR AS-IS Process Flow</a>. Updated 4 Dec 2026.</p>'))
    # at-a-glance stage summary
    o.append('<h2>' + img('UEP-Icon-TR.png', 36, 'TR icon') + ' <strong><span style="color: rgb(0,82,204);">1. Prioritized TR use cases</span></strong></h2>')
    o.append(f'<p><em>{len(UC)} use cases: {must} Must Have, {len(UC)-must} Should Have; {mvp_n} needed for MVP. '
             'Each use case carries an icon and a stage tag, and the stage tags match the workflow in section 2.</em></p>')
    head = '<tr>' + ''.join(f'<th><p><strong>{h}</strong></p></th>' for h in
                            ["Stage", "Use cases", "What it covers"]) + '</tr>'
    blurbs = {"TRI": "Prioritised queue and decision-ready context for the editor",
              "ASG": "Choosing, handing over to and reassigning the right editor",
              "TRF": "Moving a manuscript to another ACS journal without losing context",
              "GOV": "Per-journal configuration, correction, audit and evidence"}
    rows = ''
    for k, (lab, col) in STAGES.items():
        ids = [u for u in UC if u[6] == k]
        ic = ' '.join(img(f'TR-UC-{u[0]}.png', 22, str(u[0])) for u in ids)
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
                 f'<td><p>{img(f"TR-UC-{sl}.png", 24, "icon")} {esc(title)}</p><p>{loz(STAGES[st][0], STAGE_LOZ[st], True)}</p></td>'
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

    o.append('<h2>' + img('TR-UC-Workflow.png', 36, 'workflow icon') + ' <strong><span style="color: rgb(0,82,204);">2. High-level end-to-end TO-BE workflow</span></strong></h2>')
    o.append('<p>The TO-BE flow validates once at upload, accepts automatically, and then triages and routes by rules in one flow from '
             'Publishing Center to DOTS. It closes the AS-IS gaps: late checks, the manual admin check, a ServiceNow ticket per '
             'compliance hit, the manual Assign EE task and transfers with no defined destination. UC numbers on the cards refer to the table above.</p>')
    o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="TR TO-BE end-to-end workflow"><ri:attachment ri:filename="TR-TO-BE-E2E-Workflow.png" /></ac:image>')
    o.append('<p style="text-align: center;"><em>Figure TB-1: Triage and Routing, high-level end-to-end TO-BE workflow</em></p>')
    steps = [
        ("1", "Submit once, one record", "Author uploads in Publishing Center; metadata becomes one manuscript record (SIC); author intent and acceptable journals are kept (UC 58)."),
        ("2", "Upfront validation", "Generic and journal-specific rules check completeness, plagiarism, figures, OFAC and funders, and give an integrity score of 1 to 10. Score 1 to 5 goes back to the author with an itemised report."),
        ("3", "Automated acceptance", "Score 6 to 10 gives an Accepted outcome, with reasons and status flags on the record (UC 50). Only exceptions, such as a confirmed OFAC match, reach a person."),
        ("4", "Triage", "Editors work a prioritised queue with the reason for each priority, decision-ready context and scope and fit evidence (UC 47 to 49)."),
        ("5", "Routing and editor assignment", "AE and EE are selected by expertise, capacity and COI rules, in manual, recommended or automatic mode (UC 52 to 56). The EE approves the score; if an editor declines, the manuscript is reassigned with full context (UC 57)."),
        ("6", "Peer review", "Reviewers are proposed by expertise and load (RD) and review in a shared workspace (CW); integrity results are already on the record."),
        ("7", "Editor decision", "Accept goes to DOTS. Revise re-enters at validation. Reject returns to the author. Transfer proposes 3 to 5 mapped journals or the author picks one; the PE approves and the receiving journal keeps its authority (UC 58 to 62)."),
        ("G", "Setup and governance", "Journal configuration (UC 51), correcting a wrong route (UC 63), audit history (UC 64) and routing evidence (UC 65) apply across the whole flow."),
    ]
    st = ''.join(f'<tr><td><p><strong>{a}</strong></p></td><td><p><strong>{b}</strong></p></td><td><p>{esc(c)}</p></td></tr>' for a, b, c in steps)
    o.append('<table data-layout="full-width"><colgroup><col style="width: 50.0px;" /><col style="width: 240.0px;" /><col style="width: 900.0px;" /></colgroup><tbody>'
             '<tr><th><p><strong>#</strong></p></th><th><p><strong>Stage</strong></p></th><th><p><strong>What happens</strong></p></th></tr>' + st + '</tbody></table>')
    o.append(panel('note', '<p>The TO-BE flow is proposed for discussion. An authorized editor still makes every scientific and editorial decision, '
                   'and AI on manuscript content needs security, legal and privacy approval before any pilot. Open points from the 11-17 workshop: '
                   'what happens if the EE does not approve the score, and whether the author must consent to a journal the PE assigns.</p>'))
    return ''.join(o)


if __name__ == '__main__':
    open('storage.xml', 'w').write(build())
    print(len(build()))
