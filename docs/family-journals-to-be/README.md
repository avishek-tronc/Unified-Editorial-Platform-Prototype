# Family Journals MVP: TO-BE flowchart and storyline

Figures for the Confluence page "Editorial Triage Platform - Envisioned Process Flow" (GTS, id 3568893972),
drawn from "[DRAFT] MVP Future-State Workflow: Family Journals" (id 3567321128).

- `build_flowchart.py` -> `FJ_TO_BE_Flowchart.svg`; `node render.js FJ_TO_BE_Flowchart.svg FJ-TO-BE-Flowchart.png 1600 2600`
- `build_storyline.py` -> `FJ_TO_BE_Storyline_animated.svg` (CSS + SMIL animation, no JS); `node render.js FJ_TO_BE_Storyline_animated.svg FJ-TO-BE-Storyline.png 1600 1080`
- `build_conf.py` -> `storage.xml` (Confluence storage body)

Needs `lucide-static` from npm (`LUCIDE` env var points at its `icons` folder) and Playwright.
