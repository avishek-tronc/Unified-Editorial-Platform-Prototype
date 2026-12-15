# Builds confluence_body.xml for "UEP POC: Epic and Stories" (page 3588685828)
from html import escape as e
J='https://acsit.atlassian.net/browse/'
GP='https://acsit.atlassian.net/wiki/x/AwDj1Q'; PX='https://acsit.atlassian.net/wiki/x/OYDQ0g'
def ic(n,h=20): return f'<ac:image ac:height="{h}"><ri:attachment ri:filename="UEP-POC-{n}.png" /></ac:image>'
def lz(t,c='Blue',sub=False): return f'<ac:structured-macro ac:name="status"><ac:parameter ac:name="colour">{c}</ac:parameter><ac:parameter ac:name="title">{e(t)}</ac:parameter>{"<ac:parameter ac:name=\"subtle\">true</ac:parameter>" if sub else ""}</ac:structured-macro>'
def panel(kind,body): return f'<ac:structured-macro ac:name="{kind}"><ac:rich-text-body>{body}</ac:rich-text-body></ac:structured-macro>'
def a(t,u): return f'<a href="{u}">{e(t)}</a>'
def k(key): return a(key,J+key)
def ul(items): return '<ul>'+''.join(f'<li>{i}</li>' for i in items)+'</ul>'
def table(h,rows): return '<table data-layout="full-width"><tbody><tr>'+''.join(f'<th>{x}</th>' for x in h)+'</tr>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table>'
def img(fn): return f'<ac:image ac:align="center" ac:layout="full-width" ac:width="1800"><ri:attachment ri:filename="{fn}" /></ac:image>'
B=lambda s:f'<strong>{s}</strong>'
o=[]
o.append(panel('info',f'<p>🎯 {B("One Epic, five stories, one use case.")} The POC proves the Base AI Framework on AWS (DEV) with {B("MSC Summary")}: an editor uploads a manuscript, a Claude agent on Amazon Bedrock writes a grounded summary, the editor reviews it in TR, and the approved result is stored and fed back.</p>'
 f'<p>{lz("PRIORITY: HIGH","Red")} {lz("EPIC UEP-12")} {lz("~$255 / MONTH (DEV)","Green")} {lz("GO / NO-GO 22 JAN 2027 (PROPOSED)","Yellow")}</p>'
 f'<p>📘 Related: {a("UEP POC: Guiding Principles",GP)} (workstreams, timeline) · {a("POC Execution Details: Framework and Use Case",PX)} (architecture, cost) · Jira {k("UEP-12")}</p>'))
o.append('<ac:structured-macro ac:name="toc"><ac:parameter ac:name="maxLevel">2</ac:parameter></ac:structured-macro>')
o.append('<h2>🗺️ 1. POC scope at a glance</h2>'+img('UEP-POC-Scope-at-a-glance.png')+'<p style="text-align:center;"><em>Figure 1. Epic, workstreams and stories, AWS foundation and delivery stages</em></p>')
o.append(table(['✅ In scope (Phase 1 POC)','⏭️ Out of scope (later phases)'],[[ul([
 'MSC Summary as the only solution on the framework',
 'Six framework capabilities at their <em>Now</em> level: runs lifecycle, sequential runtime, Bedrock adapter, prompt and workflow registries, output contract, result reuse',
 'DEV account on AWS, Terraform-managed, ECS on one EC2 host',
 'Editor review, rating and edits in a React UI; SummaryReady event to TR',
 '25–30 MSC golden set, calibration, throughput and cost report']),ul([
 'POC 2–6: Fitment, Validation / Integrity, Transfer, Editor Auto-Assignment, Reviewer Look-up',
 'Bedrock Knowledge Bases, RAG / SQL / hybrid retrieval',
 'LangGraph, parallel runtimes, A2A agents, planner, circuit breaker',
 'In-house sources (Publishing Intelligence Services) over private link',
 'Stage / Prod hardening, SSE streaming, ElastiCache'])]]))
