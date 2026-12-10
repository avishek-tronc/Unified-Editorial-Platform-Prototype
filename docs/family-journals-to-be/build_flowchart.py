"""Family Journals TO-BE: end-to-end swimlane flowchart (primary path + alternate paths A1-A4).
Source: Confluence "[DRAFT] MVP Future-State Workflow: Family Journals" (/wiki/x/KACh1).
Writes FJ_TO_BE_Flowchart.svg; render.js makes FJ-TO-BE-Flowchart.png at 2x."""
from lib import *

W = 1600
LANES = ['AU', 'PL', 'ED', 'FE', 'PE', 'RV', 'AE']
LX0, LW = 24, 222
CX = {k: LX0 + LW * i + LW / 2 for i, k in enumerate(LANES)}
TOP = 210                      # lanes start
BW, BH = 196, 88               # process box
DW, DH = 186, 128              # decision diamond
PRI = '#0f172a'
ALT = {'A1': '#B45309', 'A2': '#0F766E', 'A3': '#BE185D', 'A4': END}
o, N = [], {}


def node(id, lane, y, kind, text, q=None):
    """kind: start | end | human | auto | milestone | dec"""
    x = CX[lane]
    if kind == 'dec':
        w, h = DW, DH
        o.append(f'<path d="M{x} {y-h/2} L{x+w/2} {y} L{x} {y+h/2} L{x-w/2} {y}Z" fill="#fff" stroke="{DEC}" stroke-width="2.4"/>')
        lines, fs = wrap(text, 16), 14
    else:
        w, h = BW, BH
        if kind in ('start', 'end'):
            col = START if kind == 'start' else END
            o.append(f'<rect x="{x-w/2}" y="{y-h/2+8}" width="{w}" height="{h-16}" rx="{(h-16)/2}" fill="{col}"/>')
        elif kind == 'milestone':
            o.append(f'<rect x="{x-w/2}" y="{y-h/2+6}" width="{w}" height="{h-12}" rx="10" fill="{INK}"/>')
        else:
            col = HUMAN if kind == 'human' else AUTO
            o.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{col}" stroke-width="2.4"/>')
            o.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="8" height="{h}" rx="4" fill="{col}"/>')
            o.append(f'<circle cx="{x+w/2}" cy="{y-h/2}" r="13" fill="#fff" stroke="{col}" stroke-width="2"/>' + lucide('user-round' if kind == 'human' else 'bot', x + w/2 - 8.5, y - h/2 - 8.5, 17, col, 2.2))
        lines, fs = wrap(text, 19 if kind in ('human', 'auto') else 21), 15
    filled = kind in ('start', 'end', 'milestone')
    tc = '#fff' if filled else INK
    y0 = y - (len(lines) - 1) * (fs + 3) / 2 + fs * .36
    for k, t in enumerate(lines):
        o.append(f'<text x="{x + (0 if kind == "dec" or filled else 3)}" y="{y0 + k*(fs+3)}" text-anchor="middle" font-size="{fs}" '
                 f'font-weight="{700 if filled or kind == "dec" else 600}" fill="{tc}">{esc(t)}</text>')
    if q:
        qx, qy = (x + w/2 - 10, y - h/2 + 18) if kind == 'dec' else (x - w/2 - 2, y - h/2 - 4)
        if kind == 'dec':
            qx, qy = x + w/4 + 12, y - h/4 - 12
        o.append(f'<g><circle cx="{qx}" cy="{qy}" r="13" fill="#F59E0B" stroke="#fff" stroke-width="2"/>'
                 f'<text x="{qx}" y="{qy+4.5}" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">{q}</text></g>')
    hw, hh = w/2, (h/2 if kind == 'dec' else h/2)
    N[id] = dict(x=x, y=y, t=(x, y - hh), b=(x, y + hh), l=(x - hw, y), r=(x + hw, y))


def P(id, side, dx=0, dy=0):
    x, y = N[id][side]
    return (x + dx, y + dy)


