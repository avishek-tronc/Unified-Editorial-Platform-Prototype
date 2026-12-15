"""Content for 'Unified Editorial Platform: Overall Functional Architecture' (GTS page 3589373993, /wiki/x/KYDx1Q).
Use case numbers are the global Sl. No# (UEP-UC-1..126) of 'Editorial Strategy - All Modules (Use Cases)'
(page 3533275158, /wiki/x/FoCZ0g, v9). Pattern: '4.1 [TR] Triage and Routing - Overall Functional Architecture'
(page 3233808397, /wiki/x/DQDAw)."""

# code -> (name, colour, lucide icon, uc range, one-line purpose)
MOD = {
    'GR': ('Guidance & Readiness', '#0F766E', 'list-checks', (1, 12),
           'Applicable guidance, pre-submission feedback and proportionate readiness checks'),
    'SIC': ('Structured Information & Continuity', '#334155', 'database', (13, 24),
            'One persistent manuscript record: content, metadata, versions, provenance and history'),
    'IA': ('Integrity Assurance', '#B45309', 'shield-check', (25, 49),
           'Configurable integrity screening, quarantine and Publishing Integrity Office (PIO) review'),
    'TR': ('Triage & Routing', '#1D4ED8', 'route', (50, 60),
           'Prioritized triage, editor assignment and portfolio routing between ACS journals'),
    'RD': ('Reviewer Discovery', '#7C3AED', 'user-search', (61, 74),
           'Explainable reviewer discovery, verification, ranking, selection and replenishment'),
    'CW': ('Contextual Workspaces', '#0E7490', 'layout-dashboard', (75, 93),
           'Role-appropriate workspaces for reading, evaluating, reviewing, consulting and revising'),
    'WC': ('Workflow Coordination', '#BE185D', 'workflow', (94, 112),
           'Process orchestration: tasks, handoffs, invitations, deadlines, communications and exceptions'),
    'OI': ('Operational Intelligence', '#15803D', 'chart-line', (113, 126),
           'End-to-end flow, capacity, reviewer funnel and automation evidence for analysts and owners'),
}
ORDER = ['GR', 'SIC', 'IA', 'TR', 'RD', 'CW', 'WC', 'OI']

