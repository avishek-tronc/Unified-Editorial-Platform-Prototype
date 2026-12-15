# UEP: Overall Functional Architecture (15 Dec 2026)

Generator for Confluence page "Unified Editorial Platform: Overall Functional Architecture" (GTS, id 3589373993, /wiki/x/KYDx1Q).
Source: "Editorial Strategy - All Modules (Use Cases)" (3533275158, v9), UEP-UC-1..126. Pattern: TR page 3233808397.

- `content.py`: modules, 48 business capabilities (6 per module, every UC once), foundational capabilities, personas, layers.
- `build_arch.py` -> Figure 1, `build_swim.py` -> Figure 2 (swimlane, colour-coded flows), `build_capmap.py` -> Figure 3.
  Render: `LUCIDE=<lucide-static>/icons python3 build_x.py`, then `node render.js in.svg out.png W H` (2x).
- `build_conf.py` -> `storage.xml`. Attachments in `attachments/`.
