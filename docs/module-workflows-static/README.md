# Static, colour-coded module workflow figures (14 Dec 2026)

Section 2 figure of each module "Prioritized Use Cases" Confluence page, without animation.
Shared style in `uepstyle.py`: stage colours, path types (main navy; correction/revision cyan; transfer blue;
replenish purple; hold brown; proceed green; config and module handoff dotted grey), filled number = MVP,
ringed number = after MVP, and a legend at the bottom. Same path palette as the All Modules figure (ALL-1).

Build: `LUCIDE=<lucide-static>/icons python3 <module>/build_flow.py`, then `node render.js <svg> <png>`.
Each module folder needs its `modicons/` and the generator's `content.py` (copies in project files).
