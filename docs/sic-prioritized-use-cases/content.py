"""SIC use cases for '2. Structured Information & Continuity [SIC] - Prioritized Use Cases' (page 3579314180, /wiki/x/BABY1Q).
Collated from the SIC requirements page (3575906332, /wiki/x/HAAk1Q, SIC-REQ-001..020) and the SIC rows 16-30 of
'Editorial Strategy - All Modules (Use Cases)' (3533275158), renumbered 1-21 in workflow order.
Priority/complexity/MVP come from that module page (split rows keep the parent row's ratings); rows marked 'new'
cover requirements the module page did not have, and their ratings are proposals."""

STAGES = {
    "FND": ("Information Foundation", "#15803D"),
    "IDN": ("Identity and History", "#1D4ED8"),
    "VER": ("Versions and Change", "#7C3AED"),
    "TRF": ("Transfer Continuity", "#B45309"),
    "SVC": ("Service and Provider Continuity", "#0369A1"),
    "TRU": ("Trust, Access and Automation", "#BE185D"),
    "DWN": ("Downstream and Configuration", "#0F766E"),
}
STAGE_LOZ = {"FND": "Green", "IDN": "Blue", "VER": "Purple", "TRF": "Yellow", "SVC": "Blue", "TRU": "Red", "DWN": "Green"}

# sl, title, priority, complexity, mvp, dependency, stage, lucide icon, requirement refs
UC = [
    (1, 'Hold manuscript content and components (text, figures, tables, references, SI, review-only material, data) as one structured, related model, without prescribing a file format', 'Must Have', 'High', 'YES', 'None (foundation)', 'FND', 'layers', 'SIC-REQ-001'),  # 16
    (2, 'Maintain reusable manuscript metadata and persistent identifiers (ORCID, affiliation, funder, research objects), reused at each stage instead of re-entered', 'Must Have', 'Medium', 'YES', 'GR (capture); external registries', 'FND', 'tags', 'SIC-REQ-002'),  # 17
    (3, 'Keep one persistent manuscript identity across versions, statuses, journals, providers and systems', 'Must Have', 'High', 'YES', 'None (foundation)', 'IDN', 'fingerprint', 'SIC-REQ-003'),  # 18
    (4, 'Link related records: proposals, revisions, resubmissions, transfers, corrections and retractions, without merging them or treating them as unrelated', 'Must Have', 'Medium', 'YES', 'None', 'IDN', 'link-2', 'SIC-REQ-004'),  # 19
    (5, 'Preserve lifecycle history that other modules attach their checks, decisions, assignments and communications to, without SIC owning those actions', 'Must Have', 'Medium', 'YES', 'All modules (GR, IA, TR, RD, CW, WC, OI)', 'IDN', 'history', 'SIC-REQ-005'),  # 20
    (6, 'Version content, metadata and supporting information at component level, so parts can change independently and prior states stay available', 'Must Have', 'High', 'YES', 'None', 'VER', 'git-branch', 'SIC-REQ-006'),  # 21
    (7, 'Identify the authoritative manuscript state for each activity (review, check, service, production) and keep activities anchored to the state they started on', 'Must Have', 'Medium', 'YES', 'TR; RD; CW', 'VER', 'stamp', 'SIC-REQ-007'),  # 22
    (8, 'Detect and expose material changes between manuscript states (content, components, SI and metadata) for authorized downstream use', 'Must Have', 'High', 'YES', 'GR; IA (re-check triggers); CW', 'VER', 'file-diff', 'SIC-REQ-008'),  # 23
    (9, 'Correct and reconcile conflicting author, reviewer and publisher information, keeping the superseded value and the lifecycle record', 'Should Have', 'Medium', 'NO', 'GR; IA', 'VER', 'eraser', 'SIC-REQ-009'),  # 24
    (10, 'Carry identity, authoritative content, metadata, versions and history through journal routing and transfer, with no re-entry and no disconnected copy', 'Must Have', 'Medium', 'YES', 'TR', 'TRF', 'arrow-right-left', 'SIC-REQ-010'),  # 25
    (11, 'Keep material transfer context (such as the transfer reason) connected and available to the receiving journal, with TR and CW deciding how it is used', 'Must Have', 'Medium', 'YES', 'TR; CW', 'TRF', 'briefcase', 'SIC-REQ-011'),  # 25 (split)
    (12, 'Serve the authoritative manuscript content, metadata, versions and history to every authorized module and to production', 'Must Have', 'High', 'YES', 'All modules (GR, IA, TR, RD, CW, WC, OI)', 'SVC', 'server', 'SIC-REQ-012'),  # 26
    (13, 'Keep continuity across internal and external services: what was sent and what came back stay linked to the right manuscript and state', 'Must Have', 'High', 'YES', 'IA (third-party checkers); external services', 'SVC', 'plug-zap', 'SIC-REQ-013'),  # 26 (split)
    (14, 'Keep manuscript data portable when a system or capability provider is introduced, changed or retired', 'Should Have', 'High', 'NO', 'Technology Definition', 'SVC', 'replace', 'SIC-REQ-014'),  # 27
    (15, 'Record provenance: supplied by a participant, obtained from an authoritative source, corrected, or machine-derived', 'Must Have', 'Medium', 'YES', 'None', 'TRU', 'badge-check', 'SIC-REQ-015'),  # 28
    (16, 'Preserve information even when a participant, journal, peer-review model or service may not see it (blinding, journal context)', 'Must Have', 'Medium', 'YES', 'IAM / security (cross-cutting); IA', 'TRU', 'eye-off', 'SIC-REQ-016'),  # 29
    (17, 'Keep confidential manuscript information protected as it crosses lifecycle stages and service boundaries', 'Must Have', 'Medium', 'YES', 'IAM / security (cross-cutting)', 'TRU', 'lock', 'SIC-REQ-017'),  # 29 (split)
    (18, 'Keep automated structuring, extraction and reconciliation transparent, so participants can confirm, correct or contest derived information', 'Must Have', 'Medium', 'YES', 'GR; IA', 'TRU', 'wand-sparkles', 'SIC-REQ-018'),  # new
    (19, 'Keep human authority over scientific and editorial interpretation, with the human decision distinct from automated processing', 'Must Have', 'Low', 'YES', 'TR; IA; CW', 'TRU', 'scale', 'SIC-REQ-019'),  # new
    (20, 'Hand authoritative content, metadata, identifiers and history on to production without re-entry, regeneration or reconciliation', 'Should Have', 'Medium', 'NO', 'Production systems', 'DWN', 'factory', 'SIC-REQ-020'),  # 30
    (21, 'Support configurable lifecycle models (journal, manuscript type, submission type, peer-review model) on one information model, keeping meaning and provenance', 'Should Have', 'High', 'NO', 'WC (configuration)', 'DWN', 'settings-2', 'SIC-REQ-020'),  # new
]
NEW = {18, 19, 21}
SPLIT = {11, 13, 17}

REQ_GROUPS = [
    ("Manuscript information foundation", 1, 2),
    ("Manuscript identity and lifecycle history", 3, 5),
    ("Version, authoritative state and change continuity", 6, 9),
    ("Transfer and portfolio continuity", 10, 11),
    ("Cross-capability and service continuity", 12, 15),
    ("Authorized use, confidentiality and trustworthy automation", 16, 19),
    ("Downstream, production and configurable continuity", 20, 20),
]
