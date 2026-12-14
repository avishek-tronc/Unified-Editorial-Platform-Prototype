"""Integrity Assurance - proposed TO-BE workflow, drawn from the 32 use cases in content.py
(numbers match the table). Writes IA_TO_BE_Workflow.svg; render.js makes the PNG (2x)."""
import re, os
from content import UC, STAGES
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from uepstyle import path as P, badge, legend, markers
MVP = {u[0]: u[4] == 'YES' for u in UC}

L = os.environ.get('LUCIDE', '/home/user/w/node_modules/lucide-static/icons')
ICON = {u[0]: u[7] for u in UC}
COL = {k: v[1] for k, v in STAGES.items()}
GRN, BLU, AMB, PUR, PNK, TEA = COL['SET'], COL['SCR'], COL['HLD'], COL['REV'], COL['PST'], COL['GOV']
RED, INK, MUT = '#B91C1C', '#0f172a', '#475569'
esc = lambda t: t.replace('&', '&amp;')
W, H = 1600, 1620
o = []


def lucide(name, x, y, s, col='#fff', sw=2.2):
    inner = re.search(r'<svg[^>]*>(.*)</svg>', open(f'{L}/{name}.svg').read(), re.S).group(1)
    return (f'<g transform="translate({x},{y}) scale({s/24})" fill="none" stroke="{col}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{inner}</g>')


def tile(name, x, y, s, col):
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s*.24}" fill="{col}"/>' + lucide(name, x + s*.2, y + s*.2, s*.6)


def step(n, x, y, w, h, lines, col, fs=16):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{col}" stroke-width="2"/>')
    badge(o, x + 26, y+h/2, n, col, MVP[n], fs=16)
    o.append(f'<rect x="{x+52}" y="{y+h/2-17}" width="34" height="34" rx="8" fill="{col}" fill-opacity=".12"/>')
    o.append(lucide(ICON[n], x + 58, y + h/2 - 11, 22, col, 2.2))
    y0 = y + h/2 - (len(lines) - 1) * (fs + 4) / 2 + fs * .35
    for k, t in enumerate(lines):
        o.append(f'<text x="{x+98}" y="{y0+k*(fs+4)}" font-size="{fs}" font-weight="600" fill="{INK}">{esc(t)}</text>')


def arrow(d, col='#334155', mk='a', dash='', sw=2.5):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"{da} stroke-linejoin="round" marker-end="url(#{mk})"/>')


def label(x, y, t, col, fs=15):
    w = len(t) * fs * .56 + 22
    o.append(f'<rect x="{x-w/2}" y="{y-fs-1}" width="{w}" height="{fs+12}" rx="{(fs+12)/2}" fill="#fff" stroke="{col}" stroke-opacity=".6"/>')
    o.append(f'<text x="{x}" y="{y+1}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{col}">{esc(t)}</text>')


def lane(x, y, w, h, code, icon, sub=''):
    lab, col = STAGES[code]
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{col}" fill-opacity=".06" stroke="{col}" stroke-width="2"/>')
    o.append(tile(icon, x + 16, y + 14, 40, col))
    o.append(f'<text x="{x+68}" y="{y+42}" font-size="21" font-weight="800" letter-spacing="1" fill="{col}">{lab.upper()}</text>')
    if sub:
        o.append(f'<text x="{x+w-18}" y="{y+42}" text-anchor="end" font-size="15" font-style="italic" fill="{MUT}">{esc(sub)}</text>')


def band(y, h, code, icon, head, sub):
    col = COL[code]
    o.append(f'<rect x="30" y="{y}" width="{W-60}" height="{h}" rx="16" fill="{col}" fill-opacity=".06" stroke="{col}" stroke-width="2"/>')
    o.append(tile(icon, 46, y + 14, 44, col))
    for k, t in enumerate(head):
        o.append(f'<text x="104" y="{y+33+k*23}" font-size="19" font-weight="800" letter-spacing="1" fill="{col}">{t}</text>')
    for k, t in enumerate(sub):
        o.append(f'<text x="46" y="{y+h-34+k*18+ (0 if len(sub) > 1 else 14)}" font-size="14" fill="{MUT}">{esc(t)}</text>')


def colhead(x, y, t, col):
    o.append(f'<text x="{x+4}" y="{y}" font-size="14" font-weight="800" letter-spacing="1.2" fill="{col}" fill-opacity=".8">{t.upper()}</text>')


# ---------- canvas ----------
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter, Arial, sans-serif">')
o.append('<defs>' + ''.join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
    for k, c in [("a", '#334155'), ("p", PUR), ("k", PNK), ("g", GRN), ("b", BLU), ("y", AMB), ("r", RED)]) + markers() + '</defs>')
o.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
o.append(f'<text x="30" y="48" font-size="30" font-weight="800" fill="{INK}">Integrity Assurance: Proposed Workflow</text>')
o.append(f'<text x="30" y="78" font-size="17" fill="{MUT}">How a submission moves through the 32 IA use cases. Each numbered box is the use case with the same number in the table.</text>')