def arrow(pts, col=PRI, dash='', sw=2.6, mk=None):
    d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ''
    m = mk or ('p' if col == PRI else {v: k for k, v in ALT.items()}.get(col, 'p'))
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"{da} stroke-linejoin="round" marker-end="url(#{m})"/>')


def lab(x, y, t, col, fs=13):
    w = len(t) * fs * .58 + 18
    o.append(f'<rect x="{x-w/2}" y="{y-fs+1}" width="{w}" height="{fs+10}" rx="{(fs+10)/2}" fill="#fff" stroke="{col}" stroke-width="1.4"/>')
    o.append(f'<text x="{x}" y="{y+3}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{col}">{esc(t)}</text>')


def tag(x, y, t, col):
    o.append(f'<rect x="{x-17}" y="{y-11}" width="34" height="22" rx="6" fill="{col}"/>'
             f'<text x="{x}" y="{y+4.5}" text-anchor="middle" font-size="12.5" font-weight="800" fill="#fff">{t}</text>')


# ---------------- nodes ----------------
node('s0', 'AU', 270, 'start', 'Author has a manuscript to submit')
node('n1', 'AU', 390, 'human', 'Upload to the journal submission page; opt in to family journals')
node('n2', 'PL', 390, 'auto', 'Extract manuscript; run screening: integrity, tech checks, OFAC')
node('d1', 'PL', 535, 'dec', 'Required elements OK?')
node('a1', 'AU', 535, 'human', 'Make the required revisions')
node('n3', 'PL', 680, 'auto', 'Record integrity issues and non-required items')
node('m1', 'PL', 790, 'milestone', 'Manuscript officially Submitted')
node('n4', 'PL', 900, 'auto', 'Assign an editor')
node('d2', 'ED', 1010, 'dec', 'Initial decision: review here?', 'Q1')
node('n6', 'PL', 1010, 'auto', 'Offer to family journals: assign an editor at each', 'Q5')
node('d3', 'FE', 1175, 'dec', 'One or more editors champion it?', 'Q3')
node('d4', 'PE', 1175, 'dec', 'PE provides peer review to entice journals?', 'Q4')
node('e1', 'RV', 1175, 'end', 'Reject / transfer')
node('n5', 'ED', 1330, 'human', 'Editor picks reviewers')
node('n7', 'FE', 1330, 'human', 'Championing editor picks reviewers')
node('n8', 'PE', 1330, 'human', 'PE picks reviewers (verify with AE?)')
BUS = 1420
node('n9', 'PL', 1490, 'auto', 'Invite reviewers')
node('r1', 'RV', 1490, 'human', 'Accept, review and submit report')
node('n10', 'PL', 1610, 'auto', 'Chase reviewers and obtain reports')
node('d5', 'PL', 1755, 'dec', 'Which review track?')
node('n12', 'PE', 1890, 'human', 'PE recommendation (to whom?)', 'Q2')
node('n11', 'AE', 1890, 'human', 'Final decision, all decision types', 'Q1')
node('d6', 'AE', 2040, 'dec', 'Accept or revise?')
node('n13', 'AE', 2190, 'human', 'Revise / accept')
node('e2', 'AE', 2300, 'end', 'Move to publication')
H = 2600

# ---------------- edges ----------------
edges = []
E = lambda *a, **k: edges.append((a, k))
E(P('s0', 'b'), P('n1', 't'))
E(P('n1', 'r'), P('n2', 'l'))
E(P('n2', 'b'), P('d1', 't'))
E(P('d1', 'b'), P('n3', 't'))
E(P('n3', 'b'), P('m1', 't'))
E(P('m1', 'b'), P('n4', 't'))
x2 = CX['ED']
E(P('n4', 'r'), (x2, 900), P('d2', 't'))
E(P('d2', 'b'), P('n5', 't'))
E(P('n5', 'b'), (x2, BUS))
# reviewer bus -> invite
E((CX['PE'], BUS), (CX['PL'], BUS), P('n9', 't'))
E(P('n9', 'r'), P('r1', 'l'))
E(P('r1', 'b'), (CX['RV'], 1610), P('n10', 'r'))
E(P('n10', 'b'), P('d5', 't'))
# editor-picked track straight to AE
E(P('d5', 'r'), (CX['AE'], 1755), P('n11', 't'))
E(P('n11', 'b'), P('d6', 't'))
E(P('d6', 'b'), P('n13', 't'))
E(P('n13', 'b'), P('e2', 't', 0, 8))
# ---- alternates ----
A1 = ALT['A1']
E(P('d1', 'l'), P('a1', 'r'), col=A1)
E(P('a1', 't'), P('n1', 'b'), col=A1)
A2 = ALT['A2']
E(P('d2', 'l'), P('n6', 'r'), col=A2)
E(P('n6', 'b'), (CX['PL'], 1095), (CX['FE'] - 120, 1095), (CX['FE'] - 120, 1175), P('d3', 'l'), col=A2, hop=True)
E(P('d3', 'b'), P('n7', 't'), col=A2)
E(P('n7', 'b'), (CX['FE'], BUS), col=A2)
A3 = ALT['A3']
E(P('d3', 'r'), P('d4', 'l'), col=A3)
E(P('d4', 'b'), P('n8', 't'), col=A3)
E(P('n8', 'b'), (CX['PE'], BUS), col=A3)
E(P('d4', 'r'), P('e1', 'l'), col=A3)
E(P('d5', 'b'), (CX['PL'], 1890), P('n12', 'l'), col=A3)
E(P('n12', 'r'), P('n11', 'l'), col=A3)
A4 = ALT['A4']
LOOPX = CX['AU'] - 80
E(P('d6', 'l'), (LOOPX, 2040), (LOOPX, 1010), P('n6', 'l'), col=A4, dash='9 6')

# ---------------- canvas ----------------
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">',
       markers([('p', PRI)] + [(k, c) for k, c in ALT.items()]), f'<rect width="{W}" height="{H}" fill="#fff"/>']
