"""Storage-format body for '5. Reviewer Discovery [RD] - Prioritized Use Cases' (page 3578626059).
Mirrors the TR Prioritized Use Cases page (3553230887); icons and the workflow PNG are page attachments."""
import uuid, re
from content import UC, STAGES, STAGE_LOZ, REQ_GROUPS

PRI = {"Must Have": "Red", "Should Have": "Yellow", "Could Have": "Blue", "Nice to Have": "Blue"}
CPX = {"High": "Red", "Medium": "Yellow", "Low": "Green"}
MVP = {"YES": "Green", "NO": "Grey"}
MODS = ["GR", "SIC", "IA", "TR", "RD", "CW", "WC", "OI"]
BLUE = 'rgb(0,82,204)'
esc = lambda t: t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def loz(title, colour, subtle=False):
    sub = '<ac:parameter ac:name="subtle">true</ac:parameter>' if subtle else ''
    return (f'<ac:structured-macro ac:name="status" ac:schema-version="1" ac:macro-id="{uuid.uuid4()}">{sub}'
            f'<ac:parameter ac:name="colour">{colour}</ac:parameter><ac:parameter ac:name="title">{esc(title)}</ac:parameter></ac:structured-macro>')


def img(fn, h, alt=''):
    return f'<ac:image ac:height="{h}" ac:alt="{alt}"><ri:attachment ri:filename="{fn}" /></ac:image>'


def dep_cell(dep):
    codes = sorted([m for m in MODS if re.search(rf'\b{m}\b', dep)], key=lambda m: re.search(rf'\b{m}\b', dep).start())
    icons = ' '.join(img(f'UEP-Icon-{m}.png', 18, m) for m in codes)
    return (icons + ' ' if icons else '') + esc(dep)


def refs(r):
    return ' '.join(loz(x.strip(), 'Blue', True) for x in r.split(','))


def table(cols, hdr, rows, layout='default'):
    return (f'<table data-layout="{layout}"><colgroup>' + ''.join(f'<col style="width: {c}.0px;" />' for c in cols) + '</colgroup><tbody>'
            + '<tr>' + ''.join(f'<th><p><strong>{h}</strong></p></th>' for h in hdr) + '</tr>' + ''.join(rows) + '</tbody></table>')


def h2(icon, text):
    return f'<h2>{img(icon, 36, "icon")} <strong><span style="color: {BLUE};">{text}</span></strong></h2>'


