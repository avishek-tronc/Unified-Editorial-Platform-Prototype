"""Storage-format body for '8. Operational Intelligence [OI] - Prioritized Use Cases' (page 3569188892).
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
    o = [h2('UEP-Icon-OI.png', '1. Prioritized OI use cases')]
    blurbs = {"FND": "Analyst role, governed metric definitions, dashboards and push reports, automatic availability of new data, working lower tiers",
              "FLW": "The connected end-to-end flow: volumes, throughput, time breakdown, work state and trends",
              "RSK": "Bottlenecks, emerging backlog, SLAs and guardrails, and exceptions explained in context",
              "CAP": "Workload and capacity without individual scoring, administrative effort, scalability, provider performance and cost",
              "PAR": "Reviewer funnel, adoption and engagement, experience evidence and the real effects of automation",
              "EXP": "Valid comparisons across journals and configurations, and controlled evaluation of changes",
              "GOV": "Evidence quality, provenance, continuity and role-scoped access across the whole flow"}
    rows = []
    for k, (lab, _) in STAGES.items():
        ids = [u for u in UC if u[6] == k]
        ic = ' '.join(img(f'OI-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{loz(lab, STAGE_LOZ[k])}</p></td><td><p>{ic}</p><p>{", ".join(str(u[0]) for u in ids)}</p></td><td><p>{blurbs[k]}</p></td></tr>')
    o.append(table([210, 300, 420], ["Stage", "Use cases", "What it covers"], rows))
    rows = []
    for sl, title, pri, cpx, mvp, dep, st, _, r in UC:
        rows.append('<tr>'
                    f'<td><p><strong>{sl}</strong></p></td>'
                    f'<td><p>{img("UEP-Icon-OI.png", 20, "OI")} Operational Intelligence (OI)</p></td>'
                    f'<td><p>{img(f"OI-UseCase-{sl}.png", 24, "icon")} {esc(title)}</p><p>{loz(STAGES[st][0], STAGE_LOZ[st], True)} {refs(r)}</p></td>'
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
    for name, rng in REQ_GROUPS:
        a, b = [int(x) for x in re.findall(r'0(\d\d)', rng)]
        rids = [f'OI-REQ-{i:03d}' for i in range(a, b + 1)]
        reqcell = ' '.join(loz(r, 'Blue', True) for r in rids)
        ids = [u for u in UC if any(r in u[8] for r in rids)]
        ic = ' '.join(img(f'OI-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{esc(name)}</p></td><td><p>{reqcell}</p></td><td><p>{ic} {", ".join(str(u[0]) for u in ids)}</p></td></tr>')
    o.append(table([330, 330, 330], ["Requirement group", "Requirements", "Use cases"], rows))
    # workflow
    o.append(h2('OI-UseCase-Workflow.png', '2. Operational Intelligence: Proposed Workflow'))
    o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="Operational Intelligence proposed workflow"><ri:attachment ri:filename="OI-TO-BE-Workflow.png" /></ac:image>')
    o.append('<p style="text-align: center;"><em>Figure OI-1: Operational Intelligence, proposed workflow</em></p>')
    steps = [
        ("Operational events", "Inputs", "Every module (GR, SIC, IA, TR, RD, CW, WC) and third-party tools emit operational events with time, configuration and responsibility context."),
        ("Data Foundation", "1 to 4", "Analysts define governed calculations with plain-language definitions in their own restricted workspace (1) and build the dashboards and push reports each class of user receives (2). New data elements from workflow configuration or third-party tools become reportable automatically, in UEP and in NERDS (3), and all of this works in lower development and test tiers (4)."),
        ("Flow Intelligence", "5 to 9", "Events are connected into one end-to-end flow, including returns, parallel work and reroutes (5). OI measures inflow, throughput, WIP, backlog and rework (6), breaks elapsed time into active and waiting time by cause (7), shows each item's work state with its owner and dependency (8), and reads current performance against history and trends in context (9)."),
        ("Risk and Exceptions", "10 to 12", "OI detects bottlenecks and emerging backlog, including delay displaced to the next stage (10), compares performance with SLAs, targets and guardrails (11), and explains exceptions and signals with what changed, why it matters, the evidence and the owner (12)."),
        ("Capacity, Effort and Cost", "13 to 16", "Workload, capacity, burden and availability stay distinct, without individual performance scoring (13). Administrative effort and avoidable rework (14), whether growth is absorbed by better flow (15), and provider and service turnaround and cost (16) are measured where the evidence is reliable."),
        ("Participants and Automation", "17 to 20", "OI connects the reviewer funnel from discovery to completed review (17), measures adoption and engagement against defined product questions (18), combines behaviour with experience research where telemetry is not enough (19), and judges automation by its effects, not its prevalence (20)."),
        ("Decision", "Needs attention?", "No: the insight is shown on dashboards and in push reports (2). Yes: a signal with context goes to the accountable owner, and Workflow Coordination owns the intervention. OI does not assign work or act itself."),
        ("Compare and Experiment", "21 to 25", "Teams compare journals, configurations, providers and periods (21), with invalid or qualified comparisons flagged (22) and legitimate local variation kept apart from common patterns (23). Changes are tested through controlled evaluations with valid baselines (24) and checked for intended, downstream and unintended effects (25), leading to evidence-based product and operational decisions. A change that is rolled out is measured again from the Data Foundation (3)."),
        ("Trust and Governance", "26 to 27", "Across every stage, evidence keeps its quality, provenance and continuity through transfers and provider changes, with role-scoped access to insights (26), and authoritative evidence stays distinct from derived measures, with corrections that never silently rewrite history (27)."),
    ]
    LZ = {"Operational events": "Grey", "Data Foundation": "Green", "Flow Intelligence": "Blue", "Risk and Exceptions": "Yellow",
          "Capacity, Effort and Cost": "Purple", "Participants and Automation": "Red", "Decision": "Grey",
          "Compare and Experiment": "Blue", "Trust and Governance": "Green"}
    rows = [f'<tr><td><p>{loz(a, LZ[a])}</p></td><td><p><strong>{b}</strong></p></td><td><p>{esc(c)}</p></td></tr>' for a, b, c in steps]
    o.append(table([200, 150, 850], ["Stage", "Use cases", "What happens"], rows, 'full-width'))
    return ''.join(o)


if __name__ == '__main__':
    s = build()
    open('storage.xml', 'w').write(s)
    print(len(s))
