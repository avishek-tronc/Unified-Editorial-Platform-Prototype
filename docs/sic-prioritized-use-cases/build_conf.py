"""Storage-format body for '2. Structured Information & Continuity [SIC] - Prioritized Use Cases' (page 3579314180).
Mirrors the TR Prioritized Use Cases page (3553230887); icons and the workflow PNG are page attachments."""
import uuid, re
from content import UC, STAGES, STAGE_LOZ, REQ_GROUPS, NEW, SPLIT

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
    o = [h2('UEP-Icon-SIC.png', '1. Prioritized SIC use cases')]
    blurbs = {"FND": "One structured, format-neutral model for content and components, with reusable metadata and persistent identifiers",
              "IDN": "One persistent identity, linked related records and a lifecycle history that other modules attach their actions to",
              "VER": "Component-level versions, the authoritative state for each activity, material changes and controlled corrections",
              "TRF": "Identity, content, history and transfer context carried through journal routing and transfer",
              "SVC": "Authoritative data served to modules and services, results re-linked, and data portable across provider changes",
              "TRU": "Provenance, information kept but hidden where required, confidentiality, transparent automation and human judgment",
              "DWN": "Hand-off to production and configurable lifecycle models on one information model"}
    rows = []
    for k, (lab, _) in STAGES.items():
        ids = [u for u in UC if u[6] == k]
        ic = ' '.join(img(f'SIC-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{loz(lab, STAGE_LOZ[k])}</p></td><td><p>{ic}</p><p>{", ".join(str(u[0]) for u in ids)}</p></td><td><p>{blurbs[k]}</p></td></tr>')
    o.append(table([230, 300, 420], ["Stage", "Use cases", "What it covers"], rows))
    rows = []
    for sl, title, pri, cpx, mvp, dep, st, _, r in UC:
        rows.append('<tr>'
                    f'<td><p><strong>{sl}</strong></p></td>'
                    f'<td><p>{img("UEP-Icon-SIC.png", 20, "SIC")} Structured Information &amp; Continuity (SIC)</p></td>'
                    f'<td><p>{img(f"SIC-UseCase-{sl}.png", 24, "icon")} {esc(title)}</p><p>{loz(STAGES[st][0], STAGE_LOZ[st], True)} {refs(r)}</p></td>'
                    f'<td><p>{loz(pri, PRI[pri])}</p></td>'
                    f'<td><p>{loz(cpx, CPX[cpx], True)}</p></td>'
                    f'<td><p>{loz(mvp, MVP[mvp])}</p></td>'
                    f'<td><p>{dep_cell(dep)}</p></td>'
                    '<td><p /></td></tr>')
    o.append(table([60, 150, 330, 110, 100, 90, 220, 330],
                   ["Sl. No#", "Module Name", "Use Case Title", "Priority", "Complexity", "Needed for MVP", "Dependency", "Notes"], rows, 'full-width'))
    o.append(f'<h3><strong><span style="color: {BLUE};">Requirement coverage</span></strong></h3>')
    rows = []
    for name, a, b in REQ_GROUPS:
        rids = [f'SIC-REQ-{i:03d}' for i in range(a, b + 1)]
        reqcell = ' '.join(loz(r, 'Blue', True) for r in rids)
        ids = [u for u in UC if any(r in u[8] for r in rids)]
        ic = ' '.join(img(f'SIC-UseCase-{u[0]}.png', 22, str(u[0])) for u in ids)
        rows.append(f'<tr><td><p>{esc(name)}</p></td><td><p>{reqcell}</p></td><td><p>{ic} {", ".join(str(u[0]) for u in ids)}</p></td></tr>')
    o.append(table([330, 330, 330], ["Requirement group", "Requirements", "Use cases"], rows))
    o.append(h2('SIC-UseCase-Workflow.png', '2. Structured Information &amp; Continuity: Proposed Workflow'))
    o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="Structured Information and Continuity proposed workflow"><ri:attachment ri:filename="SIC-TO-BE-Workflow.png" /></ac:image>')
    o.append('<p style="text-align: center;"><em>Figure SIC-1: Structured Information &amp; Continuity, proposed workflow</em></p>')
    steps = [
        ("Manuscript inputs", "Inputs", "The submission (content, components and supporting information), revisions, persistent registries such as ORCID and funders, journal routing, and results returned by checks and tools."),
        ("Information Foundation", "1 to 2", "Content and components are held as one structured, related model without prescribing a file format (1), and metadata and persistent identifiers are kept as lifecycle information that is reused rather than re-entered (2)."),
        ("Identity and History", "3 to 5", "The manuscript keeps one persistent identity across versions, journals, providers and systems (3), related records such as revisions, transfers and corrections stay linked (4), and other modules attach their checks, decisions and actions to its lifecycle history (5)."),
        ("Decision", "What happens?", "A new version or correction goes to Versions and Change, an activity or service that needs the information goes to Service and Provider Continuity, and a route or transfer goes to Transfer Continuity."),
        ("Versions and Change", "6 to 9", "Content, metadata and supporting information are versioned at component level (6), each activity knows the authoritative state it acts on (7), material changes are detected and exposed for re-checks and review (8), and corrections are reconciled without losing the superseded value (9). The manuscript returns to Identity and History in its new state."),
        ("Service and Provider Continuity", "12 to 14", "The authoritative information is served to every authorized module and to production (12), what is sent to an internal or external service and what comes back stay linked to the right manuscript and state (13), and data stays portable when a system or provider changes (14)."),
        ("Transfer Continuity", "10 to 11", "Identity, content, metadata, versions and history move with the manuscript to the new journal with no re-entry and no disconnected copy (10), and transfer context such as the reason stays connected for Triage and Routing and Contextual Workspaces to use (11). The manuscript keeps the same identity at the new journal."),
        ("Authorized consumers", "Modules", "GR, IA, TR, RD, CW, WC and OI use the information and own their own decisions, checks and workflows. SIC does not make those decisions."),
        ("Downstream and Configuration", "20 to 21", "Authoritative content, metadata, identifiers and history are handed on to production without re-entry or regeneration (20), and journals, manuscript types and peer-review models vary through configuration on one information model (21)."),
        ("Trust, Access and Automation", "15 to 19", "Across every stage, provenance shows whether information was supplied, sourced, corrected or machine-derived (15), information is preserved even where a participant or service may not see it (16), confidentiality holds across every boundary (17), derived information stays transparent and correctable (18), and humans keep scientific and editorial judgment (19)."),
    ]
    LZ = {"Manuscript inputs": "Grey", "Information Foundation": "Green", "Identity and History": "Blue", "Decision": "Grey",
          "Versions and Change": "Purple", "Service and Provider Continuity": "Blue", "Transfer Continuity": "Yellow",
          "Authorized consumers": "Grey", "Downstream and Configuration": "Green", "Trust, Access and Automation": "Red"}
    rows = [f'<tr><td><p>{loz(a, LZ[a])}</p></td><td><p><strong>{b}</strong></p></td><td><p>{esc(c)}</p></td></tr>' for a, b, c in steps]
    o.append(table([230, 150, 820], ["Stage", "Use cases", "What happens"], rows, 'full-width'))
    return ''.join(o)


if __name__ == '__main__':
    s = build()
    open('storage.xml', 'w').write(s)
    print(len(s))