# business capabilities per module: (name, [UEP-UC numbers], foundational capabilities used)
CAP = {
    'GR': [
        ('Readiness Rules & Policy Guidance', [1, 2, 9], 'Optimizer (Rules Engine); Workflow (Workflow Model); Enrichment (Taxonomy Mgmt)'),
        ('Pre-submission Feedback', [3], 'Search (Semantic Search); Optimizer (Recommender); Enrichment (Summarization)'),
        ('Completeness & Metadata Checks', [4, 5], 'Asset Mgmt (File Storage, Metadata Mgmt); Enrichment (Entity Extraction); Integration (Registries)'),
        ('Explainable, Fair Findings', [6, 10], 'Optimizer (Rules Engine, Model Mgmt); Utilities (Auditing)'),
        ('Correct & Reuse', [7, 8], 'Asset Mgmt (Version Store, Metadata Mgmt); Workflow (Task Mgmt)'),
        ('Readiness Status & Evidence', [11, 12], 'Asset Mgmt (Manuscript Record); Analytics (Event Logging, Metrics)'),
    ],
    'SIC': [
        ('Components & Metadata', [13, 14], 'Asset Mgmt (Manuscript Record, Metadata Mgmt, File Storage); Integration (Registries)'),
        ('Identity & Lifecycle History', [15, 16], 'Asset Mgmt (Manuscript Record); Utilities (Auditing); Analytics (Event Logging)'),
        ('Versioning & Change Detection', [17, 18], 'Asset Mgmt (Version Store); Enrichment (Entity Extraction)'),
        ('Correction & Provenance', [19, 23], 'Asset Mgmt (Metadata Mgmt); Utilities (Auditing); Security (Data Privacy)'),
        ('Continuity & Authoritative Access', [20, 21, 22], 'Asset Mgmt (Manuscript Record); Integration (APIs, Legacy Sync); Security (Authorization)'),
        ('Confidentiality & Blinding', [24], 'Security (Authorization, Data Privacy)'),
    ],
    'IA': [
        ('PIO Role & Visibility Controls', [25, 28, 30], 'Security (Authorization, Data Privacy); Workflow (Worklist)'),
        ('Screening Config & Providers', [26, 27, 31], 'Optimizer (Rules Engine); Integration (Provider Adapters, Event Bus); Workflow (Workflow Model)'),
        ('Content Integrity Checks', [34, 35, 36, 37, 38], 'Integration (Provider Adapters); Search (Indexing, Related Research); Optimizer (Model Mgmt)'),
        ('Identity, Device, COI & Sanctions', [29, 32, 33, 39, 40], 'Security (Authentication); Search (Expertise Graph); Integration (Registries); Optimizer (Rules Engine)'),
        ('Quarantine & Restricted Accept', [41, 42, 43, 47], 'Workflow (Task Mgmt, SLA Timers); Security (Authorization); Utilities (Exception Mgmt, Notification)'),
        ('Integrity Report & Case Record', [44, 45, 46, 48, 49], 'Enrichment (Summarization); Asset Mgmt (Manuscript Record); Utilities (Auditing)'),
    ],
    'TR': [
        ('Journal Workflow & Decision Rights', [50], 'Workflow (Workflow Model); Optimizer (Rules Engine); Security (Authorization)'),
        ('Prioritized Work Queue', [51], 'Workflow (Worklist, SLA Timers); Optimizer (Rules Engine)'),
        ('Decision Context & Fit Evidence', [52, 53], 'Enrichment (Summarization); Search (Semantic Search, Related Research)'),
        ('Editor Assignment & Reassignment', [54, 55], 'Optimizer (Recommender); Search (Expertise Graph); Workflow (Task Mgmt)'),
        ('Author Intent & Destination Fit', [56, 57], 'Security (Consent Mgmt); Optimizer (Recommender); Search (Semantic Search)'),
        ('Portfolio Routing & Evidence', [58, 59, 60], 'Workflow (Workflow Model); Asset Mgmt (Manuscript Record); Analytics (Metrics)'),
    ],
    'RD': [
        ('Selection Criteria & Context', [61, 62], 'Optimizer (Rules Engine); Enrichment (Content Tagging, Entity Extraction)'),
        ('Discovery & Expertise Model', [63, 64, 65], 'Search (Expertise Graph, Semantic Search, Indexing); Integration (Registries)'),
        ('Candidate Sources & Verification', [66, 67, 68], 'Search (Expertise Graph); Security (Authentication); Optimizer (Rules Engine)'),
        ('Ranking & Explanation', [69, 70], 'Optimizer (Recommender, Model Mgmt); Analytics (Metrics)'),
        ('Reviewer Set Selection & Override', [71, 72], 'Optimizer (Recommender, Feedback Loop); Workflow (Task Mgmt)'),
        ('Replenish & Selection History', [73, 74], 'Workflow (Task Mgmt); Asset Mgmt (Manuscript Record); Utilities (Auditing)'),
    ],
    'CW': [
        ('Role Workspaces & Resilience', [75, 76, 92, 93], 'Workflow (Worklist); Security (Authorization); Asset Mgmt (Version Store)'),
        ('Reading, Versions & Annotations', [77, 80, 81], 'Asset Mgmt (File Storage, Version Store); Enrichment (Content Tagging)'),
        ('Author Preparation & Revision', [78, 79, 90], 'Workflow (Task Mgmt); Security (Authorization); Asset Mgmt (Version Store)'),
        ('Evaluation & Assistance', [82, 83, 91], 'Workflow (Workflow Model); Enrichment (Summarization); Optimizer (Model Mgmt, Feedback Loop)'),
        ('Consultation & Communication', [84, 85, 89], 'Utilities (Notification); Security (Authorization); Utilities (Auditing)'),
        ('Peer Review Models & Reports', [86, 87, 88], 'Workflow (Workflow Model); Security (Data Privacy, Authorization)'),
    ],
    'WC': [
        ('Process Models & Configuration', [94, 95, 111], 'Workflow (Workflow Model); Optimizer (Rules Engine); Security (Authorization)'),
        ('Task Orchestration & Handoffs', [97, 98, 99, 100, 101], 'Workflow (Task Mgmt, Worklist); Integration (Event Bus, Provider Adapters)'),
        ('Invitations, Deadlines & Reminders', [96, 102, 103], 'Workflow (SLA Timers); Utilities (Notification, Templates)'),
        ('Communications', [104], 'Utilities (Templates, Notification); Asset Mgmt (Manuscript Record)'),
        ('Returns, Routing & Closure', [105, 106, 107, 108], 'Workflow (Workflow Model, Task Mgmt); Integration (APIs)'),
        ('Exceptions, Corrections & Transition', [109, 110, 112], 'Utilities (Exception Mgmt, Auditing); Workflow (SLA Timers); Integration (Legacy Sync)'),
    ],
    'OI': [
        ('Analyst Workspace & Reportable Data', [113, 114], 'Analytics (Data Store, Dashboards); Security (Authorization)'),
        ('End-to-end Flow & Bottlenecks', [115, 116, 117], 'Analytics (Event Logging, Metrics, Dashboards); Workflow (SLA Timers)'),
        ('Capacity & Workload', [118, 119], 'Analytics (Metrics); Workflow (Worklist)'),
        ('Reviewer Funnel & Providers', [120, 121], 'Analytics (Metrics); Integration (Provider Adapters)'),
        ('Automation, Adoption & Experiments', [122, 123, 125], 'Optimizer (Feedback Loop, Model Mgmt); Analytics (Metrics)'),
        ('Benchmarks & Evidence Quality', [124, 126], 'Analytics (Data Store, Metrics); Utilities (Auditing)'),
    ],
}

