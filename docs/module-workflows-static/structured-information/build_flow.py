"""Structured Information & Continuity - proposed workflow, drawn from the 21 use cases in content.py
(numbers match the table). Writes SIC_TO_BE_Workflow.svg; render.js makes the PNG (2x)."""
import re, os, base64
from content import UC, STAGES
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from uepstyle import path as P, badge, legend, markers
MVP = {u[0]: u[4] == 'YES' for u in UC}

L = os.environ.get('LUCIDE', '/home/user/w/node_modules/lucide-static/icons')
HERE = os.path.dirname(os.path.abspath(__file__))
ICON = {u[0]: u[7] for u in UC}
COL = {k: v[1] for k, v in STAGES.items()}
RED, INK, MUT = '#B91C1C', '#0f172a', '#475569'
esc = lambda t: t.replace('&', '&amp;')
W, H = 1600, 1900
X0, X1 = 70, 1530          # main content; loop arrows run in the left and right gutters
o = []


def lucide(name, x, y, s, col='#fff', sw=2.2):
    inner = re.search(r'<svg[^>]*>(.*)</svg>', open(f'{L}/{name}.svg').read(), re.S).group(1)
    return (f'<g transform="translate({x},{y}) scale({s/24})" fill="none" stroke="{col}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{inner}</g>')


def tile(name, x, y, s, col):
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s*.24}" fill="{col}"/>' + lucide(name, x + s*.2, y + s*.2, s*.6)


def modicon(code, x, y, s):
    b = base64.b64encode(open(f'{HERE}/modicons/{code}.svg', 'rb').read()).decode()
    return f'<image x="{x}" y="{y}" width="{s}" height="{s}" href="data:image/svg+xml;base64,{b}"/>'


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


def band(y, h, code, icon, head, sub):
    col = COL[code]
    o.append(f'<rect x="{X0}" y="{y}" width="{X1-X0}" height="{h}" rx="16" fill="{col}" fill-opacity=".06" stroke="{col}" stroke-width="2"/>')
    o.append(tile(icon, X0 + 16, y + 14, 44, col))
    for k, t in enumerate(head):
        o.append(f'<text x="{X0+74}" y="{y+33+k*23}" font-size="19" font-weight="800" letter-spacing="1" fill="{col}">{t}</text>')
    for k, t in enumerate(sub):
        o.append(f'<text x="{X0+16}" y="{y+h-34+k*18+(0 if len(sub) > 1 else 14)}" font-size="14" fill="{MUT}">{esc(t)}</text>')


def lane(x, y, w, h, code, icon, head):
    col = COL[code]
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{col}" fill-opacity=".06" stroke="{col}" stroke-width="2"/>')
    o.append(tile(icon, x + 14, y + 14, 40, col))
    for k, t in enumerate(head):
        o.append(f'<text x="{x+64}" y="{y+31+k*21}" font-size="17" font-weight="800" letter-spacing=".8" fill="{col}">{t}</text>')


# ---------- canvas ----------
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter, Arial, sans-serif">')
o.append('<defs>' + ''.join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
    for k, c in [("a", '#334155'), ("v", COL['VER']), ("r", COL['TRF']), ("s", COL['SVC']), ("i", COL['IDN'])]) + markers() + '</defs>')
o.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
o.append(f'<text x="{X0}" y="48" font-size="30" font-weight="800" fill="{INK}">Structured Information &amp; Continuity: Proposed Workflow</text>')
o.append(f'<text x="{X0}" y="78" font-size="17" fill="{MUT}">How one manuscript stays the same trustworthy information from submission to production through the 21 SIC use cases. Numbers match the table.</text>')
SX = X0 + 280                      # where step boxes start inside a band
SW = X1 - 14 - SX                  # usable width inside a band
MID = (X0 + X1) / 2

