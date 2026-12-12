"""Storage-format body for 'Editorial Strategy - All Modules (Use Cases)' (page 3533275158), 12 Dec 2026.
Attachments: UEP-Icon-<CODE>.png (already on the page), UEP-UC-<n>.png (icons/), UEP_Overall_Functional_Workflow_animated.svg
and UEP-Overall-Functional-Workflow.png."""
import uuid, re
from derive import rows, CODES, SRC
from consolidated import MODULES

PRI = {"Must Have": "Red", "Should Have": "Yellow", "Could Have": "Blue", "Nice to Have": "Grey"}
CPX = {"High": "Red", "Medium": "Yellow", "Low": "Green"}
MVP = {"YES": "Green", "NO": "Grey"}
BLUE = 'rgb(0,82,204)'
SITE = 'https://acsit.atlassian.net/wiki/x/'
esc = lambda t: t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
MOD = {m[0]: m for m in MODULES}


def loz(title, colour, subtle=False):
    sub = '<ac:parameter ac:name="subtle">true</ac:parameter>' if subtle else ''
    return (f'<ac:structured-macro ac:name="status" ac:schema-version="1" ac:macro-id="{uuid.uuid4()}">{sub}'
            f'<ac:parameter ac:name="colour">{colour}</ac:parameter><ac:parameter ac:name="title">{esc(title)}</ac:parameter></ac:structured-macro>')


def img(fn, h, alt=''):
    return f'<ac:image ac:height="{h}" ac:alt="{alt}"><ri:attachment ri:filename="{fn}" /></ac:image>'


def link(m, text=None):
    return f'<a href="{SITE}{MOD[m][3]}">{esc(text or MOD[m][1] + " - Prioritized Use Cases")}</a>'


def dep_cell(dep):
    codes = sorted([m for m in CODES if re.search(rf'\b{m}\b', dep)], key=lambda m: re.search(rf'\b{m}\b', dep).start())
    icons = ' '.join(img(f'UEP-Icon-{m}.png', 18, m) for m in codes)
    return (icons + ' ' if icons else '') + esc(dep)


def covers(r):
    by = {}
    for m, n in r['cov']:
        by.setdefault(m, []).append(n)
    out = []
    for m in sorted(by, key=lambda m: (m != r['mod'], CODES.index(m))):
        out.append(loz(f'{m} {", ".join(map(str, by[m]))}', 'Blue' if m == r['mod'] else 'Purple', m == r['mod']))
    if r['prop']:
        out.append(loz('Proposed rating', 'Yellow', True))
    return ' '.join(out)


def table(cols, hdr, body, layout='default'):
    return (f'<table data-layout="{layout}"><colgroup>' + ''.join(f'<col style="width: {c}.0px;" />' for c in cols) + '</colgroup><tbody>'
            + '<tr>' + ''.join(f'<th><p><strong>{h}</strong></p></th>' for h in hdr) + '</tr>' + ''.join(body) + '</tbody></table>')


def h2(icon, text):
    return f'<h2>{img(icon, 36, "icon")} <strong><span style="color: {BLUE};">{esc(text)}</span></strong></h2>'


def expand(title, body):
    return (f'<ac:structured-macro ac:name="expand" ac:schema-version="1" ac:macro-id="{uuid.uuid4()}">'
            f'<ac:parameter ac:name="title">{esc(title)}</ac:parameter><ac:rich-text-body>{body}</ac:rich-text-body></ac:structured-macro>')


