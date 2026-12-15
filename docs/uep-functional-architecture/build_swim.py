"""Figure UEP-FA-2: UEP end-to-end swimlane, colour-coded by flow (TR Figure 2 style, all modules).
python3 build_swim.py && node render.js UEP_FA2_Swimlane.svg UEP-FA2-Swimlane-Flow.png W H"""
from lib import lucide, modicon, esc, wrap, FONT
from content import MOD, PERSONA

LANES = [('AU', 'Author'), ('PL', 'UEP Platform'), ('PIO', 'Publishing Integrity Office'),
         ('EO', 'Editorial Office / Administrator'), ('ED', 'Handling Editor'), ('RV', 'Reviewer'),
         ('RJ', 'Receiving Journal Editor'), ('PR', 'Production')]
TOP, LH, LABW = 96, 136, 262
BW, BH, DW, DH = 172, 88, 58, 44
cx = lambda c: 350 + c * 188
cy = lambda l: TOP + l * LH + LH / 2
NCOL = 15
W = int(cx(NCOL - 1) + BW / 2 + 30)

FLOW = {  # kind -> colour, dash, legend
    'happy': ('#16A34A', '', 'Happy path (submit, review, accept)'),
    'hold': ('#B45309', '', 'Integrity hold (PIO)'),
    'transfer': ('#2563EB', '', 'Transfer to another ACS journal'),
    'rev': ('#0891B2', '9 6', 'Correction / revision loop'),
    'exc': ('#DC2626', '9 6', 'Exception handling'),
    'repl': ('#7C3AED', '9 6', 'Reviewer replenishment'),
    'cfg': ('#64748B', '3 6', 'Configuration applies'),
    'end': ('#DC2626', '', 'Rejected / closed'),
}

# id: (lane, col, type, text, ucs, modules)
N = {
    'cfg': (3, 0, 'box', 'Configure journals, rules, checks & roles', [1, 26, 50, 61, 94], ['GR', 'IA', 'TR', 'RD', 'WC']),
    'prep': (0, 0, 'box', 'Prepare with applicable guidance', [2, 3, 78], ['GR', 'CW']),
    'rdy': (1, 1, 'box', 'Readiness checks & explained findings', [4, 5, 6], ['GR']),
    'q1': (1, 2, 'dia', 'Ready?', [], []),
    'fix': (0, 2, 'box', 'Fix flagged items only, reuse data', [7, 8], ['GR', 'CW']),
    'rec': (1, 3, 'box', 'Create one persistent manuscript record', [13, 14, 15], ['SIC']),
    'scr': (1, 4, 'box', 'Integrity screening', [31, 34, 35, 37, 39], ['IA']),
    'q2': (1, 5, 'dia', 'Concern?', [], []),
    'pio': (2, 5, 'box', 'Quarantine & PIO review of integrity report', [41, 43, 44], ['IA']),
    'esc': (2, 4, 'pill', 'Reject / escalate', [47], ['IA']),
    'tri': (1, 6, 'box', 'Prioritized queue & decision context', [51, 52, 53], ['TR']),
    'asg': (3, 7, 'box', 'Recommend & assign Handling Editor', [54, 39, 118], ['TR', 'IA', 'OI']),
    'q3': (4, 8, 'dia', 'Initial decision', [], []),
    'desk': (4, 7, 'pill', 'Desk reject', [107], ['WC']),
    'xfer': (6, 8, 'box', 'Receiving editor takes over, same record', [56, 57, 58, 20], ['TR', 'SIC']),
    'disc': (1, 9, 'box', 'Discover, verify & rank reviewers', [63, 67, 70], ['RD']),
    'sel': (4, 10, 'box', 'Select primary & alternate reviewers', [71, 72], ['RD']),
    'inv': (1, 11, 'box', 'Invite; deadlines & reminders', [102, 103], ['WC']),
    'rev': (5, 11, 'box', 'Review & report in the workspace', [77, 86, 87], ['CW']),
    'exc': (3, 9, 'box', 'Handle exception: correct or reassign', [109, 110, 55], ['WC', 'TR']),
    'dec': (4, 12, 'box', 'Weigh reports & evidence; decide', [83, 84], ['CW']),
    'send': (1, 12, 'box', 'Send decision & close tasks', [104, 107], ['WC']),
    'q4': (1, 13, 'dia', 'Outcome?', [], []),
    'revi': (0, 13, 'box', 'Respond & submit revision', [90, 105, 18], ['CW', 'WC', 'SIC']),
    'rej': (4, 13, 'pill', 'Rejected', [], []),
    'hand': (1, 14, 'box', 'Hand off to production', [108, 21], ['WC', 'SIC']),
    'pub': (7, 14, 'pill', 'Published', [], []),
}
PILL = {'esc': '#B45309', 'desk': '#64748B', 'rej': '#64748B', 'pub': '#16A34A'}