# ---------- inputs ----------
EY, EH = 100, 100
o.append(f'<rect x="{X0}" y="{EY}" width="{X1-X0}" height="{EH}" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(lucide('inbox', X0 + 22, EY + 28, 44, '#334155', 1.9))
o.append(f'<text x="{X0+80}" y="{EY+44}" font-size="19" font-weight="800" letter-spacing="1" fill="#334155">MANUSCRIPT INPUTS</text>')
o.append(f'<text x="{X0+80}" y="{EY+68}" font-size="15" fill="{MUT}">everything that describes</text>')
o.append(f'<text x="{X0+80}" y="{EY+86}" font-size="15" fill="{MUT}">one scholarly work</text>')
ins = [('mod', 'GR', 'Submission', 'Content, components, SI'), ('tile', 'file-stack', 'Revisions', 'New or changed parts'),
       ('tile', 'book-open', 'Registries', 'ORCID, funders, affiliations'), ('mod', 'TR', 'Routing', 'Transfers between journals'),
       ('tile', 'plug', 'Services', 'Results from checks and tools')]
for k, (kind, ic, nm, sub) in enumerate(ins):
    x = SX + 20 + k * 236
    if kind == 'mod':
        o.append(modicon(ic, x + 76, EY + 10, 44))
    else:
        o.append(tile(ic, x + 76, EY + 10, 44, '#64748b'))
    o.append(f'<text x="{x+98}" y="{EY+74}" text-anchor="middle" font-size="15" font-weight="800" fill="{INK}">{nm}</text>')
    o.append(f'<text x="{x+98}" y="{EY+91}" text-anchor="middle" font-size="12.5" fill="{MUT}">{sub}</text>')
P(o, f'M{MID} {EY+EH} V{EY+EH+28}')

# ---------- information foundation (1-2) ----------
FY, FH = EY + EH + 32, 96
band(FY, FH, 'FND', 'layers', ["INFORMATION", "FOUNDATION"], [])
hw = (SW - 14) / 2
step(1, SX, FY + 14, hw, 68, ["Content and components held as one", "structured model, format-neutral"], COL['FND'])
step(2, SX + hw + 14, FY + 14, hw, 68, ["Reusable metadata and persistent", "identifiers (ORCID, funder, affiliation)"], COL['FND'])
P(o, f'M{MID} {FY+FH} V{FY+FH+28}')

# ---------- identity and history (3-5) ----------
IY, IH = FY + FH + 32, 96
band(IY, IH, 'IDN', 'fingerprint', ["IDENTITY AND", "HISTORY"], [])
tw = (SW - 28) / 3
idn = [(3, ["One persistent identity across", "versions, journals and systems"]),
       (4, ["Related records linked: revisions,", "transfers, corrections, retractions"]),
       (5, ["Lifecycle history other modules", "attach checks and decisions to"])]
for k, (n, ls) in enumerate(idn):
    step(n, SX + k * (tw + 14), IY + 14, tw, 68, ls, COL['IDN'], 15)

# ---------- decision ----------
DR = 62
DY = IY + IH + 36 + DR
P(o, f'M{MID} {IY+IH} V{DY-DR-4}')
o.append(f'<path d="M{MID} {DY-DR} L{MID+DR*1.7} {DY} L{MID} {DY+DR} L{MID-DR*1.7} {DY} Z" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
for k, t in enumerate(["What happens to", "the manuscript?"]):
    o.append(f'<text x="{MID}" y="{DY-3+k*21}" text-anchor="middle" font-size="16" font-weight="800" fill="{INK}">{t}</text>')

# ---------- three lanes ----------
LY = DY + DR + 56
GAP = 16
LW = (X1 - X0 - 2 * GAP) / 3
LH = 72 + 4 * 92 + 8
lanes = [
    ('VER', 'git-branch', ["VERSIONS AND", "CHANGE"], [
        (6, ["Component-level versions;", "prior states stay available"]),
        (7, ["Authoritative state for each", "activity, kept anchored"]),
        (8, ["Material changes detected", "and exposed downstream"]),
        (9, ["Corrections reconciled,", "superseded values kept"])]),
    ('SVC', 'server', ["SERVICE AND PROVIDER", "CONTINUITY"], [
        (12, ["Authoritative data served", "to every authorized module"]),
        (13, ["What was sent and returned", "stays linked to the state"]),
        (14, ["Data stays portable when a", "provider or system changes"])]),
    ('TRF', 'arrow-right-left', ["TRANSFER", "CONTINUITY"], [
        (10, ["Identity, content and history", "carried to the new journal"]),
        (11, ["Transfer context (e.g. reason)", "stays connected for TR and CW"])]),
]
xs = []
for i, (code, ic, head, items) in enumerate(lanes):
    x = X0 + i * (LW + GAP); xs.append(x)
    lane(x, LY, LW, LH, code, ic, head)
    for r, (n, ls) in enumerate(items):
        step(n, x + 12, LY + 72 + r * 92, LW - 24, 80, ls, COL[code], 15)
# branches from the diamond
lx, cx, rx = xs[0] + LW / 2, xs[1] + LW / 2, xs[2] + LW / 2
P(o, f'M{MID-DR*1.7} {DY} H{lx} V{LY-4}', 'rework')
label((MID - DR*1.7 + lx) / 2, DY - 12, "New version or correction", "#0891B2")
P(o, f'M{MID} {DY+DR} V{LY-4}')
label(MID, LY - 22, "An activity or service needs it", INK)
P(o, f'M{MID+DR*1.7} {DY} H{rx} V{LY-4}', 'transfer')
label((MID + DR*1.7 + rx) / 2, DY - 12, "Route or transfer to a journal", "#1D4ED8")
# loops back to identity
loopy = IY + IH / 2
P(o, f'M{xs[0]} {LY+LH/2} H{X0-30} V{loopy} H{X0-4}', 'rework')
o.append(f'<text transform="translate({X0-42},{(loopy+LY+LH/2)/2}) rotate(-90)" text-anchor="middle" font-size="14" font-weight="700" fill="#0891B2">Same manuscript, new state (3, 5)</text>')
P(o, f'M{xs[2]+LW} {LY+LH/2} H{X1+30} V{loopy} H{X1+4}', 'transfer')
o.append(f'<text transform="translate({X1+44},{(loopy+LY+LH/2)/2}) rotate(90)" text-anchor="middle" font-size="14" font-weight="700" fill="#1D4ED8">Same identity at the new journal (3, 4)</text>')

# ---------- authorized consumers ----------
CY, CH = LY + LH + 40, 100
P(o, f'M{cx} {LY+LH} V{CY-4}')
o.append(f'<rect x="{X0}" y="{CY}" width="{X1-X0}" height="{CH}" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(lucide('users-round', X0 + 22, CY + 28, 44, '#334155', 1.9))
o.append(f'<text x="{X0+80}" y="{CY+44}" font-size="19" font-weight="800" letter-spacing="1" fill="#334155">AUTHORIZED CONSUMERS</text>')
o.append(f'<text x="{X0+80}" y="{CY+68}" font-size="15" fill="{MUT}">use the information and own</text>')
o.append(f'<text x="{X0+80}" y="{CY+86}" font-size="15" fill="{MUT}">their own decisions</text>')
mods = [("GR", "Guidance and Readiness"), ("IA", "Integrity Assurance"), ("TR", "Triage and Routing"), ("RD", "Reviewer Discovery"),
        ("CW", "Contextual Workspaces"), ("WC", "Workflow Coordination"), ("OI", "Operational Intelligence")]
for k, (c, nm) in enumerate(mods):
    x = SX + 50 + k * 158
    o.append(modicon(c, x + 62, CY + 10, 44))
    o.append(f'<text x="{x+84}" y="{CY+74}" text-anchor="middle" font-size="15" font-weight="800" fill="{INK}">{c}</text>')
    o.append(f'<text x="{x+84}" y="{CY+91}" text-anchor="middle" font-size="12" fill="{MUT}">{nm}</text>')

# ---------- downstream (20-21) ----------
DWY, DWH = CY + CH + 32, 96
P(o, f'M{MID} {CY+CH} V{DWY-4}')
band(DWY, DWH, 'DWN', 'factory', ["DOWNSTREAM", "AND", "CONFIGURATION"], [])
w3 = (SW - 28) / 3
step(20, SX, DWY + 14, w3, 68, ["Hand-off to production with", "no re-entry or regeneration"], COL['DWN'], 15)
step(21, SX + w3 + 14, DWY + 14, w3, 68, ["Configurable lifecycle models", "on one information model"], COL['DWN'], 15)
px = SX + 2 * (w3 + 14)
o.append(f'<rect x="{px}" y="{DWY+14}" width="{w3}" height="68" rx="12" fill="#f8fafc" stroke="{INK}" stroke-width="2" stroke-dasharray="6 4"/>')
o.append(lucide('package-check', px + 18, DWY + 31, 32, INK, 2))
for k, t in enumerate(["Production and publication,", "same manuscript, same history"]):
    o.append(f'<text x="{px+64}" y="{DWY+44+k*20}" font-size="16" font-weight="800" fill="{INK}">{t}</text>')

# ---------- trust, access and automation (15-19) ----------
TY, TH = DWY + DWH + 30, 182
band(TY, TH, 'TRU', 'shield-check', ["TRUST, ACCESS", "AND AUTOMATION"], ["Applies across", "every stage above"])
tru = [(15, ["Provenance: supplied, sourced,", "corrected or machine-derived"]),
       (16, ["Information kept even where", "it is hidden (blinding)"]),
       (17, ["Confidentiality protected", "across every boundary"]),
       (18, ["Derived data transparent and", "correctable by participants"]),
       (19, ["Humans keep scientific and", "editorial judgment"])]
for k, (n, ls) in enumerate(tru):
    r, c = divmod(k, 3)
    step(n, SX + c * (tw + 14), TY + 14 + r * 82, tw, 72, ls, COL['TRU'], 15)
LG = legend(o, TY + TH + 30, X0, X1, STAGES, UC, [("main", "Main information path"), ("rework", "Version or correction loop"), ("transfer", "Transfer loop")], [("#0F172A", "6 4", "Production and publication"), ("#94a3b8", "", "Inputs and consumers (other modules)")])
o.append(f'<text x="{W/2}" y="{TY+TH+30+LG+36}" text-anchor="middle" font-size="14" fill="#94a3b8">Proposed for discussion. SIC owns the continuity, identity, versions and provenance of manuscript information; the decisions, checks and workflows that use it belong to the other modules.</text>')
o.append('</svg>')
Hn = int(TY + TH + 30 + LG + 58)
s = '\n'.join(o).replace(f'height="{H}" viewBox="0 0 {W} {H}"', f'height="{Hn}" viewBox="0 0 {W} {Hn}"').replace(f'<rect width="{W}" height="{H}"', f'<rect width="{W}" height="{Hn}"')
open(f'{HERE}/SIC_TO_BE_Workflow.svg', 'w').write(s)
print('ok', Hn)