def build():
    R = rows()
    o = []
    o.append('<p>Use cases in scope for all 8 Editorial Strategy modules, consolidated on 12 Dec 2026 from the eight module '
             '<em>Prioritized Use Cases</em> pages. The <strong>202</strong> module use cases are merged into <strong>'
             f'{len(R)}</strong> rows here: duplicates and overlapping use cases are combined, within a module and across modules. '
             'The <strong>Covers</strong> column lists the module page use cases each row covers (blue: same module, purple: merged in from another module), '
             'so every module use case appears exactly once on this page.</p>')
    o.append('<p><em>Ratings: a merged row takes the highest Priority and Complexity of the use cases it covers, and is needed for MVP if any of them is. '
             'A yellow <strong>Proposed rating</strong> lozenge means at least one covered use case has a rating that is a proposal for review, not yet confirmed by the module owner: '
             'all Contextual Workspaces and Workflow Coordination use cases (these modules were TBD here before), and the new rows on the GR, SIC, IA, RD and OI pages.</em></p>')

    # summary
    body = []
    for m, name, pid, short, _ in MODULES:
        mr = [r for r in R if r['mod'] == m]
        np = sum(1 for r in mr if r['prop'])
        status = loz('All proposed', 'Yellow') if np == len(mr) else (loz(f'{np} proposed', 'Yellow', True) if np else loz('From module page', 'Green', True))
        rng = f'{mr[0]["sl"]} to {mr[-1]["sl"]}'
        body.append(f'<tr><td><p>{img(f"UEP-Icon-{m}.png", 24, m)} <strong>{CODES.index(m) + 1}. {esc(name)} ({m})</strong></p></td>'
                    f'<td><p>{link(m, f"{len(SRC[m])} use cases")}</p></td><td><p><strong>{len(mr)}</strong> (Sl. No# {rng})</p></td>'
                    f'<td><p>{sum(r["mvp"] == "YES" for r in mr)}</p></td><td><p>{sum(r["pri"] == "Must Have" for r in mr)}</p></td>'
                    f'<td><p>{status}</p></td></tr>')
    body.append(f'<tr><td><p><strong>Total</strong></p></td><td><p><strong>202</strong></p></td><td><p><strong>{len(R)}</strong></p></td>'
                f'<td><p><strong>{sum(r["mvp"] == "YES" for r in R)}</strong></p></td><td><p><strong>{sum(r["pri"] == "Must Have" for r in R)}</strong></p></td><td><p /></td></tr>')
    o.append(f'<h3><strong><span style="color: {BLUE};">Summary by module</span></strong></h3>')
    o.append(table([330, 170, 200, 130, 120, 220], ["Module", "Module page", "Consolidated use cases", "Needed for MVP", "Must Have", "Ratings"], body, 'full-width'))

    # module sections
    for m, name, pid, short, _ in MODULES:
        mr = [r for r in R if r['mod'] == m]
        o.append(h2(f'UEP-Icon-{m}.png', f'{CODES.index(m) + 1}. {name}'))
        merged_in = sorted({f'{x} {n}' for r in mr for x, n in r['cov'] if x != m})
        moved = [(n, r['sl'], r['mod']) for r in R if r['mod'] != m for x, n in r['cov'] if x == m]
        txt = (f'{len(mr)} use cases, {sum(r["mvp"] == "YES" for r in mr)} needed for MVP. Source: {link(m)} '
               f'({len(SRC[m])} use cases).')
        if moved:
            txt += ' Merged into other modules\' rows: ' + ', '.join(f'{m} {n} (row {sl}, {om})' for n, sl, om in sorted(moved)) + '.'
        o.append(f'<p>{txt}</p>')
        body = []
        for r in mr:
            body.append('<tr>'
                        f'<td><p><strong>{r["sl"]}</strong></p></td>'
                        f'<td><p>{img(f"UEP-Icon-{m}.png", 20, m)} {esc(name)} ({m})</p></td>'
                        f'<td><p>{img(f"UEP-UC-{r["sl"]}.png", 24, "icon")} {esc(r["title"])}</p></td>'
                        f'<td><p>{loz(r["pri"], PRI[r["pri"]])}</p></td>'
                        f'<td><p>{loz(r["cpx"], CPX[r["cpx"]], True)}</p></td>'
                        f'<td><p>{loz(r["mvp"], MVP[r["mvp"]])}</p></td>'
                        f'<td><p>{dep_cell(r["dep"])}</p></td>'
                        f'<td><p>{covers(r)}</p></td>'
                        '<td><p /></td></tr>')
        o.append(table([60, 150, 380, 110, 100, 90, 220, 150, 220],
                       ["Sl. No#", "Module Name", "Use Case Title", "Priority", "Complexity", "Needed for MVP", "Dependency", "Covers (module page UCs)", "Notes"],
                       body, 'full-width'))

    # cross-module merges
    o.append(h2('UEP-Icon-WC.png', 'Cross-module merges'))
    o.append('<p>Where two modules described the same capability, one row now holds it, under the module that owns the outcome. '
             'The other module keeps the dependency. Within-module merges are shown in the Covers column of each table.</p>')
    body = []
    for r in R:
        if not r['cross']:
            continue
        frm = ', '.join(f'{x} {n}' for x, n in r['cov'] if x != r['mod'])
        icons = ' '.join(img(f'UEP-Icon-{x}.png', 18, x) for x in r['cross'])
        body.append(f'<tr><td><p><strong>{r["sl"]}</strong></p></td><td><p>{img(f"UEP-UC-{r["sl"]}.png", 22, "icon")} {esc(r["title"])}</p></td>'
                    f'<td><p>{img(f"UEP-Icon-{r["mod"]}.png", 18, r["mod"])} {r["mod"]}</p></td><td><p>{icons} {frm}</p></td></tr>')
    o.append(table([70, 620, 130, 250], ["Sl. No#", "Consolidated use case", "Owner", "Merged in from"], body, 'full-width'))

    # workflow
    o.append(h2('UEP-Icon-OI.png', 'Overall functional workflow (all modules)'))
    o.append('<ac:image ac:align="center" ac:layout="full-width" ac:alt="Overall functional workflow across the 8 modules (animated)">'
             '<ri:attachment ri:filename="UEP_Overall_Functional_Workflow_animated.svg" /></ac:image>')
    o.append('<p style="text-align: center;"><em>Figure ALL-1: Overall functional workflow across the 8 modules (animated: stages appear in order '
             'and the amber marker traces one manuscript from preparation to the editorial decision). Numbers in brackets are the Sl. No# above.</em></p>')
    o.append(expand('Static version of Figure ALL-1 (for slides and print)',
                    '<ac:image ac:align="center" ac:layout="full-width" ac:alt="Overall functional workflow across the 8 modules">'
                    '<ri:attachment ri:filename="UEP-Overall-Functional-Workflow.png" /></ac:image>'))
    steps = [
        ("CW", "Participant workspaces", "75 to 93", "Every participant (Author, Editor and editorial office, Reviewer, PIO, staff, analyst) works in one role-appropriate workspace that shows what the other modules own, with tasks, status and next actions in one place."),
        ("GR", "Prepare and get ready", "1 to 12", "The Author starts a submission or accepts an invitation (96). GR shows only the expectations that apply now, checks files, data and metadata, explains each finding and lets the Author correct or contest it, then publishes a readiness status for Editors (11). The destination preference and routing authorization are captured for TR (56)."),
        ("IA", "Screen integrity", "25 to 49", "On submission and at later lifecycle events IA screens similarity, images, data, references, AI use, identity, COI, sanctions and paper-mill signals (31 to 40). A concern sends the manuscript to quarantine and PIO review (41 to 47); PIO releases it to the journal or Publisher Rejects."),
        ("TR", "Triage and assign editor", "50 to 60", "Editors work a prioritised queue with decision-ready context (51 to 53) and assign or reassign an editor with full context (54, 55). COI and workload constraints come from IA (39) and OI (118). If the journal is not the right one, TR suggests destinations and routes the transfer (57, 58); SIC carries identity and context (20) and the receiving journal triages it with its own authority (59)."),
        ("RD", "Discover and select reviewers", "61 to 74", "RD builds manuscript context, finds and verifies candidates, keeps eligibility, workload and suitability separate, and ranks and explains recommendations (62 to 70). The Editor selects primary and alternate reviewers (71, 72)."),
        ("WC", "Invite and run review", "94 to 112", "WC sends invitations, applies deadlines and reminders and tracks every invitation (102, 103). Declines trigger replenishment from RD alternates (73). Throughout the flow WC starts tasks when prerequisites are met, hands work over, requests services, returns work, executes routing and recovers from errors."),
        ("CW", "Review and evaluate", "83 to 88", "Reviewers prepare reports in their assignment view under the journal's peer review model (86, 87); Editors consult colleagues and review evaluations and evidence in one place before deciding (83, 84)."),
        ("WC", "Editorial decision and outcomes", "90, 105 to 108", "Accept: WC hands the work and its authoritative data to production (108). Revise: the Author revises (90) and GR reassesses only what changed (8). Reject or withdraw: WC closes tasks and keeps the record (107). Transfer: back to TR routing."),
        ("SIC", "One authoritative record", "13 to 24", "Underneath every step, SIC holds structured content, identity, versions, changes, provenance and one lifecycle history that every module writes to (16), and serves it to modules and production."),
        ("OI", "Learn and improve", "113 to 126", "OI turns events from all modules into flow, risk, capacity, funnel and automation insight, compares journals and configurations, and runs controlled evaluations; signals go to the owner through WC."),
    ]
    body = [f'<tr><td><p>{img(f"UEP-Icon-{m}.png", 20, m)} {loz(m, "Blue", True)}</p></td><td><p><strong>{esc(a)}</strong></p></td>'
            f'<td><p>{b}</p></td><td><p>{esc(c)}</p></td></tr>' for m, a, b, c in steps]
    o.append(table([110, 220, 130, 760], ["Module", "Step", "Use cases", "What happens"], body, 'full-width'))
    return ''.join(o)


if __name__ == '__main__':
    s = build()
    open('storage.xml', 'w').write(s)
    print(len(s))
