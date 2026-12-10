"""IA use cases for '3. Integrity Assurance [IA] - Prioritized Use Cases' (page 3568893963).
Collated from the IA requirements page (3568009249, IA-01..IA-11 + capability definition) and the
IA rows 31-46.15 of 'Editorial Strategy - All Modules (Use Cases)' (3533275158), deduplicated and
renumbered 1-32 in workflow order. Priority/complexity/MVP come from that module page; row 12 is new (IA-11)."""

STAGES = {
    "SET": ("Setup and Access", "#15803D"),
    "SCR": ("Screening", "#1D4ED8"),
    "HLD": ("Hold and Quarantine", "#B45309"),
    "REV": ("PIO Review", "#7C3AED"),
    "PST": ("Post-publication", "#BE185D"),
    "GOV": ("Governance", "#0F766E"),
}
STAGE_LOZ = {"SET": "Green", "SCR": "Blue", "HLD": "Yellow", "REV": "Purple", "PST": "Red", "GOV": "Green"}

# sl, title, priority, complexity, mvp, dependency, stage, lucide icon, requirement refs
UC = [
    (1, 'Provide a Publishing Integrity Office (PIO) role with access to integrity reports, quarantined manuscripts and PIO-only features', 'Must Have', 'Low', 'YES', 'IAM / role-based access', 'SET', 'user-cog', 'IA-01'),  # 46.1
    (2, 'Configure which integrity checks run automatically by journal, manuscript type, stage and policy, skipping editorials and front matter', 'Must Have', 'Medium', 'YES', 'Configuration service', 'SET', 'settings', 'IA-03'),  # 31 + 46.3
    (3, 'Plug in first- and third-party integrity providers through defined interfaces and normalise their results', 'Must Have', 'High', 'YES', 'SIC; third-party providers (iThenticate, STM Integrity Hub, Signals, Pangram)', 'SET', 'plug', 'IA-03'),  # 33
    (4, 'Choose per tool whether returned results and files are visible to the editorial office or to PIO only', 'Must Have', 'Medium', 'YES', 'CW (editor view)', 'SET', 'sliders-horizontal', 'IA-03'),  # 46.4
    (5, 'Maintain watch-lists (persons, devices, IP addresses, institutions) and quarantine rules that can be updated with low effort', 'Must Have', 'Medium', 'YES', 'Configuration service', 'SET', 'list-checks', 'IA-04'),  # 46.8
    (6, 'Blind authors from any visibility of the peer review process on their submission', 'Must Have', 'Low', 'YES', 'IAM; CW', 'SET', 'eye-off', 'IA-06'),  # 46.10
    (7, 'Screen at defined lifecycle events and re-screen when content or participants change', 'Must Have', 'High', 'YES', 'SIC (change signals); WC', 'SCR', 'refresh-cw', 'IA-03'),  # 32
    (8, 'Record device and IP identifiers for every author, reviewer and user action (UUID v4, S1 method) and match them against known paper-mill devices', 'Should Have', 'Medium', 'YES', 'SIC (activity telemetry); S1 knowledge base', 'SCR', 'fingerprint', 'IA-02'),  # 46.2
    (9, 'Flag suspicious activity and paper-mill indicators: review rings, device and e-mail patterns', 'Nice to Have', 'High', 'NO', 'OI; SIC', 'SCR', 'radar', 'IA-11, IA-02'),  # 42
    (10, 'Verify author, reviewer and editor identity and affiliation', 'Should Have', 'Medium', 'NO', 'ORCID; IAM', 'SCR', 'id-card', 'IA-11'),  # 39
    (11, 'Run text similarity and plagiarism screening', 'Must Have', 'Medium', 'YES', 'Similarity provider (e.g. iThenticate)', 'SCR', 'file-search', 'IA-11'),  # 34
    (12, 'Detect duplicate or concurrent submissions across journals and publishers', 'Should Have', 'Medium', 'YES', 'STM Integrity Hub; SIC', 'SCR', 'copy', 'IA-11'),  # new
    (13, 'Screen images and figures for duplication or manipulation', 'Should Have', 'High', 'YES', 'Image-check provider', 'SCR', 'image', 'IA-11'),  # 35
    (14, 'Check research data integrity: presence of data, code and SI, and fabrication indicators', 'Should Have', 'Medium', 'NO', 'SIC; GR', 'SCR', 'database', 'IA-11'),  # 37
    (15, 'Validate references: existence, retractions, duplicates and citation patterns', 'Should Have', 'Medium', 'YES', 'Crossref / Retraction Watch', 'SCR', 'book-open-check', 'IA-11'),  # 36
    (16, 'Detect AI-generated content and collect structured AI-use disclosures as evidence', 'Should Have', 'Low', 'NO', 'GR (author form); AI-detection provider (e.g. Pangram)', 'SCR', 'bot', 'IA-11'),  # 38
    (17, 'Detect conflicts of interest among authors, editors and reviewers, explain the basis, and feed assignment tools', 'Must Have', 'High', 'YES', 'SIC (participants); RD; TR', 'SCR', 'scale', 'IA-07'),  # 40
    (18, 'Screen people and institutions against sanctions and restricted-party lists (e.g. OFAC) and re-screen when lists change', 'Should Have', 'Medium', 'NO', 'Compliance sources (OFAC)', 'SCR', 'shield-alert', 'IA-08'),  # 41
    (19, 'Quarantine submissions before editors can see them, based on RI tool results and watch-list screening; PIO releases them to the journal or Publisher Rejects', 'Must Have', 'High', 'YES', 'WC; TR', 'HLD', 'lock', 'IA-04'),  # 46.7
    (20, 'Let PIO move an active manuscript into quarantine, removing it from editor visibility', 'Must Have', 'Medium', 'YES', 'WC; CW', 'HLD', 'lock-keyhole', 'IA-04'),  # 46.7
    (21, 'Restricted Accept status: the editorial office keeps managing reviewers but cannot accept the manuscript during PIO review', 'Must Have', 'Low', 'YES', 'WC; RD', 'HLD', 'ban', 'IA-05'),  # 46.9
    (22, 'Let the editorial office flag a submission for PIO review and describe the concern', 'Must Have', 'Low', 'YES', 'CW; WC', 'REV', 'flag', 'IA-09'),  # 46.11
    (23, 'Show one consolidated, evidence-linked integrity report per manuscript, separating automated findings from confirmed concerns', 'Must Have', 'Medium', 'YES', 'CW (editor view)', 'REV', 'clipboard-list', 'IA-11'),  # 43
    (24, 'Let PIO run integrity tools on demand at any lifecycle point, including on manuscripts with final decisions', 'Should Have', 'Low', 'YES', 'Provider integration', 'REV', 'play', 'IA-03'),  # 46.5
    (25, 'Let authorised users confirm, dismiss or escalate each signal with a documented resolution', 'Must Have', 'Medium', 'YES', 'CW', 'REV', 'gavel', 'IA-07, IA-08, IA-11'),  # 44
    (26, 'Record PIO and editorial office communications, reports and files on the manuscript record', 'Must Have', 'Medium', 'YES', 'CW; SIC', 'REV', 'messages-square', 'IA-09'),  # 46.12
    (27, 'Let PIO add notes and files visible only to PIO staff', 'Should Have', 'Low', 'YES', 'IAM', 'REV', 'notebook-pen', 'IA-09'),  # 46.13
    (28, 'Route unresolved concerns to integrity, legal or compliance owners with SLAs', 'Must Have', 'Medium', 'YES', 'WC (SLAs, reminders)', 'REV', 'route', 'IA-08'),  # 45
    (29, 'Re-activate an accepted manuscript for post-publication review so it appears in editor queues again', 'Should Have', 'High', 'NO', 'WC; RD', 'PST', 'rotate-ccw', 'IA-10'),  # 46.14
    (30, 'Create linked submissions from the record: Additions and Corrections, Retraction, Editor Retraction, Expression of Concern', 'Should Have', 'Medium', 'NO', 'SIC; production systems', 'PST', 'link', 'IA-10'),  # 46.15
    (31, 'Keep integrity history, evidence and audit with role-based access through revisions, transfers and provider changes', 'Must Have', 'High', 'YES', 'SIC; TR (transfer policy)', 'GOV', 'history', 'Capability definition'),  # 46
    (32, 'Feed integrity tool results to downstream consumers such as Snowflake (NERDS)', 'Should Have', 'Medium', 'NO', 'Snowflake (NERDS); OI', 'GOV', 'chart-line', 'IA-03'),  # 46.6
]

REQS = [
    ("IA-01", "Specific role for Publishing Integrity Staff"),
    ("IA-02", "Device and IP address identification"),
    ("IA-03", "Modular provider integration"),
    ("IA-04", "Quarantine manuscript status"),
    ("IA-05", "Restricted Accept status"),
    ("IA-06", "Author blinding"),
    ("IA-07", "Conflict-of-interest detection"),
    ("IA-08", "Sanctions and restricted-party screening"),
    ("IA-09", "PIO communications"),
    ("IA-10", "Post-publication review and corrective actions"),
    ("IA-11", "Integrity screening capabilities"),
]
