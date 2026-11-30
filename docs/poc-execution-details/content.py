# Tracks, tasks (deck levers) and sub-tasks for the MSC Summary POC. Source: Base AI Framework deck, slides 7-8 (content slides 5-6).
TRACKS = [
 ("A", "Env Provisioning", "#0033A0", "Week 1 · 30 Nov – 4 Dec 2026", "04 Dec 2026", [
   (1, "Select an environment", ["Confirm DEV account for the POC", "Sandbox only for spikes; Stage later for hardening", "Decide the AWS region (still TBD)"],
       "DEV account for the POC; Sandbox only for spikes; Stage later for hardening."),
   (2, "Environment provisioning in DEV", ["SSO and IAM roles", "Region, VPC, subnets, VPC endpoints", "Bedrock model access (Claude)", "Tags and budget alarm"],
       "SSO and IAM roles, region, VPC, Bedrock model access (Claude), tags and budget alarm."),
   (3, "AWS services to be used", ["API Gateway (Cognito or TR auth)", "ECS Fargate (Runs API + Summary worker)", "SQS run queue + DLQ, EventBridge", "S3, Aurora PostgreSQL (pgvector)", "Bedrock: Claude, Guardrails, Knowledge Bases", "CloudWatch, X-Ray, SNS, KMS, Secrets Manager"],
       "API Gateway, Fargate, SQS, S3, Aurora PostgreSQL, Bedrock, EventBridge, CloudWatch (full list in Section 2)."),
   (4, "Terraform script creation", ["One module per concern: network, data, queue, compute, AI, observability", "Remote state in S3"],
       "One module per concern: network, data, queue, compute, AI, observability; state in S3."),
   (5, "Terraform script execution", ["plan, review, apply from CI", "Outputs (queue URL, bucket, DB endpoint, role ARNs) become app config"],
       "plan, review, apply from CI; outputs (queue URL, bucket, DB, role ARNs) become app config."),
 ]),
 ("B", "Service Implementation and Execution", "#2F6EBA", "Week 2 · 7 – 11 Dec 2026", "11 Dec 2026", [
   (6, "Environment readiness and sample data", ["Deploy Runs API and Summary worker on Fargate", "Smoke test each service", "Run 5 sample MSCs end to end (workflow steps 1–8)", "Load the 25–30 MSC golden set"],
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
 (1, "MSC upload", ".docx via presigned URL; POST /runs returns 202 + run_id", "API Gateway · Fargate · S3"),
 (2, "Parse", "python-docx in body order; parse warnings logged", "SQS · Fargate worker"),
 (3, "Content extraction", "Sections, abstract, tables, captions, refs to JSON", "Fargate worker"),
 (4, "Store", "Metadata in Postgres; material in S3 (KMS)", "Aurora PostgreSQL · S3"),
 (5, "Apply AI agent", "Summary agent runs the business logic, versioned prompt", "Bedrock (Claude) · Knowledge Bases"),
 (6, "Review and validate", "Schema, grounding, Guardrails; editor review in TR", "Bedrock Guardrails · TR UI"),
 (7, "Improve outcome", "Repair retry, LLM judge, editor edits fed back", "Bedrock · Aurora"),
 (8, "Report and store", "Result by MSC version; SummaryReady event to TR", "Aurora · EventBridge"),
 (9, "Exception handling and logging (every step)", "SQS retries with backoff, DLQ after N tries, run marked FAILED; structured logs with run_id, no manuscript text; alarms", "SQS DLQ · CloudWatch · SNS"),
 (10, "Knowledge base building (loop from 6–8 back to 5)", "Approved summaries, editor feedback and journal scope are embedded into a KB that the agent retrieves from in step 5", "Bedrock Knowledge Bases · Aurora pgvector"),
]

ARCH = [
 ("Entry and API", "API Gateway", "/runs endpoint; Cognito or TR auth", "1"),
 ("Entry and API", "ECS Fargate · Runs API", "FastAPI /runs, presigned upload URL", "1"),
 ("Queueing and events", "Amazon SQS (+ DLQ)", "Run queue; retries with backoff; failed runs to DLQ for replay", "2, 9"),
 ("Compute", "ECS Fargate · Summary worker", "Parse, extract, run agent, validate, improve. Fargate chosen for long runs without Lambda's 15-minute limit or EKS effort", "2, 3, 5, 6, 7"),
 ("Data stores", "Amazon S3 (KMS)", "Original .docx, extracted JSON, figures, reports", "1, 4, 8"),
 ("Data stores", "Aurora PostgreSQL Serverless v2", "MSC metadata, runs, results, pgvector", "4, 8, 10"),
 ("AI", "Amazon Bedrock: Claude via Converse", "Summary agent, versioned prompts, LLM judge", "5, 7"),
 ("AI", "Bedrock Guardrails", "PII, grounding, content filters", "6"),
 ("AI", "Bedrock Knowledge Bases", "Titan embeddings into pgvector", "10"),
 ("Queueing and events", "Amazon EventBridge", "SummaryReady event to TR", "8"),
 ("Operations and security", "CloudWatch, X-Ray, SNS", "Logs, metrics, alarms; traces per run; alerts to ops", "9"),
 ("Operations and security", "AWS KMS, Secrets Manager, private VPC + endpoints", "S3 and DB encryption; DB credentials; no public data path", "all"),
]

COST = [
 ("API Gateway, SQS, EventBridge", "Low POC volume", "< $5"),
 ("ECS Fargate (API + worker)", "2 tasks, 1 vCPU / 2 GB", "~$40"),
 ("Aurora PostgreSQL Serverless v2", "0.5–2 ACU, pgvector", "~$80"),
 ("S3, KMS, Secrets Manager", "< 50 GB, 1 key, 2 secrets", "~$5"),
 ("Bedrock: Claude", "~1,000 runs incl. retries, judge", "~$150"),
 ("Bedrock Knowledge Bases", "Embeddings of outcomes", "< $5"),
 ("VPC: NAT gateway, endpoints", "1 NAT, 4 endpoints", "~$65"),
 ("CloudWatch, X-Ray", "Logs, metrics, traces", "~$15"),
]
