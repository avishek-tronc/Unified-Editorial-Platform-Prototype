# Tracks, tasks (deck levers) and sub-tasks for the MSC Summary POC. Source: Base AI Framework deck v3 (2 Dec 2026), slides 4-7.
TRACKS = [
 ("A", "Env Provisioning", "#0033A0", "Week 1 · 30 Nov – 4 Dec 2026", "04 Dec 2026", [
   (1, "Select an environment", ["Confirm DEV account for the POC", "Sandbox only for spikes; Stage later for hardening", "Decide the AWS region (still TBD)"],
       "DEV account for the POC; Sandbox only for spikes; Stage later for hardening."),
   (2, "Environment provisioning in DEV", ["SSO and IAM roles", "Region, VPC, subnets, VPC endpoints (no NAT)", "Bedrock model access (Claude)", "Tags and budget alarm"],
       "SSO and IAM roles, region, VPC, Bedrock model access (Claude), tags and budget alarm."),
   (3, "AWS services to be used", ["API Gateway + Cognito, VPC Link, ALBs", "ECS on EC2 (t3.medium) + ECR", "SQS + DLQ, EventBridge, SNS", "Aurora PostgreSQL (pgvector), S3, KMS", "Bedrock Converse + Guardrails", "CloudWatch, X-Ray (Phoenix for LLM traces)"],
       "API GW, ECS on EC2, ECR, SQS, S3, Aurora, Bedrock, EventBridge, CloudWatch (full list in Section 2.2)."),
   (4, "Terraform script creation", ["One module per concern: network, data, queue, compute, AI, observability", "Remote state in S3"],
       "One module per concern: network, data, queue, compute, AI, observability; state in S3."),
   (5, "Terraform script execution", ["plan, review, apply from CI", "Outputs (queue URL, bucket, DB endpoint, role ARNs) become app config"],
       "plan, review, apply from CI; outputs (queue URL, bucket, DB, role ARNs) become app config."),
 ]),
 ("B", "Service Implementation and Execution", "#2F6EBA", "Week 2 · 7 – 11 Dec 2026", "11 Dec 2026", [
   (6, "Environment readiness and sample data", ["Push react-ui, api-service, worker-service images to ECR; deploy to ECS", "Smoke test each service", "Run 5 sample MSCs end to end (workflow steps 1–8)", "Load the 25–30 MSC golden set"],
       "Smoke test each service; 5 sample MSCs end to end; load the 25–30 MSC golden set."),
   (7, "POC execution and result validation", ["Run the golden set through the 10-step workflow", "Schema and grounding checks (Guardrails)", "Editor rating in TR and LLM judge", "Exception handling: retries, DLQ, FAILED runs"],
       "Run the golden set; schema and grounding checks; editor rating and LLM judge."),
 ]),
 ("C", "Results Calibration", "#0F7B6C", "Week 3 · 14 – 18 Dec 2026", "18 Dec 2026", [
   (8, "Model calibration and result improvement", ["Tune prompts and model choice", "Set confidence thresholds", "Per-section map-reduce if the golden set needs it", "Feed approved summaries into the KB (step 10)"],
       "Tune prompts, model choice and confidence thresholds; map-reduce per section if needed."),
   (9, "Throughput and efficiency check", ["p95 latency and MSCs per hour", "Cost per MSC", "Editor time saved against today's manual read"],
       "p95 latency, MSCs per hour, cost per MSC, editor time saved against today's manual read."),
   (10, "Final optimised result", ["Freeze prompt and model version", "Sign off metrics", "Go / no-go for the MVP build"],
       "Frozen prompt and model version, signed-off metrics, go / no-go for the MVP build. Final result due 18 Dec 2026."),
 ]),
 ("D", "Close-out", "#5B6B7F", "After sign-off · by 8 Jan 2027", "08 Jan 2027", [
   (11, "Decommissioning of the environment", ["Export results and logs", "Keep KB snapshot if POC 2–3 reuse it", "terraform destroy after sign-off, or hand over to POC 2–3"],
       "terraform destroy after sign-off; export results and logs; keep KB snapshot if POC 2–3 reuse it."),
 ]),
]

STEPS = [
 (1, "MSC upload", ".docx via presigned URL; POST /runs returns 202 + run_id", "API Gateway · ECS · S3"),
 (2, "Parse", "python-docx in body order; parse warnings logged", "SQS · ECS worker"),
 (3, "Content extraction", "Sections, abstract, tables, captions, refs to JSON", "ECS worker"),
 (4, "Store", "Metadata in Postgres; material in S3 (KMS)", "Aurora PostgreSQL · S3"),
 (5, "Apply AI agent", "Summary agent runs the business logic, versioned prompt", "Bedrock (Claude) · Knowledge Bases (later)"),
 (6, "Review and validate", "Schema, grounding, Guardrails; editor review in TR", "Bedrock Guardrails · TR UI"),
 (7, "Improve outcome", "Repair retry, LLM judge, editor edits fed back", "Bedrock · Aurora"),
 (8, "Report and store", "Result by MSC version; SummaryReady event to TR", "Aurora · EventBridge"),
 (9, "Exception handling and logging (every step)", "SQS retries with backoff, DLQ after N tries, run marked FAILED; structured logs with run_id, no manuscript text; alarms", "SQS DLQ · CloudWatch · X-Ray · SNS"),
 (10, "Knowledge base building (loop from 6–8 back to 5)", "Approved summaries, editor feedback and journal scope are embedded into a KB that the agent retrieves from in step 5", "Bedrock Knowledge Bases · Aurora pgvector"),
]

