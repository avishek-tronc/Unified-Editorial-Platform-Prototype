# Editorial Strategy - All Modules (Use Cases), 12 Dec 2026

Generator for Confluence page 3533275158 (/wiki/x/FoCZ0g).

- `modules/<CODE>.py`: snapshots of the 8 module page generators' use case lists (202 use cases).
- `consolidated.py`: 126 consolidated rows, each with the module use cases it covers.
- `derive.py`: ratings (highest priority/complexity, MVP if any), merged dependencies, proposed-rating flag.
- `render_icons.py` -> `icons/UEP-UC-<n>.png`; `build_flow.py` + `render.js` -> Figure ALL-1 (static, colour-coded SVG + PNG).
- `build_conf.py` -> `storage.xml` (page body).