# EPIC
o.append(f'<h2>{ic("aws-bedrock",28)} 2. Epic {k("UEP-12")}: UEP POC: Base AI Framework and Use Cases</h2>')
o.append('<h3>🧭 Implementation approach</h3><p>Seven workstreams run in parallel; WS1 and WS2 gate the rest and WS6 starts first because it depends on teams outside the project. Build and test locally on a Bedrock mock, then deploy to DEV with Terraform from CI.</p>')
o.append(table(['Stage','Dates','Exit criteria'],[
 ['💻 Build locally','15–23 Dec 2026','MSC Summary end to end in Docker Compose on the mock; tests green in CI'],
 ['🏗️ Provisioning prep','15–23 Dec 2026','CSRD approved; DEV account, SSO, Bedrock access requested; Terraform reviewed'],
 ['🚀 Deploy to DEV','4–8 Jan 2027','terraform apply from CI; 3 images on ECS; 5 sample MSCs on Bedrock'],
 ['🧪 Run and validate','11–15 Jan 2027','Full golden set scored; editor ratings captured'],
 ['🎚️ Calibrate','13–20 Jan 2027','p95 latency, MSCs / hour, cost per MSC measured; targets met or gap explained'],
 ['🏁 Final result','22 Jan 2027','Frozen prompt + model version; signed-off metrics; go / no-go for MVP'],
 ['🧹 Close-out','25 Jan – 5 Feb 2027','terraform destroy or hand-over to Phase 2']]))
o.append(f'<p><em>Dates follow the proposed re-baseline on the Guiding Principles page (the original plan targeted 18 Dec 2026).</em></p>')
o.append('<h3>🧩 Solution architecture: MSC Summary</h3>')
o.append(f'<p>Editor (TR / React UI) → {ic("aws-apigw")} API Gateway + {ic("aws-cognito")} Cognito JWT → VPC Link → internal ALB → {ic("si-fastapi")} API on {ic("aws-ecs")} ECS → {ic("aws-s3")} S3 + {ic("aws-sqs")} SQS → worker → {ic("aws-bedrock")} Bedrock (Claude + Guardrails) → {ic("aws-aurora")} Aurora → {ic("aws-eventbridge")} EventBridge <code>SummaryReady</code> back to TR. All AWS calls go through VPC endpoints (no NAT); data is KMS-encrypted.</p>')
o.append(table(['#','Step','What happens'],[
 ['1','📤 Upload','.docx via presigned URL; <code>POST /runs</code> → 202 + run_id'],
 ['2–3','📑 Parse and extract','python-docx in body order; sections, abstract, tables, refs → JSON'],
 ['4','🗄️ Store','Metadata in Aurora; files in S3 (KMS)'],
 ['5','🤖 Apply AI agent','Summary agent on Bedrock, versioned prompt'],
 ['6–7','🛡️ Validate and improve','Schema, grounding, Guardrails, repair retry, LLM judge, editor edits'],
 ['8','📊 Report','Result by MSC version; event to TR'],
 ['9','🚨 Exceptions (every step)','Retries, DLQ, FAILED state, logs with run_id, alarms'],
 ['10','📚 Knowledge loop','Approved summaries and feedback improve step 5']]))
