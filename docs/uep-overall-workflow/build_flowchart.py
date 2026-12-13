"""UEP Overall Workflow Definition: TO-BE end-to-end swimlane flowchart across all 8 modules
(primary path + alternate paths A1-A7). Drawn from the 8 module "Prioritized Use Cases" pages
(GR, SIC, IA, TR, RD, CW, WC, OI). Writes UEP_TO_BE_Flowchart.svg; render.js makes UEP-TO-BE-Flowchart.png at 2x."""
from lib import *

LANES = ['AU', 'PL', 'PIO', 'EO', 'ED', 'RV', 'RJ']
LX0, LW = 24, 236
W = LX0 * 2 + LW * len(LANES)
CX = {k: LX0 + LW * i + LW / 2 for i, k in enumerate(LANES)}
TOP = 236
BW, BH = 204, 92
DW, DH = 190, 128
PRI = '#0f172a'
GREEN = '#15803D'
ALT = {'A1': '#0D9488', 'A2': '#92400E', 'A3': '#1D4ED8', 'A4': '#C2410C', 'A5': '#9333EA', 'A6': '#0891B2', 'A7': '#DB2777'}
ALTNAME = {'A1': 'Readiness correction', 'A2': 'Integrity hold (PIO)', 'A3': 'Transfer to another journal',
           'A4': 'Editor reassignment', 'A5': 'Reviewer replenishment', 'A6': 'Revision loop', 'A7': 'Post-publication'}
o, N = [], {}


def chips(x, y, mods):
    """module chips centred under/over a node"""
    ws = [len(m) * 8.6 + 14 for m in mods]
    tot = sum(ws) + 4 * (len(mods) - 1)
    cx = x - tot / 2
    for m, w in zip(mods, ws):
        col = MOD[m][1]
        o.append(f'<rect x="{cx}" y="{y-10}" width="{w}" height="20" rx="10" fill="{col}" stroke="#fff" stroke-width="1.5"/>'
                 f'<text x="{cx+w/2}" y="{y+4.2}" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">{m}</text>')
        cx += w + 4


def node(id, lane, y, kind, text, mods=(), col=None):
    """kind: start | end | human | auto | milestone | dec"""
    x = CX[lane]
    if kind == 'dec':
        w, h = DW, DH
        o.append(f'<path d="M{x} {y-h/2} L{x+w/2} {y} L{x} {y+h/2} L{x-w/2} {y}Z" fill="#fff" stroke="{DEC}" stroke-width="2.4"/>')
        lines, fs = wrap(text, 16), 14
    else:
        w, h = BW, BH
        if kind in ('start', 'end'):
            c = col or (START if kind == 'start' else END)
            o.append(f'<rect x="{x-w/2}" y="{y-h/2+8}" width="{w}" height="{h-16}" rx="{(h-16)/2}" fill="{c}"/>')
        elif kind == 'milestone':
            o.append(f'<rect x="{x-w/2}" y="{y-h/2+6}" width="{w}" height="{h-12}" rx="10" fill="{INK}"/>')
        else:
            c = HUMAN if kind == 'human' else AUTO
            o.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{c}" stroke-width="2.4"/>')
            o.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="8" height="{h}" rx="4" fill="{c}"/>')
            o.append(f'<circle cx="{x+w/2}" cy="{y-h/2}" r="13" fill="#fff" stroke="{c}" stroke-width="2"/>'
                     + lucide('user-round' if kind == 'human' else 'bot', x + w/2 - 8.5, y - h/2 - 8.5, 17, c, 2.2))
        lines, fs = wrap(text, 22 if kind in ('human', 'auto') else 23), 14
    filled = kind in ('start', 'end', 'milestone')
    tc = '#fff' if filled else INK
    y0 = y - (len(lines) - 1) * (fs + 3) / 2 + fs * .36 - (4 if mods and kind != 'dec' else 0)
    for k, t in enumerate(lines):
        o.append(f'<text x="{x + (0 if kind == "dec" or filled else 3)}" y="{y0 + k*(fs+3)}" text-anchor="middle" font-size="{fs}" '
                 f'font-weight="{700 if filled or kind == "dec" else 600}" fill="{tc}">{esc(t)}</text>')
    if mods:
        chips(x, y + h/2 if kind != 'dec' else y + h/2 - 6, mods)
    N[id] = dict(x=x, y=y, t=(x, y - h/2), b=(x, y + h/2), l=(x - w/2, y), r=(x + w/2, y))


