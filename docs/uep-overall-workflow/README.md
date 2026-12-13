# UEP: Overall Workflow Definition (TO-BE)

Figures and page body for the Confluence page "UEP: Overall Workflow Definition" (GTS, id 3579445419, /wiki/x/qwBa1Q),
drawn from the 8 module "Prioritized Use Cases" pages (GR, SIC, IA, TR, RD, CW, WC, OI).

- `build_flowchart.py` -> `UEP_TO_BE_Flowchart.svg`; `node render.js UEP_TO_BE_Flowchart.svg UEP-TO-BE-Flowchart.png 1700 3075` (Figure UEP-1, primary + A1-A7)
- `build_storyline.py` -> `UEP_TO_BE_Storyline_animated.svg` (CSS + SMIL animation, no JS); `node render.js UEP_TO_BE_Storyline_animated.svg UEP-TO-BE-Storyline.png 1840 1322` (Figure UEP-2)
- `build_conf.py` -> `storage.xml` (Confluence storage body; keeps the Flowchart and High Level Process Flow labels)

Needs `lucide-static` from npm (`LUCIDE` env var points at its `icons` folder) and Playwright.
