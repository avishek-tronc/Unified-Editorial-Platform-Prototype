"""Reviewer Discovery - proposed workflow, drawn from the 21 use cases in content.py
(numbers match the table). Writes OI_TO_BE_Workflow.svg; render.js makes the PNG (2x)."""
import re, os, base64
from content import UC, STAGES
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from uepstyle import path as P, badge, legend, markers
MVP = {u[0]: u[4] == 'YES' for u in UC}

L = os.environ.get('LUCIDE', '/tmp/w/node_modules/lucide-static/icons')
HERE = os.path.dirname(os.path.abspath(__file__))
ICON = {u[0]: u[7] for u in UC}
COL = {k: v[1] for k, v in STAGES.items()}
RED, INK, MUT = '#B91C1C', '#0f172a', '#475569'
esc = lambda t: t.replace('&', '&amp;')
W, H = 1600, 1800
X0, X1 = 30, 1510          # main content; loop arrow runs in the right gutter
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
    for k, c in [("a", '#334155'), ("s", COL['SEL']), ("d", COL['DSC']), ("y", COL['ASM']), ("g", COL['SET'])]) + markers() + '</defs>')
o.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
o.append(f'<text x="{X0}" y="48" font-size="30" font-weight="800" fill="{INK}">Reviewer Discovery: Proposed Workflow</text>')
o.append(f'<text x="{X0}" y="78" font-size="17" fill="{MUT}">How a manuscript gets a secured, explainable set of reviewers through the 21 RD use cases. Each numbered box is the use case with the same number in the table.</text>')