def P(id, side, dx=0, dy=0):
    x, y = N[id][side]
    return (x + dx, y + dy)


labels = []


def lab(x, y, t, col, fs=12.5):
    w = len(t) * fs * .58 + 18
    labels.append(f'<rect x="{x-w/2}" y="{y-fs+1}" width="{w}" height="{fs+10}" rx="{(fs+10)/2}" fill="#fff" stroke="{col}" stroke-width="1.4"/>'
                  f'<text x="{x}" y="{y+3}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{col}">{esc(t)}</text>')


def tag(x, y, t, col):
    labels.append(f'<rect x="{x-17}" y="{y-11}" width="34" height="22" rx="6" fill="{col}"/>'
                  f'<text x="{x}" y="{y+4.5}" text-anchor="middle" font-size="12.5" font-weight="800" fill="#fff">{t}</text>')


# ---------------- nodes ----------------
node('s0', 'AU', 296, 'start', 'Author prepares a manuscript or accepts an invitation', ['CW', 'WC'], col=START)
node('n1', 'AU', 420, 'human', 'Prepare and confirm the submission, seeing only the requirements that apply now', ['GR', 'CW'])
node('n2', 'PL', 420, 'auto', 'Readiness checks: completeness, technical, metadata, policy', ['GR'])
node('d1', 'PL', 570, 'dec', 'Ready for this activity?')
node('a1', 'AU', 570, 'human', 'Fix only the flagged items, reuse stored information or challenge a finding', ['GR', 'CW'])
node('m1', 'PL', 700, 'milestone', 'Submitted: one persistent manuscript record', ['SIC'])
node('n4', 'PL', 815, 'auto', 'Integrity screening: similarity, images, references, COI, sanctions, watch-lists', ['IA'])
node('d2', 'PL', 965, 'dec', 'Integrity concern?')
node('p1', 'PIO', 965, 'human', 'Quarantine, hidden from editors; review the consolidated report', ['IA'])
node('d3', 'PIO', 1120, 'dec', 'Concern cleared?')
node('n5', 'PL', 1120, 'auto', 'Triage: status flags, prioritised queue with reasons, decision-ready context', ['TR', 'SIC'])
node('e1', 'PIO', 1262, 'end', 'Reject, or escalate to integrity, legal or compliance owners')
node('n6', 'EO', 1360, 'human', 'Assign the handling editor: expertise, capacity, COI (manual, recommended or rule)', ['TR', 'OI'])
node('d4', 'ED', 1360, 'dec', 'Editor accepts the assignment?')
node('d5', 'ED', 1525, 'dec', 'Initial decision')
node('e2', 'EO', 1525, 'end', 'Desk reject: decision sent, tasks closed')
node('t1', 'RJ', 1525, 'auto', 'Suggest plausible ACS journals from Author intent and fit', ['TR', 'GR'])
node('d6', 'RJ', 1680, 'dec', 'Author accepts the transfer offer?')
node('e3', 'RV', 1680, 'end', 'Author withdraws the manuscript')
node('t3', 'RJ', 1840, 'human', 'Receiving editor takes over; record, history and reviews carried', ['SIC', 'TR'])
node('n7', 'ED', 1680, 'human', 'Compare ranked, explained candidates; select primary and alternate reviewers', ['RD', 'IA'])
node('n9', 'PL', 1880, 'auto', 'Invite reviewers, track status, apply deadlines and reminders', ['WC'])
node('d7', 'RV', 1880, 'dec', 'Reviewer accepts?')
node('r1', 'RV', 2045, 'human', 'Review in the workspace; report with confidential comments kept separate', ['CW'])
node('n10', 'PL', 2045, 'auto', 'Count completed reviews; chase overdue work', ['WC', 'OI'])
node('n11', 'ED', 2215, 'human', 'Weigh reports and evidence in one place; consult if needed', ['CW'])
node('a7', 'PL', 2215, 'auto', 'Reassess only what changed; link the new version', ['GR', 'SIC'])
node('d8', 'ED', 2380, 'dec', 'Editorial decision')
node('a6', 'AU', 2380, 'human', 'Read feedback, respond and submit the revision', ['CW'])
node('e4', 'RV', 2380, 'end', 'Reject: decision sent, record kept')
node('n12', 'PL', 2545, 'auto', 'Send the decision from templates; close tasks and reminders', ['WC', 'CW'])
node('n13', 'PL', 2670, 'auto', 'Hand content, metadata, identifiers and history to production', ['SIC', 'WC'])
node('e5', 'PL', 2795, 'end', 'Production and publication', col=GREEN)
node('p2', 'PIO', 2795, 'human', 'Post-publication review: corrections, retraction, expression of concern', ['IA'])
FOOT = 2885
H = FOOT + 190

