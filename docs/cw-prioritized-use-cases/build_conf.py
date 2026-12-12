"""Storage-format body for '6. Contextual Workspaces [CW] - Prioritized Use Cases' (page 3579379715).
Mirrors the GR (3579281410), RD (3578626059) and TR (3553230887) pages; icons, the animated workflow SVG
and its static PNG are page attachments."""
import uuid, re
from content import UC, STAGES, STAGE_LOZ, REQ_GROUPS, ROLES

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


def roles(r):
    return ' '.join(loz(ROLES[c], 'Grey', True) for c in r) if r != 'AERS' else loz('All participants', 'Grey', True)


def table(cols, hdr, rows, layout='default'):
    return (f'<table data-layout="{layout}"><colgroup>' + ''.join(f'<col style="width: {c}.0px;" />' for c in cols) + '</colgroup><tbody>'
            + '<tr>' + ''.join(f'<th><p><strong>{h}</strong></p></th>' for h in hdr) + '</tr>' + ''.join(rows) + '</tbody></table>')


def h2(icon, text):
    return f'<h2>{img(icon, 36, "icon")} <strong><span style="color: {BLUE};">{text}</span></strong></h2>'


def expand(title, body):
    return (f'<ac:structured-macro ac:name="expand" ac:schema-version="1" ac:macro-id="{uuid.uuid4()}">'
            f'<ac:parameter ac:name="title">{esc(title)}</ac:parameter><ac:rich-text-body>{body}</ac:rich-text-body></ac:structured-macro>')


