"""WC use cases for '7. Workflow Coordination [WC] - Prioritized Use Cases' (page 3578494997, /wiki/x/FYBL1Q).
Collated from the WC requirements page (3575611432, /wiki/x/KIAf1Q, WC-REQ-001..020).
The All Modules page (3533275158) has WC as TBD, so every priority / complexity / MVP rating here is a
PROPOSAL for stakeholder validation, informed by the requirement text and its open questions."""

STAGES = {
    "SET": ("Configuration and Change", "#475569"),
    "INV": ("Invited Work and Proposals", "#0369A1"),
    "ORC": ("Task Orchestration", "#1D4ED8"),
    "OWN": ("Ownership and Handoffs", "#15803D"),
    "REV": ("Reviewers and Communications", "#B45309"),
    "RET": ("Returns and Transfers", "#BE185D"),
    "CMP": ("Completion and Downstream Handoff", "#0F766E"),
    "EXC": ("Exceptions and Recovery", "#C2410C"),
    "GOV": ("Record, Support and Transition", "#7C3AED"),
}
STAGE_LOZ = {"SET": "Grey", "INV": "Blue", "ORC": "Blue", "OWN": "Green", "REV": "Yellow",
             "RET": "Red", "CMP": "Green", "EXC": "Red", "GOV": "Purple"}

# sl, title, priority, complexity, mvp, dependency, stage, lucide icon, requirement refs
UC = [
    (1, 'Run shared editorial processes with approved differences by journal, manuscript type, publication component, editorial structure and review model, without separate workflow copies; hold an action when rules conflict', 'Must Have', 'High', 'YES', 'Configuration service; SIC (manuscript type, component)', 'SET', 'sliders-horizontal', 'WC-REQ-001'),
    (2, 'Apply changed rules, configurations or service providers to work in progress: continue, transition at an approved point, or flag for intervention, preserving valid completed work', 'Should Have', 'High', 'NO', 'Configuration service; SIC (versions)', 'SET', 'git-compare-arrows', 'WC-REQ-002'),
    (3, 'Create and issue invitations for invited articles, commissioned content and special issues, and track acceptance, commitments, deadlines and reminders', 'Should Have', 'Medium', 'NO', 'CW (editor views); SIC (proposal record)', 'INV', 'mail-plus', 'WC-REQ-018'),
    (4, 'Track proposals and their editorial review, and turn approved proposals or invitations into submissions with invited status and relationships kept', 'Should Have', 'Medium', 'NO', 'SIC (relationships); GR (submission entry)', 'INV', 'clipboard-list', 'WC-REQ-018'),
    (5, 'Start tasks as soon as their prerequisites are met, run them concurrently where policy allows, and recognize approvals already recorded instead of a fixed order', 'Must Have', 'High', 'YES', 'SIC (status, approvals)', 'ORC', 'list-todo', 'WC-REQ-003'),
    (6, 'Act on readiness and integrity results by their state (valid, warning, pending, missing or failed, hold, superseded) without reassessing them; confirmed holds stay until resolved', 'Must Have', 'Medium', 'YES', 'GR (readiness status); IA (integrity results, holds)', 'ORC', 'shield-check', 'WC-REQ-004'),
    (7, 'Request work from internal teams and external service providers, monitor progress and receive results linked to the right manuscript version or component', 'Must Have', 'High', 'YES', 'External services; SIC (versions)', 'ORC', 'send-to-back', 'WC-REQ-011'),
    (8, 'Use only complete, current service results; reuse valid existing results, and never let unresolved results satisfy a mandatory condition', 'Must Have', 'Medium', 'YES', 'External services; IA; SIC', 'ORC', 'badge-check', 'WC-REQ-011'),
    (9, 'Show each authorized user the current status, next actions, responsible person or team, deadlines, prerequisites and blocked or overdue work, within their permissions', 'Must Have', 'Medium', 'YES', 'CW (workspace); IAM', 'OWN', 'user-round-check', 'WC-REQ-008'),
    (10, 'Hand work over with the reason, expected action, deadline and manuscript version, keep it pending until acknowledged, and resolve failed or declined handoffs', 'Must Have', 'Medium', 'YES', 'CW; SIC (versions)', 'OWN', 'hand-helping', 'WC-REQ-009'),
    (11, 'Support delegation, consultation and JOA or staff actions on behalf of editorial roles, traceable to both people, without changing editorial authority', 'Must Have', 'High', 'YES', 'IAM (role permissions); CW', 'OWN', 'user-cog', 'WC-REQ-010'),
    (12, 'Send reviewer invitations manually or by rule, with review and edit before sending, and track every status from pending to accepted, declined, expired or cancelled', 'Must Have', 'Medium', 'YES', 'RD (reviewer lists); CW', 'REV', 'mail-check', 'WC-REQ-012'),
    (13, 'Keep an accurate count of accepted, active and completed reviews, and auto-invite from the approved alternate list when declines or expiries reach the configured threshold', 'Should Have', 'High', 'NO', 'RD (alternates); CW (editor intervention)', 'REV', 'users-round', 'WC-REQ-012'),
    (14, 'Apply approved deadlines, extensions and reminders, prevent duplicate reminders and stop those that no longer apply', 'Must Have', 'Medium', 'YES', 'Configuration service', 'REV', 'alarm-clock', 'WC-REQ-013'),
    (15, 'Manage communication templates by journal, type, event and recipient: review before send, manual or automatic sending, suppress optional messages, track delivery', 'Must Have', 'Medium', 'YES', 'Configuration service; CW', 'REV', 'mails', 'WC-REQ-013'),
    (16, 'Return work for correction, administrative return or revision, then resume on the right version, repeating only affected tasks and never switching active reviews silently', 'Must Have', 'High', 'YES', 'SIC (versions, change signals); GR (reassessment)', 'RET', 'undo-2', 'WC-REQ-005'),
    (17, 'Execute Triage and Routing instructions to move manuscripts between editors, teams, journals and services, reusing permissions and completed work, with no forced resubmission', 'Must Have', 'High', 'YES', 'TR (routing instructions); SIC (history)', 'RET', 'route', 'WC-REQ-006'),
    (18, 'Close tasks after an authorized withdrawal or final decision, stopping requests and reminders and keeping the record', 'Must Have', 'Low', 'YES', 'CW (decisions); SIC (record)', 'CMP', 'archive-x', 'WC-REQ-007'),
    (19, 'Hand accepted or otherwise concluded work to downstream teams and services and track receipt, kept distinct from the editorial decision', 'Must Have', 'Medium', 'YES', 'Production and downstream services; SIC', 'CMP', 'truck', 'WC-REQ-007'),
    (20, 'Detect overdue, unassigned, misrouted, blocked or dependency-waiting work and notify whoever can resolve it, with configurable summaries and no duplicate alerts', 'Must Have', 'Medium', 'YES', 'OI (bottleneck signals); CW', 'EXC', 'siren', 'WC-REQ-014'),
    (21, 'Correct process errors in actions, assignments, tasks and messages from a valid point, identify downstream effects, and require authority for decision, routing or hold reversals', 'Should Have', 'High', 'NO', 'CW; TR; IA (protected holds)', 'EXC', 'rotate-ccw', 'WC-REQ-015'),
    (22, 'Obtain and record approval (rationale, approver, affected requirement) before bypassing a mandatory condition or doing a significant recovery action', 'Must Have', 'Low', 'YES', 'IAM; CW', 'EXC', 'stamp', 'WC-REQ-016'),
    (23, 'Keep a traceable record of significant workflow events that separates human, delegated and automated actions, linked to the manuscript history and available to OI', 'Must Have', 'Medium', 'YES', 'SIC (history); OI', 'GOV', 'history', 'WC-REQ-017'),
    (24, 'Give administrators and support staff permissioned tools to manage configurations, automation and communications, investigate stalled processes and repair workflow state', 'Should Have', 'Medium', 'NO', 'IAM; SIC (record repairs)', 'GOV', 'wrench', 'WC-REQ-019'),
    (25, 'Keep status, tasks, deadlines, communications and history continuous while journals move from existing ACS systems in phases, with ACS identity and single sign-on', 'Must Have', 'High', 'YES', 'Existing ACS systems; ACS identity (SSO); SIC', 'GOV', 'workflow', 'WC-REQ-020'),
]