# foundational capabilities: (group, colour, icon, items)
FOUND = [
    ('Asset Mgmt', 'folder-open', ['Manuscript Record', 'Metadata Mgmt', 'Version Store', 'File Storage']),
    ('Search', 'search', ['Indexing', 'Semantic Search', 'Expertise Graph', 'Related Research']),
    ('Enrichment', 'sparkles', ['Taxonomy Mgmt', 'Content Tagging', 'Summarization', 'Entity Extraction']),
    ('Optimizer', 'brain-circuit', ['Rules Engine', 'Recommender', 'Model Mgmt', 'Feedback Loop']),
    ('Security', 'lock', ['Authentication', 'Authorization', 'Data Privacy', 'Consent Mgmt']),
    ('Workflow', 'git-branch', ['Workflow Model', 'Task Mgmt', 'Worklist', 'SLA Timers']),
    ('Integration', 'plug', ['Provider Adapters', 'Registries', 'Event Bus, APIs', 'Legacy Sync']),
    ('Analytics', 'chart-bar', ['Event Logging', 'Data Store', 'Metrics', 'Dashboards']),
    ('Utilities', 'wrench', ['Auditing', 'Notification', 'Templates', 'Exception Mgmt']),
]

# personas: key -> (name, sub, icon, colour, role, workspace, modules, use cases)
PERSONA = {
    'AU': ('Author', 'co-authors, submitting agents', 'pen-line', '#0E7490',
           'Prepares and submits, sees only the requirements that apply now, fixes readiness findings, states destination intent and routing authorization, responds to transfer offers and revises.',
           'Author Workspace', ['GR', 'CW', 'TR'], '2, 3, 7, 8, 56, 78, 79, 89, 90'),
    'PL': ('UEP Platform', 'automation and AI agents', 'bot', '#7C3AED',
           'Runs readiness and integrity checks, keeps the manuscript record, prioritizes, recommends editors, destinations and reviewers, sends invitations and reminders, detects stalled work. Always identifiable as automated; people keep the decisions.',
           'All (services behind every workspace)', ['GR', 'SIC', 'IA', 'TR', 'RD', 'WC'], '4-6, 13-18, 27, 31, 34-40, 51, 52, 57, 63, 70, 73, 97, 98, 102, 103, 109'),
    'PIO': ('Publishing Integrity Office', 'PIO', 'shield-alert', '#92400E',
            'Reviews quarantined manuscripts and consolidated integrity reports, maintains watch-lists, releases, applies Restricted Accept or escalates, and handles post-publication cases.',
            'PIO Integrity Console', ['IA'], '25, 28, 29, 41-49'),
    'EO': ('Editorial Office', 'JOA and journal staff', 'clipboard-list', '#475569',
           'Administers the journal flow: assigns and reassigns editors, acts on behalf of editorial roles, handles exceptions and corrections, sends communications, flags integrity concerns.',
           'Editorial Office Console', ['TR', 'WC', 'CW', 'IA'], '43, 54, 55, 76, 100, 101, 104, 109, 110'),
    'ED': ('Handling Editor', 'incl. EIC and assigning editors', 'user-check', '#1D4ED8',
           'Triages from a prioritized queue, makes the initial decision (review, desk reject, transfer), selects reviewers, weighs reports and evidence, consults, and makes the editorial decision.',
           'Editor Workspace', ['TR', 'RD', 'CW'], '51-55, 66, 71, 72, 77, 80-85, 89'),
    'RV': ('Reviewer', 'and co-reviewers', 'glasses', '#B45309',
           'Accepts or declines invitations, reads and annotates in the workspace, writes the report with confidential comments to the Editor kept separate, sees post-review information by policy.',
           'Reviewer Workspace', ['CW', 'WC'], '77, 81, 86, 87, 88, 102'),
    'RJ': ('Receiving Journal Editor', 'transfer destination', 'building-2', '#0F766E',
           'Takes over a transferred manuscript with the same identity, record, history and reviews, and decides independently whether and how it proceeds.',
           'Editor Workspace', ['TR', 'SIC', 'RD'], '20, 58, 59, 68, 74'),
    'PR': ('Production', 'downstream services', 'package-check', '#334155',
           'Receives accepted content, metadata, identifiers and history from the authoritative record, with no re-entry, and acknowledges receipt.',
           'Integration (no UEP workspace)', ['SIC', 'WC'], '21, 108'),
    'AN': ('Analyst', 'operational intelligence', 'chart-line', '#15803D',
           'Builds governed calculations, dashboards and push reports on flow, backlog, capacity, reviewer funnel, providers and automation effects.',
           'Analyst Workspace & Dashboards', ['OI'], '113-126'),
    'AD': ('Platform Administrator', 'configuration owner', 'settings', '#64748B',
           'Configures journals, readiness rules, integrity checks, stages, roles, decision rights, reviewer criteria and process models, and manages changes to work in progress.',
           'Administration & Configuration Console', ['GR', 'IA', 'TR', 'RD', 'WC', 'OI'], '1, 26, 50, 61, 94, 95, 111, 114'),
}

