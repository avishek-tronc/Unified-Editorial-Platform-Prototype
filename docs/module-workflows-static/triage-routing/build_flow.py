"""Triage and Routing - high-level end-to-end TO-BE workflow, drawn only from the 19 use cases
in the table (numbers 1-19 match the table). Writes TR_TO_BE_E2E_Workflow.svg; render.js makes the PNG."""
import re, os
from content import UC, STAGES
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from uepstyle import path as P, badge, legend, markers
STAGES['GOV'] = (STAGES['GOV'][0], '#0F766E')  # figure-only: keep stage colours distinct
MVP = {u[0]: u[4] == 'YES' for u in UC}

L = os.environ.get('LUCIDE', '/home/user/w/node_modules/lucide-static/icons')
ICON = {u[0]: u[7] for u in UC}
TEAL = '#0F766E'
BLU, PUR, PNK, GRN, INK, MUT = '#1D4ED8', '#7C3AED', '#BE185D', '#15803D', '#0f172a', '#475569'


def has(n): return os.path.exists(f'{L}/{n}.svg')


def lucide(name, x, y, s, col='#fff', sw=2.2):
    inner = re.search(r'<svg[^>]*>(.*)</svg>', open(f'{L}/{name}.svg').read(), re.S).group(1)
    return (f'<g transform="translate({x},{y}) scale({s/24})" fill="none" stroke="{col}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{inner}</g>')


def tile(name, x, y, s, col):
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s*.24}" fill="{col}"/>' + lucide(name, x + s*.2, y + s*.2, s*.6)


esc = lambda t: t.replace('&', '&amp;')
W, H = 1440, 1240
o = []


def step(n, x, y, w, h, lines, col, fs=17):
    """Use-case box: number badge, icon, 1-3 text lines."""
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{col}" stroke-width="2"/>')
    badge(o, x + 26, y+h/2, n, col, MVP[n], fs=17)
    o.append(f'<rect x="{x+52}" y="{y+h/2-17}" width="34" height="34" rx="8" fill="{col}" fill-opacity=".12"/>')
    o.append(lucide(ICON[n], x + 58, y + h/2 - 11, 22, col, 2.2))
    y0 = y + h/2 - (len(lines) - 1) * (fs + 3) / 2 + fs * .35
    for k, t in enumerate(lines):
        o.append(f'<text x="{x+98}" y="{y0+k*(fs+3)}" font-size="{fs}" font-weight="600" fill="{INK}">{esc(t)}</text>')


def vstep(n, x, y, w, h, lines, col, fs=16):
    """Badge + icon on top, text below (narrow transfer lane)."""
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{col}" stroke-width="2"/>')
    badge(o, x + 26, y+26, n, col, MVP[n], fs=17)
    o.append(f'<rect x="{x+52}" y="{y+9}" width="34" height="34" rx="8" fill="{col}" fill-opacity=".12"/>')
    o.append(lucide(ICON[n], x + 58, y + 15, 22, col, 2.2))
    for k, t in enumerate(lines):
        o.append(f'<text x="{x+14}" y="{y+72+k*(fs+4)}" font-size="{fs}" font-weight="600" fill="{INK}">{esc(t)}</text>')


def arrow(d, col='#334155', mk='a', dash='', sw=2.5):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"{da} stroke-linejoin="round" marker-end="url(#{mk})"/>')


def label(x, y, t, col, anchor='middle', fs=15, bg=True):
    w = len(t) * fs * .56 + 20
    x0 = x - w/2 if anchor == 'middle' else (x if anchor == 'start' else x - w)
    if bg:
        o.append(f'<rect x="{x0}" y="{y-fs-1}" width="{w}" height="{fs+12}" rx="{(fs+12)/2}" fill="#fff" stroke="{col}" stroke-opacity=".6"/>')
    o.append(f'<text x="{x0+w/2}" y="{y+1}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{col}">{esc(t)}</text>')


def lane(x, y, w, h, code, icon, sub=None, vertical_header=False):
    lab, col = STAGES[code]
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{col}" fill-opacity=".06" stroke="{col}" stroke-width="2"/>')
    if vertical_header:
        o.append(tile(icon, x + 18, y + 20, 44, col))
        o.append(f'<text x="{x+18}" y="{y+94}" font-size="20" font-weight="800" letter-spacing="1" fill="{col}">{lab.upper()}</text>')
        for k, t in enumerate(sub or []):
            o.append(f'<text x="{x+18}" y="{y+118+k*19}" font-size="15" fill="{MUT}">{esc(t)}</text>')
    else:
        o.append(tile(icon, x + 16, y + 14, 40, col))
        o.append(f'<text x="{x+68}" y="{y+42}" font-size="21" font-weight="800" letter-spacing="1" fill="{col}">{lab.upper()}</text>')


# ---------- canvas ----------
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter, Arial, sans-serif">')
o.append('<defs>' + ''.join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
    for k, c in [("a", '#334155'), ("p", PUR), ("k", PNK), ("g", GRN), ("b", BLU)]) + markers() + '</defs>')