# ---------------- edges ----------------
edges = []
E = lambda *a, **k: edges.append((a, k))
E(P('s0', 'b'), P('n1', 't'))
E(P('n1', 'r'), P('n2', 'l'))
E(P('n2', 'b', 0, 12), P('d1', 't'))
E(P('d1', 'b'), P('m1', 't', 0, 6))
E(P('m1', 'b', 0, 4), P('n4', 't'))
E(P('n4', 'b', 0, 12), P('d2', 't'))
E(P('d2', 'b'), P('n5', 't'))
E(P('n5', 'b', 0, 12), (CX['PL'], 1360 - 0), P('n6', 'l'))
E(P('n6', 'r'), P('d4', 'l'))
E(P('d4', 'b'), P('d5', 't'))
E(P('d5', 'b'), P('n7', 't'))
E(P('n7', 'l'), (CX['PL'], 1680), P('n9', 't'))
E(P('n9', 'r'), P('d7', 'l'))
E(P('d7', 'b'), P('r1', 't', 0, -2))
E(P('r1', 'l'), P('n10', 'r'))
E(P('n10', 'b', 0, 12), (CX['PL'], 2130), (CX['ED'], 2130), P('n11', 't'))
E(P('n11', 'b', 0, 12), P('d8', 't'))
E(P('d8', 'b'), (CX['ED'], 2470), (CX['PL'], 2470), P('n12', 't'))
E(P('n12', 'b', 0, 12), P('n13', 't'))
E(P('n13', 'b', 0, 12), P('e5', 't', 0, 8))
# alternates
E(P('d1', 'l'), P('a1', 'r'), col='A1')
E(P('a1', 't'), P('n1', 'b', 0, 12), col='A1')
E(P('d2', 'r'), P('p1', 'l'), col='A2')
E(P('p1', 'b', 0, 12), P('d3', 't'), col='A2')
E(P('d3', 'l'), P('n5', 'r'), col='A2')
E(P('d3', 'b'), P('e1', 't', 0, 8), col='A2')
E(P('d5', 'l'), P('e2', 'r'), col='END')
E(P('d5', 'r'), P('t1', 'l'), col='A3')
E(P('t1', 'b', 0, 12), P('d6', 't'), col='A3')
E(P('d6', 'b'), P('t3', 't'), col='A3')
E(P('d6', 'l'), P('e3', 'r'), col='A3')
RM = CX['RJ'] + 110
LOOPY = 1035
E(P('t3', 'r'), (RM, 1840), (RM, LOOPY), (CX['PL'] + 62, LOOPY), P('n5', 't', 62, 0), col='A3', dash='9 6')
E(P('d4', 't'), (CX['ED'], 1255), (CX['EO'] + 50, 1255), P('n6', 't', 50, 0), col='A4')
E(P('d7', 't'), (CX['RV'], 1790), (CX['PL'] + 62, 1790), P('n9', 't', 62, 0), col='A5')
E(P('d8', 'l'), P('a6', 'r'), col='A6')
E(P('a6', 't'), (CX['AU'], 2215), P('a7', 'l'), col='A6')
E(P('a7', 'r'), P('n11', 'l'), col='A6')
E(P('d8', 'r'), P('e4', 'l'), col='END')
E(P('e5', 'r'), P('p2', 'l'), col='A7', dash='9 6')

# ---------------- canvas ----------------
MK = [('p', PRI), ('END', END)] + list(ALT.items())
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">',
       markers(MK), f'<rect width="{W}" height="{H}" fill="#fff"/>']
out.append(f'<text x="{LX0}" y="46" font-size="30" font-weight="800" fill="{INK}">UEP Overall Workflow: TO-BE End-to-End Flowchart</text>')
out.append(f'<text x="{LX0}" y="76" font-size="17" fill="{MUT}">From preparation to publication across the 8 UEP modules, by persona. '
           'Dark arrows are the primary path; coloured arrows A1 to A7 are the alternate paths.</text>')
