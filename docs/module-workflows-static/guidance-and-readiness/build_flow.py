"""Guidance and Readiness - proposed workflow, drawn from the 24 use cases in content.py
(numbers match the table). Writes GR_TO_BE_Workflow.svg (static, for the PNG) and
no animation: colour-coded stages, path types and MVP markers with a legend (14 Dec)."""
import re, os, base64
from content import UC, STAGES
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from uepstyle import path as P, badge, legend, markers
STAGES['EVD'] = (STAGES['EVD'][0], '#A21CAF')  # figure-only: keep stage colours distinct
MVP = {u[0]: u[4] == 'YES' for u in UC}

L = os.environ.get('LUCIDE', '/home/user/w/node_modules/lucide-static/icons')
HERE = os.path.dirname(os.path.abspath(__file__))
ICON = {u[0]: u[7] for u in UC}
COL = {k: v[1] for k, v in STAGES.items()}
INK, MUT = '#0f172a', '#475569'
esc = lambda t: t.replace('&', '&amp;')
W = 1600
X0, X1 = 50, 1550
o = []
groups = []          # (group id, reveal order)


def g_open(order):
    gid = f'g{len(groups)}'
    groups.append((gid, order))
    o.append(f'<g class="rv {gid}">')


def g_close():
    o.append('</g>')


def lucide(name, x, y, s, col='#fff', sw=2.2):
    inner = re.search(r'<svg[^>]*>(.*)</svg>', open(f'{L}/{name}.svg').read(), re.S).group(1)
    return (f'<g transform="translate({x},{y}) scale({s/24})" fill="none" stroke="{col}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{inner}</g>')


def tile(name, x, y, s, col):
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s*.24}" fill="{col}"/>' + lucide(name, x + s*.2, y + s*.2, s*.6)


def modicon(code, x, y, s):
    b = base64.b64encode(open(f'{HERE}/modicons/{code}.svg', 'rb').read()).decode()
    return f'<image x="{x}" y="{y}" width="{s}" height="{s}" href="data:image/svg+xml;base64,{b}"/>'


def step(n, x, y, w, h, lines, col, fs=15):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{col}" stroke-width="2"/>')
    badge(o, x + 26, y + h/2, n, col, MVP[n])
    o.append(f'<rect x="{x+52}" y="{y+h/2-17}" width="34" height="34" rx="8" fill="{col}" fill-opacity=".12"/>')
    o.append(lucide(ICON[n], x + 58, y + h/2 - 11, 22, col, 2.2))
    y0 = y + h/2 - (len(lines) - 1) * (fs + 4) / 2 + fs * .35
    for k, t in enumerate(lines):
        o.append(f'<text x="{x+98}" y="{y0+k*(fs+4)}" font-size="{fs}" font-weight="600" fill="{INK}">{esc(t)}</text>')


def arrow(d, col='#334155', mk='a', dash='', sw=2.5, cls=''):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    c = f' class="{cls}"' if cls else ''
    o.append(f'<path{c} d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"{da} stroke-linejoin="round" marker-end="url(#{mk})"/>')


def label(x, y, t, col, fs=15):
    w = len(t) * fs * .58 + 22
    o.append(f'<rect x="{x-w/2}" y="{y-fs-1}" width="{w}" height="{fs+12}" rx="{(fs+12)/2}" fill="#fff" stroke="{col}" stroke-opacity=".6"/>')
    o.append(f'<text x="{x}" y="{y+1}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{col}">{esc(t)}</text>')


def panel(x, y, w, h, code, icon, head, sub=None, hs=17):
    col = COL[code]
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{col}" fill-opacity=".06" stroke="{col}" stroke-width="2"/>')
    o.append(tile(icon, x + 14, y + 14, 40, col))
    for k, t in enumerate(head):
        o.append(f'<text x="{x+64}" y="{y+31+k*21}" font-size="{hs}" font-weight="800" letter-spacing=".8" fill="{col}">{t}</text>')
    for k, t in enumerate(sub or []):
        o.append(f'<text x="{x+16}" y="{y+h-30+k*18}" font-size="14" fill="{MUT}">{esc(t)}</text>')


# ---------- canvas ----------
o.append('<rect width="100%" height="100%" fill="#fff"/>')
o.append(f'<text x="{X0}" y="48" font-size="30" font-weight="800" fill="{INK}">Guidance and Readiness: Proposed Workflow</text>')
o.append(f'<text x="{X0}" y="78" font-size="17" fill="{MUT}">How an Author gets from preparation to a manuscript that is ready for the next editorial activity through the 24 GR use cases. Numbers match the table.</text>')

