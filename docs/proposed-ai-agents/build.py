"""Builds the Confluence storage body for 'Proposed AI Agents' (page 3535241230)."""
import html, os
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(D, '..', 'tr-poc-use-cases')
E = lambda s: html.escape(s, quote=False)
HC = '#0f4761'

def th(t):
    return f'<th data-highlight-colour="{HC}"><p><strong><span style="color: rgb(255,255,255);">{E(t)}</span></strong></p></th>'
def loz(t, c):
    return f'<ac:structured-macro ac:name="status"><ac:parameter ac:name="colour">{c}</ac:parameter><ac:parameter ac:name="title">{E(t)}</ac:parameter></ac:structured-macro>'
def table(headers, rows, widths, raw_cols=()):
    cg = ''.join(f'<col style="width: {w}px;" />' for w in widths)
    o = f'<table data-table-width="1800" data-layout="center"><colgroup>{cg}</colgroup><tbody><tr>{"".join(th(h) for h in headers)}</tr>'
    for r in rows:
        o += '<tr>' + ''.join(f'<td><p>{c if i in raw_cols else ("<strong>"+E(c)+"</strong>" if i == 0 else E(c))}</p></td>' for i, c in enumerate(r)) + '</tr>'
    return o + '</tbody></table>'
def img(fn, cap):
    w, h = Image.open(os.path.join(FIG, fn)).size
    return (f'<ac:image ac:align="center" ac:layout="center" ac:original-height="{h}" ac:original-width="{w}" ac:custom-width="true" ac:alt="{fn}" ac:width="1706">'
            f'<ri:attachment ri:filename="{fn}" /></ac:image><p style="text-align: center;"><em>{E(cap)}</em></p>')
def panel(kind, body):
    return f'<ac:structured-macro ac:name="{kind}"><ac:rich-text-body>{body}</ac:rich-text-body></ac:structured-macro>'