o.append('<h3>☁️ AWS services and deployment</h3>')
o.append(table(['Layer','Phase 1 services'],[
 ['🔐 Entry and auth',f'{ic("aws-apigw")} API Gateway · {ic("aws-cognito")} Cognito · {ic("aws-elb")} ALB (public + internal) · VPC Link'],
 ['🖥️ Compute',f'{ic("aws-ecs")} ECS on {ic("aws-ec2")} EC2 t3.medium · {ic("aws-ecr")} ECR'],
 ['📨 Queue and events',f'{ic("aws-sqs")} SQS + DLQ · {ic("aws-eventbridge")} EventBridge · {ic("aws-sns")} SNS'],
 ['🗄️ Data',f'{ic("aws-aurora")} Aurora PostgreSQL Serverless v2 (pgvector) · {ic("aws-s3")} S3 · {ic("aws-kms")} KMS · {ic("aws-secrets")} Secrets Manager'],
 ['🤖 AI',f'{ic("aws-bedrock")} Bedrock Converse (Claude) + Guardrails'],
 ['📈 Observability',f'{ic("aws-cloudwatch")} CloudWatch · {ic("aws-xray")} X-Ray · {ic("aws-cloudtrail")} CloudTrail · Phoenix'],
 ['🧰 Stack',f'{ic("si-python")} Python · {ic("si-fastapi")} FastAPI · {ic("si-react")} React · {ic("si-postgresql")} SQLAlchemy / Alembic · {ic("si-pytest")} pytest / DeepEval · {ic("si-terraform")} Terraform · {ic("si-docker")} Docker']]))
o.append(table(['ECS service','Exposed via','Task size'],[
 [f'{ic("si-react")} React UI (Nginx)','Public ALB','0.25 vCPU · 0.5 GB'],
 [f'{ic("si-fastapi")} API (FastAPI)','API Gateway + Cognito → VPC Link → internal ALB','0.5 vCPU · 1 GB'],
 [f'{ic("si-python")} Worker','Not exposed (polls SQS)','1 vCPU · 2 GB']]))
o.append('<p>🚀 Git CI builds 3 images → ECR → task definitions → rolling deploy to ECS in the private app subnet. Aurora sits in an isolated DB subnet, reachable only from the ECS security group.</p>')
o.append('<h3>💰 Cost (DEV, per month)</h3>')
o.append(table(['Service','Sizing','$ / month'],[
 [f'{ic("aws-ec2")} ECS on EC2','t3.medium, 730 h','~$33'],[f'{ic("aws-aurora")} Aurora Serverless v2','~1 ACU, 6 h/day','~$24'],
 [f'{ic("aws-bedrock")} Bedrock Claude + Guardrails','800 runs (500 MSCs + 300 calibration)','~$92'],[f'{ic("aws-elb")} 2 ALBs','low LCU','~$43'],
 [f'{ic("aws-privatelink")} VPC interface endpoints','6 × 1 AZ; S3 gateway free','~$44'],[f'{ic("aws-s3")} ECR, S3, KMS, Secrets','5 GB images, 50 GB docs','~$4'],
 [f'{ic("aws-apigw")} API GW, SQS, EventBridge','&lt; 100K requests','~$3'],[f'{ic("aws-cloudwatch")} CloudWatch, X-Ray','15 GB logs','~$12'],
 [B('Total'),'',B('~$255 / month')]]))
o.append('<p><em>us-east-1 on-demand list prices; Claude at $2 / $10 per million input / output tokens. About $220 without calibration runs.</em></p>')
o.append('<h3>✅ Epic acceptance criteria</h3>')
o.append(ul(['DEV is built only by Terraform from CI; every service passes a smoke test.',
 'An editor uploads a .docx and gets a summary end to end; <code>SummaryReady</code> reaches TR.',
 'Golden set (25–30 MSCs): 100% schema-valid output, grounding and Guardrails applied, editor rating + judge score per MSC.',
 'A forced failure is retried, lands in the DLQ, marks the run FAILED and raises an alarm; logs carry run_id, never manuscript text.',
 'Throughput and cost report: p95 latency, MSCs / hour, cost per MSC, editor time saved.',
 'Frozen prompt + model version, signed-off metrics and a go / no-go for the MVP.',
 'Spend stays near ~$255 / month; environment destroyed or handed over at close-out.']))
