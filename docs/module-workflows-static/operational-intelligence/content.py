"""OI use cases for '8. Operational Intelligence [OI] - Prioritized Use Cases' (page 3569188892, /wiki/x/HIC91).
Collated from the OI requirements page (3567943726, OI-REQ-001..029) and the OI rows 84-100 of
'Editorial Strategy - All Modules (Use Cases)' (3533275158), renumbered 1-27 in workflow order.
Priority/complexity/MVP come from that module page; rows marked 'new' cover requirements the module
page did not have, and their ratings are proposals."""

STAGES = {
    "FND": ("Data Foundation", "#15803D"),
    "FLW": ("Flow Intelligence", "#1D4ED8"),
    "RSK": ("Risk and Exceptions", "#B45309"),
    "CAP": ("Capacity, Effort and Cost", "#7C3AED"),
    "PAR": ("Participants and Automation", "#BE185D"),
    "EXP": ("Compare and Experiment", "#0369A1"),
    "GOV": ("Trust and Governance", "#0F766E"),
}
STAGE_LOZ = {"FND": "Green", "FLW": "Blue", "RSK": "Yellow", "CAP": "Purple", "PAR": "Red", "EXP": "Blue", "GOV": "Green"}

# sl, title, priority, complexity, mvp, dependency, stage, lucide icon, requirement refs
UC = [
    (1, 'Provide an Analyst role and a restricted analytics workspace to define governed calculations, with a plain-language definition shown to end users', 'Must Have', 'Medium', 'YES', 'IAM; analytics workspace', 'FND', 'user-cog', 'OI-REQ-001'),  # new
    (2, 'Let analysts build the dashboards each class of user sees and the push reports sent to editorial users', 'Must Have', 'Medium', 'YES', 'CW (dashboards); WC (notifications)', 'FND', 'layout-dashboard', 'OI-REQ-001'),  # new
    (3, 'Make every new data element from workflow configuration or third-party tools reportable automatically, in UEP and in external systems such as NERDS', 'Must Have', 'High', 'YES', 'WC (configuration); IA (tool results); Snowflake (NERDS)', 'FND', 'database-zap', 'OI-REQ-002'),  # new
    (4, 'Keep analytics and data exports working in lower development and test tiers', 'Should Have', 'Medium', 'YES', 'GTS environments; Snowflake (NERDS)', 'FND', 'server-cog', 'OI-REQ-003'),  # new
    (5, 'Show editorial performance as one connected end-to-end flow, including returns, parallel work, reassignments and configured routes', 'Must Have', 'High', 'YES', 'All modules (events); SIC', 'FLW', 'workflow', 'OI-REQ-004'),  # 84
    (6, 'Measure inflow, outflow, volume, throughput, inventory, WIP, backlog, rework and avoidable loops', 'Must Have', 'Medium', 'YES', 'WC (work states)', 'FLW', 'chart-no-axes-gantt', 'OI-REQ-005'),  # 85
    (7, 'Break elapsed time into active processing, participant response, external service, transition, legitimate pause and other waiting time', 'Must Have', 'Medium', 'YES', 'WC (work states); CW (activity)', 'FLW', 'timer', 'OI-REQ-006'),  # 85
    (8, 'Show work state (active, waiting, blocked, paused, overdue, exception) with the accountable owner and dependency', 'Must Have', 'Medium', 'YES', 'WC; TR', 'FLW', 'list-todo', 'OI-REQ-007'),  # 86
    (9, 'Compare current performance with history and trends, separating real change from population, configuration or definition changes', 'Should Have', 'Medium', 'YES', 'None', 'FLW', 'chart-line', 'OI-REQ-008'),  # 87
    (10, 'Detect bottlenecks and emerging backlog, including delay displaced to the next stage', 'Should Have', 'High', 'NO', 'WC', 'RSK', 'traffic-cone', 'OI-REQ-009'),  # 88
    (11, 'Compare observed performance with SLAs, targets, thresholds and guardrails, keeping where and to whom each applies', 'Should Have', 'Medium', 'YES', 'WC (SLA definitions)', 'RSK', 'gauge', 'OI-REQ-010'),  # 89
    (12, 'Characterise exceptions and operational signals with context: what changed, why it matters, evidence, affected population and owner', 'Should Have', 'Medium', 'NO', 'WC; IA', 'RSK', 'siren', 'OI-REQ-011'),  # 90
    (13, 'Distinguish workload, capacity, burden and availability for editors and reviewers, without individual performance scoring', 'Must Have', 'Medium', 'YES', 'TR; RD', 'CAP', 'users-round', 'OI-REQ-012, OI-REQ-013'),  # 91
    (14, 'Measure administrative effort and avoidable rework where the evidence is reliable', 'Nice to Have', 'High', 'NO', 'GR; TR', 'CAP', 'hand', 'OI-REQ-014'),  # 92
    (15, 'Assess whether growth in demand is absorbed by better flow rather than more effort, backlog or workarounds', 'Nice to Have', 'Medium', 'NO', 'None', 'CAP', 'trending-up', 'OI-REQ-015'),  # 93
    (16, 'Track provider and service performance, turnaround, rework and cost, separating cost and effort components', 'Nice to Have', 'Medium', 'NO', 'IA (providers); SIC', 'CAP', 'wallet', 'OI-REQ-026, OI-REQ-027'),  # 99
    (17, 'Connect the reviewer funnel: discovery, invite, accept, decline, non-response, replacement and completed review', 'Should Have', 'Medium', 'YES', 'RD; WC', 'PAR', 'funnel', 'OI-REQ-016'),  # 94
    (18, 'Measure adoption and engagement against defined product questions, separate from successful use', 'Nice to Have', 'Medium', 'NO', 'CW', 'PAR', 'mouse-pointer-click', 'OI-REQ-017'),  # 95
    (19, 'Combine behavioural evidence with experience research (trust, clarity, burden) when telemetry alone cannot explain it', 'Nice to Have', 'Medium', 'NO', 'CW; user research', 'PAR', 'message-square-quote', 'OI-REQ-018'),  # 95
    (20, 'Evaluate automation and recommendations by their effects: acceptance, overrides, corrections and shifted burden', 'Should Have', 'Medium', 'YES', 'TR; RD; GR', 'PAR', 'bot', 'OI-REQ-019'),  # 96
    (21, 'Compare journals, portfolios, manuscript types, workflow configurations, providers and time periods', 'Should Have', 'High', 'NO', 'None', 'EXP', 'git-compare-arrows', 'OI-REQ-020'),  # 97
    (22, 'Flag invalid or qualified comparisons caused by differences in population, definition, policy or data completeness', 'Should Have', 'High', 'NO', 'None', 'EXP', 'octagon-alert', 'OI-REQ-021'),  # 97
    (23, 'Separate common portfolio patterns from legitimate local journal variation', 'Nice to Have', 'Medium', 'NO', 'None', 'EXP', 'map', 'OI-REQ-022'),  # new
    (24, 'Run controlled evaluations (pilots, phased rollouts, comparison groups) with valid baselines and confounders recorded', 'Nice to Have', 'High', 'NO', 'GR; TR; governance', 'EXP', 'flask-conical', 'OI-REQ-023, OI-REQ-024'),  # 98
    (25, 'Evaluate intended, downstream, unintended and scaled effects of a change', 'Nice to Have', 'High', 'NO', 'WC; governance', 'EXP', 'chart-spline', 'OI-REQ-025'),  # new
    (26, 'Keep evidence quality, provenance and continuity through transfers, resubmissions and provider changes, with role-scoped access to insights', 'Must Have', 'Medium', 'YES', 'SIC; IAM', 'GOV', 'file-check', 'OI-REQ-028'),  # 100
    (27, 'Distinguish authoritative source evidence from derived measures, forecasts and targets; corrections never silently rewrite history', 'Must Have', 'Medium', 'YES', 'SIC', 'GOV', 'badge-check', 'OI-REQ-029'),  # new
]

REQ_GROUPS = [
    ("Environments", "OI-REQ-001 to 003"),
    ("End-to-end workflow and flow intelligence", "OI-REQ-004 to 008"),
    ("Bottleneck, backlog, exception and operational-risk intelligence", "OI-REQ-009 to 011"),
    ("Workload, capacity, effort and scalability intelligence", "OI-REQ-012 to 015"),
    ("Participant, reviewer-funnel, recommendation and automation intelligence", "OI-REQ-016 to 019"),
    ("Comparative intelligence and evidence interpretation", "OI-REQ-020 to 022"),
    ("Experimentation and evaluation", "OI-REQ-023 to 025"),
    ("Provider, service, cost and economic intelligence", "OI-REQ-026 to 027"),
    ("Trustworthy, continuous and appropriately used operational evidence", "OI-REQ-028 to 029"),
]