def build():
    o = [h2('UEP-Icon-CW.png', '1. Prioritized CW use cases')]
    blurbs = {"WS": "Role-appropriate workspaces for Authors, Editors, Reviewers and staff, people with several roles, and navigation that keeps context",
              "AUT": "Proposals and invitations, guided preparation, co-author participation, submission review and Author progress visibility",
              "RDE": "One reading view, version awareness and comparison, annotations, configurable evaluation, and evidence in context",
              "COL": "Consultation without moving responsibility, collaborative assessment, reassignment, and visible responsibilities",
              "REV": "Reviewer assignment and report, peer review models, co-reviewers, and post-review information by policy",
              "DEC": "Secure manuscript communication, decision preparation, and communications drafted from context and templates",
              "ART": "Revisions with prior feedback at hand, and transfer offers without repeating completed work",
              "AST": "Transparent, controllable assistance, accessibility across devices, and recovery of interrupted work"}
    rows = []
    for k, (lab, _) in STAGES.items():
        ids = [u for u in UC if u[6] == k]
        ic = ' '.join(img(f'CW-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{loz(lab, STAGE_LOZ[k])}</p></td><td><p>{ic}</p><p>{", ".join(str(u[0]) for u in ids)}</p></td><td><p>{blurbs[k]}</p></td></tr>')
    o.append(table([230, 300, 420], ["Stage", "Use cases", "What it covers"], rows))
    o.append('<p><em>The All Modules page has no CW rows yet, so Priority, Complexity and MVP below are proposed ratings for review. '
             'MVP follows the packages in section 6 of the CW requirements page.</em></p>')
    rows = []
    for sl, title, pri, cpx, mvp, dep, st, _, r, ro in UC:
        rows.append('<tr>'
                    f'<td><p><strong>{sl}</strong></p></td>'
                    f'<td><p>{img("UEP-Icon-CW.png", 20, "CW")} Contextual Workspaces (CW)</p></td>'
                    f'<td><p>{img(f"CW-UseCase-{sl}.png", 24, "icon")} {esc(title)}</p><p>{loz(STAGES[st][0], STAGE_LOZ[st], True)} {roles(ro)} {refs(r)}</p></td>'
                    f'<td><p>{loz(pri, PRI[pri])}</p></td>'
                    f'<td><p>{loz(cpx, CPX[cpx], True)}</p></td>'
                    f'<td><p>{loz(mvp, MVP[mvp])}</p></td>'
                    f'<td><p>{dep_cell(dep)}</p></td>'
                    '<td><p /></td></tr>')
    o.append(table([60, 150, 360, 110, 100, 90, 220, 300],
                   ["Sl. No#", "Module Name", "Use Case Title", "Priority", "Complexity", "Needed for MVP", "Dependency", "Notes"], rows, 'full-width'))
    o.append(f'<h3><strong><span style="color: {BLUE};">Requirement coverage</span></strong></h3>')
    rows = []
    for name, rids, titles in REQ_GROUPS:
        reqcell = ' '.join(loz(r, 'Blue', True) for r in rids)
        ids = [u for u in UC if any(r in u[8] for r in rids)]
        ic = ' '.join(img(f'CW-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        detail = '<ul>' + ''.join(f'<li><p><strong>{r}</strong>: {esc(t)}</p></li>' for r, t in zip(rids, titles)) + '</ul>'
        rows.append(f'<tr><td><p>{esc(name)}</p>{expand("Requirement titles", detail)}</td><td><p>{reqcell}</p></td><td><p>{ic} {", ".join(str(u[0]) for u in ids)}</p></td></tr>')
    o.append(table([330, 330, 330], ["Requirement group", "Requirements", "Use cases"], rows))
    o.append(h2('CW-UseCase-Workflow.png', '2. Contextual Workspaces: Proposed Workflow'))
    o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="Contextual Workspaces proposed workflow (animated)"><ri:attachment ri:filename="CW_TO_BE_Workflow_animated.svg" /></ac:image>')
    o.append('<p style="text-align: center;"><em>Figure CW-1: Contextual Workspaces, proposed workflow (animated: stages appear in order and the amber marker traces one manuscript from the Author workspace to final disposition)</em></p>')
    o.append(expand("Static version of Figure CW-1 (for slides and print)",
                    '<ac:image ac:align="center" ac:layout="full-width" ac:alt="Contextual Workspaces proposed workflow"><ri:attachment ri:filename="CW-TO-BE-Workflow.png" /></ac:image>'))
    steps = [
        ("Inputs", "Inputs", "CW presents what other capabilities own: requirements and readiness (GR), content, versions and history (SIC), integrity evidence and access (IA), routing, consultation and transfer (TR), reviewer candidates (RD), workflow states, deadlines and policy (WC), and experience measures (OI)."),
        ("Workspace and Navigation", "1 to 4", "Every participant gets a role-appropriate workspace with their manuscripts, tasks, status and actions (1), staff get administration and exception handling (2), people with several roles work in one experience (3), and navigation keeps the working context (4)."),
        ("Author Preparation and Submission", "5 to 9", "Proposals and invitations lead into preparation (5). Authors prepare with the applicable requirements and GR readiness feedback (6), co-authors and submitting agents take part (7), the full package is reviewed before submission (8), and Authors can follow status, outstanding actions and next steps (9)."),
        ("Reading and Evaluation", "10 to 15", "Editors and Reviewers read content, figures, tables, references and SI in one view (10), know which version they see and reach prior ones (11), see material changes between versions (12), annotate (13), evaluate with configurable forms that keep incomplete work (14), and see readiness, integrity, history and scientific evidence in context (15)."),
        ("Reviewer Experience", "20 to 24", "Reviewers selected with RD and invited through WC get a clear assignment view (20) and prepare a report that keeps confidential Editor comments apart (21). The peer review model governs what each participant sees (22), co-reviewers are attributed (23), and post-review information is shared as policy allows (24). Reports return to the Editor."),
        ("Consultation and Collaboration", "16 to 19", "Editors and staff consult colleagues without moving responsibility (16), contribute to shared assessments with clear decision rights (17), reassign work with its context and history (18), and see who is responsible for what, with confidentiality enforced (19)."),
        ("Communication and Decision", "25 to 27", "Manuscript communications and their history stay with the manuscript (25). The Editor reviews evaluations, evidence and prior actions in one place (26) and prepares and approves the decision letter from context and templates (27). The Editor decides; CW prepares."),
        ("Decision", "Revision or transfer?", "Yes: the Author works on the revision or transfer offer and the manuscript returns to the Author workspace. No: final editorial disposition; WC records the state, SIC keeps the history and OI measures the experience."),
        ("Revision and Transfer", "28 to 29", "Authors review Editor and Reviewer feedback, prepare responses and submit revisions with prior information at hand (28), and respond to transfer offers without repeating completed work (29)."),
        ("Assistance, Access and Recovery", "30 to 33", "Across every workspace, assistance helps participants understand information and complete tasks (30), always with its basis shown and under the participant's control (31). Experiences are accessible on supported devices (32), and interrupted work is recovered (33)."),
    ]
    LZ = {"Inputs": "Grey", "Decision": "Grey"}
    LZ.update({v[0]: STAGE_LOZ[k] for k, v in STAGES.items()})
    rows = [f'<tr><td><p>{loz(a, LZ[a])}</p></td><td><p><strong>{b}</strong></p></td><td><p>{esc(c)}</p></td></tr>' for a, b, c in steps]
    o.append(table([230, 150, 820], ["Stage", "Use cases", "What happens"], rows, 'full-width'))
    return ''.join(o)


if __name__ == '__main__':
    s = build()
    open('storage.xml', 'w').write(s)
    print(len(s))
