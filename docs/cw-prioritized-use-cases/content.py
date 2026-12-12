"""CW use cases for '6. Contextual Workspaces [CW] - Prioritized Use Cases' (page 3579379715, /wiki/x/AwBZ1Q).
Collated from the CW requirements page '6. Contextual Workspaces [CW]' (3577708565, by Hank Sway, CW-FR-01..28
in sections 5.1-5.8, participant experiences in section 4, MVP packages 6.1-6.5). The All Modules page
(3533275158) has no CW rows, so every Priority / Complexity / MVP value here is a PROPOSED rating:
MVP = YES where the requirement sits in an MVP package of section 6, NO where section 6 lists it as later
exploration or does not name it."""

STAGES = {
    "WS":  ("Workspace and Navigation", "#475569"),
    "AUT": ("Author Preparation and Submission", "#15803D"),
    "RDE": ("Reading and Evaluation", "#1D4ED8"),
    "COL": ("Consultation and Collaboration", "#B45309"),
    "REV": ("Reviewer Experience", "#7C3AED"),
    "DEC": ("Communication and Decision", "#BE185D"),
    "ART": ("Revision and Transfer", "#0369A1"),
    "AST": ("Assistance, Access and Recovery", "#0F766E"),
}
STAGE_LOZ = {"WS": "Grey", "AUT": "Green", "RDE": "Blue", "COL": "Yellow", "REV": "Purple",
             "DEC": "Red", "ART": "Blue", "AST": "Green"}
ROLES = {"A": "Author", "E": "Editor", "R": "Reviewer", "S": "Staff"}