A = [
 dict(t='MSC Summary Agent', skill='manuscript.summarize', rt='Sequential runtime',
  fig='TR-Figure11-POC-1-MSC-Summary-Technical-Process-Flow.png',
  uc=['Generates a structured summary of every manuscript: aims, methods, key findings and novelty claims.',
      'Extracts topics, keywords, chemical entities and methods, which the Fitment, Transfer, Editor and Reviewer agents reuse.',
      'Every statement links to its source passage in the manuscript; unsupported statements are blocked.',
      'For revisions, only the changed sections are summarized again, so the summary stays current at low cost.',
      'Shown in the Editor Triage Workspace, where the Editor rates or corrects it to improve the prompts.'],
  arch=[('Trigger','ManuscriptParsed event (EventBridge, SQS) → Context & Enrichment microservice → Agent Connector opens a manuscript.summarize run.'),
        ('Agent and AI services','Summary & Fit agent on Bedrock AgentCore Runtime; Claude on Amazon Bedrock with versioned prompt templates per article type; Bedrock Guardrails grounding check.'),
        ('Processing and data','Textract and Comprehend extract text, figures, tables and entities; summaries and section fingerprints in DynamoDB with an ElastiCache cache; topics indexed in OpenSearch; files in S3.'),
        ('Interfaces','GET /triage/cases/{caseId}/summary and POST …/summary/feedback; publishes SummaryReady.'),
        ('Human in the loop','Helps Editors read faster and never replaces reading the manuscript.')]),
 dict(t='MSC Fitment for a Journal Agent', skill='scope.assess', rt='Sequential runtime with retrieval',
  fig='TR-Figure13-POC-2-MSC-Fitment-Technical-Process-Flow.png',
  uc=["Assesses how well a manuscript fits the scope and editorial criteria of the journal it was submitted to.",
      "Compares the manuscript with the journal's recent publications and related research, and cites the evidence.",
      'Gives a fit level with a short explanation to support the Editor\'s early decision: proceed, transfer or decline.',
      'Uses criteria configured per journal, so each journal keeps its own standards.',
      'A poor fit can start the MSC Transfer agent with suggested destination journals.'],
  arch=[('Trigger','Case opened in the Editor Triage Workspace, or ContextReady → Context & Enrichment requests a scope.assess run.'),
        ('Agent and AI services','Summary & Fit agent on Bedrock AgentCore Runtime; Claude on Amazon Bedrock for the assessment and explanation; Guardrails so every claim cites a source.'),
        ('Knowledge and data',"Bedrock Knowledge Bases on OpenSearch with the journal's scope, recent publications and a related-research index (Crossref); journal criteria in Aurora PostgreSQL; assessments in DynamoDB and ElastiCache."),
        ('Interfaces','GET /triage/cases/{caseId}/scope-fit; publishes ScopeAssessed. Reuses the MSC Summary profile to avoid repeat model calls.'),
        ('Human in the loop',"Informs the Editor's judgment and never decides; a suggested decline is only a prompt for the Editor.")]),
 dict(t='MSC Validation and Integrity Check Agent', skill='integrity.screen', rt='Parallel runtime',
  fig='TR-Figure15-POC-3-MSC-Validation-Integrity-Technical-Process-Flow.png',
  uc=['Validates every new manuscript and revision on arrival for submission completeness (rules V-01 to V-16); gaps go back to the Author.',
      'Screens the manuscript against common and journal-specific integrity parameters (I-01 to I-22) in parallel.',
      'Covers similarity, references, author identity, image integrity, conflicts of interest and policy statements.',
      'Presents explained findings, each linked to evidence, and an overall score to the Editor.',
      'Reuses results for unchanged sections on revisions, cutting model and vendor calls.'],
  arch=[('Trigger','ManuscriptParsed event → Integrity Orchestrator → Agent Connector opens an integrity.screen run; a Step Functions Parallel state runs one branch per parameter.'),
        ('Agent and AI services','Integrity Check agent on Bedrock AgentCore Runtime; Claude on Amazon Bedrock for policy and statement checks, grounded in a Knowledge Base of journal guidelines; Guardrails for PII and grounding.'),
        ('Tools and integrations','MCP tools through AgentCore Gateway for iThenticate, Crossref, ORCID, image forensics and COI / sanctions screening, each with a timeout and circuit breaker.'),
        ('Data and interfaces','Parameter sets as versioned configuration in Aurora PostgreSQL; findings and fingerprints in DynamoDB and ElastiCache; GET …/integrity-findings, PATCH for overrides; publishes IntegrityAssessed.'),
        ('Human in the loop','The agent flags and explains; Editors and Editorial Operations decide, and every override is recorded with a reason.')]),
 dict(t='MSC Transfer to Another Journal Agent', skill='destination.recommend', rt='Advanced runtime with human in the loop',
  fig='TR-Figure17-POC-4-MSC-Transfer-Technical-Process-Flow.png',
  uc=['Recommends better-fitting ACS journals when review or the fitment assessment suggests a transfer.',
      "Only recommends destinations within the Author's transfer authorization, checked again before the transfer.",
      'Explains each recommendation using the manuscript summary, topics and the destination journal\'s scope.',
      'Transfers the manuscript with the same manuscript ID and the history the receiving journal may see, with no re-keying.',
      'The receiving Editor decides independently; a failed transfer is rolled back automatically.'],
  arch=[('Trigger','DecisionRecorded (transfer suggested) → Transfer & Portfolio Routing requests a destination.recommend run; after selection a Step Functions saga runs consent, package build and handoff.'),
        ('Agent and AI services','Transfer agent on Bedrock AgentCore Runtime, reusing the MSC Summary profile; Claude on Amazon Bedrock for the rationale; Guardrails; human-in-the-loop checkpoints for selection and consent.'),
        ('Data','Author authorization and transfer routes in Aurora PostgreSQL; transfer package in S3 (versioned, KMS); history visibility rules applied per destination.'),
        ('Integrations and interfaces','Receiving journal notified through EventBridge API destinations; Author notices through SES; status synced to Chronosub; publishes DestinationRecommended and ManuscriptTransferred.'),
        ('Human in the loop',"The Editor selects the destination and the Author's authorization is enforced.")]),
 dict(t='Editor Auto Assignment Agent', skill='editor.recommend', rt='Advanced runtime with human in the loop',
  fig='TR-Figure19-POC-5-Editor-Auto-Assignment-Technical-Process-Flow.png',
  uc=["Runs as soon as a manuscript appears on the journal's dashboard.",
      "Finds Editors on the journal's board whose expertise matches the manuscript's topics and methods.",
      'Checks current workload, availability and conflicts of interest, then ranks the candidates with reasons.',
      "Assigns the Handling Editor automatically when the journal's policy allows it and confidence is above the threshold; otherwise the Assignment Authority confirms.",
      'An Editor decline passes the manuscript to the next candidate; every assignment can be overridden and is audited.'],
  arch=[('Trigger','Manuscript reaches the dashboard (MscQueued once ContextReady arrives) → Editor Assignment microservice requests an editor.recommend run at once.'),
        ('Agent and AI services','Editor Recommendation agent on Bedrock AgentCore Runtime; SageMaker ranking model trained on past assignments and overrides; Claude on Amazon Bedrock for the explanation.'),
        ('Data','Expertise and conflict graph in Neptune; Editor profiles in OpenSearch; live workload and availability in ElastiCache; journal policy and assignments in Aurora PostgreSQL.'),
        ('Orchestration and interfaces','Step Functions policy and confidence gate (auto-assign or Assignment Console); optimistic locking prevents double assignment; publishes EditorAssigned; dashboard updates over WebSocket.'),
        ('Human in the loop','Auto-assignment only where the journal enables it; manual assignment is always available.')]),
 dict(t='Reviewer Look-up Agent for Sending Invitations', skill='reviewer.recommend', rt='Advanced runtime with human in the loop',
  fig='TR-Figure21-POC-6-Reviewer-Lookup-Technical-Process-Flow.png',
  uc=['Finds manuscripts on the dashboard that have no Reviewer assigned yet.',
      "Looks up Reviewers on four parameters: availability, applicability for the selected journal, capacity and past experience with similar manuscripts.",
      'Excludes Reviewers who are unavailable, over capacity or have a conflict of interest.',
      'Proposes the top 5 Reviewers on the dashboard, each with a score and one reason per parameter; the Handling Editor picks and sends invitations.',
      'Re-runs the look-up automatically when an invitation is declined or expires.'],
  arch=[('Trigger','ReviewerLookupRequested (on EditorAssigned, on dashboard load for unassigned manuscripts, and on a declined or expired invitation) → Reviewer Mgmt & Invitation requests a reviewer.recommend run.'),
        ('Agent and AI services','Reviewer Recommendation agent on Bedrock AgentCore Runtime; embeddings of the MSC Summary compared with manuscripts each Reviewer reviewed; SageMaker ranking model (weighted score); Claude on Amazon Bedrock for the reasons.'),
        ('Data','Reviewer pool, journal eligibility and availability calendar in Aurora PostgreSQL; live open-review counts in ElastiCache; review-history vectors in OpenSearch; conflict graph in Neptune.'),
        ('Invitations and interfaces','Step Functions and SES send invitations, reminders and expiry; GET …/reviewer-candidates, POST …/reviewer-invitations; publishes ReviewerInvited.'),
        ('Human in the loop','The agent proposes; the Handling Editor chooses whom to invite. Parameter weights are configurable per journal.')]),
]

