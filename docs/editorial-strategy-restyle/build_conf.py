"""Storage XML for the restyled Editorial Strategy page (3509878796), 15 Dec 2026."""
import os
from html import escape as e
B = 'https://acsit.atlassian.net/wiki/spaces/GTS'
HDR = '#DCFCE7'

def img(f, w, alt='', align=None):
    a = f' ac:align="{align}" ac:layout="center"' if align else ''
    return f'<ac:image{a} ac:width="{w}" ac:alt="{e(alt)}"><ri:attachment ri:filename="{f}" /></ac:image>'

def status(t, c):
    return (f'<ac:structured-macro ac:name="status"><ac:parameter ac:name="colour">{c}</ac:parameter>'
            f'<ac:parameter ac:name="title">{e(t)}</ac:parameter></ac:structured-macro>')

def emo(short, code, ch):
    return f'<ac:emoticon ac:name="blue-star" ac:emoji-shortname=":{short}:" ac:emoji-id="{code}" ac:emoji-fallback="{ch}" />'

def link(url, t): return f'<a href="{url}">{e(t)}</a>'
def th(x, w=None): return f'<th data-highlight-colour="{HDR}"><p><strong>{x}</strong></p></th>'

MODS = [  # n, name, code, covers, owner, req page id, req title, UC page id, UC count, lozenge colour
 (1, 'Guidance &amp; Readiness', 'GR', 'Real-time feedback on completeness and technical readiness at submission. Automated journal-fit checks, scope guidance and transfer recommendations.', 'Goodman, Catherine and Blickem, Melissa', 3577708575, '1. Guidance and Readiness [GR]', 3579281410, 24, 'Green'),
 (2, 'Structured Info &amp; Continuity', 'SIC', 'Manuscript content and metadata structured as XML early. Data reused across lifecycle stages and journal transfers.', 'McCord, Rose', 3575906332, '2. Structured Information &amp; Continuity [SIC]', 3579314180, 21, 'Grey'),
 (3, 'Integrity Assurance', 'IA', 'Automated conflict-of-interest and sanctions screening. Checks for plagiarism, image manipulation and citations.', 'Plank, Jody', 3568009249, '3. Integrity Assurance [IA]', 3568893963, 32, 'Yellow'),
 (4, 'Triage &amp; Routing', 'TR', 'Prioritized editorial work queues with structured manuscript context. Automated routing recommendations based on expertise and workload.', 'Goodman, Catherine and Blickem, Melissa', 3514302504, '4. Triage &amp; Routing [TR]', 3553230887, 19, 'Blue'),
 (5, 'Reviewer Discovery', 'RD', 'Deep reviewer matching based on semantic expertise. Broad candidate pools that factor in diversity and current review load.', 'Goodman, Catherine and Blickem, Melissa', 3576529767, '5. Reviewer Discovery [RD]', 3578626059, 21, 'Purple'),
 (6, 'Contextual Workspaces', 'CW', 'Inline reading, annotation and structured evaluation templates. In-context scientific decision support and secure collaboration.', 'Goodman, Catherine and Blickem, Melissa', 3577708565, '6. Contextual Workspaces [CW]', 3579379715, 33, 'Blue'),
 (7, 'Workflow Coordination', 'WC', 'Configurable journal policies mapped onto standardized core templates. Frictionless two-way handoffs with internal and external vendors.', 'McCord, Rose', 3575611432, '7. Workflow Coordination [WC]', 3578494997, 25, 'Red'),
 (8, 'Operational Intelligence', 'OI', 'End-to-end visibility of workflow, throughput and bottlenecks. Controlled A/B testing to validate capabilities.', 'Plank, Jody', 3567943726, '8. Operational Intelligence [OI]', 3569188892, 27, 'Green'),
]
LINKS = [
 ('ES-Link-Requirements.png', f'{B}/folder/3512729634', 'Future-State Peer Review Product Definition &amp; Requirements',
  'The requirements page for each of the 8 modules, plus the draft MVP Future-State Workflow for Family Journals.'),
 ('ES-Link-Envisioned.png', f'{B}/pages/3568893972', 'Editorial Triage Platform - Envisioned Process Flow',
  'Family Journals TO-BE flowchart and the illustrated process storyline.'),
 ('ES-Link-AllModules.png', f'{B}/pages/3533275158', 'Editorial Strategy - All Modules (Use Cases)',
  'All 202 module use cases merged into 126 consolidated UEP use cases, with the overall workflow.'),
 ('ES-Link-OverallFlow.png', f'{B}/pages/3579445419', 'UEP: Overall Workflow Definition',
  'All-module TO-BE flowchart with the primary path, alternate paths A1 to A7 and cross-cutting capabilities.'),
 ('ES-Link-FuncArch.png', f'{B}/pages/3589373993', 'Unified Editorial Platform: Overall Functional Architecture',
  'Layered functional architecture, personas in scope, end-to-end swimlane and the 48-capability map.'),
]
WS = [
 ('ES-WS-Functional.png', 'Functional Definition', ['Functional Specifications for MVP', 'Business Capability Mapping', 'Functional Architecture', 'UX and Wireframes']),
 ('ES-WS-Technical.png', 'Technical Solution &amp; Architecture', ['Technical Solution / Design', 'Tools Evaluation and Product Selection', 'Overall System Integration', 'Solution Architecture with the AWS Services']),
 ('ES-WS-AIPOC.png', 'AI Proof of Concepts', ['POC’s to be Done (AI Centric)']),
 ('ES-WS-Data.png', 'Data, Integration &amp; Deployment', ['Define the Data Flow', 'API’s in Scope', 'Deployment Architecture']),
 ('ES-WS-Delivery.png', 'Delivery &amp; Governance', ['Implementation Plan for the MVP with the Milestones defined', 'Teams and Stakeholders']),
]
UCT = {'GR': '1. Guidance and Readiness [GR] - Prioritized Use Cases', 'SIC': '2. Structured Information &amp; Continuity [SIC] - Prioritized Use Cases',
       'IA': '3. Integrity Assurance [IA] - Prioritized Use Cases', 'TR': '4. Triage and Routing [TR] - Prioritized Use Cases',
       'RD': '5. Reviewer Discovery [RD] - Prioritized Use Cases', 'CW': '6. Contextual Workspaces [CW] - Prioritized Use Cases',
       'WC': '7. Workflow Coordination [WC] - Prioritized Use Cases', 'OI': '8. Operational Intelligence [OI] - Prioritized Use Cases'}