# sl, title, priority, complexity, mvp, dependency, stage, lucide icon, requirement refs, roles
UC = [
    (1, 'Give each participant a role-appropriate workspace with their manuscripts, tasks, status and available actions, per responsibilities and permissions', 'Must Have', 'Medium', 'YES', 'WC (states, tasks); IAM (permissions)', 'WS', 'layout-dashboard', 'CW-FR-01', 'AERS'),
    (2, 'Give editorial staff a workspace for manuscript administration, coordination and exception handling, without duplicating Editor work', 'Should Have', 'Medium', 'YES', 'WC; OI', 'WS', 'clipboard-list', 'CW-FR-01', 'S'),
    (3, 'Support participants who hold several roles, including across journals, in one experience without duplicating work or context', 'Should Have', 'Medium', 'NO', 'IAM; WC', 'WS', 'contact', 'CW-FR-02', 'AERS'),
    (4, 'Move between manuscript content, supporting information, evaluations and communications while keeping the working context', 'Must Have', 'Medium', 'YES', 'SIC', 'WS', 'compass', 'CW-FR-03', 'AERS'),
    (5, 'Handle Author proposals, invitations and responses, and carry them into submission preparation', 'Could Have', 'Medium', 'NO', 'WC; GR', 'AUT', 'mail-open', 'CW-FR-04', 'A'),
    (6, 'Guide manuscript preparation with the applicable requirements, readiness feedback and contextual guidance for content, metadata and supporting materials', 'Must Have', 'High', 'YES', 'GR (requirements, readiness); SIC', 'AUT', 'file-pen-line', 'CW-FR-05', 'A'),
    (7, 'Let authorized co-authors and submitting agents take part, without requiring a particular manuscript-authoring technology', 'Should Have', 'Medium', 'NO', 'IAM; SIC', 'AUT', 'users', 'CW-FR-05', 'A'),
    (8, 'Let the Author review the full manuscript package and submission information before confirming submission', 'Must Have', 'Low', 'YES', 'SIC; GR', 'AUT', 'file-check', 'CW-FR-06', 'A'),
    (9, 'Show Authors manuscript status, outstanding actions, communications and next steps, within disclosure policies', 'Must Have', 'Medium', 'YES', 'WC; SIC', 'AUT', 'activity', 'CW-FR-07', 'A'),
    (10, 'Provide one reading experience for manuscript content, figures, tables, references and supporting materials', 'Must Have', 'High', 'YES', 'SIC (content)', 'RDE', 'book-open', 'CW-FR-10', 'ER'),
    (11, 'Show which manuscript version is being viewed and give access to the relevant prior versions', 'Must Have', 'Low', 'YES', 'SIC (versions)', 'RDE', 'git-branch', 'CW-FR-11', 'ERS'),
    (12, 'Show the material changes between manuscript versions', 'Should Have', 'High', 'NO', 'SIC (versions)', 'RDE', 'git-compare', 'CW-FR-11', 'ER'),
    (13, 'Create, organize, revisit and manage annotations and notes on manuscript content', 'Must Have', 'Medium', 'YES', 'SIC', 'RDE', 'highlighter', 'CW-FR-12', 'ER'),
    (14, 'Provide configurable evaluation forms, checklists, questions and narrative assessments that keep incomplete work', 'Must Have', 'Medium', 'YES', 'WC (configuration)', 'RDE', 'list-checks', 'CW-FR-13', 'ER'),
    (15, 'Bring scientific, editorial, readiness, integrity and historical evidence into the evaluation, subject to authorization', 'Must Have', 'Medium', 'YES', 'GR; IA; SIC; RD', 'RDE', 'layers', 'CW-FR-14', 'ES'),
    (16, 'Request and give consultation on a manuscript, with its purpose, shared context and a record, without transferring responsibility', 'Must Have', 'Medium', 'YES', 'TR (consultation); WC', 'COL', 'message-circle-question', 'CW-FR-15', 'ES'),
    (17, 'Support collaborative assessment with parallel or sequential contributions and clear individual responsibilities and decision rights', 'Should Have', 'High', 'YES', 'WC; TR', 'COL', 'handshake', 'CW-FR-16', 'ES'),
    (18, 'Reassign manuscript work while keeping context, prior contributions and action history, distinct from consultation', 'Should Have', 'Medium', 'NO', 'TR (assignment); WC', 'COL', 'repeat', 'CW-FR-17', 'ES'),
    (19, 'Show responsibilities, contributions and collaboration status to authorized users while enforcing confidentiality and access policies', 'Must Have', 'Medium', 'YES', 'IA (access); WC', 'COL', 'eye', 'CW-FR-18', 'ERS'),
    (20, 'Give Reviewers a clear assignment view: expectations, applicable policies, deadlines, manuscript and supporting materials', 'Must Have', 'Medium', 'YES', 'WC; GR; RD', 'REV', 'clipboard-check', 'CW-FR-01, CW-FR-13', 'R'),
    (21, 'Prepare the review report, keeping confidential comments to the Editor separate from Author-facing feedback', 'Must Have', 'Medium', 'YES', 'WC', 'REV', 'file-lock', 'CW-FR-13, CW-FR-22', 'R'),
    (22, 'Support open, single-anonymous, double-anonymous and collaborative peer review, with visibility governed by ACS and journal policy', 'Must Have', 'High', 'YES', 'WC (policy); IA (blinding)', 'REV', 'eye-off', 'CW-FR-22', 'AER'),
    (23, 'Support authorized Reviewer collaboration and co-reviewers, with attribution, responsibility and confidentiality controls', 'Should Have', 'Medium', 'YES', 'WC; IAM', 'REV', 'user-plus', 'CW-FR-23', 'R'),
    (24, 'Give Reviewers policy-driven access to post-review information: decisions, feedback, other reports, Author responses, revisions, outcomes', 'Should Have', 'Medium', 'YES', 'WC (policy); SIC', 'REV', 'inbox', 'CW-FR-24', 'R'),
    (25, 'Keep secure communications with each manuscript and make their history available to authorized participants', 'Must Have', 'Medium', 'YES', 'WC (notifications); SIC', 'DEC', 'messages-square', 'CW-FR-19', 'AERS'),
    (26, 'Help Editors review evaluations, evidence and prior actions in one place before preparing an editorial decision', 'Must Have', 'Medium', 'YES', 'WC; IA; SIC', 'DEC', 'gavel', 'CW-FR-20', 'E'),
    (27, 'Prepare, personalize, review and approve manuscript communications from context and configurable templates', 'Must Have', 'Medium', 'YES', 'WC (templates)', 'DEC', 'send', 'CW-FR-21', 'ES'),
    (28, 'Let Authors review Editor and Reviewer feedback, prepare responses and submit revisions with prior information at hand', 'Must Have', 'High', 'YES', 'SIC; GR; WC', 'ART', 'file-diff', 'CW-FR-08', 'A'),
    (29, 'Let Authors understand and respond to journal-transfer offers without repeating work already done', 'Should Have', 'Medium', 'YES', 'TR (transfer); SIC; GR', 'ART', 'arrow-right-left', 'CW-FR-09', 'A'),
    (30, 'Offer task-relevant assistance that helps participants understand information, complete tasks and prepare assessments', 'Should Have', 'High', 'NO', 'GR; SIC; IA', 'AST', 'sparkles', 'CW-FR-25', 'AERS'),
    (31, 'Show the basis of any assistance and let participants accept, correct, reject or disregard it', 'Must Have', 'Medium', 'NO', 'None', 'AST', 'scale', 'CW-FR-26', 'AERS'),
    (32, 'Provide accessible experiences across supported devices, meeting applicable accessibility requirements', 'Must Have', 'Medium', 'YES', 'UX (accessibility validation)', 'AST', 'accessibility', 'CW-FR-27', 'AERS'),
    (33, 'Recover from interrupted sessions, incomplete activities and correctable errors without losing work', 'Must Have', 'Medium', 'YES', 'None', 'AST', 'rotate-ccw', 'CW-FR-28', 'AERS'),
]

