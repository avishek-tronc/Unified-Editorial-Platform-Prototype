"""Storage-format body for '1. Guidance and Readiness [GR] - Prioritized Use Cases' (page 3579281410).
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


def build():
    o = [h2('UEP-Icon-GR.png', '1. Prioritized GR use cases')]
    blurbs = {"SET": "Readiness rules configured once for journals, manuscript types, collections, publication models and entry routes",
              "CTX": "Only the expectations that apply now, one coherent instruction, and feedback early enough to prevent rework",
              "ASM": "Completeness, technical and metadata readiness, proportionate to the next activity",
              "FBK": "Findings that say what, why and how to fix, which the Author can challenge, with low-value noise suppressed",
              "COR": "Focused correction, reuse of trusted information and reassessment of only what changed",
              "DST": "Plausible ACS destinations with evidence and limits, and Author intent passed to TR",
              "POL": "Policy made actionable, external determinations used without re-adjudication, no proxy attributes",
              "STS": "A reusable readiness status that each role sees only as far as it needs",
              "EVD": "Evidence on rework and destination guidance for OI, and safe controlled evaluation"}
    rows = []
    for k, (lab, _) in STAGES.items():
        ids = [u for u in UC if u[6] == k]
        ic = ' '.join(img(f'GR-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{loz(lab, STAGE_LOZ[k])}</p></td><td><p>{ic}</p><p>{", ".join(str(u[0]) for u in ids)}</p></td><td><p>{blurbs[k]}</p></td></tr>')
    o.append(table([210, 300, 420], ["Stage", "Use cases", "What it covers"], rows))
    rows = []
    for sl, title, pri, cpx, mvp, dep, st, _, r in UC:
        rows.append('<tr>'
                    f'<td><p><strong>{sl}</strong></p></td>'
                    f'<td><p>{img("UEP-Icon-GR.png", 20, "GR")} Guidance &amp; Readiness (GR)</p></td>'
                    f'<td><p>{img(f"GR-UseCase-{sl}.png", 24, "icon")} {esc(title)}</p><p>{loz(STAGES[st][0], STAGE_LOZ[st], True)} {refs(r)}</p></td>'
                    f'<td><p>{loz(pri, PRI[pri])}</p></td>'
                    f'<td><p>{loz(cpx, CPX[cpx], True)}</p></td>'
                    f'<td><p>{loz(mvp, MVP[mvp])}</p></td>'
                    f'<td><p>{dep_cell(dep)}</p></td>'
                    '<td><p /></td></tr>')
    o.append(table([60, 150, 330, 110, 100, 90, 220, 330],
                   ["Sl. No#", "Module Name", "Use Case Title", "Priority", "Complexity", "Needed for MVP", "Dependency", "Notes"], rows, 'full-width'))
    o.append(f'<h3><strong><span style="color: {BLUE};">Requirement coverage</span></strong></h3>')
    rows = []
    for name, rng, titles in REQ_GROUPS:
        a, b = [int(x) for x in re.findall(r'0(\d\d)', rng)]
        rids = [f'GR-REQ-{i:03d}' for i in range(a, b + 1)]
        reqcell = ' '.join(loz(r, 'Blue', True) for r in rids)
        detail = '<ul>' + ''.join(f'<li><p><strong>{r}</strong>: {esc(t)}</p></li>' for r, t in zip(rids, titles)) + '</ul>'
        ids = [u for u in UC if any(r in u[8] for r in rids)]
        ic = ' '.join(img(f'GR-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{esc(name)}</p>{expand("Requirement titles", detail)}</td><td><p>{reqcell}</p></td><td><p>{ic} {", ".join(str(u[0]) for u in ids)}</p></td></tr>')
    o.append(table([330, 330, 330], ["Requirement group", "Requirements", "Use cases"], rows))
    o.append(h2('GR-UseCase-Workflow.png', '2. Guidance and Readiness: Proposed Workflow'))
    o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="Guidance and Readiness proposed workflow (animated)"><ri:attachment ri:filename="GR_TO_BE_Workflow_animated.svg" /></ac:image>')
    o.append('<p style="text-align: center;"><em>Figure GR-1: Guidance and Readiness, proposed workflow (animated: stages appear in order and the amber marker traces the path to "ready")</em></p>')
    o.append(expand("Static version of Figure GR-1 (for slides and print)",
                    '<ac:image ac:align="center" ac:layout="full-width" ac:alt="Guidance and Readiness proposed workflow"><ri:attachment ri:filename="GR-TO-BE-Workflow.png" /></ac:image>'))
    steps = [
        ("Author entry", "Inputs", "The Author arrives to prepare, submit or re-enter: new or invited submission, authorized external entry, revision or resubmission, or a transfer in."),
        ("Setup and Configuration", "1", "Readiness rules are configured once for journals, manuscript types, special collections, publication models and entry routes, and become applicable as the Author's intent or destination becomes more specific (1)."),
        ("Context and Timing", "2 to 4", "The Author sees only the expectations that apply now, with ACS-wide, destination, policy-derived and advisory items kept apart (2). Overlapping instructions become one coherent instruction and genuine conflicts go to the owning authority (3). Feedback is available before formal submission, with no journal choice or irreversible step needed (4)."),
        ("Readiness Assessment", "5 to 7", "GR checks that files, figures, references, SI, data, statements and accessibility materials are present and usable (5), matches checks to the next activity so early work is never blocked for production-only items (6), and checks metadata against authoritative sources without creating a second record (7)."),
        ("Policy and Safeguards", "17 to 19", "In parallel, applicable policy is explained in context and marked as policy-derived (17), the readiness impact of integrity, COI or sanctions determinations is shown without re-adjudicating them (18), and personal or proxy attributes are never used as evidence of quality or fit (19)."),
        ("Destination Guidance", "15 to 16", "Also in parallel, the Author can explore plausible ACS destinations with the evidence and limits behind each, or be told that no credible option exists (15). Their preference and any separate routing authorization are kept for TR, without routing or placement (16)."),
        ("Findings and Author Control", "8 to 11", "Each finding states its condition, progression impact and basis (8) and explains what was found, why it matters now and how to fix it (9). The Author can correct, mark a false positive, add evidence, request review or continue past an advisory finding (10), and redundant or low-confidence feedback is suppressed (11)."),
        ("Decision", "Blocking issue still open?", "Yes: the Author corrects it. No: the manuscript is ready for the next activity. Readiness to proceed is not a judgment of scientific merit."),
        ("Correction and Reuse", "12 to 14", "The Author fixes one issue without restarting unrelated work (12), trusted information is reused instead of re-entered (13), and only the findings affected by the change are reassessed, showing what is resolved, open, new or superseded (14). The manuscript then goes back through the checks."),
        ("Readiness Status", "20 to 21", "GR publishes a reusable readiness status (what was assessed, source, when, significance, disposition) (20), visible to each role only as far as it needs (21). TR receives the Author's intent and status, Editors and staff see it in their workspace, Workflow Coordination owns the next action, and SIC keeps the authoritative record."),
        ("Evidence and Learning", "22 to 24", "Across every stage, GR generates evidence on correction loops and rework, including passed versus bypassed checks (22), connects destination guidance with Author choices and later outcomes (23), and supports controlled evaluation without changing policy, standards or Author rights (24). OI owns the analysis."),
    ]
    LZ = {"Author entry": "Grey", "Setup and Configuration": "Grey", "Context and Timing": "Blue", "Readiness Assessment": "Green",
          "Policy and Safeguards": "Purple", "Destination Guidance": "Blue", "Findings and Author Control": "Yellow", "Decision": "Grey",
          "Correction and Reuse": "Red", "Readiness Status": "Green", "Evidence and Learning": "Purple"}
    rows = [f'<tr><td><p>{loz(a, LZ[a])}</p></td><td><p><strong>{b}</strong></p></td><td><p>{esc(c)}</p></td></tr>' for a, b, c in steps]
    o.append(table([200, 150, 850], ["Stage", "Use cases", "What happens"], rows, 'full-width'))
    return ''.join(o)

if __name__ == '__main__':
    s = build()
    open('storage.xml', 'w').write(s)
    print(len(s))