# ---------- inputs ----------
EY, EH = 100, 96
o.append(f'<rect x="{X0}" y="{EY}" width="{X1-X0}" height="{EH}" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(lucide('inbox', X0 + 22, EY + 26, 44, '#334155', 1.9))
o.append(f'<text x="{X0+80}" y="{EY+42}" font-size="19" font-weight="800" letter-spacing="1" fill="#334155">INPUTS</text>')
o.append(f'<text x="{X0+80}" y="{EY+66}" font-size="15" fill="{MUT}">manuscript ready for peer</text>')
o.append(f'<text x="{X0+80}" y="{EY+84}" font-size="15" fill="{MUT}">review, plus module signals</text>')
mods = [("TR", "Editor assigned"), ("SIC", "Content and history"), ("IA", "COI, identity, sanctions"),
        ("OI", "Workload signals"), ("WC", "Invitation responses"), ("CW", "Editor workspace")]
for k, (c, nm) in enumerate(mods):
    x = 350 + k * 150
    o.append(modicon(c, x + 52, EY + 12, 44))
    o.append(f'<text x="{x+74}" y="{EY+74}" text-anchor="middle" font-size="15" font-weight="800" fill="{INK}">{c}</text>')
    o.append(f'<text x="{x+74}" y="{EY+90}" text-anchor="middle" font-size="12" fill="{MUT}">{nm}</text>')
o.append(tile('globe', 1250 + 52, EY + 12, 44, '#64748b'))
o.append(f'<text x="{1250+74}" y="{EY+74}" text-anchor="middle" font-size="15" font-weight="800" fill="{INK}">Sources</text>')
o.append(f'<text x="{1250+74}" y="{EY+90}" text-anchor="middle" font-size="12" fill="{MUT}">Publications, ORCID, boards</text>')
P(o, f'M{(X0+X1)/2} {EY+EH} V{EY+EH+26}')

# ---------- context and policy (1-2) ----------
FY, FH = 226, 96
band(FY, FH, 'SET', 'settings-2', ["CONTEXT AND", "POLICY"], [])
step(1, 310, FY + 15, 590, 66, ["Journal and peer-review model", "selection criteria and policy"], COL['SET'])
step(2, 914, FY + 15, 590, 66, ["Manuscript context: subjects, concepts,", "methods; confidential handling"], COL['SET'])
# ---------- lanes ----------
IY = 380
GAP = 30
LW = (X1 - X0 - 3 * GAP) / 4
P(o, f'M{(X0+X1)/2} {FY+FH} V{FY+FH+22} H{X0+LW/2-40} V{IY-4}')
LH = 72 + 4 * 94
lanes = [
    ('DSC', 'user-search', ["FIND", "CANDIDATES"], [
        (3, ["Plausible reviewers from", "manuscript expertise"]),
        (4, ["Expertise as evolving,", "uncertain evidence"]),
        (5, ["Beyond known ACS", "reviewers and networks"]),
        (6, ["Editor searches and", "adds own candidate"])]),
    ('DSC', 'user-plus', ["SUGGESTIONS", "AND HISTORY"], [
        (7, ["Provenance of every", "candidate recorded"]),
        (8, ["Author suggestions verified;", "restrictions applied"]),
        (9, ["Prior reviewers for revisions,", "resubmissions, transfers"])]),
    ('ASM', 'shield-check', ["ASSESS AND CHECK", "ELIGIBILITY"], [
        (10, ["Separate dimensions,", "no composite score"]),
        (11, ["Right person: identities", "resolved, duplicates merged"]),
        (12, ["COI, sanctions, identity:", "block or constrain"]),
        (13, ["Workload, availability and", "invitation burden"])]),
    ('REC', 'list-ordered', ["RECOMMEND AND", "EXPLAIN"], [
        (14, ["Ranked recommendations", "as decision support"]),
        (15, ["Broad, complementary", "candidate sets"]),
        (16, ["Why each candidate is or", "is not appropriate"])]),
]
xs = []
for i, (code, ic, head, items) in enumerate(lanes):
    x = X0 + i * (LW + GAP)
    xs.append(x)
    lane(x, IY, LW, LH, code, ic, head)
    for r, (n, ls) in enumerate(items):
        step(n, x + 10, IY + 72 + r * 94, LW - 20, 82, ls, COL[code], 14)
for i in (1, 2):
    xa = xs[i] + LW
    P(o, f'M{xa+2} {IY+LH/2} H{xa+GAP-4}')
# lane 1 also feeds assessment (bracket under lanes 1-2)
o.append(f'<path d="M{xs[0]+LW+2} {IY+LH-40} H{xs[0]+LW+GAP/2} V{IY+LH+14} H{xs[1]+LW+GAP/2} V{IY+LH/2+40}" fill="none" stroke="#0F172A" stroke-width="3"/>')
P(o, f'M{xs[1]+LW+GAP/2} {IY+LH/2+40} H{xs[2]-4}')

# ---------- editor selection (17-18) ----------
SY, SH = IY + LH + 56, 100
P(o, f'M{xs[3]+LW/2} {IY+LH} V{SY-4}')
band(SY, SH, 'SEL', 'user-check', ["EDITOR", "SELECTION"], ["Editor stays in control"])
step(17, 310, SY + 15, 590, 70, ["Inspect, compare, reject or override;", "pick a reviewer not highly ranked"], COL['SEL'])
step(18, 914, SY + 15, 590, 70, ["Primary and alternate reviewers,", "sized for complementary coverage"], COL['SEL'])

# ---------- handoff + decision ----------
BW, BH = 470, 112
HY = SY + SH + 40
hx = (X0 + X1) / 2 - BW / 2
P(o, f'M{(X0+X1)/2} {SY+SH} V{HY-4}', 'handoff')
o.append(f'<rect x="{hx}" y="{HY}" width="{BW}" height="{BH-20}" rx="16" fill="#f8fafc" stroke="#64748b" stroke-width="2" stroke-dasharray="7 5"/>')
o.append(modicon('WC', hx + 16, HY + 20, 50))
o.append(f'<text x="{hx+80}" y="{HY+36}" font-size="18" font-weight="800" fill="{INK}">Invitations sent by Workflow Coordination</text>')
for k, t in enumerate(["Sequencing, reminders, timeouts and responses", "sit outside Reviewer Discovery"]):
    o.append(f'<text x="{hx+80}" y="{HY+60+k*19}" font-size="15" fill="{MUT}">{t}</text>')
DX, DR = (X0 + X1) / 2, 66
DY = HY + BH - 20 + 30 + DR
P(o, f'M{DX} {HY+BH-20} V{DY-DR-4}')
o.append(f'<path d="M{DX} {DY-DR} L{DX+DR*1.7} {DY} L{DX} {DY+DR} L{DX-DR*1.7} {DY} Z" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
for k, t in enumerate(["Declined, no response", "or no longer viable?"]):
    o.append(f'<text x="{DX}" y="{DY-3+k*21}" text-anchor="middle" font-size="15" font-weight="800" fill="{INK}">{t}</text>')


def outbox(x, y, col, icon, head, lines):
    o.append(f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="16" fill="{col}" fill-opacity=".07" stroke="{col}" stroke-width="2"/>')
    o.append(tile(icon, x + 16, y + 16, 44, col))
    o.append(f'<text x="{x+74}" y="{y+36}" font-size="18" font-weight="800" fill="{INK}">{head}</text>')
    for k, t in enumerate(lines):
        o.append(f'<text x="{x+74}" y="{y+62+k*20}" font-size="15" fill="{MUT}">{esc(t)}</text>')


lx, rx = X0 + 30, X1 - 30 - BW
outbox(lx, DY - BH/2, COL['GOV'], 'badge-check', "Reviewers secured",
       ["Peer review proceeds; selection evidence", "is kept with the manuscript (20)"])
P(o, f'M{DX-DR*1.7} {DY} H{lx+BW+4}', 'proceed')
label((DX - DR*1.7 + lx + BW) / 2, DY - 14, "No", "#15803D")
# renew (19)
o.append(f'<rect x="{rx}" y="{DY-BH/2}" width="{BW}" height="{BH}" rx="16" fill="{COL["SEL"]}" fill-opacity=".07" stroke="{COL["SEL"]}" stroke-width="2"/>')
step(19, rx + 12, DY - 41, BW - 24, 82, ["Reassess and replenish from alternates", "and new discovery; no re-inviting decliners"], COL['SEL'], 15)
P(o, f'M{DX+DR*1.7} {DY} H{rx-4}', 'renew')
label((DX + DR*1.7 + rx) / 2, DY - 14, "Yes", "#7C3AED")
# loop back up the right gutter to the discovery lanes
GX = 1556
P(o, f'M{rx+BW} {DY} H{GX} V{IY-20} H{X0+LW/2+40} V{IY-4}', 'renew')
o.append(f'<text transform="translate({GX+18},{(IY+DY)/2}) rotate(-90)" text-anchor="middle" font-size="15" font-weight="700" fill="#7C3AED">Renewed discovery for remaining expertise needs (19)</text>')

# ---------- governance (20-21) ----------
GY, GH = DY + BH/2 + 36, 104
band(GY, GH, 'GOV', 'file-check', ["EVIDENCE AND", "CONTINUITY"], ["Across every stage above"])
step(20, 310, GY + 12, 590, 80, ["Selection evidence kept with the manuscript", "across revisions and transfers"], COL['GOV'])
step(21, 914, GY + 12, 590, 80, ["Reviewer history survives changes of", "source, method or provider"], COL['GOV'])
LG = legend(o, GY + GH + 30, X0, X1, STAGES, UC, ["main", ("handoff", "Handoff to WC for invitations"), ("proceed", "No: reviewers secured"), ("renew", "Yes: replenish and renew discovery")], [("#64748b", "7 5", "Outside RD (WC invitations)"), ("#94a3b8", "", "Inputs from modules")])
o.append(f'<text x="{W/2}" y="{GY+GH+30+LG+36}" text-anchor="middle" font-size="14" fill="#94a3b8">Proposed for discussion. RD supports the editor: it does not make the final selection, send invitations, or score reviewer quality.</text>')
o.append('</svg>')
Hn = GY + GH + 30 + LG + 56
s = '\n'.join(o).replace(f'height="{H}" viewBox="0 0 {W} {H}"', f'height="{int(Hn)}" viewBox="0 0 {W} {int(Hn)}"').replace(f'<rect width="{W}" height="{H}"', f'<rect width="{W}" height="{int(Hn)}"')
open(f'{HERE}/RD_TO_BE_Workflow.svg', 'w').write(s)
print('ok', int(Hn))
