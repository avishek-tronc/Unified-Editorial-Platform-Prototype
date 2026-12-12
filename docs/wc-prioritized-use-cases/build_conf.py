"""Storage-format body for '7. Workflow Coordination [WC] - Prioritized Use Cases' (page 3578494997).
Mirrors the TR (3553230887) and OI (3569188892) pages; icons, the animated workflow SVG and its static PNG are page attachments."""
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


def expand(title, body):
    return (f'<ac:structured-macro ac:name="expand" ac:schema-version="1" ac:macro-id="{uuid.uuid4()}">'
            f'<ac:parameter ac:name="title">{esc(title)}</ac:parameter><ac:rich-text-body>{body}</ac:rich-text-body></ac:structured-macro>')



OPEN_Q = {  # open questions on the WC requirements page, mapped to use cases
    1: "Which submission types need distinct processes?", 2: None, 3: "Which invited workflows are in the MVP?",
    4: "Which invited workflows are in the MVP?", 11: "Which actions can JOAs perform for each role?",
    13: "What triggers automatic invitations, and when must an editor intervene?",
    15: "Which messages need review before sending?", 23: "How much history is needed, and from which capability?",
    24: "Which repair actions go directly to support staff?",
    25: "Which integrations run concurrently during migration; which identity requirements first?",
}


def note(sl):
    q = OPEN_Q.get(sl)
    return loz('Proposed rating', 'Grey', True) + (f' Open question: {esc(q)}' if q else '')