def geom(k):
    l, c, t = N[k][:3]
    x, y = cx(c), cy(l)
    hw, hh = (DW, DH) if t == 'dia' else (BW / 2, BH / 2)
    return x, y, hw, hh


def A(k, side, d=0):
    x, y, hw, hh = geom(k)
    return {'L': (x - hw, y + d), 'R': (x + hw, y + d), 'T': (x + d, y - hh), 'B': (x + d, y + hh)}[side]


lines, labels = [], []


def E(kind, pts, lab=None, lp=None, anchor='middle'):
    c, dash, _ = FLOW[kind]
    d = 'M' + ' L'.join(f'{x:.0f} {y:.0f}' for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ''
    lines.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="3"{da} stroke-linejoin="round" marker-end="url(#m_{kind})"/>')
    if lab:
        x, y = lp
        labels.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="16" font-weight="700" fill="{c}" '
                      f'stroke="#fff" stroke-width="5" paint-order="stroke">{esc(lab)}</text>')


G = 94  # half column gap
E('happy', [A('prep', 'R'), (cx(1) - 22, cy(0)), A('rdy', 'T', -22)])
E('cfg', [A('cfg', 'T'), (cx(0), cy(1)), A('rdy', 'L')], 'Rules apply', (cx(0) + 8, cy(2) - 6), 'start')
E('happy', [A('rdy', 'R'), A('q1', 'L')])
E('rev', [A('q1', 'T'), A('fix', 'B')], 'Not ready', (cx(2) + 10, cy(0) + 70), 'start')
E('rev', [A('fix', 'L'), (cx(1) + 22, cy(0)), A('rdy', 'T', 22)])
E('happy', [A('q1', 'R'), A('rec', 'L')], 'Ready', (cx(2) + 30, cy(1) - 28), 'start')
E('happy', [A('rec', 'R'), A('scr', 'L')])
E('happy', [A('scr', 'R'), A('q2', 'L')])
E('hold', [A('q2', 'B'), A('pio', 'T')], 'Concern', (cx(5) - 8, cy(1) + 72), 'end')
E('hold', [A('pio', 'L'), A('esc', 'R')])
E('happy', [A('q2', 'R'), A('tri', 'L')], 'Clear', (cx(5) + 30, cy(1) - 28), 'start')
E('hold', [A('pio', 'R'), (cx(6) - 24, cy(2)), A('tri', 'B', -24)], 'Release', (cx(6) - 30, cy(2) - 12), 'end')
E('happy', [A('tri', 'R'), (cx(7), cy(1)), A('asg', 'T')])
E('happy', [A('asg', 'R'), (cx(8), cy(3)), A('q3', 'T')])
E('end', [A('q3', 'L'), A('desk', 'R')])
E('transfer', [A('q3', 'B'), A('xfer', 'T')], 'Transfer', (cx(8) + 10, cy(5)), 'start')
E('transfer', [A('xfer', 'L'), (cx(6) + 24, cy(6)), A('tri', 'B', 24)], 'Triage at destination', (cx(6) + 34, cy(6) + 24), 'start')
E('happy', [A('q3', 'R'), (cx(8) + G, cy(4)), (cx(8) + G, cy(1)), A('disc', 'L')], 'Send to review', (cx(8) + G - 6, cy(4) + 26), 'start')
E('happy', [A('disc', 'R'), (cx(10), cy(1)), A('sel', 'T')])
E('happy', [A('sel', 'R'), (cx(10) + G, cy(4)), (cx(10) + G, cy(1)), A('inv', 'L')])
E('happy', [A('inv', 'B'), A('rev', 'T')])
E('repl', [A('rev', 'R', -20), (cx(11) + G, cy(5) - 20), (cx(11) + G, cy(1) + 14), A('inv', 'R', 14)],
  'Declined / no response', (cx(11) + G + 8, cy(2) + 4), 'start')