out.append(f'<text x="{LX0}" y="46" font-size="30" font-weight="800" fill="{INK}">Family Journals MVP: TO-BE End-to-End Flowchart</text>')
out.append(f'<text x="{LX0}" y="76" font-size="17" fill="{MUT}">From upload to publication, by persona. Dark arrows are the primary path; coloured arrows A1 to A4 are the alternate paths.</text>')
# legend
lx, ly = LX0, 104
def leg(x, w, draw, t):
    out.append(draw); out.append(f'<text x="{x+w+10}" y="{ly+22}" font-size="14" font-weight="600" fill="{INK}">{t}</text>')
leg(lx, 40, f'<rect x="{lx}" y="{ly+6}" width="40" height="24" rx="6" fill="#fff" stroke="{HUMAN}" stroke-width="2.4"/>', 'Human step')
lx += 150
leg(lx, 40, f'<rect x="{lx}" y="{ly+6}" width="40" height="24" rx="6" fill="#fff" stroke="{AUTO}" stroke-width="2.4"/>', 'Automated step')
lx += 180
leg(lx, 34, f'<path d="M{lx+17} {ly+4} L{lx+34} {ly+18} L{lx+17} {ly+32} L{lx} {ly+18}Z" fill="#fff" stroke="{DEC}" stroke-width="2"/>', 'Decision')
lx += 130
leg(lx, 40, f'<rect x="{lx}" y="{ly+6}" width="40" height="24" rx="12" fill="{END}"/>', 'Endpoint')
lx += 130
leg(lx, 26, f'<circle cx="{lx+13}" cy="{ly+18}" r="12" fill="#F59E0B"/><text x="{lx+13}" y="{ly+22}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">Q</text>', 'Open question')
lx += 150
for k, (t, c) in enumerate([('Primary', PRI), ('A1', ALT['A1']), ('A2', ALT['A2']), ('A3', ALT['A3']), ('A4', ALT['A4'])]):
    x = lx + [0, 130, 225, 320, 415][k]
    out.append(f'<path d="M{x} {ly+18} H{x+34}" stroke="{c}" stroke-width="3" {"stroke-dasharray=\"7 5\"" if t == "A4" else ""} marker-end="url(#{"p" if t == "Primary" else t})"/>')
    out.append(f'<text x="{x+44}" y="{ly+23}" font-size="14" font-weight="700" fill="{c}">{t}</text>')

# lanes
for i, k in enumerate(LANES):
    name, sub, ic, col = PERSONA[k]
    x = LX0 + LW * i
    out.append(f'<rect x="{x+3}" y="{TOP-60}" width="{LW-6}" height="{H-TOP+40}" rx="14" fill="{col}" fill-opacity="{.05 if i % 2 == 0 else .03}" stroke="{col}" stroke-opacity=".35" stroke-width="1.5"/>')
    out.append(f'<rect x="{x+3}" y="{TOP-60}" width="{LW-6}" height="64" rx="14" fill="{col}" fill-opacity=".12"/>')
    out.append(tile(ic, x + 12, TOP - 50, 40, col))
    nm = wrap(name, 15)
    for j, t in enumerate(nm):
        out.append(f'<text x="{x+60}" y="{TOP-32+j*17 - (8 if len(nm) > 1 else 0)}" font-size="15" font-weight="800" fill="{col}">{esc(t)}</text>')
    out.append(f'<text x="{x+60}" y="{TOP-32+len(nm)*17 - (8 if len(nm) > 1 else 0)}" font-size="12" fill="{MUT}">{esc(sub)}</text>')