# legend row 1: shapes
lx, ly = LX0, 98
def leg(x, w, draw, t):
    out.append(draw); out.append(f'<text x="{x+w+10}" y="{ly+22}" font-size="14" font-weight="600" fill="{INK}">{t}</text>')
leg(lx, 40, f'<rect x="{lx}" y="{ly+6}" width="40" height="24" rx="6" fill="#fff" stroke="{HUMAN}" stroke-width="2.4"/>', 'Human step')
lx += 150
leg(lx, 40, f'<rect x="{lx}" y="{ly+6}" width="40" height="24" rx="6" fill="#fff" stroke="{AUTO}" stroke-width="2.4"/>', 'Automated step')
lx += 180
leg(lx, 34, f'<path d="M{lx+17} {ly+4} L{lx+34} {ly+18} L{lx+17} {ly+32} L{lx} {ly+18}Z" fill="#fff" stroke="{DEC}" stroke-width="2"/>', 'Decision')
lx += 125
leg(lx, 40, f'<rect x="{lx}" y="{ly+6}" width="40" height="24" rx="12" fill="{GREEN}"/>', 'Outcome: publish')
lx += 175
leg(lx, 40, f'<rect x="{lx}" y="{ly+6}" width="40" height="24" rx="12" fill="{END}"/>', 'Outcome: reject / withdraw / escalate')
lx += 330
out.append(f'<text x="{lx}" y="{ly+22}" font-size="14" font-weight="700" fill="{MUT}">UEP modules:</text>')
lx += 102
for m in MOD:
    w = len(m) * 8.6 + 14
    out.append(f'<rect x="{lx}" y="{ly+8}" width="{w}" height="20" rx="10" fill="{MOD[m][1]}"/>'
               f'<text x="{lx+w/2}" y="{ly+22.5}" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">{m}</text>')
    lx += w + 5
# legend row 2: paths
lx, ly2 = LX0, 136
out.append(f'<path d="M{lx} {ly2+18} H{lx+34}" stroke="{PRI}" stroke-width="3" marker-end="url(#p)"/>'
           f'<text x="{lx+44}" y="{ly2+23}" font-size="14" font-weight="700" fill="{PRI}">Primary</text>')
lx += 120
for k, c in ALT.items():
    t = f'{k} {ALTNAME[k]}'
    out.append(f'<path d="M{lx} {ly2+18} H{lx+30}" stroke="{c}" stroke-width="3" marker-end="url(#{k})"/>'
               f'<text x="{lx+38}" y="{ly2+23}" font-size="13.5" font-weight="700" fill="{c}">{esc(t)}</text>')
    lx += 56 + len(t) * 7.2

# lanes
for i, k in enumerate(LANES):
    name, sub, ic, col = PERSONA[k]
    x = LX0 + LW * i
    out.append(f'<rect x="{x+3}" y="{TOP-60}" width="{LW-6}" height="{FOOT-TOP+40}" rx="14" fill="{col}" fill-opacity="{.05 if i % 2 == 0 else .03}" stroke="{col}" stroke-opacity=".35" stroke-width="1.5"/>')
    out.append(f'<rect x="{x+3}" y="{TOP-60}" width="{LW-6}" height="64" rx="14" fill="{col}" fill-opacity=".12"/>')
    out.append(tile(ic, x + 12, TOP - 50, 40, col))
    nm = wrap(name, 17)
    for j, t in enumerate(nm):
        out.append(f'<text x="{x+60}" y="{TOP-32+j*17 - (8 if len(nm) > 1 else 0)}" font-size="15" font-weight="800" fill="{col}">{esc(t)}</text>')
    out.append(f'<text x="{x+60}" y="{TOP-32+len(nm)*17 - (8 if len(nm) > 1 else 0)}" font-size="12" fill="{MUT}">{esc(sub)}</text>')

for pts, k in edges:
    c = k.get('col')
    colr = PRI if not c else (END if c == 'END' else ALT[c])
    d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
    da = f' stroke-dasharray="{k["dash"]}"' if k.get('dash') else ''
    out.append(f'<path d="{d}" fill="none" stroke="{colr}" stroke-width="{3 if not c else 2.6}"{da} stroke-linejoin="round" marker-end="url(#{c or "p"})"/>')
out += o

