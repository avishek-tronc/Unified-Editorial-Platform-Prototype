"""TR use cases (rows 47-65 of 'Editorial Strategy - All Modules (Use Cases)', page 3533275158),
renumbered 1-19 in workflow order (Setup, Triage, Assignment, Transfer, Governance)
for the 'Triage and Routing - Prioritized Use Cases' page (3553230887)."""

# stage code -> (label, colour)
STAGES = {
    "SET": ("Setup", "#15803D"),
    "TRI": ("Triage", "#1D4ED8"),
    "ASG": ("Assignment", "#7C3AED"),
    "TRF": ("Transfer", "#BE185D"),
    "GOV": ("Governance", "#15803D"),
}

# sl, title, priority, complexity, mvp, dependency, stage, lucide icon
UC = [
    (1, 'Configure editorial stages, roles, permissions and decision rights per journal', 'Must Have', 'High', 'YES', 'Configuration service', 'SET', 'settings'),  # module page row 51
    (2, 'Flag invited, resubmitted, transferred, special-issue and policy-sensitive status', 'Must Have', 'Low', 'YES', 'SIC; GR', 'TRI', 'flag'),  # module page row 50
    (3, 'Show editors a prioritised queue with the reason for each priority', 'Must Have', 'Medium', 'YES', 'OI (age, state); WC', 'TRI', 'list-ordered'),  # module page row 47
    (4, 'Present decision-ready context: content, readiness, integrity, history, actions', 'Must Have', 'Medium', 'YES', 'GR; IA; SIC; CW', 'TRI', 'file-search'),  # module page row 48
    (5, 'Surface scope, fit and related-research evidence for the editor', 'Should Have', 'High', 'YES', 'SIC; literature sources', 'TRI', 'telescope'),  # module page row 49
    (6, 'Maintain structured, searchable editor expertise profiles', 'Must Have', 'Medium', 'YES', 'SIC; RD (shared expertise model)', 'ASG', 'graduation-cap'),  # module page row 53
    (7, 'Show meaningful editor capacity and availability, not raw open counts', 'Must Have', 'Medium', 'YES', 'OI', 'ASG', 'gauge'),  # module page row 54
    (8, 'Apply eligibility, COI and workload constraints to assignment', 'Must Have', 'Medium', 'YES', 'IA (COI); OI', 'ASG', 'shield-check'),  # module page row 55
    (9, 'Assign editors manually, with recommendations, or automatically under rules', 'Must Have', 'High', 'YES', 'OI (acceptance/override)', 'ASG', 'wand-sparkles'),  # module page row 56
    (10, 'Make transfer of responsibility explicit (vs recommendation or admin action)', 'Must Have', 'Medium', 'YES', 'SIC (history)', 'ASG', 'handshake'),  # module page row 52
    (11, 'Reassign with full context when an editor declines or is unavailable', 'Must Have', 'Medium', 'YES', 'SIC; WC', 'ASG', 'refresh-cw'),  # module page row 57
    (12, 'Preserve author intent, acceptable/excluded journals and routing authorisation', 'Must Have', 'Medium', 'YES', 'GR', 'TRF', 'bookmark-check'),  # module page row 58
    (13, 'Assess plausible alternative ACS journals, including several at once', 'Should Have', 'High', 'YES', 'GR; SIC', 'TRF', 'library'),  # module page row 59
    (14, 'Support traditional, pre-authorised, ranked, portfolio and publisher-level routing', 'Should Have', 'High', 'NO', 'SIC; GR; policy', 'TRF', 'split'),  # module page row 60
    (15, 'Keep manuscript identity and context when journal or editor changes', 'Must Have', 'Medium', 'YES', 'SIC', 'TRF', 'fingerprint'),  # module page row 61
    (16, "Preserve the receiving journal's editorial authority", 'Must Have', 'Low', 'YES', 'None', 'TRF', 'landmark'),  # module page row 62
    (17, 'Correct or undo a wrong assignment or route without unsubmission', 'Must Have', 'Medium', 'YES', 'SIC', 'GOV', 'undo-2'),  # module page row 63
    (18, 'Keep full routing audit history with role-appropriate visibility', 'Must Have', 'Medium', 'YES', 'SIC; IAM', 'GOV', 'history'),  # module page row 64
    (19, 'Produce evidence on routing time, assignment quality, transfers and recovery', 'Should Have', 'Medium', 'YES', 'OI', 'GOV', 'chart-line'),  # module page row 65
]