o.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
o.append(f'<text x="30" y="48" font-size="30" font-weight="800" fill="{INK}">Triage and Routing: Proposed Workflow</text>')
o.append(f'<text x="30" y="78" font-size="17" fill="{MUT}">How a manuscript moves through the 19 use cases. Each numbered box is the use case with the same number in the table.</text>')

# ---------- setup band (UC 1) ----------
sy, sh = 100, 76
o.append(f'<rect x="30" y="{sy}" width="{W-60}" height="{sh}" rx="16" fill="{GRN}" fill-opacity=".06" stroke="{GRN}" stroke-width="2"/>')
o.append(tile('wrench' if has('wrench') else 'settings', 46, sy + 16, 44, GRN))
o.append(f'<text x="104" y="{sy+34}" font-size="20" font-weight="800" letter-spacing="1" fill="{GRN}">SETUP</text>')
o.append(f'<text x="104" y="{sy+57}" font-size="15" fill="{MUT}">Before any manuscript</text>')
step(1, 300, sy + 10, 760, 56, ["Configure stages, roles, permissions and decision rights per journal"], GRN)
o.append(f'<text x="{W-50}" y="{sy+45}" text-anchor="end" font-size="15" font-style="italic" fill="{GRN}">These rules drive every stage below</text>')

# ---------- main lanes ----------
LY, LH = 206, 580
MID = LY + LH / 2
BW = 348

