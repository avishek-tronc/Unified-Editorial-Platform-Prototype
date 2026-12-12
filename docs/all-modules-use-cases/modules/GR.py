"""GR use cases for '1. Guidance and Readiness [GR] - Prioritized Use Cases' (page 3579281410, /wiki/x/AoBX1Q).
Collated from the GR requirements page (3577708575, /wiki/x/H4A-1Q, GR-REQ-001..022) and the GR rows 1-15 of
'Editorial Strategy - All Modules (Use Cases)' (3533275158), split/extended to 24 in workflow order.
Priority/complexity/MVP come from that module page; rows marked 'new' cover requirements the module
page did not have, and their ratings are proposals."""

STAGES = {
    "SET": ("Setup and Configuration", "#475569"),
    "CTX": ("Context and Timing", "#1D4ED8"),
    "ASM": ("Readiness Assessment", "#15803D"),
    "FBK": ("Findings and Author Control", "#B45309"),
    "COR": ("Correction and Reuse", "#BE185D"),
    "DST": ("Destination Guidance", "#0369A1"),
    "POL": ("Policy and Safeguards", "#7C3AED"),
    "STS": ("Readiness Status", "#0F766E"),
    "EVD": ("Evidence and Learning", "#9333EA"),
}
STAGE_LOZ = {"SET": "Grey", "CTX": "Blue", "ASM": "Green", "FBK": "Yellow", "COR": "Red",
             "DST": "Blue", "POL": "Purple", "STS": "Green", "EVD": "Purple"}

# sl, title, priority, complexity, mvp, dependency, stage, lucide icon, requirement refs
UC = [
    (1, 'Configure readiness rules once for journals, manuscript types, special collections, publication models and entry routes, instead of separate submission products', 'Must Have', 'High', 'YES', 'Configuration service; SIC (manuscript type, destination)', 'SET', 'settings-2', 'GR-REQ-019'),  # 14
    (2, 'Show the Author only the expectations that apply now, separating ACS-wide, destination, policy-derived and advisory items', 'Must Have', 'Medium', 'YES', 'SIC (manuscript type, destination); policy owners', 'CTX', 'list-checks', 'GR-REQ-001'),  # 1
    (3, 'Reconcile overlapping instructions into one coherent instruction, and surface genuine conflicts to the owning authority', 'Should Have', 'High', 'NO', 'Policy owners; configuration service', 'CTX', 'git-merge', 'GR-REQ-002'),  # new
    (4, 'Give readiness and destination feedback before formal submission (preparation, upload, on request), with no journal choice or irreversible step needed', 'Must Have', 'Medium', 'YES', 'SIC', 'CTX', 'clock-arrow-up', 'GR-REQ-003'),  # 2
    (5, 'Check completeness and technical readiness of files, figures, references, SI, data, statements and accessibility materials', 'Must Have', 'Medium', 'YES', 'SIC (components)', 'ASM', 'file-check-2', 'GR-REQ-004'),  # 3
    (6, 'Match checks to the next activity (initial, invited, revision, resubmission, transfer); never block early work for production-only items', 'Must Have', 'Medium', 'YES', 'SIC (lifecycle stage); TR (transfer)', 'ASM', 'layers-3', 'GR-REQ-004'),  # new
    (7, 'Check metadata readiness against authoritative sources, without creating a second manuscript record', 'Must Have', 'Medium', 'YES', 'SIC (authoritative metadata)', 'ASM', 'tags', 'GR-REQ-005'),  # 4
    (8, 'Classify each finding by condition, progression impact and basis (rule, probabilistic, recommendation or human determination)', 'Must Have', 'Medium', 'YES', 'None', 'FBK', 'scan-search', 'GR-REQ-006'),  # 5
    (9, 'Explain each finding: what was found, why it matters now and how to fix it', 'Must Have', 'Medium', 'YES', 'None', 'FBK', 'message-circle-warning', 'GR-REQ-007'),  # 5
    (10, 'Let the Author correct information, mark a false positive, add evidence, request review or continue past an advisory finding', 'Should Have', 'Low', 'YES', 'WC (review request)', 'FBK', 'hand-helping', 'GR-REQ-008'),  # 6
    (11, 'Prioritize or suppress redundant, immaterial or low-confidence feedback', 'Should Have', 'Medium', 'NO', 'OI (evidence on burden)', 'FBK', 'filter', 'GR-REQ-009'),  # 7
    (12, 'Fix a single issue without restarting unrelated work', 'Must Have', 'High', 'YES', 'SIC (versions); WC', 'COR', 'wrench', 'GR-REQ-010'),  # 8
    (13, 'Reuse trustworthy information across returns, revisions, resubmissions and transfers instead of re-entering it', 'Must Have', 'Medium', 'YES', 'SIC (record, versions); TR (transfers)', 'COR', 'recycle', 'GR-REQ-010'),  # new
    (14, 'Reassess only the findings affected by a material change and show what is resolved, open, new or superseded', 'Must Have', 'High', 'YES', 'SIC (change signals); WC', 'COR', 'refresh-cw', 'GR-REQ-011'),  # 8
    (15, 'Suggest plausible ACS destinations with the evidence and limits, or say when no credible option exists', 'Should Have', 'High', 'NO', 'TR; SIC', 'DST', 'compass', 'GR-REQ-012'),  # 9
    (16, 'Capture the Author destination preference and any routing authorization, and pass it to TR without routing', 'Must Have', 'Medium', 'YES', 'TR', 'DST', 'send', 'GR-REQ-013'),  # 10
    (17, 'Explain applicable policy (AI use, licensing, funder, disclosure) in context, marked as policy-derived', 'Should Have', 'Medium', 'NO', 'IA; policy owners', 'POL', 'scale', 'GR-REQ-014'),  # 11
    (18, 'Show the readiness impact of external determinations (integrity, COI, sanctions) without re-adjudicating them', 'Should Have', 'Medium', 'NO', 'IA', 'POL', 'shield-alert', 'GR-REQ-015'),  # 12
    (19, 'Never use nationality, geography, institutional prestige or reputation as evidence of quality or fit', 'Must Have', 'Low', 'YES', 'Policy owners; OI (monitoring)', 'POL', 'user-x', 'GR-REQ-016'),  # new
    (20, 'Publish a reusable readiness status (what, source, when, significance, disposition) for Editors and other modules', 'Must Have', 'Medium', 'YES', 'SIC; TR; CW', 'STS', 'clipboard-check', 'GR-REQ-017'),  # 13
    (21, 'Limit readiness visibility to what each role needs and is authorised to see', 'Must Have', 'Medium', 'YES', 'IAM; CW (role views)', 'STS', 'eye-off', 'GR-REQ-018'),  # new
    (22, 'Generate evidence on correction loops, repeated entry and administrative returns, including passed versus bypassed checks', 'Should Have', 'Low', 'NO', 'OI', 'EVD', 'repeat', 'GR-REQ-020'),  # 15
    (23, 'Connect destination guidance with Author choices and later outcomes, without treating uptake as proof of quality', 'Should Have', 'Low', 'NO', 'OI; TR', 'EVD', 'route', 'GR-REQ-021'),  # 15
    (24, 'Run controlled evaluations of guidance, timing and readiness logic without changing policy, standards or Author rights', 'Should Have', 'Low', 'NO', 'OI; governance', 'EVD', 'flask-conical', 'GR-REQ-022'),  # 15
]

