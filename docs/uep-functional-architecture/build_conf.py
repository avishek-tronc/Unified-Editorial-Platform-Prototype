"""Confluence storage body for 'Unified Editorial Platform: Overall Functional Architecture' (page 3589373993).
Writes storage.xml. Attachments: UEP-FA1/2/3 PNGs, UEP-Icon-<CODE>.png, UEP-FA-Persona-<KEY>.png."""
from content import MOD, ORDER, CAP, PERSONA, EXPERIENCE, SERVICES, INTEGRATIONS, FOUND
from build_capmap import rng

ALL = 'Editorial Strategy - All Modules (Use Cases)'
PAGES = {
    'GR': '1. Guidance and Readiness [GR] - Prioritized Use Cases',
    'SIC': '2. Structured Information & Continuity [SIC] - Prioritized Use Cases',
    'IA': '3. Integrity Assurance [IA] - Prioritized Use Cases',
    'TR': '4. Triage and Routing [TR] - Prioritized Use Cases',
    'RD': '5. Reviewer Discovery [RD] - Prioritized Use Cases',
    'CW': '6. Contextual Workspaces [CW] - Prioritized Use Cases',
    'WC': '7. Workflow Coordination [WC] - Prioritized Use Cases',
    'OI': '8. Operational Intelligence [OI] - Prioritized Use Cases',
}


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def img(fn, h, alt):
    return f'<ac:image ac:height="{h}" ac:alt="{esc(alt)}"><ri:attachment ri:filename="{fn}" /></ac:image>'


def link(title, text):
    return (f'<ac:link><ri:page ri:content-title="{esc(title)}" ri:space-key="GTS" />'
            f'<ac:plain-text-link-body><![CDATA[{text}]]></ac:plain-text-link-body></ac:link>')


def table(cols, hdr, rows):
    return ('<table data-layout="full-width"><colgroup>' + ''.join(f'<col style="width: {c}.0px;" />' for c in cols) + '</colgroup><tbody>'
            + '<tr>' + ''.join(f'<th><p><strong>{h}</strong></p></th>' for h in hdr) + '</tr>'
            + ''.join('<tr>' + ''.join(f'<td><p>{c}</p></td>' for c in r) + '</tr>' for r in rows) + '</tbody></table>')


def figure(fn, alt, cap):
    return (f'<ac:image ac:align="center" ac:layout="full-width" ac:alt="{esc(alt)}"><ri:attachment ri:filename="{fn}" /></ac:image>'
            f'<p style="text-align: center;"><em>{cap}</em></p>')


def hexrgb(h):
    h = h.lstrip('#'); return f'rgb({int(h[0:2],16)},{int(h[2:4],16)},{int(h[4:6],16)})'


def col(t, h, bold=True):
    s = f'<span style="color: {hexrgb(h)};">{t}</span>'
    return f'<strong>{s}</strong>' if bold else s


mods = lambda ms: '<br />'.join(f'{img(f"UEP-Icon-{m}.png", 20, m)} {m}' for m in ms)
uc = lambda s: f'UEP-UC {s}'

o = []
o.append('<p><strong>Index</strong></p><ac:structured-macro ac:name="toc"><ac:parameter ac:name="maxLevel">2</ac:parameter></ac:structured-macro>')

# ---------- 1
o.append('<h1>1. Background and Objective</h1>')
o.append('<p>ACS journals run editorial work across many tools and journal-specific processes. Authors meet overlapping instructions and late '
         'readiness surprises; Editors rebuild manuscript context by hand, rely on informal knowledge of expertise and raw assignment counts, '
         'and work inside a fixed hierarchy and a reject, transfer-offer and resubmission model; integrity concerns surface late and are handled '
         'outside the manuscript record; reviewer discovery leans on personal networks; and no one sees the end-to-end flow, so backlog and '
         'capacity problems are found after the fact.</p>')
o.append('<p>The objective of the Unified Editorial Platform (UEP) is one configurable platform that carries a manuscript from preparation '
         'to production as a single persistent record, with guidance and readiness up front, integrity assurance built in, explainable '
         'triage, routing and reviewer discovery, role-appropriate workspaces, coordinated workflow and end-to-end operational intelligence. '
         'Automation and AI recommend, check and coordinate; scientific and editorial judgment stays with authorized people, and every '
         'automated action is identifiable, explainable and audited.</p>')
o.append(f'<p>In scope are the eight UEP modules and their 126 consolidated use cases (UEP-UC-1 to UEP-UC-126) on {link(ALL, ALL)}, '
         'which merges the 202 use cases of the eight module pages. Out of scope here are architecture, APIs, hosting and model selection '
         '(Technical Solution Architecture) and post-acceptance production itself, which UEP hands off to.</p>')
