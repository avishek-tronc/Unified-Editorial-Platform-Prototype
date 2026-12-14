"""Operational Intelligence - proposed workflow, drawn from the 27 use cases in content.py
(numbers match the table). Writes OI_TO_BE_Workflow.svg; render.js makes the PNG (2x)."""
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
W, H = 1600, 1640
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
    for k, c in [("a", '#334155'), ("g", COL['FND']), ("e", COL['EXP']), ("y", COL['RSK']), ("t", COL['GOV'])]) + markers() + '</defs>')
o.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
o.append(f'<text x="{X0}" y="48" font-size="30" font-weight="800" fill="{INK}">Operational Intelligence: Proposed Workflow</text>')
o.append(f'<text x="{X0}" y="78" font-size="17" fill="{MUT}">How operational evidence becomes insight, signals and decisions through the 27 OI use cases. Each numbered box is the use case with the same number in the table.</text>')

# ---------- event sources ----------
EY, EH = 100, 96
o.append(f'<rect x="{X0}" y="{EY}" width="{X1-X0}" height="{EH}" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>')
o.append(lucide('radio-tower' if os.path.exists(f'{L}/radio-tower.svg') else 'activity', X0 + 22, EY + 26, 44, '#334155', 1.9))
o.append(f'<text x="{X0+80}" y="{EY+42}" font-size="19" font-weight="800" letter-spacing="1" fill="#334155">OPERATIONAL EVENTS</text>')
o.append(f'<text x="{X0+80}" y="{EY+66}" font-size="15" fill="{MUT}">from every module, with time,</text>')
o.append(f'<text x="{X0+80}" y="{EY+84}" font-size="15" fill="{MUT}">configuration and responsibility</text>')
mods = [("GR", "Guidance and Readiness"), ("SIC", "Structured Information"), ("IA", "Integrity Assurance"), ("TR", "Triage and Routing"),
        ("RD", "Reviewer Discovery"), ("CW", "Contextual Workspaces"), ("WC", "Workflow Coordination")]
for k, (c, nm) in enumerate(mods):
        x = 350 + k * 142
        o.append(modicon(c, x + 52, EY + 12, 44))
        o.append(f'<text x="{x+74}" y="{EY+74}" text-anchor="middle" font-size="15" font-weight="800" fill="{INK}">{c}</text>')
        o.append(f'<text x="{x+74}" y="{EY+90}" text-anchor="middle" font-size="12" fill="{MUT}">{nm}</text>')
o.append(tile('plug', 1350 + 52, EY + 12, 44, '#64748b'))
o.append(f'<text x="{1350+74}" y="{EY+74}" text-anchor="middle" font-size="15" font-weight="800" fill="{INK}">Tools</text>')
o.append(f'<text x="{1350+74}" y="{EY+90}" text-anchor="middle" font-size="12" fill="{MUT}">Third-party providers</text>')
P(o, f'M{(X0+X1)/2} {EY+EH} V{EY+EH+26}')

# ---------- data foundation (1-4) ----------
FY, FH = 226, 166
band(FY, FH, 'FND', 'database', ["DATA", "FOUNDATION"], ["Analysts set up the", "metrics once, for all"])
fnd = [(1, ["Analyst role and workspace:", "governed metric definitions"]),
       (2, ["Analyst-built dashboards", "and push reports"]),
       (3, ["New data elements reportable", "automatically, incl. NERDS"]),
       (4, ["Analytics and exports work", "in lower dev and test tiers"])]
