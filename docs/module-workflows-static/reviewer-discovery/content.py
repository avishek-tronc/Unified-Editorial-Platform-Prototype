"""RD use cases for '5. Reviewer Discovery [RD] - Prioritized Use Cases' (page 3578626059, /wiki/x/C4BN1Q).
Collated from the RD requirements page (3576529767, RD-REQ-001..016 incl. revised 005 and 014) and the RD rows
66-81 of 'Editorial Strategy - All Modules (Use Cases)' (3533275158), renumbered 1-21 in workflow order.
Priority/complexity/MVP come from that module page; rows marked 'new' or 'split' have proposed ratings."""

STAGES = {
    "SET": ("Context and Policy", "#15803D"),
    "DSC": ("Candidate Discovery", "#1D4ED8"),
    "ASM": ("Assessment and Eligibility", "#B45309"),
    "REC": ("Recommendation and Explanation", "#7C3AED"),
    "SEL": ("Selection and Renewal", "#BE185D"),
    "GOV": ("Evidence and Continuity", "#0F766E"),
}
STAGE_LOZ = {"SET": "Green", "DSC": "Blue", "ASM": "Yellow", "REC": "Purple", "SEL": "Red", "GOV": "Green"}

# sl, title, priority, complexity, mvp, dependency, stage, lucide icon, requirement refs
UC = [
    (1, 'Configure reviewer-selection criteria by journal, manuscript type, subject area, peer-review model and policy, reusing common discovery behavior', 'Should Have', 'Medium', 'NO', 'Configuration service; WC', 'SET', 'settings-2', 'RD-REQ-015'),  # 80
    (2, 'Build manuscript-relevant context (subjects, concepts, methods) for discovery, with approved handling of confidential manuscript content', 'Must Have', 'Medium', 'YES', 'SIC (content); security governance', 'SET', 'file-search', 'RD-REQ-001'),  # new
    (3, 'Find scientifically plausible reviewers from manuscript-relevant expertise, drawing on several distinguishable evidence sources', 'Must Have', 'High', 'YES', 'SIC (content); expertise sources', 'DSC', 'user-search', 'RD-REQ-001'),  # 66
    (4, 'Represent expertise as evolving evidence, showing stale, conflicting or uncertain evidence instead of a definitive match', 'Should Have', 'High', 'NO', 'None', 'DSC', 'circle-help', 'RD-REQ-002'),  # 67
    (5, 'Discover candidates beyond known ACS reviewers and personal networks, including boards and research communities, without needing an ACS account', 'Should Have', 'High', 'NO', 'External publication databases; IA (identity)', 'DSC', 'globe', 'RD-REQ-003'),  # 68
    (6, 'Let the editor search directly and add their own candidate, assessed with the same context as recommended candidates', 'Must Have', 'Low', 'YES', 'CW (editor workspace)', 'DSC', 'search', 'RD-REQ-013'),  # 78 (split)
    (7, 'Record where each candidate came from: discovery, editor search, author or declining-reviewer suggestion, board or prior participation', 'Must Have', 'Low', 'YES', 'SIC', 'DSC', 'user-plus', 'RD-REQ-005'),  # 70
    (8, 'Verify author-suggested and reviewer-suggested candidates (identity, COI, integrity) and apply journal restrictions on author suggestions', 'Must Have', 'Medium', 'YES', 'IA (identity, COI); SIC', 'DSC', 'fingerprint', 'RD-REQ-005'),  # new (005 revised)
    (9, 'Reuse prior reviewer history for revisions, resubmissions and transfers, without assuming continued suitability', 'Should Have', 'Medium', 'YES', 'SIC (related records); WC (responses)', 'DSC', 'history', 'RD-REQ-006'),  # 71
    (10, 'Keep discoverability, suitability, eligibility, workload, availability, priority and selection as separate dimensions, with no composite score', 'Must Have', 'Medium', 'YES', 'IA; OI', 'ASM', 'layers', 'RD-REQ-007'),  # 72
    (11, 'Disambiguate candidate identities and merge duplicates, so history and eligibility attach to the right person', 'Should Have', 'Medium', 'NO', 'IA (identity); IAM; ORCID', 'ASM', 'id-card', 'RD-REQ-011'),  # 76
    (12, 'Apply COI, sanctions, identity and integrity results to block or constrain selection, separating true ineligibility from deprioritization', 'Must Have', 'Medium', 'YES', 'IA (COI, sanctions, identity)', 'ASM', 'shield-x', 'RD-REQ-010'),  # 75
    (13, 'Show reviewer workload, recent activity, availability and invitation burden across the portfolio, never as evidence of expertise', 'Should Have', 'Medium', 'YES', 'OI; WC', 'ASM', 'calendar-clock', 'RD-REQ-012'),  # 77
    (14, 'Rank recommended reviewers as decision support, using legitimate selection evidence only', 'Must Have', 'Medium', 'YES', 'None', 'REC', 'list-ordered', 'RD-REQ-008'),  # 73
    (15, 'Build broad, complementary candidate sets for multi-reviewer needs, without demographic or prestige proxies', 'Should Have', 'Medium', 'NO', 'None', 'REC', 'users', 'RD-REQ-004'),  # 69
    (16, 'Explain why each candidate is or is not appropriate, with source-identifiable evidence, constraints and uncertainty', 'Must Have', 'Medium', 'YES', 'IA; SIC', 'REC', 'message-square-text', 'RD-REQ-009'),  # 74
    (17, 'Let the editor inspect, compare, reject and override recommendations, and select a reviewer who was not highly ranked', 'Must Have', 'Low', 'YES', 'CW (editor workspace)', 'SEL', 'mouse-pointer-click', 'RD-REQ-013'),  # 78
    (18, 'Select an appropriately sized set of primary and alternate reviewers with complementary coverage, handed to Workflow Coordination for invitations', 'Must Have', 'Medium', 'YES', 'WC (invitations, reminders, timeouts)', 'SEL', 'user-check', 'RD-REQ-014'),  # 79
    (19, 'Reassess and replenish candidates when reviewers decline, do not respond, become unavailable or ineligible, without re-inviting decliners', 'Must Have', 'Medium', 'YES', 'WC (responses)', 'SEL', 'refresh-cw', 'RD-REQ-014'),  # 79 (split, 014 revised)
    (20, 'Preserve reviewer-selection evidence (provenance, recommendation context, eligibility used, selected and alternates) across revisions and transfers', 'Should Have', 'Low', 'YES', 'SIC; OI', 'GOV', 'file-check', 'RD-REQ-016'),  # 81
    (21, 'Keep reviewer history and selection context usable when a discovery source, recommendation method or provider changes', 'Should Have', 'Medium', 'NO', 'SIC', 'GOV', 'archive-restore', 'RD-REQ-016'),  # 81 (split)
]

REQ_GROUPS = [
    ("Reviewer expertise and candidate discovery", ["RD-REQ-001", "RD-REQ-002", "RD-REQ-003", "RD-REQ-004"]),
    ("Candidate inputs and prior context", ["RD-REQ-005", "RD-REQ-006"]),
    ("Candidate assessment, recommendation and explainability", ["RD-REQ-007", "RD-REQ-008", "RD-REQ-009"]),
    ("Eligibility, integrity and identity context", ["RD-REQ-010", "RD-REQ-011"]),
    ("Workload, availability and selection context", ["RD-REQ-012"]),
    ("Human selection and continued discovery", ["RD-REQ-013", "RD-REQ-014"]),
    ("Variation, continuity and accountable evidence", ["RD-REQ-015", "RD-REQ-016"]),
]