# start node
o.append(f'<rect x="30" y="{MID-80}" width="150" height="160" rx="18" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(lucide('file-text', 83, MID - 66, 44, '#334155', 1.8))
for k, t in enumerate(["Manuscript", "ready for", "triage"]):
    o.append(f'<text x="105" y="{MID+12+k*21}" text-anchor="middle" font-size="17" font-weight="700" fill="{INK}">{t}</text>')

# triage lane
TX = 220
lane(TX, LY, 380, LH, 'TRI', 'inbox')
P(o, f'M180 {MID} H{TX-4}')
tri = [(2, ["Flag status: invited,", "resubmitted, transferred,", "special issue"]),
       (3, ["Prioritized queue, with", "the reason for each item"]),
       (4, ["Decision-ready context", "in one view"]),
       (5, ["Scope, fit and related-", "research evidence"])]
ty0, TH, TG = LY + 74, 92, 30
for k, (n, ls) in enumerate(tri):
    y = ty0 + k * (TH + TG)
    step(n, TX + 16, y, BW, TH, ls, BLU)
    if k < 3:
        P(o, f'M{TX+190} {y+TH+2} V{y+TH+TG-2}')

# decision diamond
DX, DY, DR = 680, MID, 62
P(o, f'M{TX+380} {DY} H{DX-DR-4}')
o.append(f'<path d="M{DX} {DY-DR} L{DX+DR} {DY} L{DX} {DY+DR} L{DX-DR} {DY} Z" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
for k, t in enumerate(["Right", "journal?"]):
    o.append(f'<text x="{DX}" y="{DY-3+k*21}" text-anchor="middle" font-size="17" font-weight="800" fill="{INK}">{t}</text>')

# assignment lane
AX = 760
lane(AX, LY, 380, LH, 'ASG', 'user-check')
P(o, f'M{DX+DR} {DY} H{AX-4}')
label((DX + DR + AX) / 2 - 2, DY - 14, "Yes", '#334155', fs=15)
asg = [(6, ["Searchable editor", "expertise profiles"]),
       (7, ["Real capacity and", "availability"]),
       (8, ["Eligibility, COI and", "workload rules"]),
       (9, ["Assign: manual, recom-", "mended or automatic"]),
       (10, ["Explicit hand-over", "of responsibility"])]
ay0, AH, AG = LY + 70, 82, 19
for k, (n, ls) in enumerate(asg):
    y = ay0 + k * (AH + AG)
    step(n, AX + 16, y, BW, AH, ls, PUR)
    if k < 4:
        P(o, f'M{AX+190} {y+AH+2} V{y+AH+AG-2}')
y9 = ay0 + 3 * (AH + AG); y10 = ay0 + 4 * (AH + AG)

# end node (right of UC 10) and reassign (UC 11, right of UC 9)
EX, EW = 1200, 212
c10, c9 = y10 + AH/2, y9 + AH/2
o.append(f'<rect x="{EX}" y="{c10-52}" width="{EW}" height="112" rx="18" fill="{PUR}" fill-opacity=".08" stroke="{PUR}" stroke-width="2"/>')
o.append(lucide('circle-check-big' if has('circle-check-big') else 'badge-check', EX + 14, c10 - 13, 34, PUR, 2.2))
o.append(f'<text x="{EX+60}" y="{c10-12}" font-size="17" font-weight="800" fill="{INK}">Editor owns</text>')
o.append(f'<text x="{EX+60}" y="{c10+10}" font-size="17" font-weight="800" fill="{INK}">manuscript</text>')
o.append(f'<text x="{EX+60}" y="{c10+34}" font-size="16" font-weight="600" fill="{PUR}">→ peer review</text>')
P(o, f'M{AX+364} {c10} H{EX-4}', 'proceed')
o.append(f'<circle cx="1160" cy="{c10}" r="4.5" fill="#7C3AED"/>')
step(11, EX - 30, c9 - 70, EW + 30, 92, ["If declined:", "reassign with", "full context"], PUR, fs=16)
P(o, f'M1160 {c10-4} V{c9+10} H{EX-34}', 'renew')
P(o, f'M{EX-30} {c9-30} H{AX+368}', 'renew')

# ---------- transfer lane ----------
FY, FH = 836, 180
FX, FW = 220, 1180
lane(FX, FY, FW, FH, 'TRF', 'arrow-right-left', ["To another", "ACS journal"], vertical_header=True)
P(o, f'M{DX} {DY+DR} V{FY-4}', 'transfer')
label(DX, FY - 32, "No: better fit elsewhere", "#1D4ED8", fs=15)
trf = [(12, ["Keep author intent", "and allowed", "journals"]),
       (13, ["Assess alternative", "ACS journals"]),
       (14, ["Choose routing", "model (ranked,", "portfolio...)"]),
       (15, ["Keep manuscript", "identity and", "context"]),
       (16, ["Receiving journal", "keeps editorial", "authority"])]
bx0, bw, bg = FX + 175, 182, 20
for k, (n, ls) in enumerate(trf):
    x = bx0 + k * (bw + bg)
    vstep(n, x, FY + 14, bw, FH - 28, ls, PNK)
    if k < 4:
        P(o, f'M{x+bw+1} {FY+FH/2} H{x+bw+bg-1}', 'transfer', sw=2.2)
lx = bx0 + 4 * (bw + bg) + bw
ry = FY + FH + 26
P(o, f'M{lx} {FY+FH/2} H{FX+FW+14} V{ry} H105 V{MID+84}', 'transfer')
label(720, ry + 6, "Re-enters triage at the receiving journal", "#1D4ED8", fs=15)

# ---------- governance band ----------
GY, GH = 1072, 116
o.append(f'<rect x="30" y="{GY}" width="{W-60}" height="{GH}" rx="16" fill="{TEAL}" fill-opacity=".06" stroke="{TEAL}" stroke-width="2"/>')
o.append(tile('shield-ellipsis' if has('shield-ellipsis') else 'shield', 46, GY + 18, 44, TEAL))
o.append(f'<text x="104" y="{GY+38}" font-size="20" font-weight="800" letter-spacing="1" fill="{TEAL}">GOVERNANCE</text>')
for k, t in enumerate(["Across every", "stage above"]):
    o.append(f'<text x="104" y="{GY+62+k*19}" font-size="15" fill="{MUT}">{t}</text>')
gov = [(17, ["Correct or undo a wrong", "assignment or route"]),
       (18, ["Full routing audit", "history"]),
       (19, ["Evidence on routing time,", "quality and transfers"])]
for k, (n, ls) in enumerate(gov):
    step(n, 300 + k * 368, GY + 18, 348, 80, ls, TEAL)
LG = legend(o, GY + GH + 30, 30, W - 30, STAGES, UC, ["main", ("proceed", "Editor owns: on to peer review"), ("renew", "If declined: reassign"), ("transfer", "Transfer and re-entry")], [("#94a3b8", "", "Start: manuscript ready for triage")])
Hn = GY + GH + 30 + LG + 56
o.append(f'<text x="{W/2}" y="{Hn-22}" text-anchor="middle" font-size="14" fill="#94a3b8">Proposed for discussion. An authorised editor makes every scientific and editorial decision.</text>')
o.append('</svg>')
s = '\n'.join(o).replace(f'height="{H}" viewBox="0 0 {W} {H}"', f'height="{Hn}" viewBox="0 0 {W} {Hn}"', 1).replace(f'<rect width="{W}" height="{H}"', f'<rect width="{W}" height="{Hn}"', 1)
open('TR_TO_BE_E2E_Workflow.svg', 'w').write(s)
print('ok')
