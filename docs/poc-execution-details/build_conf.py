# Builds the storage XML for the info panel, TOC and Sections 1-5 of the POC execution page.
# Section 6 (Status tracking) is not generated: it is kept verbatim from the live page when uploading.
import sys, html
sys.path.insert(0, '.')
from content import TRACKS, STEPS, ARCH, SERVICES, DEPLOY, COST
e = html.escape
F1 = "POC-Exec-Figure1-MSC-Summary-Workflow.png"
F2 = "POC-Exec-Figure2-AWS-Service-Architecture.png"
F3 = "POC-Exec-Figure3-AWS-Services-Needed.png"
F4 = "POC-Exec-Figure4-Deployment-Architecture.png"
F5 = "POC-Exec-Figure5-Primary-Tasks-Schematic-Flow.png"
def img(f, w=1400): return f'<ac:image ac:align="center" ac:layout="center" ac:width="{w}"><ri:attachment ri:filename="{f}" /></ac:image>'
def cap(t): return f'<p style="text-align: center;"><em>{e(t)}</em></p>'
def loz(t, c="Grey", subtle=False): return f'<ac:structured-macro ac:name="status"><ac:parameter ac:name="colour">{c}</ac:parameter><ac:parameter ac:name="title">{e(t)}</ac:parameter>' + ('<ac:parameter ac:name="subtle">true</ac:parameter>' if subtle else '') + '</ac:structured-macro>'
def table(head, rows):
    h = ''.join(f'<th><p><strong>{x}</strong></p></th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table data-layout="full-width"><tbody><tr>{h}</tr>{b}</tbody></table>'
P = lambda t: f'<p>{t}</p>'
def panel(kind, t): return f'<ac:structured-macro ac:name="{kind}"><ac:rich-text-body><p>{t}</p></ac:rich-text-body></ac:structured-macro>'
o = []
o.append(panel('info', 'This page sets out how the POC for the first use case, <strong>MSC Summary</strong>, runs on the Base AI Framework in the AWS DEV account: the execution steps, the solution architecture, the AWS services, the deployment architecture, the tasks in sequence, the indicative cost, the timeline and a status tracker. Source: the deck "Base AI Framework and POC: Foundation and First Use Case" v3 (slides "MSC Summary Workflow and AWS Service Architecture", "MSC Summary: AWS Services Needed", "MSC Summary: Deployment Architecture" and "Workflow steps for Environment provisioning and use case execution"), updated 2 Dec 2026. Cost and dates are tentative.'))
o.append('<ac:structured-macro ac:name="toc"><ac:parameter ac:name="maxLevel">2</ac:parameter></ac:structured-macro>')
# 1
o.append('<h1>1. Steps for the POC execution: MSC Summary</h1>')
o.append(P('The MSC Summary runs as a ten-step workflow. Steps 1 to 8 run in order for each manuscript; step 9 (exception handling and logging) applies to every step, and step 10 (knowledge base building) loops approved outcomes from steps 6 to 8 back into the agent in step 5. The API and the worker run as ECS services on an EC2 host.'))
o.append(img(F1)); o.append(cap('Figure 1: MSC Summary ten-step workflow'))
o.append(table(['Step', 'Name', 'What happens', 'AWS services'], [[P(str(n)), P(f'<strong>{e(t)}</strong>'), P(e(d)), P(e(s))] for n, t, d, s in STEPS]))
# 2
o.append('<h1>2. High level solution architecture (AWS services)</h1>')
o.append(P('All services run in the AWS DEV account. The API and worker sit in a private VPC that reaches AWS services through VPC endpoints (no NAT gateway), with KMS encryption at rest; logs and traces go to CloudWatch, X-Ray and Phoenix. Solid boxes are in the POC; dashed boxes are added in later phases.'))
o.append('<h2>2.1 Solution architecture</h2>')
o.append(P('Editors in TR call API Gateway with a Cognito JWT. The API service enqueues the run on SQS; the worker claims it, looks up the workflow (solution, version, runtime, retrieval mode and human review, held as YAML in git), reads files from S3, calls Bedrock, stores state in Aurora and publishes an AgentRunCompleted event back to TR. Circles on the figure are workflow steps from Section 1; numbered labels on the arrows give the call order.'))
o.append(img(F2)); o.append(cap('Figure 2: MSC Summary AWS solution architecture'))
o.append(table(['Layer', 'Component', 'Role in the POC (later additions)', 'Call order', 'Workflow steps'], [[P(e(a)), P(f'<strong>{e(b)}</strong>'), P(e(c)), P(e(d) or '–'), P(e(x))] for a, b, c, d, x in ARCH]))
o.append('<h2>2.2 AWS services needed</h2>')
o.append(P('Services, libraries and tools by layer: what the MSC Summary POC uses in Phase 1 and what is added in later phases.'))
o.append(img(F3)); o.append(cap('Figure 3: MSC Summary AWS services, libraries and tools by layer'))
o.append(table(['Layer', 'Phase 1 (POC)', 'Later phases'], [[P(f'<strong>{e(a)}</strong>'), P(e(b)), P(e(c))] for a, b, c in SERVICES]))
o.append('<h2>2.3 Deployment architecture</h2>')
o.append(P('Git CI builds and tags three Docker images and pushes them to Amazon ECR. ECS task definitions map the ECR image URIs, and a rolling deploy updates the ECS cluster, which runs on one EC2 t3.medium host in the private app subnet. Aurora PostgreSQL sits in an isolated DB subnet, reachable only from the ECS security group. The public ALB serves the React UI; API Gateway with Cognito reaches the API through a VPC Link to the internal ALB. VPC endpoints cover ECR API/DKR, S3 (gateway), SQS, Bedrock, EventBridge and Logs. The environment is Terraform managed, with IAM task roles and KMS.'))
o.append(img(F4)); o.append(cap('Figure 4: MSC Summary deployment architecture (DEV account)'))
o.append(table(['ECS service', 'Task', 'ECR repository', 'Exposed via', 'Task size'], [[P(f'<strong>{e(a)}</strong>'), P(e(b)), P(f'<code>{e(c)}</code>'), P(e(d)), P(e(x))] for a, b, c, d, x in DEPLOY]))
o.append(P('<strong>Deploy flow:</strong> Git CI builds images → push to ECR → task definitions map the ECR URI → rolling deploy to the ECS cluster in the private VPC.'))
o.append(panel('note', '<strong>Decide before provisioning:</strong> AWS region (cost is priced on us-east-1); the Bedrock model and rate for Claude in that region; whether ACS DevOps or the project team writes and applies the Terraform.'))
# 3
o.append('<h1>3. Primary tasks and sub-tasks (schematic flow)</h1>')
o.append(P('The deck lists thirteen levers: levers 1 to 11 are the provisioning and execution tasks, lever 12 is the cost (Section 4) and lever 13 the timeline (Section 5). The deck groups levers 1 to 11 into four phases: Prepare (1–3), Build (4–6), Execute (7–10) and Close (11). On this page they are tracked by delivery week in four tracks: Env Provisioning (1–5), Service Implementation and Execution (6–7), Results Calibration (8–10) and Close-out (11). Task numbers match the SL NO# in the status tracking table (Section 6).'))
o.append(img(F5)); o.append(cap('Figure 5: Primary tasks and sub-tasks by track'))
# 4
o.append('<h1>4. Tentative cost projection</h1>')
o.append(P('Indicative monthly cost of running the DEV environment for the POC (deck lever 12):'))
crow = [[P(f'<strong>{e(a)}</strong>'), P(e(b)), f'<p style="text-align: right;">{e(c)}</p>'] for a, b, c in COST]
crow.append([P('<strong>Total, DEV environment</strong>'), P('&#160;'), '<p style="text-align: right;"><strong>~$255 / month</strong></p>'])
o.append(table(['Service', 'Sizing and usage', '$ / month'], crow))
o.append(panel('note', 'us-east-1 on-demand list prices, 730 hours a month. Usage assumes about 500 MSCs and 300 calibration runs a month; a run is the summary (15K input / 2K output tokens) plus 30% retries and the LLM judge. Claude is priced at the Sonnet 5.5 list rate, $2 / $10 per million input / output tokens; confirm the Bedrock rate for the chosen model and region. About $220 a month without the calibration runs. Compared with the earlier estimate (~$365), the saving comes from ECS on one EC2 host instead of Fargate and VPC endpoints instead of a NAT gateway. The environment is decommissioned after sign-off (by 8 Jan 2027), so the POC is expected to need about one to one and a half months of this cost.'))
# 5
o.append('<h1>5. Tentative timeline for execution</h1>')
o.append(P('Deck lever 13:'))
tl = [('Week 1', '30 Nov – 4 Dec 2026', 'A: Env Provisioning', '1–5', 'Environment, provisioning, Terraform'),
      ('Week 2', '7 – 11 Dec 2026', 'B: Service Implementation and Execution', '6–7', 'Readiness, sample data, POC run'),
      ('Week 3', '14 – 18 Dec 2026', 'C: Results Calibration', '8–10', 'Calibrate, throughput, final result (due 18 Dec 2026)'),
      ('After sign-off', 'By 8 Jan 2027', 'D: Close-out', '11', 'Decommission, or hand over to POC 2–3')]
o.append(table(['Week', 'Dates', 'Track', 'Tasks (SL NO#)', 'Outcome'], [[P(f'<strong>{a}</strong>'), P(b), P(c), P(d), P(x)] for a, b, c, d, x in tl]))
o.append(P(f'Milestones: {loz("Final result 18 Dec 2026", "Blue", True)} {loz("Decommission by 8 Jan 2027", "Grey", True)}'))
open(sys.argv[1], 'w').write(''.join(o))