EXPERIENCE = [
    ('Author Workspace', 'pen-line'), ('Editor Workspace', 'user-check'), ('Reviewer Workspace', 'glasses'),
    ('Editorial Office Console', 'clipboard-list'), ('PIO Integrity Console', 'shield-alert'),
    ('Analyst Workspace & Dashboards', 'chart-line'), ('Administration & Configuration', 'settings'),
]
SERVICES = [
    ('Manuscript Lifecycle Record', 'database'), ('Workflow & Rules Engine', 'git-branch'),
    ('AI, Search & Recommendation', 'brain-circuit'), ('Identity, Roles & Permissions', 'lock'),
    ('Event, Audit & Analytics Store', 'history'), ('Notifications & Templates', 'bell'),
    ('Integration & Provider Adapters', 'plug'),
]
INTEGRATIONS = [
    ('UPSTREAM', 'Authoring & Submission Channels', 'upload'),
    ('REFERENCE DATA', 'Identity & Metadata Registries', 'id-card'),
    ('PROVIDERS', 'Integrity Service Providers', 'scan-search'),
    ('REFERENCE DATA', 'Literature, Content & Expertise Sources', 'library'),
    ('TRANSITION', 'Existing ACS Editorial Systems', 'arrow-left-right'),
    ('DOWNSTREAM', 'Production & Publishing', 'package-check'),
]