o.append(table([60, 290, 80, 560, 150, 300], ['', 'Module', 'Code', 'What it covers', 'Use cases', 'Module page'],
               [[img(f'UEP-Icon-{m}.png', 32, m), f'<strong>{MOD[m][0]}</strong>', m, MOD[m][4],
                 f'{uc(f"{MOD[m][3][0]}-{MOD[m][3][1]}")}<br />({MOD[m][3][1]-MOD[m][3][0]+1} use cases)', link(PAGES[m], f'{m} Prioritized Use Cases')]
                for m in ORDER]))

# ---------- 2
o.append('<h1>2. High Level Functional Architecture</h1>')
o.append('<p>The UEP functional architecture has five layers. Ten personas work through seven role-specific workspaces. The eight capability '
         'modules deliver the 126 use cases, grouped into 48 business capabilities (six per module). They run on shared platform services, '
         'with the manuscript lifecycle record at the centre, and connect to authoring channels, registries, integrity providers, content and '
         'expertise sources, existing ACS systems during transition, and production.</p>')
o.append('<h2>2.1 Functional architecture view</h2>')
o.append(figure('UEP-FA1-Functional-Architecture.png', 'UEP high-level functional architecture',
                'Figure 1. UEP high-level functional architecture (UEP-UC numbers grouped into business capabilities per module)'))
o.append(table([250, 560, 470], ['Layer', 'Components', 'Responsibility'], [
    ['<strong>Personas</strong>', ', '.join(PERSONA[k][0] for k in PERSONA),
     'Hold editorial responsibilities and decision rights. One person may hold several roles; journals configure who holds which.'],
    ['<strong>Experience layer</strong>', '; '.join(n for n, _ in EXPERIENCE),
     'Role-specific workspaces. Each shows only the manuscripts, context, history and actions that persona is permitted to see.'],
    ['<strong>UEP capability modules</strong>', '<br />'.join(f'{img(f"UEP-Icon-{m}.png", 20, m)} {MOD[m][0]} ({uc(f"{MOD[m][3][0]}-{MOD[m][3][1]}")})' for m in ORDER),
     'The 126 use cases, each owned by one module. Modules exchange work through the shared record and workflow, not point-to-point copies.'],
    ['<strong>Shared platform services</strong>', '; '.join(n for n, _ in SERVICES),
     'One persistent manuscript record, configurable states and rules, explainable AI and recommendations, access control, an immutable event history, templated communications and provider adapters.'],
    ['<strong>Integrations</strong>', '<br />'.join(f'{k.title()}: {n}' for k, n, _ in INTEGRATIONS),
     'UEP consumes reference data and provider results without handing decisions to them, keeps running alongside existing ACS systems during transition, and hands accepted work downstream.'],
]))

# ---------- 3
o.append('<h1>3. Personas in Scope</h1>')
o.append('<p>Ten personas take part. Journals configure who holds each role, and one person can hold several (for example an Editor-in-Chief '
         'who also handles manuscripts). The UEP Platform is listed as a persona because it acts in the flow, but it is always identifiable as '
         'automated and never takes a scientific or editorial decision.</p>')
o.append(table([290, 520, 220, 150, 250], ['Persona', 'Role in UEP', 'Workspace', 'Modules', 'Key use cases (UEP-UC)'],
               [[f'{img(f"UEP-FA-Persona-{k}.png", 28, p[0])} <strong>{p[0]}</strong><br /><em>{p[1]}</em>', p[4], p[5], mods(p[6]), p[7]]
                for k, p in PERSONA.items()]))

# ---------- 4
FL = {'happy': '#16A34A', 'hold': '#B45309', 'transfer': '#2563EB', 'rev': '#0891B2', 'exc': '#DC2626', 'repl': '#7C3AED', 'cfg': '#64748B'}
o.append('<h1>4. End to End Workflow (Swimlane diagram)</h1>')
o.append('<p>Figure 2 follows one manuscript across eight persona lanes, from preparation to production. Each step carries the UEP-UC numbers '
         'it delivers (dark badge) and the modules that support it (coloured chips). The flows are colour-coded: '
         f'{col("Happy path", FL["happy"])} in green, {col("Integrity hold", FL["hold"])} in brown, {col("Transfer", FL["transfer"])} in blue, '
         f'{col("Correction and revision", FL["rev"])} in cyan, {col("Exception handling", FL["exc"])} in red, {col("Reviewer replenishment", FL["repl"])} '
         f'in purple and {col("Configuration", FL["cfg"])} in grey. Dashed lines are loops or returns. The band at the bottom shows what runs across every step.</p>')
o.append(figure('UEP-FA2-Swimlane-Flow.png', 'UEP end-to-end swimlane flow',
                'Figure 2. UEP end-to-end swimlane by persona, colour-coded by flow (badges show UEP-UC numbers, chips show modules)'))