# ---------- setup band (1-6) ----------
SY, SH = 100, 166
band(SY, SH, 'SET', 'user-cog', ["SETUP AND", "ACCESS"], ["Before any submission;", "drives every stage below"])
setup = [(1, ["PIO role: reports, quarantine", "and PIO-only features"]),
         (2, ["Auto-run rules by journal,", "manuscript type and stage"]),
         (3, ["Plug-in integrity providers,", "normalised results"]),
         (4, ["Result visibility per tool:", "editorial office or PIO only"]),
         (5, ["Watch-lists and quarantine", "rules, easy to update"]),
         (6, ["Authors blinded from the", "peer review process"])]
for k, (n, ls) in enumerate(setup):
    step(n, 310 + (k % 3) * 422, SY + 12 + (k // 3) * 76, 408, 66, ls, GRN)

# ---------- screening lane (7-18) ----------
LY, LH = 304, 478
MID = LY + LH / 2
o.append(f'<rect x="30" y="{MID-82}" width="150" height="164" rx="18" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(lucide('file-text', 83, MID - 68, 44, '#334155', 1.8))
for k, t in enumerate(["Submission", "received"]):
    o.append(f'<text x="105" y="{MID+14+k*22}" text-anchor="middle" font-size="17" font-weight="700" fill="{INK}">{t}</text>')
SX, SW = 210, 1030
lane(SX, LY, SW, LH, 'SCR', 'scan-search', 'Automatic, by the rules in Setup')
P(o, f'M180 {MID} H{SX-4}')
cols = [("Triggers and people", [(7, ["Screen at lifecycle events,", "re-screen on change"]),
                                 (8, ["Device and IP IDs (UUID v4)", "vs paper-mill devices"]),
                                 (9, ["Paper-mill and suspicious", "activity indicators"]),
                                 (10, ["Verify identity and", "affiliation"])]),
        ("Content checks", [(11, ["Text similarity and", "plagiarism"]),
                            (12, ["Duplicate or concurrent", "submissions"]),
                            (13, ["Image and figure", "manipulation"]),
                            (14, ["Research data integrity", "and fabrication signals"])]),
        ("Evidence and compliance", [(15, ["References: existence", "and retractions"]),
                                     (16, ["AI-generated content and", "AI-use disclosures"]),
                                     (17, ["Conflicts of interest,", "basis explained"]),
                                     (18, ["Sanctions screening", "(e.g. OFAC)"])])]
for c, (head, items) in enumerate(cols):
    x = SX + 16 + c * 340
    colhead(x, LY + 88, head, BLU)
    for r, (n, ls) in enumerate(items):
        step(n, x, LY + 102 + r * 92, 326, 80, ls, BLU)

# decision
DX, DR = 1322, 64
P(o, f'M{SX+SW} {MID} H{DX-DR-4}')
o.append(f'<path d="M{DX} {MID-DR} L{DX+DR} {MID} L{DX} {MID+DR} L{DX-DR} {MID} Z" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
for k, t in enumerate(["Material", "risk?"]):
    o.append(f'<text x="{DX}" y="{MID-3+k*21}" text-anchor="middle" font-size="17" font-weight="800" fill="{INK}">{t}</text>')

# released node
RX, RW, RYY, RH = 1404, 166, LY + 10, 170
o.append(f'<rect x="{RX}" y="{RYY}" width="{RW}" height="{RH}" rx="18" fill="{GRN}" fill-opacity=".08" stroke="{GRN}" stroke-width="2"/>')
o.append(lucide('circle-check-big', RX + 14, RYY + 14, 34, GRN, 2.2))
for k, t in enumerate(["Released to", "journal editors"]):
    o.append(f'<text x="{RX+14}" y="{RYY+76+k*22}" font-size="17" font-weight="800" fill="{INK}">{t}</text>')
for k, t in enumerate(["→ Triage and", "Routing"]):
    o.append(f'<text x="{RX+14}" y="{RYY+124+k*20}" font-size="16" font-weight="600" fill="{GRN}">{t}</text>')
P(o, f'M{DX} {MID-DR} V{RYY+RH/2} H{RX-4}', 'proceed')
label(DX, RYY + RH/2 + 56, "No", GRN)

# ---------- hold lane (19-21) ----------
RY = 832
HX, HW, HH = 1110, 460, 372
lane(HX, RY, HW, HH, 'HLD', 'shield-ban' if os.path.exists(f'{L}/shield-ban.svg') else 'lock')
P(o, f'M{DX} {MID+DR} V{RY-4}', 'hold')
label(DX, RY - 22, "Yes", AMB)
hold = [(19, ["Quarantine before editors see", "it, from tools and watch-lists"]),
        (20, ["PIO moves an active", "manuscript into quarantine"]),
        (21, ["Restricted Accept: reviewers", "continue, no acceptance"])]
for k, (n, ls) in enumerate(hold):
    step(n, HX + 16, RY + 74 + k * 96, HW - 32, 82, ls, AMB)
# active manuscript under concern -> hold
P(o, f'M{RX+RW/2} {RYY+RH} V{RY-4}', 'reopen')
o.append(f'<text x="{RX+RW/2-12}" y="{RY-110}" text-anchor="end" font-size="15" font-weight="700" fill="#BE185D">Concern on</text>')
o.append(f'<text x="{RX+RW/2-12}" y="{RY-91}" text-anchor="end" font-size="15" font-weight="700" fill="#BE185D">an active</text>')
o.append(f'<text x="{RX+RW/2-12}" y="{RY-72}" text-anchor="end" font-size="15" font-weight="700" fill="#BE185D">manuscript</text>')

# ---------- PIO review lane (22-28 + outcome) ----------
PX, PW, PH = 210, 860, 470
lane(PX, RY, PW, PH, 'REV', 'shield-check', 'Publishing Integrity Office')
P(o, f'M{HX} {RY+HH/2} H{PX+PW+4}', 'hold')
pio = [(22, ["Editorial office flags", "a concern for PIO"]),
       (23, ["Consolidated, evidence-", "linked integrity report"]),
       (24, ["PIO runs tools on demand,", "at any lifecycle point"]),
       (25, ["Confirm, dismiss or", "escalate each signal"]),
       (26, ["PIO and editorial office", "communication on record"]),
       (27, ["PIO-only notes", "and files"]),
       (28, ["Route unresolved concerns", "to owners, with SLAs"])]
for k, (n, ls) in enumerate(pio):
    c, r = divmod(k, 4)
    x, y = PX + 16 + c * 422, RY + 74 + r * 98
    step(n, x, y, 408, 84, ls, PUR)
    if r < 3 and not (c == 1 and r == 2):
        P(o, f'M{x+204} {y+86} V{y+96}', sw=2.2)
# outcome slot
ox, oy = PX + 16 + 422, RY + 74 + 3 * 98
o.append(f'<rect x="{ox}" y="{oy}" width="408" height="84" rx="12" fill="#f8fafc" stroke="{INK}" stroke-width="2" stroke-dasharray="6 4"/>')
o.append(lucide('gavel', ox + 16, oy + 16, 26, INK, 2))
o.append(f'<text x="{ox+16}" y="{oy+68}" font-size="15" font-weight="800" fill="{INK}">PIO outcome</text>')
for k, (t, c) in enumerate([("Release to journal / lift hold", GRN), ("Publisher Reject", RED)]):
    yy = oy + 12 + k * 34
    o.append(f'<rect x="{ox+134}" y="{yy}" width="258" height="28" rx="14" fill="{c}" fill-opacity=".1" stroke="{c}"/>')
    o.append(f'<text x="{ox+263}" y="{yy+19}" text-anchor="middle" font-size="15" font-weight="700" fill="{c}">{t}</text>')
P(o, f'M{PX+16+408+2} {oy+42} H{ox-4}', sw=2.2)

# ---------- post-publication band (29-30) ----------
BY, BH = 1336, 104
band(BY, BH, 'PST', 'rotate-ccw', ["POST-", "PUBLICATION"], ["After acceptance or publication"])
step(29, 330, BY + 12, 520, 80, ["Re-activate an accepted manuscript", "for review and editor queues"], PNK)
step(30, 872, BY + 12, 520, 80, ["Linked submissions: A&C, Retraction,", "Editor Retraction, EoC"], PNK)
P(o, f'M590 {BY-2} V{RY+PH+4}', 'reopen')
o.append(f'<text x="604" y="{BY-10}" font-size="14" font-weight="700" fill="{PNK}">Re-opens PIO review</text>')

# ---------- governance band (31-32) ----------
GY, GH = 1468, 104
band(GY, GH, 'GOV', 'history', ["GOVERNANCE"], ["Across every stage above"])
step(31, 330, GY + 12, 520, 80, ["Integrity history, evidence and audit,", "role-based, across revisions"], TEA)
step(32, 872, GY + 12, 520, 80, ["Tool results fed downstream", "to Snowflake (NERDS)"], TEA)
LG = legend(o, GY + GH + 30, 30, W - 30, STAGES, UC, ["main", ("proceed", "No material risk: released"), ("hold", "Material risk: hold, then PIO review"), ("reopen", "Concern later: re-opens hold or PIO review")], [("#0F172A", "6 4", "PIO outcome"), ("#94a3b8", "", "Start: submission received")])
Hn = int(GY + GH + 30 + LG + 56)
o.append(f'<text x="{W/2}" y="{Hn-18}" text-anchor="middle" font-size="14" fill="#94a3b8">Proposed for discussion. Automated signals inform, and authorised people decide: PIO and editors keep every integrity and editorial decision.</text>')
o.append('</svg>')
s = '\n'.join(o).replace(f'height="{H}" viewBox="0 0 {W} {H}"', f'height="{Hn}" viewBox="0 0 {W} {Hn}"', 1).replace(f'<rect width="{W}" height="{H}"', f'<rect width="{W}" height="{Hn}"', 1)
open('IA_TO_BE_Workflow.svg', 'w').write(s)
print('ok')
