"""Storage-format body for '3. Integrity Assurance [IA] - Prioritized Use Cases' (page 3568893963).
Mirrors the TR Prioritized Use Cases page (3553230887); icons and the workflow PNG are page attachments."""
import uuid, re
from content import UC, STAGES, STAGE_LOZ, REQS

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
    o = [h2('UEP-Icon-IA.png', '1. Prioritized IA use cases')]
    blurbs = {"SET": "PIO role, tool rules, providers, result visibility, watch-lists and author blinding, set once per journal",
              "SCR": "Automatic checks on people, content and evidence at each lifecycle event",
              "HLD": "Keeping a risky manuscript away from editors, or blocking acceptance, while PIO reviews",
              "REV": "Consolidated evidence, PIO and editorial office collaboration, and a documented outcome",
              "PST": "Re-opening accepted work and raising corrective linked submissions",
              "GOV": "Audit, history and downstream reporting across the whole flow"}
    rows = []
    for k, (lab, _) in STAGES.items():
        ids = [u for u in UC if u[6] == k]
        ic = ' '.join(img(f'IA-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{loz(lab, STAGE_LOZ[k])}</p></td><td><p>{ic}</p><p>{", ".join(str(u[0]) for u in ids)}</p></td><td><p>{blurbs[k]}</p></td></tr>')
    o.append(table([190, 300, 420], ["Stage", "Use cases", "What it covers"], rows))
    rows = []
    for sl, title, pri, cpx, mvp, dep, st, _, r in UC:
        rows.append('<tr>'
                    f'<td><p><strong>{sl}</strong></p></td>'
                    f'<td><p>{img("UEP-Icon-IA.png", 20, "IA")} Integrity Assurance (IA)</p></td>'
                    f'<td><p>{img(f"IA-UseCase-{sl}.png", 24, "icon")} {esc(title)}</p><p>{loz(STAGES[st][0], STAGE_LOZ[st], True)} {refs(r)}</p></td>'
                    f'<td><p>{loz(pri, PRI[pri])}</p></td>'
                    f'<td><p>{loz(cpx, CPX[cpx], True)}</p></td>'
                    f'<td><p>{loz(mvp, MVP[mvp])}</p></td>'
                    f'<td><p>{dep_cell(dep)}</p></td>'
                    '<td><p /></td></tr>')
    o.append(table([60, 150, 330, 110, 100, 90, 220, 330],
                   ["Sl. No#", "Module Name", "Use Case Title", "Priority", "Complexity", "Needed for MVP", "Dependency", "Notes"], rows, 'full-width'))
    # requirement coverage
    o.append(f'<h3><strong><span style="color: {BLUE};">Requirement coverage</span></strong></h3>')
    rows = []
    for rid, name in REQS:
        ids = [u for u in UC if rid in u[8]]
        ic = ' '.join(img(f'IA-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{loz(rid, "Blue")}</p></td><td><p>{esc(name)}</p></td><td><p>{ic} {", ".join(str(u[0]) for u in ids)}</p></td></tr>')
    rows.append(f'<tr><td><p>{loz("Capability", "Grey")}</p></td><td><p>Capability definition: connected history, role-based access, controlled AI infrastructure</p></td>'
                f'<td><p>{img("IA-UseCase-31.png", 22, "31")} 31</p></td></tr>')
    o.append(table([150, 420, 400], ["Requirement", "Title", "Use cases"], rows))
    # workflow
    o.append(h2('IA-UseCase-Workflow.png', '2. Integrity Assurance: Proposed Workflow'))
    o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="Integrity Assurance proposed workflow"><ri:attachment ri:filename="IA-TO-BE-Workflow.png" /></ac:image>')
    o.append('<p style="text-align: center;"><em>Figure IA-1: Integrity Assurance, proposed workflow</em></p>')
    steps = [
        ("Setup and Access", "1 to 6", "The PIO role is set up (1). Each journal configures which checks run automatically by manuscript type and stage (2), which providers are plugged in (3), which results the editorial office can see (4), and the watch-lists and quarantine rules (5). Authors are blinded from peer review throughout (6)."),
        ("Screening", "7 to 18", "Checks run at each lifecycle event and again when content or participants change (7). They cover people and behaviour (device and IP 8, paper-mill indicators 9, identity 10), content (similarity 11, duplicate submissions 12, images 13, research data 14) and evidence and compliance (references 15, AI content 16, conflicts of interest 17, sanctions 18)."),
        ("Decision", "Material risk?", "No: the submission is released to journal editors and moves on to Triage and Routing. Yes: it is held for PIO review."),
        ("Hold and Quarantine", "19 to 21", "A risky submission is quarantined before editors can see it (19). If a concern comes up on an active manuscript, PIO can move it into quarantine (20) or apply Restricted Accept, so reviewers carry on but nobody can accept it (21)."),
        ("PIO Review", "22 to 28", "The editorial office can flag a concern for PIO (22). PIO works from one consolidated, evidence-linked report (23), runs more tools on demand (24), and confirms, dismisses or escalates each signal (25). PIO and the editorial office communicate on the manuscript record (26), PIO keeps private notes (27), and unresolved concerns go to integrity, legal or compliance owners with SLAs (28). The outcome is release to the journal (lifting the hold) or Publisher Reject."),
        ("Post-publication", "29 to 30", "An accepted manuscript can be re-activated for further review and editor queues (29), and linked submissions are created for Additions and Corrections, Retractions, Editor Retractions or Expressions of Concern (30). This re-opens PIO review."),
        ("Governance", "31 to 32", "Across every stage, integrity history, evidence and audit stay with the manuscript under role-based access (31), and tool results feed downstream reporting in Snowflake (NERDS) (32)."),
    ]
    LZ = {"Setup and Access": "Green", "Screening": "Blue", "Decision": "Grey", "Hold and Quarantine": "Yellow",
          "PIO Review": "Purple", "Post-publication": "Red", "Governance": "Green"}
    rows = [f'<tr><td><p>{loz(a, LZ[a])}</p></td><td><p><strong>{b}</strong></p></td><td><p>{esc(c)}</p></td></tr>' for a, b, c in steps]
    o.append(table([170, 150, 880], ["Stage", "Use cases", "What happens"], rows, 'full-width'))
    return ''.join(o)


if __name__ == '__main__':
    s = build()
    open('storage.xml', 'w').write(s)
    print(len(s))
