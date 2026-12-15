"""Build Confluence storage XML for 'UEP POC: Guiding Principles' (page 3588423683)."""
from html import escape as e

def img(name, w=None, h=None):
    a = f' ac:width="{w}"' if w else ''
    a += f' ac:height="{h}"' if h else ''
    return f'<ac:image ac:align="center" ac:layout="center"{a}><ri:attachment ri:filename="{name}"/></ac:image>'

def icon(k):
    return f'<ac:image ac:height="28"><ri:attachment ri:filename="UEP-GP-icon-{k}.png"/></ac:image>'

def cap(t):
    return f'<p style="text-align:center;"><sub><em>{e(t)}</em></sub></p>'

def lozenge(t, colour='Blue', subtle=True):
    return (f'<ac:structured-macro ac:name="status"><ac:parameter ac:name="title">{e(t)}</ac:parameter>'
            f'<ac:parameter ac:name="colour">{colour}</ac:parameter>' + ('<ac:parameter ac:name="subtle">true</ac:parameter>' if subtle else '') + '</ac:structured-macro>')

def panel(kind, body):
    return f'<ac:structured-macro ac:name="{kind}"><ac:rich-text-body>{body}</ac:rich-text-body></ac:structured-macro>'

def expand(title, body):
    return f'<ac:structured-macro ac:name="expand"><ac:parameter ac:name="title">{e(title)}</ac:parameter><ac:rich-text-body>{body}</ac:rich-text-body></ac:structured-macro>'

def table(head, rows, widths=None):
    cg = ''.join(f'<col style="width:{w}px;"/>' for w in widths) if widths else ''
    h = ''.join(f'<th><p><strong>{x}</strong></p></th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td><p>{c}</p></td>' for c in r) + '</tr>' for r in rows)
    return f'<table data-layout="full-width"><colgroup>{cg}</colgroup><tbody><tr>{h}</tr>{b}</tbody></table>'

jira = lambda k: f'<a href="https://acsit.atlassian.net/browse/{k}">{k}</a>'

# 1 Guiding principles
s1 = ('<p>Seven rules steer every design and delivery choice in the POC. The aim: one reusable framework, proven on MSC Summary, that the next five agents plug into.</p>'
      + img('UEP-GP-Figure1-Guiding-Principles.png', w=1100) + cap('Figure 1. Guiding principles for the Base AI Framework'))

# 2 Framework scope
s2 = ('<p>The POC builds all six framework capabilities at their <strong>Now</strong> level; <strong>Later</strong> items stay as interfaces until a use case needs them. MSC Summary is the only solution on top.</p>'
      + img('UEP-GP-Figure2-Framework-Scope.png', w=1100) + cap('Figure 2. Framework scope: solutions, six capabilities, AWS foundation and stack')
      + panel('tip', '<p><strong>Test that the framework is real:</strong> adding a second solution touches only <code>solutions/</code> and one workflow YAML file, nothing in the framework core.</p>'))