E('happy', [A('rev', 'R', 18), (cx(12), cy(5) + 18), A('dec', 'B')])
E('exc', [A('inv', 'B', -48), (cx(11) - 48, cy(3)), A('exc', 'R')], 'Overdue / blocked', (cx(11) - 56, cy(3) - 12), 'end')
E('exc', [A('exc', 'L', 22), A('asg', 'R', 22)], 'Reassign / correct', (cx(8) + 2, cy(3) + 46))
E('happy', [A('dec', 'T'), A('send', 'B')])
E('happy', [A('send', 'R'), A('q4', 'L')])
E('rev', [A('q4', 'T'), A('revi', 'B')], 'Revise', (cx(13) + 10, cy(0) + 76), 'start')
E('rev', [A('revi', 'L'), (cx(11) + 30, cy(0)), A('inv', 'T', 30)], 'Re-review if needed', (cx(12) - 10, cy(0) - 12))
E('end', [A('q4', 'B'), A('rej', 'T')], 'Reject', (cx(13) + 10, cy(3) - 30), 'start')
E('happy', [A('q4', 'R'), A('hand', 'L')], 'Accept', (cx(13) + 30, cy(1) - 28), 'start')
E('happy', [A('hand', 'B'), A('pub', 'T')])

o = []
H = int(TOP + len(LANES) * LH + 150)
# legend
lx = 20
for k in ['happy', 'hold', 'transfer', 'rev', 'exc', 'repl', 'cfg']:
    c, dash, t = FLOW[k]
    da = f' stroke-dasharray="{dash}"' if dash else ''
    o.append(f'<line x1="{lx}" y1="34" x2="{lx+44}" y2="34" stroke="{c}" stroke-width="4"{da}/>')
    o.append(f'<text x="{lx+54}" y="40" font-size="18" font-weight="700" fill="#0f172a">{t}</text>')
    lx += 54 + len(t) * 9.6 + 34
o.append(f'<text x="20" y="74" font-size="16" fill="#475569">Badges = UEP-UC numbers (All Modules page). Coloured chips = UEP modules supporting the step. '
         f'Grey pills = closed outcomes, green pill = success outcome.</text>')

# lanes
for i, (k, name) in enumerate(LANES):
    y = TOP + i * LH
    o.append(f'<rect x="0" y="{y}" width="{W}" height="{LH}" fill="{"#f1f7fb" if i % 2 else "#fff"}"/>')
    o.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#dbe3ea" stroke-width="1.5"/>')
    col, ic = PERSONA[k][3], PERSONA[k][2]
    o.append(f'<circle cx="38" cy="{y+LH/2}" r="22" fill="{col}"/>' + lucide(ic, 26, y + LH / 2 - 12, 24))
    ls = wrap(name, 17)
    for j, l in enumerate(ls):
        o.append(f'<text x="72" y="{y+LH/2+7+j*23-(len(ls)-1)*11.5}" font-size="19" font-weight="700" fill="#0f172a">{esc(l)}</text>')
o.append(f'<line x1="{LABW}" y1="{TOP}" x2="{LABW}" y2="{TOP+len(LANES)*LH}" stroke="#cbd5e1" stroke-width="3"/>')

o += lines