flows = [
    ('happy', 'Happy path', 'The Administrator has configured journals, readiness rules, integrity checks, roles and process models (UEP-UC 1, 26, 50, 61, 94). '
     'The Author prepares with only the guidance that applies now and gets pre-submission feedback (2, 3, 78). Readiness checks explain each finding (4-6); '
     'a ready submission becomes one persistent manuscript record (13-15) and is screened for integrity (31, 34, 35, 37, 39). A clear manuscript enters a '
     'prioritized queue with decision-ready context (51-53), and the Editorial Office assigns the Handling Editor from explained recommendations that respect '
     'COI and real capacity (54, 39, 118). On "send to review", UEP discovers, verifies and ranks reviewers (63, 67, 70), the Editor selects primary and '
     'alternate reviewers (71, 72), and invitations, deadlines and reminders run by rule (102, 103). Reviewers report in their workspace (77, 86, 87); the '
     'Editor weighs reports and evidence and decides (83, 84); the decision is sent from templates and open tasks close (104, 107); an accepted manuscript is '
     'handed to production with its authoritative content, metadata and history (108, 21).'),
    ('rev', 'Correction and revision', 'If a readiness check blocks progress, the Author fixes only the flagged items and reuses stored information, and only the affected '
     'checks rerun (7, 8). On a revise decision the Author responds and submits the revision (90); work resumes on the right version and only what changed is '
     'reassessed (105, 18), with re-review if needed.'),
    ('hold', 'Integrity hold', 'If screening raises a concern, the manuscript is quarantined before Editors see it and the PIO reviews one consolidated, '
     'evidence-linked report (41, 43, 44). The PIO releases it to triage, or rejects or escalates to integrity, legal or compliance owners (47). '
     'Restricted Accept lets review continue while acceptance is blocked (42).'),
    ('transfer', 'Transfer', 'At the initial decision the Editor can route the manuscript to a better-fit ACS journal within the Author\'s stated intent and '
     'authorization (56-58). The receiving editor takes over with the same identity, record and history (20) and keeps full editorial authority (59); '
     'triage continues at the destination.'),
    ('exc', 'Exception handling', 'UEP detects overdue, unassigned, misrouted or blocked work and notifies whoever can resolve it (109). The Editorial Office '
     'corrects the error from a valid point without unsubmission, or reassigns with full context and history (110, 55).'),
    ('repl', 'Reviewer replenishment', 'When a reviewer declines, does not respond or becomes ineligible, UEP reassesses candidates and invites the next approved '
     'alternate (73).'),
]
for k, n, t in flows:
    o.append(f'<p>{col(n + ".", FL[k])} {t}</p>')
o.append('<p>Closed outcomes are desk reject at the initial decision, reject at the editorial decision, and reject or escalation after PIO review; '
         'withdrawal can happen at any point and closes open tasks the same way (107). Across all steps, the manuscript record and lifecycle history '
         '(15, 16, 20, 21), re-screening on change and post-publication review (31, 48), orchestration and handoffs (97-101, 109) and operational '
         'intelligence for the Analyst (113-126) apply.</p>')

# ---------- 5
o.append('<h1>5. Overall Functional Capability Mapping</h1>')
o.append('<p>The capability map organizes UEP into 48 business capabilities, six per module, each built from the use cases on '
         f'{link(ALL, "the All Modules page")}, on top of nine groups of shared foundational capabilities. It follows the structure of the '
         'Triage &amp; Routing capability map, extended to all eight modules. Every one of the 126 use cases maps to exactly one business capability.</p>')
o.append('<h2>5.1 Capability map</h2>')
o.append(figure('UEP-FA3-Capability-Map.png', 'UEP functional capability map',
                'Figure 3. UEP functional capability map (badges show the UEP-UC numbers each capability delivers)'))
o.append('<h2>5.2 Use case to capability mapping</h2>')
rows = []
for m in ORDER:
    for i, (cn, ucs, fnd) in enumerate(CAP[m]):
        rows.append([f'{img(f"UEP-Icon-{m}.png", 20, m)} {m}' if True else '', f'<strong>{cn}</strong>', uc(rng(ucs)), fnd])
o.append(table([110, 330, 200, 640], ['Module', 'Business capability', 'Use cases', 'Foundational capabilities used'], rows))
o.append(table([200, 1080], ['Foundational group', 'Capabilities'], [[f'<strong>{g}</strong>', ', '.join(it)] for g, _, it in FOUND]))
o.append(f'<p><em>Source: {link(ALL, ALL)} (v9, 12 Dec 2026), which consolidates the eight module "Prioritized Use Cases" pages. '
         'Pattern: 4.1 [TR] Triage and Routing - Overall Functional Architecture. Generated 15 Dec 2026.</em></p>')

open('storage.xml', 'w').write(''.join(o))
print(len(''.join(o)))