TL = [  # agent, date, depends on, status
 ('MSC Summary', '18 Dec 2026', 'None (foundation for the other agents)', 'PLANNED', 'Blue'),
 ('MSC Fitment for a Journal', '08 Jan 2027', 'MSC Summary', 'PLANNED', 'Blue'),
 ('MSC Validation and Integrity Check', '08 Jan 2027', 'Submission & Parsing; integrity vendor connections', 'PLANNED', 'Blue'),
 ('MSC Transfer to Another Journal', '22 Jan 2027', 'MSC Summary, MSC Fitment for a Journal', 'PLANNED', 'Blue'),
 ('Editor Auto Assignment', 'TBD', 'MSC Summary; Editor profiles and journal policy data', 'TBD', 'Grey'),
 ('Reviewer Look-up for Sending Invitations', 'TBD', 'MSC Summary; Reviewer pool and review history data', 'TBD', 'Grey'),
]

def build():
    o = []
    o.append(panel('info', '<p><strong>Proposed AI agents for Triage and Routing.</strong> Six AI agents are proposed. Each one runs on the Base AI Framework (Amazon Bedrock AgentCore, Claude on Amazon Bedrock, SageMaker), reuses the TR microservices and AWS services, and keeps the Editor in control of every decision. Detailed design tables, functional flows and success criteria are on <ac:link><ri:page ri:content-title="TR Use Cases for POC (AI Based)" /><ac:plain-text-link-body><![CDATA[TR Use Cases for POC (AI Based)]]></ac:plain-text-link-body></ac:link>.</p>'))
    o.append('<h1>Agents at a glance</h1>')
    rows = [(f'{i+1}. {a["t"]}', a['uc'][0], f'{a["skill"]} · {a["rt"]}', TL[i][1]) for i, a in enumerate(A)]
    o.append(table(['Agent', 'What it does', 'Agent skill and runtime', 'Target date'], rows, [420, 760, 380, 240]))
    for i, a in enumerate(A):
        n = i + 1
        o.append(f'<h1>{n}. {E(a["t"])}</h1>')
        o.append(f'<h2>{n}.1 Use case</h2><ul>' + ''.join(f'<li><p>{E(b)}</p></li>' for b in a['uc']) + '</ul>')
        o.append(f'<h2>{n}.2 High level solution architecture</h2>')
        o.append(f'<p><strong>Agent skill:</strong> <code>{E(a["skill"])}</code> · <strong>Runtime:</strong> {E(a["rt"])}</p>')
        o.append(img(a['fig'], f'Figure A{n}: {a["t"]}, solution architecture and technical process flow'))
        o.append(table(['Layer', 'Implementation'], a['arch'], [360, 1440]))
    o.append('<h1>7. Proposed timeline for implementation</h1>')
    o.append('<p>MSC Summary comes first because the other agents reuse its manuscript profile. Fitment and Validation and Integrity Check follow together, then Transfer, which builds on both Summary and Fitment. Dates for Editor Auto Assignment and Reviewer Look-up are to be confirmed.</p>')
    rows = [(f'{i+1}. {t[0]}', f'<strong>{E(t[1])}</strong>', E(t[2]), loz(t[3], t[4])) for i, t in enumerate(TL)]
    o.append(table(['Agent', 'Target date', 'Depends on', 'Status'], rows, [560, 280, 700, 260], raw_cols=(1, 2, 3)))
    return ''.join(o)

if __name__ == '__main__':
    out = os.path.join(D, 'confluence_body.xml')
    open(out, 'w').write(build())
    print(out, os.path.getsize(out))