# edges (drawn under nodes)
for pts, k in edges:
    col = k.get('col', PRI)
    d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
    da = f' stroke-dasharray="{k["dash"]}"' if k.get('dash') else ''
    m = 'p' if col == PRI else {v: kk for kk, v in ALT.items()}[col]
    out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{3 if col == PRI else 2.6}"{da} stroke-linejoin="round" marker-end="url(#{m})"/>')
# hop where the A2 line crosses the editor's Yes line
out.append(f'<rect x="{CX["ED"]-6}" y="1086" width="12" height="18" fill="#fff"/>'
           f'<path d="M{CX["ED"]-8} 1095 A8 8 0 0 1 {CX["ED"]+8} 1095" fill="none" stroke="{A2}" stroke-width="2.6"/>'
           f'<path d="M{CX["ED"]} 1078 V1112" stroke="{PRI}" stroke-width="3"/>')
# bus dot
out.append(f'<circle cx="{CX["PL"]}" cy="{BUS}" r="0"/>')
NO = len(o)
out += o
# branch labels and path tags
lab(CX['PL'] - 50, 512, 'No', A1); tag(CX['AU'] + 70, 470, 'A1', A1)
lab(CX['PL'] + 20, 618, 'Yes', PRI)
lab(CX['ED'] + 2, 1240, 'Yes: review here', PRI)
lab((CX['PL'] + CX['ED']) / 2 + 18, 975, 'No', A2); tag(CX['PL'] + 20, 1060, 'A2', A2)
lab(CX['FE'] + 52, 1262, 'Yes', A2)
lab((CX['FE'] + CX['PE']) / 2, 1155, 'No one', A3); tag((CX['FE'] + CX['PE']) / 2, 1200, 'A3', A3)
lab(CX['PE'] + 34, 1262, 'Yes', A3)
lab((CX['PE'] + CX['RV']) / 2, 1155, 'No', A3)
lab(CX['ED'] + 20, 1735, 'Editor-picked', PRI)
lab(CX['PL'] + 56, 1858, 'PE-picked', A3)
lab(CX['AE'] + 40, 2122, 'Yes', PRI)
lab(CX['AU'] + 150, 2020, 'No: reject, transfer or major revision', A4); tag(LOOPX + 26, 1500, 'A4', A4)
o2 = []
# open questions footer
qs = [('Q1', 'Does the two-tier EE / AE decision tree continue?'),
      ('Q2', 'Who receives the PE recommendation, and should the PE verify reviewers with the AE?'),
      ('Q3', 'How are several interested editors handled?'),
      ('Q4', 'Which path applies if no journal wants the paper (PE review vs reject / transfer)?'),
      ('Q5', 'Are family editors asked in priority order, and how long does each have (48 hours?)')]
fy = 2400
out_q = [f'<rect x="{LX0}" y="{fy}" width="{W-2*LX0}" height="{H-fy-24}" rx="14" fill="#FFFBEB" stroke="#F59E0B" stroke-width="1.6"/>',
         f'<text x="{LX0+20}" y="{fy+32}" font-size="16" font-weight="800" letter-spacing="1" fill="#B45309">OPEN QUESTIONS IN THE DRAFT</text>']
for k, (q, t) in enumerate(qs):
    x = LX0 + 20 + (k % 2) * 770
    y = fy + 66 + (k // 2) * 40
    out_q.append(f'<circle cx="{x+13}" cy="{y-5}" r="13" fill="#F59E0B"/><text x="{x+13}" y="{y-0.5}" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">{q}</text>')
    out_q.append(f'<text x="{x+34}" y="{y}" font-size="15" fill="{INK}">{esc(t)}</text>')
out += o[NO:] + out_q
out.append('</svg>')
open('FJ_TO_BE_Flowchart.svg', 'w').write('\n'.join(out))
print('ok', len('\n'.join(out)))