def build():
    o = [h2('UEP-Icon-WC.png', '1. Prioritized WC use cases')]
    blurbs = {"SET": "Shared processes with approved differences, and rule or provider changes applied safely to work in progress",
              "INV": "Invitations, commissioned content and proposals tracked until they become submissions",
              "ORC": "Tasks start when prerequisites are met, act on GR and IA results by state, and use only valid service results",
              "OWN": "Clear status, owner and next action, complete handoffs, and delegation that never moves editorial authority",
              "REV": "Reviewer invitations and replacement from approved alternates, deadlines, reminders and communications",
              "RET": "Returns for correction and authorized moves that resume on the right version without repeat steps",
              "CMP": "Finished work closed cleanly and concluded work handed downstream with receipt tracked",
              "EXC": "Stalled work escalated to who can fix it, process errors corrected, and significant exceptions approved",
              "GOV": "A traceable event record, permissioned support tools, and continuity while journals move in phases"}
    rows = []
    for k, (lab, _) in STAGES.items():
        ids = [u for u in UC if u[6] == k]
        ic = ' '.join(img(f'WC-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{loz(lab, STAGE_LOZ[k])}</p></td><td><p>{ic}</p><p>{", ".join(str(u[0]) for u in ids)}</p></td><td><p>{blurbs[k]}</p></td></tr>')
    o.append(table([210, 300, 420], ["Stage", "Use cases", "What it covers"], rows))
    rows = []
    for sl, title, pri, cpx, mvp, dep, st, _, r in UC:
        rows.append('<tr>'
                    f'<td><p><strong>{sl}</strong></p></td>'
                    f'<td><p>{img("UEP-Icon-WC.png", 20, "WC")} Workflow Coordination (WC)</p></td>'
                    f'<td><p>{img(f"WC-UseCase-{sl}.png", 24, "icon")} {esc(title)}</p><p>{loz(STAGES[st][0], STAGE_LOZ[st], True)} {refs(r)}</p></td>'
                    f'<td><p>{loz(pri, PRI[pri])}</p></td>'
                    f'<td><p>{loz(cpx, CPX[cpx], True)}</p></td>'
                    f'<td><p>{loz(mvp, MVP[mvp])}</p></td>'
                    f'<td><p>{dep_cell(dep)}</p></td>'
                    f'<td><p>{note(sl)}</p></td></tr>')
    o.append(table([60, 150, 330, 110, 100, 90, 220, 330],
                   ["Sl. No#", "Module Name", "Use Case Title", "Priority", "Complexity", "Needed for MVP", "Dependency", "Notes"], rows, 'full-width'))
    o.append(f'<h3><strong><span style="color: {BLUE};">Requirement coverage</span></strong></h3>')
    rows = []
    for name, rng, titles in REQ_GROUPS:
        a, b = [int(x) for x in re.findall(r'0(\d\d)', rng)]
        rids = [f'WC-REQ-{i:03d}' for i in range(a, b + 1)]
        reqcell = ' '.join(loz(r, 'Blue', True) for r in rids)
        detail = '<ul>' + ''.join(f'<li><p><strong>{r}</strong>: {esc(t)}</p></li>' for r, t in zip(rids, titles)) + '</ul>'
        ids = [u for u in UC if any(r in u[8] for r in rids)]
        ic = ' '.join(img(f'WC-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{esc(name)}</p>{expand("Requirement titles", detail)}</td><td><p>{reqcell}</p></td><td><p>{ic} {", ".join(str(u[0]) for u in ids)}</p></td></tr>')
    o.append(table([330, 330, 330], ["Requirement group", "Requirements", "Use cases"], rows))
    o.append(h2('WC-UseCase-Workflow.png', '2. Workflow Coordination: Proposed Workflow'))
    o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="Workflow Coordination proposed workflow (animated)"><ri:attachment ri:filename="WC_TO_BE_Workflow_animated.svg" /></ac:image>')
    o.append('<p style="text-align: center;"><em>Figure WC-1: Workflow Coordination, proposed workflow (animated: stages appear in order and the amber marker traces the path from trigger to completion and handoff)</em></p>')
    o.append(expand("Static version of Figure WC-1 (for slides and print)",
                    '<ac:image ac:align="center" ac:layout="full-width" ac:alt="Workflow Coordination proposed workflow"><ri:attachment ri:filename="WC-TO-BE-Workflow.png" /></ac:image>'))
    steps = [
        ("Triggers", "Inputs", "Work starts or moves when something arrives: an invitation or proposal, a submission or revision, a readiness status from GR, integrity results from IA, a routing instruction from TR, or reviewer lists from RD. WC acts on these; it does not make the decisions behind them."),
        ("Configuration and Change", "1 to 2", "Shared ACS processes run with approved differences by journal, manuscript type, publication component, editorial structure and review model, without separate workflow copies, and an action is held when rules conflict (1). When rules, configurations or providers change, work in progress continues, transitions at an approved point or is flagged for intervention, keeping valid completed work (2)."),
        ("Invited Work and Proposals", "3 to 4", "Before any formal submission, WC issues invitations for invited and commissioned content and special issues, tracking acceptance, commitments, deadlines and reminders (3). Proposals and their editorial review are tracked, and approved ones become submissions with their invited status and relationships kept (4)."),
        ("Task Orchestration", "5 to 8", "Tasks start as soon as their prerequisites are met and run concurrently where policy allows, recognizing approvals already recorded (5). GR and IA results are acted on by state, without reassessment, and confirmed holds stay in force (6). Internal and external services are requested and monitored, with results linked to the right version (7), and only complete, current results count, with valid ones reused (8)."),
        ("Ownership and Handoffs", "9 to 11", "In parallel, every authorized user sees the current status, next action, owner, deadlines and blocked or overdue work within their permissions (9). Handoffs carry the reason, expected action, deadline and version, and stay pending until acknowledged (10). JOAs and staff can act on behalf of editorial roles, traceably and without changing editorial authority (11)."),
        ("Reviewers and Communications", "12 to 15", "Reviewer invitations go out manually or by rule, with review before sending and full status tracking (12). WC keeps an accurate count of accepted, active and completed reviews and invites approved alternates when declines or expiries reach the threshold (13); who to invite stays with RD and the editor. Deadlines, extensions and reminders apply without duplicates (14), and templated communications are reviewed, sent, suppressed and tracked under the rules (15)."),
        ("Decision", "What does the work need next?", "A correction or an authorized move goes to Returns and Transfers. An authorized withdrawal or final decision goes to Completion. WC carries out the decision; it does not make it."),
        ("Returns and Transfers", "16 to 17", "Work is returned for correction, administrative return or revision and resumes on the right version, repeating only affected tasks and never switching active reviews silently (16). TR routing instructions move the manuscript between editors, teams, journals and services, reusing permissions and completed work with no forced resubmission (17). Work then goes back to orchestration."),
        ("Completion and Downstream Handoff", "18 to 19", "Tasks close after a withdrawal or final decision, with requests and reminders stopped and the record kept (18). Accepted or otherwise concluded work is handed to production and downstream services and receipt is tracked, separately from the editorial decision (19). SIC keeps the authoritative record, editors and staff see the outcome in their workspace, and OI receives the event record."),
        ("Exceptions and Recovery", "20 to 22", "Across every stage, overdue, unassigned, misrouted or blocked work is sent to whoever can resolve it, without duplicate alerts (20). Process errors are corrected from a valid point with downstream effects identified, and reversing a decision, routing outcome or protected hold needs the responsible authority (21). Bypassing a mandatory condition or a significant recovery needs recorded approval (22)."),
        ("Record, Support and Transition", "23 to 25", "WC keeps a traceable record of significant events, separating human, delegated and automated actions, linked to the manuscript history and available to OI (23). Administrators and support staff get permissioned, audited tools to manage configuration and repair workflow state (24). Status, tasks, deadlines, communications and history stay continuous while journals move from existing ACS systems in phases, with ACS single sign-on (25)."),
    ]
    LZ = {"Triggers": "Grey", "Configuration and Change": "Grey", "Invited Work and Proposals": "Blue", "Task Orchestration": "Blue",
          "Ownership and Handoffs": "Green", "Reviewers and Communications": "Yellow", "Decision": "Grey", "Returns and Transfers": "Red",
          "Completion and Downstream Handoff": "Green", "Exceptions and Recovery": "Red", "Record, Support and Transition": "Purple"}
    rows = [f'<tr><td><p>{loz(a, LZ[a])}</p></td><td><p><strong>{b}</strong></p></td><td><p>{esc(c)}</p></td></tr>' for a, b, c in steps]
    o.append(table([200, 150, 850], ["Stage", "Use cases", "What happens"], rows, 'full-width'))
    return ''.join(o)

if __name__ == '__main__':
    s = build()
    open('storage.xml', 'w').write(s)
    print(len(s))
