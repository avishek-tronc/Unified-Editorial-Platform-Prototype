"""Contextual Workspaces - proposed workflow, drawn from the 33 use cases in content.py
(numbers match the table). Writes CW_TO_BE_Workflow.svg (static, for the PNG) and
no animation: colour-coded stages, path types and MVP markers with a legend (14 Dec).
Helpers copied from the GR generator (guidance-and-readiness/gr-prioritized-use-cases/build_flow.py)."""
import re, os, base64
from content import UC, STAGES
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from uepstyle import path as P, badge, legend, markers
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
o.append(f'<text x="{X0}" y="48" font-size="30" font-weight="800" fill="{INK}">Contextual Workspaces: Proposed Workflow</text>')
o.append(f'<text x="{X0}" y="78" font-size="17" fill="{MUT}">How Authors, Editors, Reviewers and staff work on one manuscript, from preparation to final disposition, through the 33 CW use cases. Numbers match the table.</text>')

# ---------- capabilities strip ----------
SY, SH = 100, 100
g_open(0)
o.append(f'<rect x="{X0}" y="{SY}" width="{X1-X0}" height="{SH}" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(modicon('CW', X0 + 18, SY + 22, 56))
o.append(f'<text x="{X0+88}" y="{SY+42}" font-size="17" font-weight="800" letter-spacing="1" fill="#334155">CW PRESENTS,</text>')
o.append(f'<text x="{X0+88}" y="{SY+64}" font-size="17" font-weight="800" letter-spacing="1" fill="#334155">OTHERS SUPPLY</text>')
o.append(f'<text x="{X0+88}" y="{SY+84}" font-size="13" fill="{MUT}">logic and data stay with their owner</text>')
caps = [('GR', 'requirements, readiness'), ('SIC', 'content, versions, history'), ('IA', 'integrity, access'),
        ('TR', 'routing, consultation'), ('RD', 'reviewer candidates'), ('WC', 'states, deadlines, policy'), ('OI', 'experience measures')]
for k, (c, t) in enumerate(caps):
    cx = 455 + k * 160
    o.append(modicon(c, cx - 20, SY + 12, 40))
    o.append(f'<text x="{cx}" y="{SY+70}" text-anchor="middle" font-size="15" font-weight="800" fill="{INK}">{c}</text>')
    o.append(f'<text x="{cx}" y="{SY+88}" text-anchor="middle" font-size="12.5" fill="{MUT}">{t}</text>')
g_close()

# ---------- workspace band (1-4) ----------
WY, WH = SY + SH + 30, 178
g_open(1)
panel(X0, WY, X1 - X0, WH, 'WS', 'app-window', ["WORKSPACE AND", "NAVIGATION"])
for k, (ic, t) in enumerate([('pen-tool', 'Author'), ('book-open-check', 'Editor'), ('user-check', 'Reviewer'), ('briefcase', 'Staff')]):
    cx = X0 + 40 + k * 56
    o.append(tile(ic, cx - 18, WY + 86, 36, '#64748b'))
    o.append(f'<text x="{cx}" y="{WY+140}" text-anchor="middle" font-size="12.5" font-weight="700" fill="{INK}">{t}</text>')
ws = [(1, ["Role-appropriate workspace: manuscripts,", "tasks, status and available actions"]),
      (2, ["Staff workspace for administration,", "coordination and exceptions"]),
      (3, ["One experience for people holding", "several roles, across journals"]),
      (4, ["Move between content, evidence and", "communications, context kept"])]
for k, (n, ls) in enumerate(ws):
    step(n, 300 + (k % 2) * 630, WY + 16 + (k // 2) * 80, 616, 70, ls, COL['WS'])
g_close()

# ---------- three participant columns ----------
CY = WY + WH + 54
STEP = 94
cols = [
    ('AUT', 'pen-tool', ["AUTHOR", "WORKSPACE"], X0, 440, [
        (5, ["Proposals and invitations", "lead into preparation"]),
        (6, ["Guided preparation with", "requirements and readiness"]),
        (7, ["Co-authors and submitting", "agents take part"]),
        (8, ["Review the full package,", "then confirm submission"]),
        (9, ["Status, outstanding actions", "and next steps, per policy"])]),
    ('RDE', 'book-open-check', ["EDITOR READING", "AND EVALUATION"], 560, 480, [
        (10, ["One reading view: text, figures,", "tables, references, SI"]),
        (11, ["Version being viewed,", "and its prior versions"]),
        (12, ["Material changes between", "versions shown"]),
        (13, ["Annotations and notes,", "organized and revisited"]),
        (14, ["Configurable evaluation forms,", "incomplete work kept"]),
        (15, ["Readiness, integrity, history and", "scientific evidence in context"])]),
    ('REV', 'user-check', ["REVIEWER", "WORKSPACE"], 1110, 440, [
        (20, ["Assignment view: expectations,", "policies, deadlines, materials"]),
        (21, ["Report with confidential Editor", "comments kept apart"]),
        (22, ["Open, single- or double-anonymous,", "or collaborative review"]),
        (23, ["Co-reviewers with attribution", "and confidentiality"]),
        (24, ["Post-review outcomes and", "reports, as policy allows"])]),
]
colh = {}
for i, (code, ic, head, x, w, items) in enumerate(cols):
    h = 72 + len(items) * STEP + 4
    colh[code] = (x, w, h)
    g_open(2 + i)
    P(o, f'M{x+w/2} {WY+WH} V{CY-4}', 'config')
    panel(x, CY, w, h, code, ic, head)
    for r, (n, ls) in enumerate(items):
        step(n, x + 12, CY + 70 + r * STEP, w - 24, 84, ls, COL[code])
    g_close()

ax, aw, ah = colh['AUT']; ex, ew, eh = colh['RDE']; rx_, rw, rh = colh['REV']
Y_SUB = CY + 70 + 3 * STEP + 42      # step 8
Y_INV = CY + 70 + 0 * STEP + 42      # step 20
Y_REP = CY + 70 + 1 * STEP + 42      # step 21
g_open(3)
P(o, f'M{ax+aw} {Y_SUB} H{ex-4}')
label((ax + aw + ex) / 2, Y_SUB - 14, "Submit", INK, 13)
g_close()
g_open(4)
P(o, f'M{ex+ew} {Y_INV} H{rx_-4}', 'exchange')
label((ex + ew + rx_) / 2, Y_INV - 14, "Invite", COL['REV'], 13)
P(o, f'M{rx_} {Y_REP} H{ex+ew+4}', 'exchange')
label((ex + ew + rx_) / 2, Y_REP - 14, "Report", COL['REV'], 13)
o.append(f'<text x="{(ex+ew+rx_)/2}" y="{Y_INV+22}" text-anchor="middle" font-size="12" fill="{MUT}">via WC,</text>')
o.append(f'<text x="{(ex+ew+rx_)/2}" y="{Y_INV+37}" text-anchor="middle" font-size="12" fill="{MUT}">from RD</text>')
g_close()

# ---------- consultation and collaboration (16-19) ----------
BY, BH = CY + eh + 50, 196
g_open(5)
P(o, f'M{ex+ew/2} {CY+eh} V{BY-4}')
P(o, f'M{rx_+rw/2} {CY+rh} V{BY-4}', 'exchange')
panel(X0, BY, X1 - X0, BH, 'COL', 'handshake', ["CONSULTATION AND", "COLLABORATION"], ["Editors, staff", "and co-reviewers"])
cl = [(16, ["Consultation with purpose and record;", "responsibility does not move"]),
      (17, ["Collaborative assessment, parallel or", "sequential, decision rights clear"]),
      (18, ["Reassignment keeps context and", "history, distinct from consultation"]),
      (19, ["Responsibilities and contributions", "visible, confidentiality enforced"])]
for k, (n, ls) in enumerate(cl):
    step(n, 320 + (k % 2) * 615, BY + 16 + (k // 2) * 86, 600, 76, ls, COL['COL'])
g_close()

# ---------- communication and decision (25-27) ----------
DY0, DH = BY + BH + 50, 124
g_open(6)
P(o, f'M{(X0+X1)/2} {BY+BH} V{DY0-4}')
panel(X0, DY0, X1 - X0, DH, 'DEC', 'gavel', ["COMMUNICATION", "AND DECISION"], ["Editor decides;", "CW prepares"])
for k, (n, ls) in enumerate([(25, ["Secure manuscript messages,", "history for authorized users"]),
                             (26, ["Evaluations, evidence and prior", "actions in one place"]),
                             (27, ["Letters drafted from context", "and templates, then approved"])]):
    step(n, 300 + k * 418, DY0 + 22, 404, 80, ls, COL['DEC'])
g_close()

# ---------- decision ----------
DX, DR = (X0 + X1) / 2, 66
DYc = DY0 + DH + 36 + DR
g_open(7)
P(o, f'M{DX} {DY0+DH} V{DYc-DR-4}')
o.append(f'<g><path d="M{DX} {DYc-DR} L{DX+DR*1.6} {DYc} L{DX} {DYc+DR} L{DX-DR*1.6} {DYc} Z" fill="#fff" stroke="{INK}" stroke-width="2.5"/></g>')
for k, t in enumerate(["Revision or", "transfer?"]):
    o.append(f'<text x="{DX}" y="{DYc-3+k*21}" text-anchor="middle" font-size="17" font-weight="800" fill="{INK}">{t}</text>')
g_close()

BW = 560
RX, RY, RH = X0, DYc - 40, 72 + 2 * STEP + 8
g_open(8)
P(o, f'M{DX-DR*1.6} {DYc} H{RX+BW+4}', 'rework', head=True)
label((DX - DR*1.6 + RX + BW) / 2, DYc - 14, "Yes", "#0891B2")
panel(RX, RY, BW, RH, 'ART', 'file-diff', ["REVISION AND", "TRANSFER"])
for r, (n, ls) in enumerate([(28, ["Feedback, responses and revision", "with prior information at hand"]),
                             (29, ["Transfer offers answered without", "repeating completed work"])]):
    step(n, RX + 12, RY + 70 + r * STEP, BW - 24, 84, ls, COL['ART'])
GX = 24
P(o, f'M{RX} {RY+RH-40} H{GX} V{CY+ah/2} H{X0-4}', 'rework')
o.append(f'<text transform="translate({GX-8},{(CY+ah/2+RY+RH)/2}) rotate(-90)" text-anchor="middle" font-size="14" font-weight="700" fill="#0891B2">Revised or transferred manuscript returns to the Author workspace</text>')
g_close()

TX, TY, TH = X1 - BW, DYc - 40, RH
g_open(8.7)
P(o, f'M{DX+DR*1.6} {DYc} H{TX-4}', 'proceed')
label((DX + DR*1.6 + TX) / 2, DYc - 14, "No", "#15803D")
o.append(f'<rect x="{TX}" y="{TY}" width="{BW}" height="{TH}" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(tile('flag', TX + 14, TY + 14, 40, '#475569'))
o.append(f'<text x="{TX+64}" y="{TY+31}" font-size="17" font-weight="800" letter-spacing=".8" fill="#334155">FINAL EDITORIAL</text>')
o.append(f'<text x="{TX+64}" y="{TY+52}" font-size="17" font-weight="800" letter-spacing=".8" fill="#334155">DISPOSITION</text>')
for k, t in enumerate(["Decision sent to the Author (25, 27); Reviewers", "see the outcome as policy allows (24)."]):
    o.append(f'<text x="{TX+18}" y="{TY+92+k*20}" font-size="15" fill="{INK}">{t}</text>')
for k, (c, t) in enumerate([('WC', 'records the state'), ('SIC', 'keeps the history'), ('OI', 'measures the experience')]):
    cx = TX + 95 + k * 185
    o.append(modicon(c, cx - 18, TY + 148, 36))
    o.append(f'<text x="{cx}" y="{TY+200}" text-anchor="middle" font-size="14" font-weight="800" fill="{INK}">{c}</text>')
    o.append(f'<text x="{cx}" y="{TY+218}" text-anchor="middle" font-size="12.5" fill="{MUT}">{t}</text>')
g_close()

# ---------- assistance, access and recovery (30-33) ----------
VY, VH = max(RY + RH, TY + TH) + 44, 126
g_open(9.5)
panel(X0, VY, X1 - X0, VH, 'AST', 'sparkles', ["ASSISTANCE,", "ACCESS, RECOVERY"], ["Across every", "workspace"])
for k, (n, ls) in enumerate([(30, ["Task-relevant help", "for reading and tasks"]),
                             (31, ["Basis shown: accept,", "correct or reject"]),
                             (32, ["Accessible on every", "supported device"]),
                             (33, ["Interrupted work", "recovered, not lost"])]):
    step(n, 330 + k * 305, VY + 22, 293, 80, ls, COL['AST'])
LG = legend(o, VY + VH + 30, X0, X1, STAGES, UC, ["main", ("config", "Workspace frames each participant"), ("exchange", "Invite and report: Editor, Reviewer"), ("rework", "Revision or transfer loop"), ("proceed", "Final disposition")], [("#94a3b8", "", "Outside CW: other modules and final disposition")])
o.append(f'<text x="{W/2}" y="{VY+VH+30+LG+34}" text-anchor="middle" font-size="14" fill="#94a3b8">Proposed for discussion. CW owns the participant experience, not the business logic, authoritative information or workflow orchestration of other capabilities.</text>')
g_close()
H = VY + VH + 30 + LG + 56

# travelling token: workspace -> author -> submit -> editor -> collaboration -> decision -> disposition
TOKEN = (f'M{ax+aw/2} {WY+WH} V{Y_SUB} H{ex+ew/2} V{CY+eh} V{BY} '
         f'M{(X0+X1)/2} {BY+BH} V{DY0} M{DX} {DY0+DH} V{DYc} H{TX}')

defs = ('<defs>' + ''.join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
    for k, c in [("a", '#334155'), ("s", COL['WS']), ("r", COL['ART']), ("g", COL['AUT']), ("v", COL['REV'])]) + markers() + '</defs>')


def doc(animated):
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" font-family="Inter, Segoe UI, Arial, sans-serif">' + defs)
    if not animated:
        return head + '\n'.join(o) + '</svg>'
    T = 18.0                      # seconds per cycle
    css = ['.flow{animation:dash 1.2s linear infinite}@keyframes dash{to{stroke-dashoffset:-28}}',
           '.pulse{transform-origin:%spx %spx;animation:pulse 2.4s ease-in-out infinite}' % (DX, DYc),
           '@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}']
    for gid, order in groups:
        a = order * 6.2                     # reveal start, % of cycle
        css.append(f'.{gid}{{animation:k{gid} {T}s ease-out infinite}}'
                   f'@keyframes k{gid}{{0%,{a:.1f}%{{opacity:0}}{a+5:.1f}%,93%{{opacity:1}}100%{{opacity:0}}}}')
    token = (f'<circle r="9" fill="#F59E0B" stroke="#fff" stroke-width="3" opacity="0">'
             f'<animateMotion dur="{T}s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="0;.66;.92;1" calcMode="linear" path="{TOKEN}"/>'
             f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" values="0;0;1;1;0" keyTimes="0;.65;.67;.92;1"/></circle>')
    return head + '<style>' + ''.join(css) + '</style>' + '\n'.join(o) + token + '</svg>'


open(f'{HERE}/CW_TO_BE_Workflow.svg', 'w').write(doc(False))
print('ok', W, H)