# STORIES
o.append('<h2>📦 3. Stories</h2>')
o.append(table(['Story','WS','Deliverable','Done when','Priority'],[
 [f'{ic("aws-s3")} {k("UEP-13")} Content Repo and Data Source','WS2','S3 + Aurora data layer, schema, golden set','30 golden MSCs parse; no content lost',lz('HIGH','Red')],
 [f'{ic("aws-bedrock")} {k("UEP-14")} Agentic AI Framework','WS1','MSC Summary agent + framework core, calibration report','Runs end to end on the mock, then Bedrock',lz('HIGH','Red')],
 [f'{ic("si-fastapi")} {k("UEP-15")} REST API for Use Cases','WS3','API + worker on ECS, OpenAPI spec','Contract tests pass; TR calls it with a token',lz('HIGH','Red')],
 [f'{ic("si-react")} {k("UEP-16")} React JS UI Layer','WS4','Upload, status, review and rating screens','An editor reviews and rates a summary unaided',lz('HIGH','Red')],
 [f'{ic("aws-cloudwatch")} {k("UEP-17")} Exception Handling and Logging','WS5','Shared utilities, logs, traces, DLQ, alarms','A forced failure lands in the DLQ, alarms and shows in traces',lz('HIGH','Red')]]))
def story(key,icons,title,ws,desc,deliv,outcome,ac,tasks):
    s=f'<h3>{" ".join(ic(i,24) for i in icons)} {k(key)} {e(title)} {lz(ws,"Blue",True)}</h3>'
    s+=f'<p>📝 {desc}</p>'
    s+=panel('tip',f'<p>📦 {B("Deliverable:")} {deliv}</p><p>🏁 {B("Outcome:")} {outcome}</p>')
    s+='<ac:layout><ac:layout-section ac:type="two_equal"><ac:layout-cell><p><strong>✅ Acceptance criteria</strong></p>'+ul(ac)+'</ac:layout-cell><ac:layout-cell><p><strong>🛠️ Dev tasks</strong></p>'+ul(tasks)+'</ac:layout-cell></ac:layout-section></ac:layout>'
    return s
o.append(story('UEP-13',['aws-s3','aws-aurora','aws-kms'],'Content Repo and Data Source','WS2',
 'Secure store for manuscripts (S3 + KMS) and for run state, results and feedback (Aurora PostgreSQL, pgvector), so every summary traces to the MSC version that produced it.',
 'Terraform data module, Alembic schema, data-access layer, golden set loaded.','Any run is retrievable by run_id or MSC id + version.',
 ['Presigned upload lands in S3 under a run/MSC prefix, KMS-encrypted, no public access','Aurora only reachable from the ECS security group; creds in Secrets Manager','Migrations build the schema from scratch; pgvector enabled','Run status and results stored per MSC version','30 golden MSCs parse with warnings logged, no content lost'],
 ['Terraform: S3, KMS, Aurora SLv2, Secrets, S3 endpoint','S3 key layout + presigned helper','SQLAlchemy models + Alembic migrations','Repository / DAO layer','Seed scripts for samples and golden set','Local stack: Docker Compose, Postgres, MinIO']))
o.append(story('UEP-14',['aws-bedrock','si-anthropic','si-python'],'Agentic AI Framework','WS1',
 'Framework core plus the MSC Summary agent: Claude on Bedrock writes a grounded, schema-valid summary; Guardrails, repair retry and an LLM judge keep quality measurable.',
 'Summary agent on the framework core (runs lifecycle, registries, Bedrock adapter + mock, output contract) and the calibration report.','Signed-off quality metrics and a go / no-go for the MVP.',
 ['Workflow resolved from the YAML registry (version, runtime, retrieval mode, human review)','Output valid against the schema; one repair retry, then flagged','Every statement grounded in MSC sections; Guardrails pass','Judge score, prompt version and model id stored per result','Adding a 2nd solution touches only solutions/ and one YAML'],
 ['Bedrock model access + Guardrail','Bedrock adapter (Converse, timeouts, retries) + mock','Workflow and prompt registries (YAML, Jinja2)','Summary agent logic, map-reduce for long MSCs','Output schema, validators, repair retry','LLM judge; feedback capture for the knowledge loop']))