REQ_GROUPS = [
    ("Shared processes and approved differences", "WC-REQ-001 to 002", ["Use shared processes while allowing approved differences", "Change rules or services without disrupting work already underway"]),
    ("Moving work forward and handling changes", "WC-REQ-003 to 007", ["Start work when its requirements are met, without an unnecessary fixed order", "Act on readiness and integrity results without reassessing them", "Return work for correction and continue when it comes back", "Move manuscripts as authorized without unnecessary repeat steps", "Close finished work or pass it to the next team or service"]),
    ("Who is responsible and how work changes hands", "WC-REQ-008 to 010", ["Show what happens next, who is responsible, and the current status", "Give the next person the information needed to take over", "Assign tasks to others without changing editorial authority"]),
    ("Coordination with internal teams and external services", "WC-REQ-011 to 011", ["Coordinate service requests and use only valid results"]),
    ("Reviewer invitations, deadlines and communications", "WC-REQ-012 to 013", ["Manage reviewer invitations and make clear when more reviewers are needed", "Manage deadlines, reminders, and communications"]),
    ("Handling problems, correcting errors and keeping a record", "WC-REQ-014 to 017", ["Get stalled work to someone who can resolve it", "Correct process errors without undoing the submission or losing valid work", "Get approval before making significant exceptions", "Keep a record of important events in the process"]),
    ("Invited workflows and publication components", "WC-REQ-018 to 018", ["Coordinate invited submissions, proposals, and commissioned content"]),
    ("Operational administration and support", "WC-REQ-019 to 019", ["Support authorized workflow administration and issue resolution"]),
    ("Transition and continuity", "WC-REQ-020 to 020", ["Maintain workflow continuity across platform transitions"]),
]
