# MSC validation parameters: clause set v2

Review of 13 Dec 2026 of the Author **MSC Validation** parameters against the consolidated use cases on the Confluence page *Editorial Strategy - All Modules (Use Cases)* (page 3533275158, version 9 of 12 Dec 2026, 126 rows). The scored integrity parameters implement rows **UEP-UC-32 … UEP-UC-40** of the Integrity Assurance (IA) module; the other IA rows are covered by the Integrity Office features or are outside the score.

Scoring is unchanged: each clause passes, is flagged (half deduction) or fails (critical 3 · major 1.5 · minor 0.75). Score = 10 − deductions (min 1), capped at 4 for >25% similarity or a duplicate submission and at 5 for two or more critical failures. PASS above 6.

## Use case coverage (IA rows 25–49)

| UC | Use case (short) | In the MSC validation score? | Where it lives |
|---|---|---|---|
| 25 | PIO role and access | No (role) | Integrity Office page (`src/pio.js`) |
| 26 | Configure checks by journal, type, stage | No (configuration) | Integrity tool config, auto-run by article type |
| 27 | Plug in providers, normalise results, feed NERDS | No (integration) | Tool registry maps clauses to providers; NERDS export |
| 28 | Visibility per tool (editorial vs PIO-only) | No (visibility) | PIO tool visibility, `redactForEditorial` |
| 29 | Watch-lists and quarantine rules | No (PIO only, never shown to authors) | PIO pre-screen at submission |
| 30 | Blind authors from the review process | **Applied to the Author view** | `clauses.forAuthor`: I-14…I-16, I-19…I-21, I-23 show outcome only |
| 31 | Screen at lifecycle events, re-screen on change | **Yes** (how the score runs) | Live re-validation (`service.liveValidation`) |
| 32 | Device / IP, paper-mill devices, review rings, suspicious patterns | **Yes**, V-9 | I-18, I-19, I-20, I-21, **I-23 (new)**; device watch-list in PIO pre-screen |
| 33 | Verify author, reviewer, editor identity; merge duplicate people | **Yes**, V-6 | I-12 (revised), I-13 (revised) |
| 34 | Similarity / plagiarism; duplicate or concurrent submissions | **Yes**, V-1 | I-01, I-02 (revised) |
| 35 | Image duplication / manipulation | **Yes**, V-2 | I-03 … I-06 |
| 36 | Research data: data, code, SI, fabrication indicators | **Yes**, V-4 | I-10 (revised), **I-22 (new)** |
| 37 | References: existence, retractions, duplicates, citation patterns | **Yes**, V-3 | I-07, I-08, I-09 (revised) |
| 38 | AI-generated content + structured AI-use disclosure | **Yes**, V-5 | I-11 (revised) |
| 39 | COI with basis; ineligible vs deprioritised | **Yes**, V-7 | I-14, I-15, I-16 (reworded) |
| 40 | Sanctions screening, re-screen when lists change | **Yes**, V-8 | I-17 (reworded) |
| 41–49 | Quarantine, Restricted Accept, flag for PIO, consolidated report, on-demand tools, communications, SLAs, post-publication, audit | No (workflow) | Integrity Office features |

GR row 10 (never use nationality, geography or prestige as evidence) was checked: no clause scores on country or institution reputation. Sanctions screening uses named restricted parties only.

## What changed

| Clause | Change | Use case |
|---|---|---|
| I-02 | **Revised**: duplicate *or concurrent* submission across journals / publishers; an overlapping MSC still under consideration is reported as concurrent | UC-34 |
| I-09 | **Replaced**: "each citing claim is supported by the cited source" (not in any use case) → "every cited reference exists, is well formed and is listed once" (missing references, repeated references, malformed DOIs, uncited references) | UC-37 |
| I-10 | **Revised**: data, *code* and SI availability (custom code without an availability statement is flagged). The text-to-table cross-check moved to I-22 | UC-36 |
| I-11 | **Revised**: the AI-use disclosure statement is captured and shown as evidence | UC-38 |
| I-12 | **Revised**: also lists the assigned editor and reviewers as verified accounts (verified at onboarding) | UC-33 |
| I-13 | **Revised**: duplicate *people records* across authors, reviewers and editors (near-duplicate names) | UC-33 |
| I-14 … I-16 | **Reworded**: findings say *ineligible* (shared affiliation, opposed, declared conflict) or *deprioritised* (co-authorship) | UC-39 |
| I-17 | **Reworded**: re-screened whenever the MSC is re-validated or a list changes | UC-40 |
| I-20 | **Reworded**: notes the paper-mill device watch-list match in the PIO pre-screen | UC-32 |
| I-22 | **New** (major): fabrication indicators: values in the text that are not in the cited table, and yields / conversions / purities / efficiencies over 100% | UC-36 |
| I-23 | **New** (major): review rings: the assigned reviewer is an author of another platform MSC reviewed by one of this MSC's authors (flag, fail if repeated) | UC-32 |
| Areas | Relabelled after their use case and tagged UC-32 … UC-40 in the UI | — |

No clause was dropped outright; the claim-support check of I-09 is the only parameter removed. The integrity tool registry adds I-22 to *Image & data checks* and I-23 to *STM Integrity Hub*.

## Re-validation of the demo MSCs

All stored MSCs are re-validated once on the new clause set at start-up (`service.migrateClauseSet`), keeping their workflow state; the previous score is kept in `integrity.previousScore`.

| Demo MSC | Journal(s) | Score before (21 clauses) | Score after (23 clauses) | Open clauses after |
|---|---|---|---|---|
| sample-msc-pass-JACS.docx | JACS | 10 | 10 | none |
| sample-msc-fail.docx | JACS | 1 (−20.6) | 1 (−22.5) | 11 fail, 2 flagged (new: I-09 flag, I-22 fail, I-10 also flags the undisclosed Python script) |
| JACS-MSC-Template.docx | JACS | 7.8 | 7.8 | I-08 fail, I-12 flag |
| ja6c20962 | JACS, ORGLETT | 8.9 | 8.9 | I-09 flag (citation 19 has no reference), I-10 flag (no data statement) |
| ja6c19336 | JACS, INORGCHEM, ACSNANO | 8.5 | 8.5 | I-08 flag (26% self-citation), I-10 flag |
| ja6c20174 | JACS, JPCC | 8.5 | 8.5 | I-10 flag, I-12 flag (no author e-mail) |

Seeded dashboard (113 MSCs, live workflow state): average 8.01 before and after, 95 PASS / 18 FAIL before and after, no MSC changed score. The three published seed papers have no repeated references, malformed DOIs, impossible values, undisclosed code or reciprocal reviewing, so the new parameters pass on them; the weak sample was extended (in-house Python script, 112% yield, a repeated reference and a malformed DOI) so every new parameter can be demonstrated.
