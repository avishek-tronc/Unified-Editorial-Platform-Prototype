"""TR use cases (rows 47-65 of 'Editorial Strategy - All Modules (Use Cases)', page 3533275158)
with the stage and icon added for the 'Triage and Routing - Prioritized Use Cases' page."""

# stage code -> (label, colour)
STAGES = {
    "TRI": ("Triage", "#1D4ED8"),
    "ASG": ("Assignment", "#7C3AED"),
    "TRF": ("Transfer", "#BE185D"),
    "GOV": ("Setup & Governance", "#15803D"),
}

# sl, title, priority, complexity, mvp, dependency, stage, lucide icon
UC = [
    (47, "Show editors a prioritised queue with the reason for each priority", "Must Have", "Medium", "YES", "OI (age, state); WC", "TRI", "list-ordered"),
    (48, "Present decision-ready context: content, readiness, integrity, history, actions", "Must Have", "Medium", "YES", "GR; IA; SIC; CW", "TRI", "file-search"),
    (49, "Surface scope, fit and related-research evidence for the editor", "Should Have", "High", "YES", "SIC; literature sources", "TRI", "telescope"),
    (50, "Flag invited, resubmitted, transferred, special-issue and policy-sensitive status", "Must Have", "Low", "YES", "SIC; GR", "TRI", "flag"),
    (51, "Configure editorial stages, roles, permissions and decision rights per journal", "Must Have", "High", "YES", "Configuration service", "GOV", "settings"),
    (52, "Make transfer of responsibility explicit (vs recommendation or admin action)", "Must Have", "Medium", "YES", "SIC (history)", "ASG", "handshake"),
    (53, "Maintain structured, searchable editor expertise profiles", "Must Have", "Medium", "YES", "SIC; RD (shared expertise model)", "ASG", "graduation-cap"),
    (54, "Show meaningful editor capacity and availability, not raw open counts", "Must Have", "Medium", "YES", "OI", "ASG", "gauge"),
    (55, "Apply eligibility, COI and workload constraints to assignment", "Must Have", "Medium", "YES", "IA (COI); OI", "ASG", "shield-check"),
    (56, "Assign editors manually, with recommendations, or automatically under rules", "Must Have", "High", "YES", "OI (acceptance/override)", "ASG", "wand-sparkles"),
    (57, "Reassign with full context when an editor declines or is unavailable", "Must Have", "Medium", "YES", "SIC; WC", "ASG", "refresh-cw"),
    (58, "Preserve author intent, acceptable/excluded journals and routing authorisation", "Must Have", "Medium", "YES", "GR", "TRF", "bookmark-check"),
    (59, "Assess plausible alternative ACS journals, including several at once", "Should Have", "High", "YES", "GR; SIC", "TRF", "library"),
    (60, "Support traditional, pre-authorised, ranked, portfolio and publisher-level routing", "Should Have", "High", "NO", "SIC; GR; policy", "TRF", "split"),
    (61, "Keep manuscript identity and context when journal or editor changes", "Must Have", "Medium", "YES", "SIC", "TRF", "fingerprint"),
    (62, "Preserve the receiving journal's editorial authority", "Must Have", "Low", "YES", "None", "TRF", "landmark"),
    (63, "Correct or undo a wrong assignment or route without unsubmission", "Must Have", "Medium", "YES", "SIC", "GOV", "undo-2"),
    (64, "Keep full routing audit history with role-appropriate visibility", "Must Have", "Medium", "YES", "SIC; IAM", "GOV", "history"),
    (65, "Produce evidence on routing time, assignment quality, transfers and recovery", "Should Have", "Medium", "YES", "OI", "GOV", "chart-line"),
]