# Solution architecture components (deck slide 4). Call order labels 1-11 as on the figure.
ARCH = [
 ("Users and UI", "Editors in TR · S3 + CloudFront", "React build served as a static UI; editors upload manuscripts and review results", "1 JWT", "1, 6, 7"),
 ("Entry and auth", "API Gateway + Cognito JWT authorizer", "Single entry point; VPC Link to the internal ALB in the private VPC", "1 JWT, 2 VPC Link", "1"),
 ("Control", "Workflow Lookup (YAML in git)", "Resolves solution + version from the workflow registry; picks runtime, retrieval (none, RAG, SQL or hybrid) and human review", "5", "5"),
 ("Compute", "API · ECS service (FastAPI)", "/runs endpoint, presigned upload URL, enqueues the run. Later: authz, decisions, streaming", "3 enqueue", "1"),
 ("Compute", "Worker · ECS service", "Claims the run; parse, extract, run agent, validate, improve. Later: planner, runtimes, retrieval, breaker", "4 claim, 6 files, 7 AI + RAG, 8 publish", "2, 3, 5, 6, 7"),
 ("Data", "Aurora PostgreSQL · pgvector", "Run state and results. Later: reference data, registries, hashes, audit log, sessions", "", "4, 8, 10"),
 ("Regional services", "SQS + DLQ", "One queue per solution; retries with backoff; failed runs to the DLQ", "3, 4", "2, 9"),
 ("Regional services", "S3 + KMS", "Documents and results, encrypted at rest. Later: source docs", "6 files", "1, 4, 8"),
 ("Regional services", "Bedrock: Converse + Guardrails", "Claude summary agent and LLM judge; Guardrails for grounding and PII. Later: Knowledge Bases", "7 AI + RAG", "5, 6, 7, 10"),
 ("Regional services", "EventBridge", "AgentRunCompleted event back to TR. Later: Scheduler", "8 publish, 9 back to TR", "8"),
 ("Operations", "CloudWatch, X-Ray, Phoenix", "Logs, metrics, alarms and traces per run; Phoenix for LLM traces", "", "9"),
 ("Later phases", "Publishing Intelligence Services (in-house)", "Researcher's metadata, journals and review history, read-only over a private link; synced by an ingestion task to S3, KB and Aurora", "10 sync, 11 load", "10"),
 ("Later phases", "ElastiCache, Eval runner, A2A agents", "Valkey cache and sessions; nightly DeepEval runs; remote skill agents", "", "–"),
]

# AWS services, libraries and tools by layer (deck slide 5): (layer, Phase 1 POC, later phases)
SERVICES = [
 ("Entry, auth", "API Gateway, Cognito, VPC Link, Internal ALB", "Authz policy, SSE streaming"),
 ("Compute", "ECS, ECR", "Worker pools, Ingestion task, Eval task, A2A agents"),
 ("Queue, events", "SQS + DLQ, EventBridge, SNS", "EventBridge Scheduler"),
 ("Data", "Aurora PostgreSQL, S3, KMS", "Reference data, Registries, Audit log, ElastiCache, Workflow state"),
 ("AI services", "Bedrock Converse, Guardrails", "Knowledge Bases, Fallback models"),
 ("Retrieval", "None (workflow flag)", "RAG, SQL lookup, Hybrid, Metadata filters"),
 ("In-house sources", "TR events", "Source registry, Private link / VPN, Scheduled sync"),
 ("Runtimes", "Sequential runner", "Parallel runner, LangGraph, a2a-sdk"),
 ("Registries", "Workflows (YAML), Prompt", "Agents, Sources, Capabilities"),
 ("Reliability", "tenacity, Timeouts, DLQ, Result reuse", "Circuit breaker, Planner, Change detection"),
 ("Observability", "structlog, OpenTelemetry, CloudWatch, X-Ray, Phoenix", "Audit log, Cost analytics, Alerts"),
 ("Evaluation", "pytest, DeepEval, Golden set, Bedrock judge", "Eval runner, Regression set"),
 ("Libraries", "FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, boto3, python-docx, Jinja2", "langgraph, a2a-sdk, valkey-py, sse-starlette"),
 ("Dev, delivery", "Docker Compose, LocalStack, MinIO, pytest, moto, ruff, uv, Terraform, CI", "Nightly eval in CI"),
]

# Deployment (deck slide 6): (service, task, ECR repo, exposed via, size)
DEPLOY = [
 ("React app", "Nginx task", "react-ui", "Public ALB", "0.25 vCPU · 0.5 GB"),
 ("API", "FastAPI task", "api-service", "API Gateway + Cognito → VPC Link → internal ALB", "0.5 vCPU · 1 GB"),
 ("Worker", "Python worker, polls SQS", "worker-service", "Not exposed; SQS only", "1 vCPU · 2 GB"),
]

# Lever 12 cost (deck slide 7)
COST = [
 ("ECS on EC2 host", "t3.medium 730 h + 30 GB", "~$33"),
 ("Aurora Serverless v2", "~1 ACU, 6 h/day, 20 GB", "~$24"),
 ("Bedrock: Claude + Guardrails", "800 runs, ~37K in / 3K out", "~$92"),
 ("Load balancers (2 ALBs)", "low LCU, 2 public IPv4", "~$43"),
 ("VPC interface endpoints", "6 × 1 AZ; S3 gateway free", "~$44"),
 ("ECR, S3, KMS, Secrets", "5 GB images, 50 GB docs", "~$4"),
 ("API GW, SQS, EventBridge", "< 100K req; Cognito free", "~$3"),
 ("CloudWatch, X-Ray", "15 GB logs, alarms, traces", "~$12"),
]