REQ_GROUPS = [
    ("5.1 Workspace organization and navigation", ["CW-FR-01", "CW-FR-02", "CW-FR-03"],
     ["Role-appropriate workspaces", "Cross-role participation", "Contextual navigation and continuity"]),
    ("5.2 Author preparation and submission", ["CW-FR-04", "CW-FR-05", "CW-FR-06", "CW-FR-07", "CW-FR-08", "CW-FR-09"],
     ["Proposal and invitation experience", "Manuscript preparation and guidance", "Submission review and confirmation",
      "Author progress visibility", "Revision experience", "Transfer experience"]),
    ("5.3 Manuscript reading and evaluation", ["CW-FR-10", "CW-FR-11", "CW-FR-12", "CW-FR-13", "CW-FR-14"],
     ["Integrated manuscript reading", "Manuscript version awareness and comparison", "Annotation and note management",
      "Structured evaluation and work continuity", "Contextual evidence presentation"]),
    ("5.4 Consultation, collaboration and reassignment", ["CW-FR-15", "CW-FR-16", "CW-FR-17", "CW-FR-18"],
     ["Consultation", "Collaborative assessment", "Reassignment", "Collaboration transparency and access"]),
    ("5.5 Communications and decision preparation", ["CW-FR-19", "CW-FR-20", "CW-FR-21"],
     ["Manuscript-level communication", "Decision preparation", "Editorial communication preparation"]),
    ("5.6 Reviewer experience and review models", ["CW-FR-22", "CW-FR-23", "CW-FR-24"],
     ["Configurable peer review experiences", "Reviewer collaboration", "Post-review information access"]),
    ("5.7 Contextual assistance", ["CW-FR-25", "CW-FR-26"],
     ["Task-relevant assistance", "Transparent and controllable assistance"]),
    ("5.8 Accessibility and work recovery", ["CW-FR-27", "CW-FR-28"],
     ["Accessible and device-appropriate experiences", "Work recovery"]),
]