# ---------- Author entry + setup ----------
EY, EH = 104, 112
g_open(0)
o.append(f'<rect x="{X0}" y="{EY}" width="1010" height="{EH}" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(modicon('GR', X0 + 18, EY + 18, 48))
o.append(f'<text x="{X0+80}" y="{EY+40}" font-size="19" font-weight="800" letter-spacing="1" fill="#334155">AUTHOR ENTRY</text>')
o.append(f'<text x="{X0+80}" y="{EY+64}" font-size="15" fill="{MUT}">preparation, entry</text>')
o.append(f'<text x="{X0+80}" y="{EY+82}" font-size="15" fill="{MUT}">or re-entry</text>')
entries = [('file-plus', 'New submission'), ('mail-open', 'Invited'), ('globe', 'External entry'),
           ('file-pen-line', 'Revision or resubmission'), ('arrow-right-left', 'Transfer in')]
for k, (ic, t) in enumerate(entries):
    cx = 420 + k * 145
    o.append(tile(ic, cx - 22, EY + 16, 44, '#64748b'))
    words = t.split(' ')
    ls = [t] if len(t) < 16 else [' '.join(words[:1]), ' '.join(words[1:])]
    for j, s in enumerate(ls):
        o.append(f'<text x="{cx}" y="{EY+80+j*17}" text-anchor="middle" font-size="14" font-weight="700" fill="{INK}">{s}</text>')
g_close()
g_open(0)
SX = 1080
panel(SX, EY, X1 - SX, EH, 'SET', 'sliders-horizontal', ["SETUP"], hs=17)
step(1, SX + 14, EY + 58 - 8, X1 - SX - 28, 54, ["Readiness rules configured once,", "not separate submission products"], COL['SET'], 14)
g_close()

# ---------- context and timing (2-4) ----------
CY, CH = 252, 124
g_open(1)
P(o, f'M{X0+505} {EY+EH} V{CY-4}')
P(o, f'M{(SX+X1)/2} {EY+EH} V{CY-4}', 'config')
panel(X0, CY, X1 - X0, CH, 'CTX', 'clock-3', ["CONTEXT", "AND TIMING"], ["Guidance arrives when", "the Author can act"])
ctx = [(2, ["Only the expectations", "that apply now"]),
       (3, ["Overlapping rules reconciled,", "conflicts surfaced"]),
       (4, ["Feedback before formal", "submission, no lock-in"])]
for k, (n, ls) in enumerate(ctx):
    step(n, 270 + k * 428, CY + 22, 414, 80, ls, COL['CTX'])
g_close()

# ---------- three parallel lanes ----------
LY, LH = 420, 374
lanes = [
    ('ASM', 'file-search', ["READINESS", "ASSESSMENT"], 500, [
        (5, ["Completeness and technical", "readiness of every component"]),
        (6, ["Checks matched to the next", "activity, not production"]),
        (7, ["Metadata checked against", "authoritative sources"])]),
    ('POL', 'shield-half', ["POLICY AND", "SAFEGUARDS"], 500, [
        (17, ["Applicable policy explained,", "marked as policy-derived"]),
        (18, ["Impact of IA determinations,", "not re-adjudicated"]),
        (19, ["No nationality, prestige or", "reputation as a proxy"])]),
    ('DST', 'compass', ["DESTINATION", "GUIDANCE"], 470, [
        (15, ["Plausible ACS destinations,", "with evidence and limits"]),
        (16, ["Author intent and routing", "authorization kept for TR"])]),
]
g_open(2)
P(o, f'M{(X0+X1)/2} {CY+CH} V{LY-30}')
o.append(f'<text x="{X0+6}" y="{LY-12}" font-size="14" font-weight="800" letter-spacing="1.4" fill="{MUT}">ASSESSED IN PARALLEL, PROPORTIONATE TO THE NEXT ACTIVITY</text>')
g_close()
x = X0
lane_x = []
for i, (code, ic, head, lw, items) in enumerate(lanes):
    g_open(3 + i * .5)
    panel(x, LY, lw, LH, code, ic, head)
    for r, (n, ls) in enumerate(items):
        step(n, x + 12, LY + 72 + r * 96, lw - 24, 84, ls, COL[code])
    if code == 'DST':
        o.append(f'<text x="{x+lw/2}" y="{LY+LH-22}" text-anchor="middle" font-size="14" fill="{MUT}">Guidance only: not a decision or</text>')
        o.append(f'<text x="{x+lw/2}" y="{LY+LH-4}" text-anchor="middle" font-size="14" fill="{MUT}">a prediction of acceptance</text>')
    g_close()
    lane_x.append((x, lw))
    x += lw + 15

# ---------- findings and author control (8-11) ----------
FY, FH = LY + LH + 46, 196
g_open(4.5)
bus = LY + LH + 18
for lx, lw in lane_x[:2]:
    o.append(f'<path d="M{lx+lw/2} {LY+LH} V{bus}" stroke="#0F172A" stroke-width="3" fill="none"/>')
o.append(f'<path d="M{lane_x[0][0]+lane_x[0][1]/2} {bus} H{lane_x[1][0]+lane_x[1][1]/2}" stroke="#0F172A" stroke-width="3" fill="none"/>')
P(o, f'M{(X0+X1)/2 - 30} {bus} V{FY-4}')
panel(X0, FY, X1 - X0, FH, 'FBK', 'message-square-warning', ["FINDINGS AND", "AUTHOR CONTROL"], ["Explainable and", "contestable feedback"])
fb = [(8, ["Condition, progression impact", "and basis of each finding"]),
      (9, ["What was found, why it", "matters now, how to fix it"]),
      (10, ["Author corrects, disputes,", "adds evidence or continues"]),
      (11, ["Low-value and redundant", "feedback suppressed"])]
for k, (n, ls) in enumerate(fb):
    step(n, 300 + (k % 2) * 630, FY + 16 + (k // 2) * 86, 616, 76, ls, COL['FBK'])
g_close()

# ---------- decision ----------
DX, DR = (X0 + X1) / 2, 66
DY = FY + FH + 36 + DR
g_open(5.5)
P(o, f'M{DX} {FY+FH} V{DY-DR-4}')
o.append(f'<g><path d="M{DX} {DY-DR} L{DX+DR*1.6} {DY} L{DX} {DY+DR} L{DX-DR*1.6} {DY} Z" fill="#fff" stroke="{INK}" stroke-width="2.5"/></g>')
for k, t in enumerate(["Blocking issue", "still open?"]):
    o.append(f'<text x="{DX}" y="{DY-3+k*21}" text-anchor="middle" font-size="17" font-weight="800" fill="{INK}">{t}</text>')
g_close()

BW = 560
# correction (left)
RX, RY, RH = X0, DY - 40, 360
g_open(6.5)
P(o, f'M{DX-DR*1.6} {DY} H{RX+BW+4}', 'hold')
label((DX - DR*1.6 + RX + BW) / 2, DY - 14, "Yes", "#B45309")
panel(RX, RY, BW, RH, 'COR', 'wrench', ["CORRECTION", "AND REUSE"])
cor = [(12, ["Fix one issue without", "restarting unrelated work"]),
       (13, ["Trusted information reused,", "not re-entered"]),
       (14, ["Only affected findings", "reassessed after a change"])]
for r, (n, ls) in enumerate(cor):
    step(n, RX + 12, RY + 70 + r * 94, BW - 24, 82, ls, COL['COR'])
# loop back to assessment in the left gutter
GX = 24
P(o, f'M{RX} {RY+RH-40} H{GX} V{LY+LH/2} H{X0-4}', 'rework')
o.append(f'<text transform="translate({GX-8},{(LY+LH/2+RY+RH)/2}) rotate(-90)" text-anchor="middle" font-size="14" font-weight="700" fill="#0891B2">Reassess (14), then back through the checks</text>')
g_close()

# status (right)
TX, TY, TH = X1 - BW, DY - 40, 270
g_open(7.5)
P(o, f'M{DX+DR*1.6} {DY} H{TX-4}', 'proceed')
label((DX + DR*1.6 + TX) / 2, DY - 14, "No", "#15803D")
panel(TX, TY, BW, TH, 'STS', 'badge-check', ["READY FOR THE", "NEXT ACTIVITY"])
for r, (n, ls) in enumerate([(20, ["Reusable readiness status:", "what, source, when, disposition"]),
                             (21, ["Visibility limited to what", "each role needs to see"])]):
    step(n, TX + 12, TY + 70 + r * 94, BW - 24, 82, ls, COL['STS'])
g_close()

# ---------- handoff ----------
HY, HH = TY + TH + 50, 120
g_open(8.5)
P(o, f'M{TX+BW/2} {TY+TH} V{HY-4}', 'handoff')
o.append(f'<rect x="{X0+BW+30}" y="{HY}" width="{X1-X0-BW-30}" height="{HH}" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(f'<text x="{X0+BW+52}" y="{HY+32}" font-size="17" font-weight="800" letter-spacing="1" fill="#334155">HANDOFF TO</text>')
o.append(f'<text x="{X0+BW+52}" y="{HY+56}" font-size="14" fill="{MUT}">GR informs;</text>')
o.append(f'<text x="{X0+BW+52}" y="{HY+74}" font-size="14" fill="{MUT}">others decide</text>')
o.append(f'<text x="{X0+BW+52}" y="{HY+92}" font-size="14" fill="{MUT}">and act</text>')
hand = [('TR', 'Triage and Routing', 'intent + status (16, 20)'), ('CW', 'Editors and staff', 'readiness view (20, 21)'),
        ('WC', 'Workflow Coordination', 'next readiness action'), ('SIC', 'Structured Information', 'authoritative record')]
for k, (c, nm, sub) in enumerate(hand):
    cx = X0 + BW + 30 + 260 + k * 180
    o.append(modicon(c, cx - 20, HY + 10, 40))
    o.append(f'<text x="{cx}" y="{HY+68}" text-anchor="middle" font-size="15" font-weight="800" fill="{INK}">{c}</text>')
    o.append(f'<text x="{cx}" y="{HY+86}" text-anchor="middle" font-size="13" font-weight="600" fill="{INK}">{nm}</text>')
    o.append(f'<text x="{cx}" y="{HY+104}" text-anchor="middle" font-size="12" fill="{MUT}">{sub}</text>')
g_close()

# ---------- evidence and learning ----------
VY, VH = max(RY + RH, HY + HH) + 40, 126
g_open(9.5)
panel(X0, VY, X1 - X0, VH, 'EVD', 'chart-network', ["EVIDENCE", "AND LEARNING"], ["Across every stage,", "shared with OI"])
for k, (n, ls) in enumerate([(22, ["Correction loops and rework,", "passed vs bypassed checks"]),
                             (23, ["Destination guidance vs", "later outcomes"]),
                             (24, ["Controlled evaluation,", "rights unchanged"])]):
    step(n, 270 + k * 372, VY + 22, 358, 80, ls, COL['EVD'])
o.append(modicon('OI', X1 - 100, VY + 30, 50))
o.append(f'<text x="{X1-75}" y="{VY+100}" text-anchor="middle" font-size="14" font-weight="800" fill="{INK}">OI</text>')
LG = legend(o, VY + VH + 30, X0, X1, STAGES, UC, ["main", "config", ("hold", "Blocking issue: correct first"), "rework", ("proceed", "Ready: proceeds"), "handoff"], [("#94a3b8", "", "Outside GR: entry routes and receiving modules")])
g_close()
o.append(f'<text x="{W/2}" y="{VY+VH+30+LG+34}" text-anchor="middle" font-size="14" fill="#94a3b8">Proposed for discussion. Readiness to proceed is not a judgment of scientific merit: GR does not infer novelty or significance, predict acceptance, route, or adjudicate integrity.</text>')
H = VY + VH + 30 + LG + 56

# travelling token path: entry -> context -> assessment -> findings -> decision -> ready -> handoff
TOKEN = (f'M{X0+505} {EY+EH} V{CY+CH} M{(X0+X1)/2} {CY+CH} V{LY-30} '
         f'M{(X0+X1)/2-30} {bus} V{FY} M{DX} {FY+FH} V{DY} H{TX} M{TX+BW/2} {TY+TH} V{HY}')

defs = ('<defs>' + ''.join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
    for k, c in [("a", '#334155'), ("s", COL['SET']), ("r", COL['COR']), ("t", COL['STS'])]) + markers() + '</defs>')


def doc(animated):
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" font-family="Inter, Segoe UI, Arial, sans-serif">' + defs)
    if not animated:
        return head + '\n'.join(o) + '</svg>'
    T = 18.0                      # seconds per cycle
    css = ['.flow{animation:dash 1.2s linear infinite}@keyframes dash{to{stroke-dashoffset:-28}}',
           '.pulse{transform-origin:%spx %spx;animation:pulse 2.4s ease-in-out infinite}' % (DX, DY),
           '@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}']
    for gid, order in groups:
        a = order * 6.2                     # reveal start, % of cycle
        css.append(f'.{gid}{{animation:k{gid} {T}s ease-out infinite}}'
                   f'@keyframes k{gid}{{0%,{a:.1f}%{{opacity:0}}{a+5:.1f}%,93%{{opacity:1}}100%{{opacity:0}}}}')
    token = (f'<circle r="9" fill="#F59E0B" stroke="#fff" stroke-width="3" opacity="0">'
             f'<animateMotion dur="{T}s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="0;.66;.92;1" calcMode="linear" path="{TOKEN}"/>'
             f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" values="0;0;1;1;0" keyTimes="0;.65;.67;.92;1"/></circle>')
    return head + '<style>' + ''.join(css) + '</style>' + '\n'.join(o) + token + '</svg>'


open(f'{HERE}/GR_TO_BE_Workflow.svg', 'w').write(doc(False))
print('ok', W, H)