# 3 Workstreams
O = {'GTS': lozenge('GTS', 'Blue'), 'CO': lozenge('CloudOps', 'Purple'), 'DO': lozenge('DevOps', 'Green'), 'ED': lozenge('Editors', 'Yellow')}
ws = [
    ('ws1', 'WS1', 'Agentic AI Framework core', jira('UEP-14'), 'Runs lifecycle, sequential runtime, Bedrock adapter + mock, prompt and workflow registries, output contract, result reuse', 'MSC Summary runs end to end in Docker Compose on the mock', O['GTS']),
    ('ws2', 'WS2', 'Content repo and data source', jira('UEP-13'), 'S3 layout, Aurora schema, python-docx parse and extraction to JSON, golden set loader', '30 golden MSCs parse; warnings logged, no content lost', O['GTS']),
    ('ws3', 'WS3', 'REST API for use cases', jira('UEP-15'), 'POST /runs, GET /runs/{id}, presigned upload, Cognito JWT, OpenAPI spec', 'Contract tests pass; TR calls it with a token', O['GTS']),
    ('ws4', 'WS4', 'React UI layer', jira('UEP-16'), 'Upload, run status, side-by-side summary review, editor rating and edits', 'An editor reviews and rates a summary unaided', O['GTS']),
    ('ws5', 'WS5', 'Exception handling and logging', jira('UEP-17'), 'structlog with run_id, OpenTelemetry to X-Ray and Phoenix, DLQ, FAILED state, SNS alarms', 'A forced failure lands in the DLQ, alarms and shows in traces', O['GTS']),
    ('ws6', 'WS6', 'Infrastructure and environment', jira('UEP-11') + ', levers 1-5, 11', 'CSRD approval, DEV account, SSO, Bedrock access, Terraform modules, CI apply, decommission', '<code>terraform apply</code> from CI builds DEV; smoke tests green', O['CO'] + ' ' + O['DO'] + ' ' + O['GTS']),
    ('ws7', 'WS7', 'Evaluation and calibration', 'Levers 6-10 (new story)', 'Golden set, LLM judge, metrics, calibration runs, throughput and cost report', 'Signed-off metrics; frozen prompt and model version', O['GTS'] + ' ' + O['ED']),
]
s3 = ('<p>Seven workstreams run in parallel. WS1 and WS2 gate the rest; WS6 is the only one that depends on teams outside the project, so it starts first.</p>'
      + table(['', 'WS', 'Workstream', 'Jira', 'Scope', 'Done when', 'Owner'],
              [(icon(k), f'<strong>{w}</strong>', f'<strong>{e(n)}</strong>', j, e(sc), dw, o) for k, w, n, j, sc, dw, o in ws],
              [50, 55, 170, 120, 330, 260, 140])
      + panel('note', '<p><strong>Suggested Jira changes:</strong> add a WS7 evaluation story under ' + jira('UEP-12') + ', and link ' + jira('UEP-11') + ' to the epic as a blocker of the AWS deployment.</p>'))

# 4 Delivery plan and timeline
st = [
    ('st1', 'Build locally', '15-23 Dec 2026', 'WS1-WS5, WS7 set-up', 'MSC Summary end to end in Docker Compose on the mock; unit, contract and integration tests green in CI; 10+ golden MSCs collected'),
    ('st2', 'Provisioning prep (parallel)', '15-23 Dec 2026', '1-4', 'CSRD approved; DEV account, SSO and Bedrock model access requested; Terraform modules written and reviewed'),
    ('st3', 'Deploy to DEV', '4-8 Jan 2027', '5, 6', '<code>terraform apply</code> from CI; 3 images on ECS; 5 sample MSCs end to end on Bedrock; forced failure raises an alarm'),
    ('st4', 'Run and validate', '11-15 Jan 2027', '7', 'Full golden set scored; editor ratings captured in the review screen'),
    ('st5', 'Calibrate', '13-20 Jan 2027', '8, 9', 'Targets met or gap explained; p95 latency, MSCs per hour and cost per MSC measured'),
    ('st6', 'Final result', '22 Jan 2027', '10', 'Frozen prompt and model version; signed-off metrics; <strong>go / no-go for the MVP</strong>'),
    ('st7', 'Close-out', '25 Jan - 5 Feb 2027', '11', '<code>terraform destroy</code> or hand-over to Phase 2; results and logs exported; KB snapshot kept if reused'),
]
s4 = (panel('warning', '<p><strong>Proposed re-baseline.</strong> The parent page targets a final result on 18 Dec 2026, but on 15 Dec every task there and every POC story in Jira is still Not started / To Do. New target: <strong>POC result and go / no-go on 22 Jan 2027</strong>, with DEV live by 8 Jan. Dates move up if DEV is ready earlier.</p>')
      + img('UEP-GP-Figure3-Delivery-Timeline.png', w=1100) + cap('Figure 3. Delivery timeline with gates (proposed)')
      + '<p><strong>Exit criteria per stage</strong></p>'
      + table(['', 'Stage', 'Dates', 'Levers', 'Exit criteria'],
              [(icon(k), f'<strong>{e(n)}</strong>', d, l, x) for k, n, d, l, x in st],
              [50, 200, 160, 140, 560]))

body = (expand('Guiding principles', s1) + expand('Framework scope', s2) + expand('Workstreams', s3)
        + expand('Delivery plan and timeline', s4))
open('confluence_body.xml', 'w').write(body)
print(len(body))