for k, (n, ls) in enumerate(fnd):
    step(n, 310 + (k % 2) * 604, FY + 12 + (k // 2) * 76, 590, 66, ls, COL['FND'])
P(o, f'M{(X0+X1)/2} {FY+FH} V{FY+FH+30}')

# ---------- intelligence lanes ----------
IY = 426
o.append(f'<text x="{X0+6}" y="{IY-4}" text-anchor="start" font-size="14" font-weight="800" letter-spacing="1.4" fill="{MUT}">CONNECTED OPERATIONAL INTELLIGENCE</text>')
IY += 10
LW, GAP, LH = 358, 16, 548
lanes = [
    ('FLW', 'workflow', ["FLOW", "INTELLIGENCE"], [
        (5, ["Connected end-to-end flow,", "incl. returns and reroutes"]),
        (6, ["Inflow, throughput, WIP,", "backlog and rework"]),
        (7, ["Active vs waiting time,", "broken down by cause"]),
        (8, ["Work state with owner", "and dependency"]),
        (9, ["History and trends,", "in context"])]),
    ('RSK', 'siren', ["RISK AND", "EXCEPTIONS"], [
        (10, ["Bottlenecks and emerging", "backlog, displaced delay"]),
        (11, ["Performance vs SLAs,", "targets and guardrails"]),
        (12, ["Exceptions and signals,", "with context and owner"])]),
    ('CAP', 'users-round', ["CAPACITY, EFFORT", "AND COST"], [
        (13, ["Workload, capacity and", "availability, no scoring"]),
        (14, ["Administrative effort and", "avoidable rework"]),
        (15, ["Growth absorbed by flow,", "not by more effort"]),
        (16, ["Provider and service", "turnaround and cost"])]),
    ('PAR', 'bot', ["PARTICIPANTS AND", "AUTOMATION"], [
        (17, ["Reviewer funnel, from", "discovery to review"]),
        (18, ["Adoption and engagement", "vs product questions"]),
        (19, ["Behaviour combined with", "experience research"]),
        (20, ["Automation judged by", "effects, not prevalence"])]),
]
bus = IY + LH + 26
for i, (code, ic, head, items) in enumerate(lanes):
    x = X0 + i * (LW + GAP)
    lane(x, IY, LW, LH, code, ic, head)
    for r, (n, ls) in enumerate(items):
        step(n, x + 12, IY + 72 + r * 94, LW - 24, 82, ls, COL[code], 15)
    o.append(f'<path d="M{x+LW/2} {IY+LH} V{bus}" stroke="#0F172A" stroke-width="3" fill="none"/>')
o.append(f'<path d="M{X0+LW/2} {bus} H{X0+3*(LW+GAP)+LW/2}" stroke="#0F172A" stroke-width="3" fill="none"/>')

# ---------- decision ----------
DX, DR = (X0 + X1) / 2, 64
DY = bus + 26 + DR
P(o, f'M{DX} {bus} V{DY-DR-4}')
o.append(f'<path d="M{DX} {DY-DR} L{DX+DR*1.5} {DY} L{DX} {DY+DR} L{DX-DR*1.5} {DY} Z" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
for k, t in enumerate(["Condition needs", "attention?"]):
    o.append(f'<text x="{DX}" y="{DY-3+k*21}" text-anchor="middle" font-size="16" font-weight="800" fill="{INK}">{t}</text>')
BW, BH = 470, 112


def outbox(x, y, col, icon, head, lines):
    o.append(f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="16" fill="{col}" fill-opacity=".07" stroke="{col}" stroke-width="2"/>')
    o.append(tile(icon, x + 16, y + 16, 44, col))
    o.append(f'<text x="{x+74}" y="{y+36}" font-size="18" font-weight="800" fill="{INK}">{head}</text>')
    for k, t in enumerate(lines):
        o.append(f'<text x="{x+74}" y="{y+62+k*20}" font-size="15" fill="{MUT}">{esc(t)}</text>')


lx, rx = X0 + 40, X1 - 40 - BW
outbox(lx, DY - BH/2, COL['FLW'], 'layout-dashboard', "Insight on dashboards and reports",
       ["For editors, staff, Product and GTS,", "through analyst-built views (2)"])
outbox(rx, DY - BH/2, COL['RSK'], 'bell-ring', "Signal to the accountable owner",
       ["What changed, why it matters and the evidence.", "Workflow Coordination owns the intervention."])
P(o, f'M{DX-DR*1.5} {DY} H{lx+BW+4}', 'proceed')
label((DX - DR*1.5 + lx + BW) / 2, DY - 14, "No", "#15803D")
P(o, f'M{DX+DR*1.5} {DY} H{rx-4}', 'hold')
label((DX + DR*1.5 + rx) / 2, DY - 14, "Yes", COL['RSK'])

# ---------- compare and experiment (21-25 + outcome) ----------
CY, CH = DY + BH/2 + 44, 170
P(o, f'M{lx+BW/2} {DY+BH/2} V{CY-4}', 'proceed')
P(o, f'M{rx+BW/2} {DY+BH/2} V{CY-4}', 'hold')
band(CY, CH, 'EXP', 'flask-conical', ["COMPARE AND", "EXPERIMENT"], ["Test improvements", "safely, then decide"])
exp = [(21, ["Compare journals, configs,", "providers and periods"]),
       (22, ["Flag invalid or qualified", "comparisons"]),
       (23, ["Common patterns vs", "legitimate local variation"]),
       (24, ["Controlled evaluations with", "valid baselines"]),
       (25, ["Intended, downstream and", "unintended effects"])]
CWD = 392
for k, (n, ls) in enumerate(exp):
    step(n, 310 + (k % 3) * (CWD + 12), CY + 12 + (k // 3) * 76, CWD, 66, ls, COL['EXP'], 15)
ox, oy = 310 + 2 * (CWD + 12), CY + 12 + 76
o.append(f'<rect x="{ox}" y="{oy}" width="{CWD}" height="66" rx="12" fill="#f8fafc" stroke="{INK}" stroke-width="2" stroke-dasharray="6 4"/>')
o.append(lucide('lightbulb', ox + 16, oy + 18, 30, INK, 2))
for k, t in enumerate(["Evidence-based product and", "operational decisions"]):
    o.append(f'<text x="{ox+60}" y="{oy+29+k*20}" font-size="16" font-weight="800" fill="{INK}">{t}</text>')
# feedback loop up the right gutter to the foundation
GX = 1556
P(o, f'M{ox+CWD} {oy+33} H{GX} V{FY+FH/2} H{X1+4}', 'rework')
o.append(f'<text transform="translate({GX+18},{(FY+FH+CY)/2}) rotate(-90)" text-anchor="middle" font-size="15" font-weight="700" fill="#0891B2">Change rolled out and measured again (3)</text>')

# ---------- governance (26-27) ----------
GY, GH = CY + CH + 30, 104
band(GY, GH, 'GOV', 'shield-check', ["TRUST AND", "GOVERNANCE"], ["Across every stage above"])
step(26, 310, GY + 12, 590, 80, ["Evidence quality, provenance and continuity,", "with role-scoped access to insights"], COL['GOV'])
step(27, 914, GY + 12, 590, 80, ["Authoritative vs derived evidence;", "corrections never rewrite history"], COL['GOV'])
LG = legend(o, GY + GH + 30, X0, X1, STAGES, UC, [("main", "Main evidence flow"), ("proceed", "No: insight on dashboards"), ("hold", "Yes: signal to the accountable owner"), ("rework", "Change measured again (loop)")], [("#0F172A", "6 4", "Decision outcome"), ("#94a3b8", "", "Module events in")])
o.append(f'<text x="{W/2}" y="{GY+GH+30+LG+36}" text-anchor="middle" font-size="14" fill="#94a3b8">Proposed for discussion. OI informs: it does not assign work, run interventions or make editorial decisions, and it does not score individuals.</text>')
o.append('</svg>')
Hn = GY + GH + 30 + LG + 56
s = '\n'.join(o).replace(f'height="{H}" viewBox="0 0 {W} {H}"', f'height="{int(Hn)}" viewBox="0 0 {W} {int(Hn)}"').replace(f'<rect width="{W}" height="{H}"', f'<rect width="{W}" height="{int(Hn)}"')
open(f'{HERE}/OI_TO_BE_Workflow.svg', 'w').write(s)
print('ok', int(Hn))