# branch labels and tags
lab(CX['PL'] - 62, 545, 'No', ALT['A1']); tag(CX['AU'] + 78, 506, 'A1', ALT['A1'])
lab(CX['PL'] + 24, 648, 'Yes', PRI)
lab(CX['PL'] + 22, 1045 - 30, 'No', PRI)
lab((CX['PL'] + CX['PIO']) / 2 + 10, 942, 'Yes', ALT['A2']); tag(CX['PIO'] - 70, 900, 'A2', ALT['A2'])
lab((CX['PL'] + CX['PIO']) / 2 + 20, 1100, 'Yes: release', ALT['A2'])
lab(CX['PIO'] + 26, 1196, 'No', ALT['A2'])
lab(CX['ED'] + 50, 1440, 'Yes', PRI)
lab(CX['ED'] + 60, 1240, 'No: reassign with context', ALT['A4']); tag(CX['EO'] + 22, 1225, 'A4', ALT['A4'])
lab(CX['ED'] + 38, 1606, 'Send to review', PRI)
lab((CX['EO'] + CX['ED']) / 2 + 4, 1470, 'Desk reject', END)
lab((CX['ED'] + CX['RV']) / 2 + 20, 1505, 'Transfer', ALT['A3']); tag(CX['RV'] + 10, 1550, 'A3', ALT['A3'])
lab(CX['RJ'] + 36, 1760, 'Yes', ALT['A3'])
lab((CX['RV'] + CX['RJ']) / 2 + 8, 1660, 'No', ALT['A3'])
lab((CX['ED'] + CX['RV']) / 2 + 30, LOOPY - 18, 'Back to triage at the receiving journal (no re-entry)', ALT['A3'])
lab(CX['RV'] + 40, 1960, 'Yes', PRI)
lab((CX['ED'] + CX['RV']) / 2 + 10, 1772, 'Declines / no response: invite next alternate', ALT['A5']); tag(CX['RV'] + 22, 1820, 'A5', ALT['A5'])
lab(CX['ED'] + 40, 2448, 'Accept', GREEN)
lab((CX['PIO'] + CX['EO']) / 2, 2360, 'Revise', ALT['A6']); tag(CX['AU'] - 70, 2300, 'A6', ALT['A6'])
lab((CX['ED'] + CX['RV']) / 2 + 10, 2360, 'Reject', END)
lab((CX['PL'] + CX['PIO']) / 2 + 4, 2735, 'Concern raised', ALT['A7']); tag((CX['PL'] + CX['PIO']) / 2 + 4, 2850, 'A7', ALT['A7'])
out += labels

# footer bands: SIC spine + OI and WC
fy = FOOT
bands = [('SIC', 'database', 'One manuscript record, end to end', 'Identity, components, versions, provenance and history are reused by every step, kept through revision and transfer, and handed to production.'),
         ('WC', 'workflow', 'Orchestration under every step', 'Tasks start when prerequisites are met; handoffs, deadlines, reminders, exceptions and approved bypasses are tracked and audited.'),
         ('OI', 'chart-line', 'Operational intelligence over the whole flow', 'Analysts see flow, backlog, SLA risk, capacity and the reviewer funnel; signals go to the owner and WC acts on them.')]
bw = (W - 2 * LX0 - 2 * 16) / 3
for k, (m, ic, t, d) in enumerate(bands):
    x = LX0 + k * (bw + 16)
    col = MOD[m][1]
    out.append(f'<rect x="{x}" y="{fy}" width="{bw}" height="160" rx="14" fill="{col}" fill-opacity=".07" stroke="{col}" stroke-width="1.6"/>')
    out.append(modicon(m, x + 16, fy + 16, 44))
    out.append(f'<text x="{x+72}" y="{fy+36}" font-size="13" font-weight="800" letter-spacing="1" fill="{col}">{m} · {esc(MOD[m][0].upper())}</text>')
    out.append(f'<text x="{x+72}" y="{fy+58}" font-size="16" font-weight="800" fill="{INK}">{esc(t)}</text>')
    for j, ln in enumerate(wrap(d, 70)):
        out.append(f'<text x="{x+18}" y="{fy+96+j*21}" font-size="14.5" fill="{INK}">{esc(ln)}</text>')
out.append('</svg>')
open('UEP_TO_BE_Flowchart.svg', 'w').write('\n'.join(out))
print('ok', W, H, len('\n'.join(out)))