STATS = [('ES-Stat-Modules.png', '8', 'Modules'), ('ES-Stat-UseCases.png', '202', 'Prioritized module use cases'),
         ('ES-Stat-Consolidated.png', '126', 'Consolidated UEP use cases'), ('ES-Stat-Owners.png', '4', 'Business owners')]

def build():
    o = []
    o.append('<ac:structured-macro ac:name="tip"><ac:rich-text-body>'
             '<p><strong>Purpose: </strong>Define the roadmap and come up with the use cases for driving the Editorial Strategy.</p>'
             '<p>This page is the starting point for the Unified Editorial Platform (UEP) definition: the 8 modules, who owns them, '
             'their prioritized use cases, and how the work comes together end to end.</p>'
             '</ac:rich-text-body></ac:structured-macro>')
    o.append('<p>' + img('ES-Module-Strip.png', 1800, 'Unified Editorial Platform: the 8 modules in process order', 'center') + '</p>')
    # stats
    o.append('<table data-layout="center" data-table-width="1800"><tbody><tr>')
    for f, n, lbl in STATS:
        o.append(f'<td data-highlight-colour="#f8fafc">{img(f, 48, lbl, 'center')}'
                 f'<h1 style="text-align: center;">{n}</h1><p style="text-align: center;">{lbl}</p></td>')
    o.append('</tr></tbody></table>')
    # module index
    o.append(f'<h2>{emo("compass", "1f9ed", "🧭")} Module Index</h2>')
    o.append('<p>The 8 primary areas of the platform, in process order. Open a module’s <strong>Requirements</strong> page for its '
             'product definition, or its <strong>Prioritized Use Cases</strong> page for the rated use cases and proposed workflow.</p>')
    o.append('<table data-layout="full-width" data-table-width="1800"><colgroup><col style="width: 70px;" /><col style="width: 300px;" />'
             '<col style="width: 520px;" /><col style="width: 190px;" /><col style="width: 330px;" /><col style="width: 390px;" /></colgroup><tbody><tr>')
    o.append(th('#') + th('Module') + th('What it covers') + th('Business Owner') + th('Requirements') + th('Prioritized Use Cases'))
    o.append('</tr>')
    for n, name, code, cov, own, rid, rt, uid, cnt, col in MODS:
        ut = UCT[code]
        o.append(f'<tr><td><p style="text-align: center;"><strong>{n}</strong></p></td>'
                 f'<td><p>{img(f"UEP-Icon-{code}.png", 40, code)} <strong>{name}</strong></p><p>{status(code, col)}</p></td>'
                 f'<td><p>{cov}</p></td><td><p>{own}</p></td>'
                 f'<td><p>{emo("page_facing_up", "1f4c4", "📄")} <a href="{B}/pages/{rid}">{rt}</a></p></td>'
                 f'<td><p>{emo("dart", "1f3af", "🎯")} <a href="{B}/pages/{uid}">{ut}</a></p><p>{status(f"{cnt} use cases", col)}</p></td></tr>')
    o.append('</tbody></table>')
    # explore
    o.append(f'<h2>{emo("mag", "1f50d", "🔍")} Explore the Definition</h2>')
    o.append('<table data-layout="center" data-table-width="1800"><colgroup><col style="width: 90px;" /><col style="width: 560px;" />'
             '<col style="width: 1150px;" /></colgroup><tbody><tr>' + th('') + th('Page') + th('What you will find') + '</tr>')
    for f, url, t, d in LINKS:
        o.append(f'<tr><td><p style="text-align: center;">{img(f, 44, t)}</p></td>'
                 f'<td><p><strong><a href="{url}">{t}</a></strong></p></td><td><p>{d}</p></td></tr>')
    o.append('</tbody></table>')
    # e2e
    o.append(f'<h2>{emo("arrows_counterclockwise", "1f504", "🔄")} End-to-End Workflow across the 8 Modules</h2>')
    o.append('<p>The diagram below shows how a manuscript moves through the modules in process order, from author submission (GR) to '
             'decision and handoff (WC). Structured Info &amp; Continuity (SIC) supplies one structured record reused at every later stage, '
             'and Operational Intelligence (OI) observes all stages and feeds improvements back. A journal transfer sends the manuscript '
             'back to GR for the new journal while reusing the SIC record.</p>')
    o.append('<ac:image ac:align="center" ac:layout="center" ac:original-height="1720" ac:original-width="4620" ac:custom-width="true" '
             'ac:alt="Editorial Triage Platform end-to-end workflow across the 8 modules" ac:width="1800">'
             '<ri:attachment ri:filename="Editorial_Triage_E2E_Workflow.png" /></ac:image>')
    o.append('<p style="text-align: center;"><em>Figure 1: Editorial Triage Platform, end-to-end workflow across GR, SIC, IA, TR, RD, CW, WC and OI</em></p>')
    # implementation approach
    o.append(f'<h2>{emo("building_construction", "1f3d7", "🏗️")} Functional and Solution Architecture: Implementation Approach</h2>')
    o.append('<table data-layout="center" data-table-width="1800"><colgroup><col style="width: 90px;" /><col style="width: 520px;" />'
             '<col style="width: 1190px;" /></colgroup><tbody><tr>' + th('') + th('Workstream') + th('Deliverables') + '</tr>')
    for f, t, items in WS:
        li = ''.join(f'<li><p>{e(x)}</p></li>' for x in items)
        o.append(f'<tr><td><p style="text-align: center;">{img(f, 44, t)}</p></td><td><p><strong>{t}</strong></p></td><td><ul>{li}</ul></td></tr>')
    o.append('</tbody></table>')
    o.append('<ac:image ac:align="center" ac:layout="center" ac:original-height="1501" ac:original-width="1688" ac:custom-width="true" '
             'ac:alt="image-20261118-155709.png" ac:width="1688"><ri:attachment ri:filename="image-20261118-155709.png" /></ac:image>')
    return ''.join(o)

if __name__ == '__main__':
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'storage.xml'), 'w').write(build())
