import sys, html
sys.path.insert(0, '.')
from content import TRACKS, STEPS, ARCH, COST
e = html.escape
F1, F2, F3 = ("POC-Exec-Figure1-MSC-Summary-Workflow.png", "POC-Exec-Figure2-AWS-Service-Architecture.png", "POC-Exec-Figure3-Primary-Tasks-Schematic-Flow.png")
def img(f, w=1400): return f'<ac:image ac:align="center" ac:layout="center" ac:width="{w}"><ri:attachment ri:filename="{f}" /></ac:image>'
def cap(t): return f'<p style="text-align: center;"><em>{e(t)}</em></p>'
def loz(t, c="Grey", subtle=False): return f'<ac:structured-macro ac:name="status"><ac:parameter ac:name="colour">{c}</ac:parameter><ac:parameter ac:name="title">{e(t)}</ac:parameter>' + ('<ac:parameter ac:name="subtle">true</ac:parameter>' if subtle else '') + '</ac:structured-macro>'
def table(head, rows): 
    h = ''.join(f'<th><p><strong>{x}</strong></p></th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table data-layout="full-width"><tbody><tr>{h}</tr>{b}</tbody></table>'
P = lambda t: f'<p>{t}</p>'
o = []
o.append('<ac:structured-macro ac:name="info"><ac:rich-text-body><p>This page sets out how the POC for the first use case, <strong>MSC Summary</strong>, runs on the Base AI Framework in the AWS DEV account: the execution steps, the AWS services, the tasks in sequence, the indicative cost, the timeline and a status tracker. Source: the deck "Base AI Framework: Foundation and First Use Case" (slides "MSC Summary Workflow and AWS Service Architecture" and "Levers for Environment Provisioning and Use Case Execution"), 30 Nov 2026. Cost and dates are tentative.</p></ac:rich-text-body></ac:structured-macro>')
o.append('<ac:structured-macro ac:name="toc"><ac:parameter ac:name="maxLevel">2</ac:parameter></ac:structured-macro>')
# 1
o.append('<h1>1. Steps for the POC execution: MSC Summary</h1>')
o.append(P('The MSC Summary runs as a ten-step workflow. Steps 1 to 8 run in order for each manuscript; step 9 (exception handling and logging) applies to every step, and step 10 (knowledge base building) loops approved outcomes from steps 6 to 8 back into the agent in step 5.'))
o.append(img(F1)); o.append(cap('Figure 1: MSC Summary ten-step workflow'))
o.append(table(['Step', 'Name', 'What happens', 'AWS services'], [[P(str(n)), P(f'<strong>{e(t)}</strong>'), P(e(d)), P(e(s))] for n, t, d, s in STEPS]))
# 2
o.append('<h1>2. High level solution architecture (AWS services)</h1>')
o.append(P('All services run in the AWS DEV account inside a private VPC with VPC endpoints and KMS encryption at rest (region still to be decided). TR / Chronosub submits the MSC and polls the run; the editor reviews, rates and corrects the summary in TR. The step badges on the figure match the workflow steps in Section 1.'))
o.append(img(F2)); o.append(cap('Figure 2: MSC Summary AWS service architecture'))
o.append(table(['Layer', 'AWS service', 'Role in the POC', 'Workflow steps'], [[P(e(a)), P(f'<strong>{e(b)}</strong>'), P(e(c)), P(e(d))] for a, b, c, d in ARCH]))
o.append('<ac:structured-macro ac:name="note"><ac:rich-text-body><p><strong>Decide before provisioning:</strong> AWS region; Cognito or TR auth for API Gateway; Fargate (proposed) or EKS for the worker; whether ACS DevOps or the project team writes and applies the Terraform.</p></ac:rich-text-body></ac:structured-macro>')
# 3
o.append('<h1>3. Primary tasks and sub-tasks (schematic flow)</h1>')
o.append(P('The eleven provisioning and execution levers from the deck are grouped into four tracks that run in sequence: Env Provisioning, Service Implementation and Execution, Results Calibration and Close-out. Task numbers match the SL NO# in the status tracking table (Section 6).'))
o.append(img(F3)); o.append(cap('Figure 3: Primary tasks and sub-tasks by track'))
rows = []
for code, name, color, when, eta, tasks in TRACKS:
    rows.append([P(f'<strong>Track {code}: {e(name)}</strong>'), P(e(when)), P(', '.join(f'{n}. {e(t)}' for n, t, _, _ in tasks)), P(e(eta))])
o.append(table(['Track', 'When', 'Tasks', 'Exit ETA'], rows))
# 4
o.append('<h1>4. Tentative cost projection</h1>')
o.append(P('Indicative monthly cost of running the DEV environment for the POC:'))
crow = [[P(f'<strong>{e(a)}</strong>'), P(e(b)), f'<p style="text-align: right;">{e(c)}</p>'] for a, b, c in COST]
crow.append([P('<strong>Total, DEV environment</strong>'), P('&#160;'), '<p style="text-align: right;"><strong>~$365</strong></p>'])
o.append(table(['Service', 'Basis', '$ / month'], crow))
o.append('<ac:structured-macro ac:name="note"><ac:rich-text-body><p>Indicative on-demand list prices (us-east-1). Claude is priced at the Sonnet 5.5 list rate, $2 / $10 per million input / output tokens, for about 1,000 runs including retries and the LLM judge. Confirm the Bedrock rate for the chosen model and region, and validate the total in the AWS Pricing Calculator. The environment is decommissioned after sign-off (by 8 Jan 2027), so the POC is expected to need about one to one and a half months of this cost.</p></ac:rich-text-body></ac:structured-macro>')
# 5
o.append('<h1>5. Tentative timeline for execution</h1>')
tl = [('Week 1', '30 Nov – 4 Dec 2026', 'A: Env Provisioning', '1–5', 'Environment, provisioning, Terraform'),
      ('Week 2', '7 – 11 Dec 2026', 'B: Service Implementation and Execution', '6–7', 'Readiness, sample data, POC run'),
      ('Week 3', '14 – 18 Dec 2026', 'C: Results Calibration', '8–10', 'Calibrate, throughput, final result (due 18 Dec 2026)'),
      ('After sign-off', 'By 8 Jan 2027', 'D: Close-out', '11', 'Decommission, or hand over to POC 2–3')]
o.append(table(['Week', 'Dates', 'Track', 'Tasks (SL NO#)', 'Outcome'], [[P(f'<strong>{a}</strong>'), P(b), P(c), P(d), P(x)] for a, b, c, d, x in tl]))
o.append(P(f'Milestones: {loz("Final result 18 Dec 2026", "Blue", True)} {loz("Decommission by 8 Jan 2027", "Grey", True)}'))
# 6
o.append('<h1>6. Status tracking</h1>')
o.append(P('One row per task, in the sequence of the schematic flow. Owner and status are to be filled in as the work is assigned; ETA is the end of the week the deck plans the task for.'))
rows = []
for code, name, color, when, eta, tasks in TRACKS:
    for n, t, subs, det in tasks:
        rows.append([P(str(n)), P(f'{e(name)}'), P(f'<strong>{e(t)}</strong>'), '<ul>' + ''.join(f'<li><p>{e(s)}</p></li>' for s in subs) + '</ul>', P(e(det)), P('TBD'), P(e(eta)), P(loz('Not started')), P('&#160;')])
o.append(table(['SL NO#', 'Track', 'Task', 'Sub-Task(s)', 'Task Details', 'Owner', 'ETA', 'Status', 'Notes'], rows))
open(sys.argv[1], 'w').write(''.join(o))
