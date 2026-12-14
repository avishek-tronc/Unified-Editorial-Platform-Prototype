"""Workflow Coordination - proposed workflow, drawn from the 25 use cases in content.py
(numbers match the table). Writes WC_TO_BE_Workflow.svg (static, for the PNG) and
no animation: colour-coded stages, path types and MVP markers with a legend (14 Dec)."""
import re, os, base64
from content import UC, STAGES
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from uepstyle import path as P, badge, legend, markers
STAGES['EXC'] = (STAGES['EXC'][0], '#B91C1C')  # figure-only: keep stage colours distinct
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
    badge(o, x + 26, y+h/2, n, col, MVP[n], fs=16)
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
o.append(f'<text x="{X0}" y="48" font-size="30" font-weight="800" fill="{INK}">Workflow Coordination: Proposed Workflow</text>')
o.append(f'<text x="{X0}" y="78" font-size="17" fill="{MUT}">How WC moves editorial work from invitation or submission to completion through the 25 WC use cases. Numbers match the table.</text>')

# ---------- triggers + configuration ----------
EY, EH = 104, 196
SX = 1080
g_open(0)
o.append(f'<rect x="{X0}" y="{EY}" width="{SX-30-X0}" height="{EH}" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(modicon('WC', X0 + 18, EY + 18, 48))
o.append(f'<text x="{X0+80}" y="{EY+40}" font-size="19" font-weight="800" letter-spacing="1" fill="#334155">WHAT STARTS</text>')
o.append(f'<text x="{X0+80}" y="{EY+63}" font-size="19" font-weight="800" letter-spacing="1" fill="#334155">OR MOVES WORK</text>')
o.append(f'<text x="{X0+18}" y="{EY+112}" font-size="15" fill="{MUT}">WC acts on what the</text>')
o.append(f'<text x="{X0+18}" y="{EY+131}" font-size="15" fill="{MUT}">responsible capabilities</text>')
o.append(f'<text x="{X0+18}" y="{EY+150}" font-size="15" fill="{MUT}">provide; it does not make</text>')
o.append(f'<text x="{X0+18}" y="{EY+169}" font-size="15" fill="{MUT}">editorial decisions</text>')
entries = [('t', 'mail-open', 'Invitation', 'or proposal'), ('t', 'file-plus', 'Submission', 'or revision'),
           ('m', 'GR', 'Readiness', 'status (GR)'), ('m', 'IA', 'Integrity', 'results (IA)'),
           ('m', 'TR', 'Routing', 'instruction (TR)'), ('m', 'RD', 'Reviewer', 'lists (RD)')]
for k, (kind, ic, a, b) in enumerate(entries):
    cx = 340 + k * 128
    if kind == 't':
        o.append(tile(ic, cx - 26, EY + 58, 52, '#64748b'))
    else:
        o.append(modicon(ic, cx - 26, EY + 58, 52))
    o.append(f'<text x="{cx}" y="{EY+138}" text-anchor="middle" font-size="14" font-weight="700" fill="{INK}">{a}</text>')
    o.append(f'<text x="{cx}" y="{EY+156}" text-anchor="middle" font-size="14" font-weight="700" fill="{INK}">{b}</text>')
g_close()
g_open(0)
panel(SX, EY, X1 - SX, EH, 'SET', 'settings-2', ["CONFIGURATION", "AND CHANGE"], hs=16)
step(1, SX + 14, EY + 64, X1 - SX - 28, 56, ["Shared processes, approved", "differences, no workflow copies"], COL['SET'], 14)
step(2, SX + 14, EY + 128, X1 - SX - 28, 56, ["Rule or provider changes applied", "safely to work in progress"], COL['SET'], 14)
g_close()

# ---------- orchestration (5-8) + invited work (3-4) ----------
CY, CH = EY + EH + 50, 262
OW = 960
IX = X0 + OW + 30
g_open(1)
P(o, f'M{X0+560} {EY+EH} V{CY-4}')
P(o, f'M{(SX+X1)/2} {EY+EH} V{CY-4}', 'config')
o.append(f'<text x="{(SX+X1)/2+10}" y="{EY+EH+30}" font-size="13" font-weight="700" fill="{COL["SET"]}">rules apply to every stage</text>')
panel(X0, CY, OW, CH, 'ORC', 'workflow', ["TASK", "ORCHESTRATION"])
orc = [(5, ["Tasks start when prerequisites", "are met, concurrent where allowed"]),
       (6, ["Act on GR and IA results by", "state; holds stay in force"]),
       (7, ["Request internal and external", "services, linked to the version"]),
       (8, ["Only complete, current results", "count; valid ones are reused"])]
for k, (n, ls) in enumerate(orc):
    step(n, X0 + 14 + (k % 2) * 472, CY + 72 + (k // 2) * 94, 460, 82, ls, COL['ORC'])
panel(IX, CY, X1 - IX, CH, 'INV', 'mail-plus', ["INVITED WORK", "AND PROPOSALS"], hs=16)
for r, (n, ls) in enumerate([(3, ["Invitations, commitments,", "deadlines and reminders"]),
                             (4, ["Proposal review; approved", "ones become submissions"])]):
    step(n, IX + 12, CY + 72 + r * 94, X1 - IX - 24, 82, ls, COL['INV'])
P(o, f'M{IX} {CY+CH/2+66} H{X0+OW+4}')
g_close()

# ---------- three parallel lanes ----------
LY = CY + CH + 70
LH = 72 + 3 * 96 + 8
lanes = [
    ('OWN', 'users', ["OWNERSHIP", "AND HANDOFFS"], [
        (9, ["Status, next action, owner", "and deadline, by role"]),
        (10, ["Handoff with reason, action,", "deadline and version"]),
        (11, ["Delegation and JOA proxy,", "authority unchanged"])], None),
    ('REV', 'user-search', ["REVIEWER", "INVITATIONS"], [
        (12, ["Invite manually or by rule,", "edit before send, track status"]),
        (13, ["Count reviews; auto-invite", "alternates at the threshold"])],
     ["Who to invite stays with", "RD and the editor"]),
    ('REV', 'mails', ["DEADLINES AND", "COMMUNICATIONS"], [
        (14, ["Deadlines, extensions and", "reminders, no duplicates"]),
        (15, ["Templates, review before", "send, delivery tracking"])],
     ["Sent only when conditions", "and permissions are met"]),
]
g_open(2)
P(o, f'M{X0+OW/2} {CY+CH} V{LY-30}')
o.append(f'<text x="{X0+6}" y="{LY-12}" font-size="14" font-weight="800" letter-spacing="1.4" fill="{MUT}">COORDINATED IN PARALLEL WHILE THE MANUSCRIPT IS IN EDITORIAL WORK</text>')
g_close()
lw = (X1 - X0 - 30) / 3
lane_x = []
for i, (code, ic, head, items, note) in enumerate(lanes):
    x = X0 + i * (lw + 15)
    g_open(3 + i * .5)
    panel(x, LY, lw, LH, code, ic, head)
    for r, (n, ls) in enumerate(items):
        step(n, x + 12, LY + 72 + r * 96, lw - 24, 84, ls, COL[code])
    if note:
        for j, t in enumerate(note):
            o.append(f'<text x="{x+lw/2}" y="{LY+LH-42+j*20}" text-anchor="middle" font-size="14" fill="{MUT}">{t}</text>')
    if code == 'REV' and i == 1:
        o.append(modicon('RD', x + lw - 62, LY + 14, 44))
    g_close()
    lane_x.append((x, lw))

# ---------- decision ----------
DX, DR = (X0 + X1) / 2, 70
bus = LY + LH + 22
DY = bus + 40 + DR
g_open(4.5)
for lx, w_ in lane_x:
    o.append(f'<path d="M{lx+w_/2} {LY+LH} V{bus}" stroke="#0F172A" stroke-width="3" fill="none"/>')
o.append(f'<path d="M{lane_x[0][0]+lane_x[0][1]/2} {bus} H{lane_x[2][0]+lane_x[2][1]/2}" stroke="#0F172A" stroke-width="3" fill="none"/>')
P(o, f'M{DX} {bus} V{DY-DR-4}')
o.append(f'<g><path d="M{DX} {DY-DR} L{DX+DR*1.5} {DY} L{DX} {DY+DR} L{DX-DR*1.5} {DY} Z" fill="#fff" stroke="{INK}" stroke-width="2.5"/></g>')
for k, t in enumerate(["What does the", "work need next?"]):
    o.append(f'<text x="{DX}" y="{DY-3+k*21}" text-anchor="middle" font-size="17" font-weight="800" fill="{INK}">{t}</text>')
g_close()

BW = 500
# returns and transfers (left)
RX, RY = X0, DY - 40
RH = 72 + 2 * 96 + 8
g_open(5.5)
P(o, f'M{DX-DR*1.5} {DY} H{RX+BW+4}', 'rework')
label((DX - DR*1.5 + RX + BW) / 2, DY - 14, "Fix or move", "#0891B2", 14)
panel(RX, RY, BW, RH, 'RET', 'undo-2', ["RETURNS AND", "TRANSFERS"])
for r, (n, ls) in enumerate([(16, ["Return for correction, resume", "on the right version"]),
                             (17, ["Execute TR routing; reuse", "permissions and work"])]):
    step(n, RX + 12, RY + 72 + r * 96, BW - 24, 84, ls, COL['RET'])
GX = 24
P(o, f'M{RX} {RY+RH-40} H{GX} V{CY+CH/2} H{X0-4}', 'rework')
o.append(f'<text transform="translate({GX-8},{(CY+CH/2+RY+RH)/2}) rotate(-90)" text-anchor="middle" font-size="14" font-weight="700" fill="#0891B2">Resume: only affected tasks and checks repeat</text>')
g_close()

# completion (right)
TX, TY = X1 - BW, DY - 40
TH = RH
g_open(6.5)
P(o, f'M{DX+DR*1.5} {DY} H{TX-4}', 'proceed')
label((DX + DR*1.5 + TX) / 2, DY - 14, "Decision made", "#15803D", 14)
panel(TX, TY, BW, TH, 'CMP', 'circle-check-big', ["COMPLETION", "AND HANDOFF"])
for r, (n, ls) in enumerate([(18, ["Close tasks, stop requests", "and reminders, keep record"]),
                             (19, ["Deliver downstream and track", "receipt, apart from decision"])]):
    step(n, TX + 12, TY + 72 + r * 96, BW - 24, 84, ls, COL['CMP'])
g_close()

# downstream
HY, HH = TY + TH + 46, 120
g_open(7.5)
P(o, f'M{TX+BW/2} {TY+TH} V{HY-4}', 'handoff')
o.append(f'<rect x="{X0+BW+30}" y="{HY}" width="{X1-X0-BW-30}" height="{HH}" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(f'<text x="{X0+BW+52}" y="{HY+32}" font-size="17" font-weight="800" letter-spacing="1" fill="#334155">HANDOFF TO</text>')
for j, t in enumerate(["WC coordinates;", "receipt confirmed,", "not a new decision"]):
    o.append(f'<text x="{X0+BW+52}" y="{HY+56+j*18}" font-size="14" fill="{MUT}">{t}</text>')
hand = [('t', 'truck', 'Production', 'downstream services'), ('SIC', 'SIC', 'Structured Information', 'authoritative record'),
        ('CW', 'CW', 'Editors and staff', 'workspace view'), ('OI', 'OI', 'Operational Intelligence', 'event record (23)')]
for k, (c, code, nm, sub) in enumerate(hand):
    cx = X0 + BW + 30 + 270 + k * 190
    if c == 't':
        o.append(tile('truck', cx - 20, HY + 10, 40, COL['CMP']))
    else:
        o.append(modicon(code, cx - 20, HY + 10, 40))
    o.append(f'<text x="{cx}" y="{HY+70}" text-anchor="middle" font-size="14" font-weight="800" fill="{INK}">{nm}</text>')
    o.append(f'<text x="{cx}" y="{HY+90}" text-anchor="middle" font-size="13" fill="{MUT}">{sub}</text>')
g_close()

# ---------- exceptions band ----------
VY, VH = max(RY + RH, HY + HH) + 40, 126
g_open(8.5)
panel(X0, VY, X1 - X0, VH, 'EXC', 'siren', ["EXCEPTIONS", "AND RECOVERY"], ["Watches every stage"])
for k, (n, ls) in enumerate([(20, ["Stalled, overdue or misrouted", "work goes to who can fix it"]),
                             (21, ["Process errors corrected from", "a valid point; work kept"]),
                             (22, ["Approval recorded before any", "significant exception"])]):
    step(n, 300 + k * 418, VY + 22, 404, 80, ls, COL['EXC'])
g_close()

# ---------- governance band ----------
QY, QH = VY + VH + 24, 126
g_open(9.5)
panel(X0, QY, X1 - X0, QH, 'GOV', 'history', ["RECORD,", "SUPPORT AND", "TRANSITION"], ["Across the whole workflow"])
for k, (n, ls) in enumerate([(23, ["Traceable event record: human,", "delegated or automated"]),
                             (24, ["Permissioned admin and", "support tools, audited"]),
                             (25, ["Continuity as journals move", "in phases; ACS sign-on"])]):
    step(n, 300 + k * 418, QY + 22, 404, 80, ls, COL['GOV'])
LG = legend(o, QY + QH + 30, X0, X1, STAGES, UC, ["main", ("config", "Rules apply to every stage"), ("rework", "Return, correction or transfer loop"), ("proceed", "Decision made: complete"), "handoff"], [("#94a3b8", "", "Outside WC: triggers and receiving services")])
o.append(f'<text x="{W/2}" y="{QY+QH+30+LG+34}" text-anchor="middle" font-size="14" fill="#94a3b8">Proposed for discussion. WC applies approved rules and carries out decisions made by authorized people: it does not make scientific or editorial decisions, choose destinations, or reassess screening results.</text>')
g_close()
H = QY + QH + 30 + LG + 56

TOKEN = (f'M{X0+560} {EY+EH} V{CY} M{X0+OW/2} {CY+CH} V{LY-30} '
         f'M{DX} {bus} V{DY} H{TX} M{TX+BW/2} {TY+TH} V{HY}')
defs = ('<defs>' + ''.join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
    for k, c in [("a", '#334155'), ("s", COL['SET']), ("r", COL['RET']), ("t", COL['CMP']), ("i", COL['INV'])]) + markers() + '</defs>')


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
        a = order * 5.9                     # reveal start, % of cycle
        css.append(f'.{gid}{{animation:k{gid} {T}s ease-out infinite}}'
                   f'@keyframes k{gid}{{0%,{a:.1f}%{{opacity:0}}{a+5:.1f}%,93%{{opacity:1}}100%{{opacity:0}}}}')
    token = (f'<circle r="9" fill="#F59E0B" stroke="#fff" stroke-width="3" opacity="0">'
             f'<animateMotion dur="{T}s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="0;.66;.92;1" calcMode="linear" path="{TOKEN}"/>'
             f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" values="0;0;1;1;0" keyTimes="0;.65;.67;.92;1"/></circle>')
    return head + '<style>' + ''.join(css) + '</style>' + '\n'.join(o) + token + '</svg>'


open(f'{HERE}/WC_TO_BE_Workflow.svg', 'w').write(doc(False))
print('ok', W, H)