def build():
    o = [h2('UEP-Icon-RD.png', '1. Prioritized RD use cases')]
    blurbs = {"SET": "Journal and peer-review-model selection criteria, and the manuscript context discovery works from, handled confidentially",
              "DSC": "Finding plausible reviewers from expertise evidence, beyond known networks, plus editor search, suggestions with provenance, and prior history",
              "ASM": "Keeping suitability, eligibility, workload and priority apart, resolving identity, and applying IA eligibility results",
              "REC": "Ranked, broad and complementary recommendations, each explained with its evidence and uncertainty",
              "SEL": "The editor stays in control: override, select primary and alternate reviewers, and replenish after declines",
              "GOV": "Selection evidence and reviewer history kept with the manuscript and across provider changes"}
    rows = []
    for k, (lab, _) in STAGES.items():
        ids = [u for u in UC if u[6] == k]
        ic = ' '.join(img(f'RD-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{loz(lab, STAGE_LOZ[k])}</p></td><td><p>{ic}</p><p>{", ".join(str(u[0]) for u in ids)}</p></td><td><p>{blurbs[k]}</p></td></tr>')
    o.append(table([210, 300, 420], ["Stage", "Use cases", "What it covers"], rows))
    rows = []
    for sl, title, pri, cpx, mvp, dep, st, _, r in UC:
        rows.append('<tr>'
                    f'<td><p><strong>{sl}</strong></p></td>'
                    f'<td><p>{img("UEP-Icon-RD.png", 20, "RD")} Reviewer Discovery (RD)</p></td>'
                    f'<td><p>{img(f"RD-UseCase-{sl}.png", 24, "icon")} {esc(title)}</p><p>{loz(STAGES[st][0], STAGE_LOZ[st], True)} {refs(r)}</p></td>'
                    f'<td><p>{loz(pri, PRI[pri])}</p></td>'
                    f'<td><p>{loz(cpx, CPX[cpx], True)}</p></td>'
                    f'<td><p>{loz(mvp, MVP[mvp])}</p></td>'
                    f'<td><p>{dep_cell(dep)}</p></td>'
                    '<td><p /></td></tr>')
    o.append(table([60, 150, 330, 110, 100, 90, 220, 330],
                   ["Sl. No#", "Module Name", "Use Case Title", "Priority", "Complexity", "Needed for MVP", "Dependency", "Notes"], rows, 'full-width'))
    o.append(f'<h3><strong><span style="color: {BLUE};">Requirement coverage</span></strong></h3>')
    rows = []
    for name, rids in REQ_GROUPS:
        reqcell = ' '.join(loz(r, 'Blue', True) for r in rids)
        ids = [u for u in UC if any(r in u[8] for r in rids)]
        ic = ' '.join(img(f'RD-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{esc(name)}</p></td><td><p>{reqcell}</p></td><td><p>{ic} {", ".join(str(u[0]) for u in ids)}</p></td></tr>')
    o.append(table([330, 330, 330], ["Requirement group", "Requirements", "Use cases"], rows))
    o.append(h2('RD-UseCase-Workflow.png', '2. Reviewer Discovery: Proposed Workflow'))
    o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="Reviewer Discovery proposed workflow"><ri:attachment ri:filename="RD-TO-BE-Workflow.png" /></ac:image>')
    o.append('<p style="text-align: center;"><em>Figure RD-1: Reviewer Discovery, proposed workflow</em></p>')
    steps = [
        ("Inputs", "Inputs", "A manuscript is ready for peer review with its handling editor assigned (TR). SIC supplies content and prior history, IA supplies COI, identity and sanctions results, OI and WC supply workload and invitation-response signals, and external sources (publications, ORCID, boards) supply expertise evidence."),
        ("Context and Policy", "1 to 2", "The journal's selection criteria, peer-review model and policy apply (1), and discovery works from manuscript-relevant subjects, concepts and methods under approved confidential handling (2)."),
        ("Candidate Discovery", "3 to 9", "RD finds scientifically plausible reviewers from several kinds of expertise evidence (3), shows that evidence as evolving and possibly uncertain (4), and reaches beyond known ACS reviewers and personal networks (5). The editor can search and add their own candidate (6). Every candidate keeps its provenance (7), author and reviewer suggestions are verified and journal restrictions applied (8), and prior reviewers are surfaced for revisions, resubmissions and transfers (9)."),
        ("Assessment and Eligibility", "10 to 13", "Suitability, eligibility, workload, availability and priority stay separate, with no composite score (10). Identities are resolved so history and eligibility attach to the right person (11), IA results block or constrain ineligible candidates (12), and workload, availability and invitation burden are shown without being treated as expertise (13)."),
        ("Recommendation and Explanation", "14 to 16", "Candidates are ranked as decision support (14) into broad, complementary sets for multi-reviewer needs (15), and each one comes with an explanation of why they are or are not appropriate (16)."),
        ("Selection and Renewal", "17 to 18", "The editor inspects, compares, rejects or overrides recommendations (17) and selects an appropriately sized set of primary and alternate reviewers (18). Workflow Coordination then sends the invitations and handles reminders, timeouts and responses."),
        ("Decision", "Declined or not viable?", "No: reviewers are secured and peer review proceeds. Yes: RD reassesses and replenishes candidates from alternates and renewed discovery for the remaining expertise needs, without re-inviting decliners (19), and the loop returns to Candidate Discovery."),
        ("Evidence and Continuity", "20 to 21", "Across every stage, selection evidence stays with the manuscript across revisions and transfers (20), and reviewer history survives a change of discovery source, recommendation method or provider (21)."),
    ]
    LZ = {"Inputs": "Grey", "Context and Policy": "Green", "Candidate Discovery": "Blue", "Assessment and Eligibility": "Yellow",
          "Recommendation and Explanation": "Purple", "Selection and Renewal": "Red", "Decision": "Grey", "Evidence and Continuity": "Green"}
    rows = [f'<tr><td><p>{loz(a, LZ[a])}</p></td><td><p><strong>{b}</strong></p></td><td><p>{esc(c)}</p></td></tr>' for a, b, c in steps]
    o.append(table([200, 150, 850], ["Stage", "Use cases", "What happens"], rows, 'full-width'))
    return ''.join(o)


if __name__ == '__main__':
    s = build()
    open('storage.xml', 'w').write(s)
    print(len(s))