REQ_GROUPS = [
    ("Contextual guidance and timing", "GR-REQ-001 to 003", ["Present the expectations that apply now", "Reconcile overlapping instructions", "Make guidance and feedback available early enough to prevent rework"]),
    ("Readiness assessment", "GR-REQ-004 to 005", ["Assess completeness and technical readiness for the next activity", "Assess metadata readiness using authoritative manuscript information"]),
    ("Findings, feedback and Author control", "GR-REQ-006 to 009", ["Distinguish what the finding means, how it affects progression, and how it was reached", "Explain actionable findings and how to resolve them", "Let Authors respond to potentially incorrect findings", "Suppress or deprioritize feedback that adds disproportionate burden"]),
    ("Correction, reassessment and reuse", "GR-REQ-010 to 011", ["Support focused correction without losing valid work", "Reassess findings affected by a material change"]),
    ("Scope, fit and destination guidance", "GR-REQ-012 to 013", ["Explain plausible ACS destinations and the limits of the guidance", "Preserve Author choice and pass authorized destination context to Triage & Routing"]),
    ("Policy, assurance and eligibility safeguards", "GR-REQ-014 to 016", ["Make approved policy actionable in context", "Use externally owned determinations without re-adjudicating them", "Do not use personal or proxy attributes to infer quality or fit"]),
    ("Readiness status and downstream use", "GR-REQ-017 to 018", ["Provide a readiness state that authorized downstream users can interpret and reuse", "Limit readiness visibility to what the recipient needs and is authorized to see"]),
    ("Configurability", "GR-REQ-019 to 019", ["Support legitimate variation through configuration rather than separate submission products"]),
    ("Evidence and continuous learning", "GR-REQ-020 to 022", ["Generate evidence about correction loops and downstream rework", "Generate evidence about destination guidance without treating uptake as proof of quality", "Support controlled evaluation without changing policy, standards, or rights"]),
]