# nodes
for k, (l, c, t, text, ucs, mods) in N.items():
    x, y, hw, hh = geom(k)
    if t == 'dia':
        o.append(f'<path d="M{x} {y-hh} L{x+hw} {y} L{x} {y+hh} L{x-hw} {y} Z" fill="#fff" stroke="#334155" stroke-width="2.5"/>')
        ls = wrap(text, 9)
        for j, s in enumerate(ls):
            o.append(f'<text x="{x}" y="{y+6+j*19-(len(ls)-1)*9.5}" text-anchor="middle" font-size="16.5" font-weight="700" fill="#0f172a">{esc(s)}</text>')
        continue
    if t == 'pill':
        o.append(f'<rect x="{x-hw}" y="{y-hh+8}" width="{2*hw}" height="{2*hh-16}" rx="{hh-8}" fill="{PILL[k]}"/>')
        ls = wrap(text, 14)
        for j, s in enumerate(ls):
            o.append(f'<text x="{x}" y="{y+6+j*20-(len(ls)-1)*10}" text-anchor="middle" font-size="17" font-weight="700" fill="#fff">{esc(s)}</text>')
    else:
        o.append(f'<rect x="{x-hw}" y="{y-hh}" width="{2*hw}" height="{2*hh}" rx="10" fill="#fff" stroke="#334155" stroke-width="2.2"/>')
        ls = wrap(text, 20)
        for j, s in enumerate(ls):
            o.append(f'<text x="{x}" y="{y+2+j*19.5-(len(ls)-1)*9.75}" text-anchor="middle" font-size="16" fill="#0f172a">{esc(s)}</text>')
    if ucs:
        b = 'UC ' + '·'.join(map(str, ucs))
        bw = 14 + len(b) * 8.2
        o.append(f'<rect x="{x+hw-bw+10}" y="{y-hh-13}" width="{bw}" height="24" rx="12" fill="#12445C"/>')
        o.append(f'<text x="{x+hw-bw/2+10}" y="{y-hh+4}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#fff">{b}</text>')
    mx = x - hw + 6
    for m in mods:
        mw = 12 + len(m) * 9
        o.append(f'<rect x="{mx}" y="{y+hh-11}" width="{mw}" height="21" rx="5" fill="{MOD[m][1]}"/>')
        o.append(f'<text x="{mx+mw/2}" y="{y+hh+4}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">{m}</text>')
        mx += mw + 4

o += labels

# cross-cutting band
by = TOP + len(LANES) * LH + 18
band = [('SIC', 'One manuscript record and lifecycle history behind every step', 'UC 15-16, 20-21'),
        ('IA', 'Re-screen on change; post-publication review', 'UC 31, 48'),
        ('WC', 'Orchestration, handoffs, exception detection', 'UC 97-101, 109'),
        ('OI', 'Analyst: flow, capacity, reviewer funnel, automation evidence', 'UC 113-126')]
o.append(f'<text x="20" y="{by+22}" font-size="17" font-weight="700" fill="#0f172a">Across all steps</text>')
bx0, bx1 = LABW + 10, W - 20
bw = (bx1 - bx0 - 3 * 14) / 4
for i, (m, t, u) in enumerate(band):
    x = bx0 + i * (bw + 14)
    col = MOD[m][1]
    o.append(f'<rect x="{x}" y="{by}" width="{bw}" height="100" rx="12" fill="{col}" fill-opacity=".08" stroke="{col}" stroke-width="2"/>')
    o.append(modicon(m, x + 14, by + 22, 56))
    ls = wrap(t, 44)
    for j, s in enumerate(ls):
        o.append(f'<text x="{x+84}" y="{by+38+j*22}" font-size="17" fill="#0f172a">{esc(s)}</text>')
    o.append(f'<text x="{x+84}" y="{by+38+len(ls)*22+2}" font-size="15" font-weight="700" fill="{col}">{m} · {u}</text>')
H = by + 120

defs = '<defs>' + ''.join(
    f'<marker id="m_{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
    f'<path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for k, (c, _, _) in FLOW.items()) + '</defs>'
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">'
       f'{defs}<rect width="{W}" height="{H}" fill="#fff"/>' + ''.join(o) + '</svg>')
open('UEP_FA2_Swimlane.svg', 'w').write(svg)
print(W, H)