o.append(story('UEP-15',['si-fastapi','aws-apigw','aws-sqs'],'REST API for Use Cases','WS3',
 'FastAPI service and SQS worker on ECS behind API Gateway + Cognito, so TR and the UI can submit manuscripts and get summaries asynchronously.',
 'API + worker deployed on ECS, OpenAPI spec and contract tests.','A manuscript sent to the API yields a stored summary and a SummaryReady event in TR, with no manual step.',
 ['<code>POST /runs</code> → 202 + run_id; no valid JWT → 401','<code>GET /runs/{id}</code> returns status and result with prompt / model version','Event published to EventBridge on completion','Only API Gateway is public; internal ALB and worker are private','5 sample MSCs complete end to end'],
 ['FastAPI scaffold, Pydantic models, OpenAPI','/runs, presigned upload, status, result, feedback','Worker: SQS claim, parse, extract, call agent','EventBridge publisher','Terraform: API GW, Cognito, VPC Link, ALB, SQS, ECS','Dockerfiles, CI to ECR, rolling deploy; contract tests']))
o.append(story('UEP-16',['si-react','si-nginx','aws-elb'],'React JS UI Layer','WS4',
 'Editor screens to upload a manuscript, follow its run, and review, edit and rate the AI summary. Served by Nginx on ECS behind the public ALB.',
 'React UI in DEV with upload, status and review screens on the REST API.','Editors review the golden set themselves; ratings and edits feed calibration.',
 ['Only Cognito-signed-in users get in','Upload creates a run with live status','Review shows summary side by side with grounding references and flags','Edit, approve / reject and rating are saved','Failed runs show a clear message, never a stack trace'],
 ['React scaffold, routing, Cognito auth, API client','Upload screen (presigned URL)','Run list and detail with status polling','Side-by-side review: refs, flags, edit, rate','Nginx image, CI to ECR, ECS behind public ALB','Component tests and DEV smoke test']))
o.append(story('UEP-17',['aws-cloudwatch','aws-xray','si-opentelemetry'],'Exception Handling and Logging','WS5',
 'Consistent error handling, logging and tracing across API, worker and agent, so failed runs are caught, retried and diagnosed fast without exposing manuscript text.',
 'Shared Python utilities (errors, logging, retry, config, AWS helpers) plus dashboard, alarms, X-Ray, Phoenix and CloudTrail in DEV.','Every failed run is retried, parked in the DLQ with an alert, and traceable by run_id in minutes.',
 ['Retryable errors back off; after N tries → DLQ, run FAILED with an error code','JSON logs with run_id and step; no manuscript text','Run traceable across API, worker and Bedrock in X-Ray; LLM calls in Phoenix','DLQ depth, error-rate and latency alarms notify SNS','CloudTrail enabled for the DEV account'],
 ['Error taxonomy and exception classes','Utilities: config, structlog, correlation-id, tenacity retry, AWS helpers','SQS redrive + DLQ; FAILED handling','OpenTelemetry → X-Ray; Phoenix for LLM traces','Terraform: log groups, dashboard, alarms, SNS, CloudTrail','Log redaction filter; forced-failure tests']))
o.append('<h2>🔗 4. Related and proposed work</h2>')
o.append(table(['Item','Why it matters','Status'],[
 [f'{ic("si-terraform")} {k("UEP-11")} Sandbox for Editorial POC: CSRD (WS6)','CSRD approval, DEV account, SSO, Bedrock access and Terraform from CI; blocks the AWS deployment',lz('LINK TO EPIC AS BLOCKER','Purple')],
 [f'{ic("si-pytest")} WS7 Evaluation and calibration (new story)','Golden set, LLM judge, metrics, calibration runs, throughput and cost report; owns the go / no-go evidence',lz('PROPOSED','Yellow')]]))
open('confluence_body.xml','w').write(''.join(o)); print(len(''.join(o)))
