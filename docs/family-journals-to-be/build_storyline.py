"""Family Journals TO-BE: high-level end-to-end storyline across all personas, as an ANIMATED SVG
(CSS keyframes + SMIL only, no JS, so it plays when Confluence shows the attachment as an image).
Writes FJ_TO_BE_Storyline_animated.svg; render.js makes a static PNG of the first frame."""
from lib import *

W, H = 1600, 1080
T = 16.0                                   # animation cycle, seconds
CW, CH, GAP, X0 = 344, 236, 34, 40
R1, R2 = 236, 718                          # card tops
cx = lambda i: X0 + i * (CW + GAP)         # card left, column i
NAVY, TEAL, AMB, PINK, RED = '#1e3a8a', '#0F766E', '#B45309', '#BE185D', END

# chapter: (no, title, personas, modules, text lines, column, row, accent)
CH_ = [
    (1, 'Submit once', ['AU'], ['GR'], ['Author uploads to the journal\'s', 'submission page and opts in to be', 'considered by family journals.'], 0, 0, NAVY),
    (2, 'Screen and record', ['PL'], ['SIC', 'IA'], ['Manuscript extracted; integrity, tech', 'and OFAC checks run; issues logged.', 'Manuscript is officially Submitted.'], 1, 0, NAVY),
    (3, 'Assign and decide', ['PL', 'ED'], ['TR'], ['An editor is assigned automatically', 'and decides: review here, or offer', 'the paper to family journals.'], 2, 0, NAVY),
    (4, 'Find the right home', ['PL', 'FE'], ['TR'], ['An editor at each family journal', 'sees the paper (time-boxed);', 'one or more champion it.'], 3, 0, TEAL),
    (5, 'Pick reviewers', ['ED', 'FE'], ['RD'], ['The original or championing editor', 'picks reviewers. One track per', 'manuscript: editor or PE.'], 3, 1, NAVY),
    (6, 'Invite and chase', ['PL', 'RV'], ['WC'], ['Platform invites reviewers, chases', 'them and collects the reports;', 'reviewers review and report.'], 2, 1, NAVY),
    (7, 'Decide', ['AE', 'PE'], ['CW'], ['The AE makes the final decision.', 'On the PE track, the PE first', 'sends a recommendation.'], 1, 1, NAVY),
    (8, 'Publish', ['AE', 'AU'], ['OI'], ['Accept or revise, then the paper', 'moves to publication, retained', 'in the ACS portfolio.'], 0, 1, NAVY),
]
MODNAME = {'GR': 'Guided Readiness', 'SIC': 'Submission', 'IA': 'Integrity Assur.', 'TR': 'Triage and Routing',
           'RD': 'Reviewer Discovery', 'WC': 'Workflow Coord.', 'CW': 'Contextual Workspaces', 'OI': 'Operational Intel.'}
CEN = {c[0]: (cx(c[5]) + CW / 2, (R1 if c[6] == 0 else R2) + CH / 2) for c in CH_}
# token stops: right end of each card's header band (keeps the body text readable)
ST = {c[0]: (cx(c[5]) + CW - 34, (R1 if c[6] == 0 else R2) + 28) for c in CH_}

o = []
css = ['text{font-family:' + FONT + '}',
       '.ants{stroke-dasharray:10 12;animation:ants 1.2s linear infinite}',
       '@keyframes ants{to{stroke-dashoffset:-22}}',
       '.pulse{animation:pulse 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}',
       '@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.08)}}']

# ---------------- token timing (primary path pauses at every card except 4) ----------------
def plen(pts):
    return [0] + [sum(abs(pts[i+1][0]-pts[i][0]) + abs(pts[i+1][1]-pts[i][1]) for i in range(k)) for k in range(1, len(pts))]

BYX = ST[3][0]                                # review-here bypass drops from card 3
BYY = R1 + CH + 196                            # runs just above row 2
C5X = ST[5][0]                                 # lands on card 5's stop
prim = [ST[1], ST[2], ST[3], (BYX, BYY), (C5X, BYY), ST[5], ST[6], ST[7], ST[8]]
stops_p = {1: 0, 2: 1, 3: 2, 5: 5, 6: 6, 7: 7, 8: 8}     # card -> index in prim
GUT = cx(3) + CW + 28
fam = [ST[3], ST[4], (GUT, ST[4][1]), (GUT, ST[5][1]), ST[5]]
stops_f = {3: 0, 4: 1, 5: 4}


def motion(pts, stops, t0, t1, dwell):
    """keyPoints/keyTimes for animateMotion: travel between stops in [t0,t1] (fractions of T), dwell at each stop."""
    L = plen(pts); tot = L[-1]
    idx = sorted(stops.values())
    travel = (t1 - t0) - dwell * len(idx)
    dist = [L[idx[k+1]] - L[idx[k]] for k in range(len(idx) - 1)]
    kp, kt, t, at = [0.0], [0.0], t0, {}
    if t0 > 0:
        kp.append(0.0); kt.append(t0)
    for k, i in enumerate(idx):
        at[i] = (t, t + dwell)
        kp.append(L[i] / tot); kt.append(min(t + dwell, 1)); t += dwell
        if k < len(dist):
            t += travel * dist[k] / sum(dist)
            kp.append(L[idx[k+1]] / tot); kt.append(t)
    kt[-1] = t1
    if t1 < 1:
        kp.append(1.0); kt.append(1.0)
    # strip the duplicate first point when dwell starts at 0
    pairs = []
    for p, q in zip(kp, kt):
        if pairs and abs(pairs[-1][1] - q) < 1e-9:
            pairs[-1] = (p, q); continue
        pairs.append((p, q))
    path = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
    return path, ';'.join(f'{p:.4f}' for p, _ in pairs), ';'.join(f'{q:.4f}' for _, q in pairs), at


pp, pkp, pkt, pat = motion(prim, stops_p, 0, .96, .085)
fp, fkp, fkt, fat = motion(fam, stops_f, .17, .5, .09)
active = {}
for card, i in stops_p.items():
    active.setdefault(card, []).append(pat[i])
for card, i in stops_f.items():
    if card == 4:
        active.setdefault(card, []).append(fat[i])

for n, spans in active.items():
    kf = ['0%{opacity:0}']
    for a, b in spans:
        a1, b1 = max(a - .005, 0) * 100, min(b + .02, 1) * 100
        kf += [f'{a1:.2f}%{{opacity:0}}', f'{a*100+1:.2f}%{{opacity:1}}', f'{b1-1:.2f}%{{opacity:1}}', f'{b1:.2f}%{{opacity:0}}']
    kf.append('100%{opacity:0}')
    css.append(f'@keyframes hl{n}{{{"".join(kf)}}} .hl{n}{{opacity:0;animation:hl{n} {T}s linear infinite}}')

# ---------------- drawing helpers ----------------
def line(pts, col, w=4, cls='', dash='', mk=''):
    d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
    a = f' class="{cls}"' if cls else ''
    da = f' stroke-dasharray="{dash}"' if dash else ''
    m = f' marker-end="url(#{mk})"' if mk else ''
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{da}{a}{m}/>')


def flow(pts, col, w=4, dash=False, mk=''):
    line(pts, col, w, dash='9 7' if dash else '', mk=mk)
    line(pts, '#fff', w * .45, cls='ants')


def pill(x, y, t, col, fs=14, fill=False):
    w = len(t) * fs * .57 + 24
    o.append(f'<rect x="{x-w/2}" y="{y-fs+2}" width="{w}" height="{fs+12}" rx="{(fs+12)/2}" fill="{col if fill else "#fff"}" stroke="{col}" stroke-width="1.6"/>')
    o.append(f'<text x="{x}" y="{y+5}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{"#fff" if fill else col}">{esc(t)}</text>')


def tag(x, y, t, col):
    o.append(f'<rect x="{x-18}" y="{y-12}" width="36" height="24" rx="7" fill="{col}"/>'
             f'<text x="{x}" y="{y+5}" text-anchor="middle" font-size="13" font-weight="800" fill="#fff">{t}</text>')


def card(n, title, pers, mods, lines, col, row, acc):
    x, y = cx(col), (R1 if row == 0 else R2)
    o.append(f'<rect x="{x-6}" y="{y-6}" width="{CW+12}" height="{CH+12}" rx="22" fill="none" stroke="{acc}" stroke-width="5" class="hl{n}"/>')
    o.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="18" fill="#fff" stroke="{acc}" stroke-width="2"/>')
    o.append(f'<path d="M{x} {y+18} a18 18 0 0 1 18 -18 h{CW-36} a18 18 0 0 1 18 18 v38 h-{CW} z" fill="{acc}"/>')
    o.append(f'<circle cx="{x+30}" cy="{y+28}" r="17" fill="#fff"/><text x="{x+30}" y="{y+34}" text-anchor="middle" font-size="17" font-weight="800" fill="{acc}">{n}</text>')
    o.append(f'<text x="{x+58}" y="{y+35}" font-size="20" font-weight="800" fill="#fff">{esc(title)}</text>')
    # personas
    for k, p in enumerate(pers):
        nm, _, ic, pc = PERSONA[p]
        px = x + 16 + k * 160
        o.append(disc(ic, px + 17, y + 84, 17, pc))
        short = {'Production Editor (PE)': 'PE', 'Associate Editor (AE)': 'AE', 'Family Journal Editors': 'Family editors',
                 'Assigned Editor': 'Editor'}.get(nm, nm)
        o.append(f'<text x="{px+40}" y="{y+90}" font-size="15" font-weight="700" fill="{pc}">{esc(short)}</text>')
    for k, t in enumerate(lines):
        o.append(f'<text x="{x+16}" y="{y+132+k*21}" font-size="15.5" fill="{INK}">{esc(t)}</text>')
    # module logos
    for k, m in enumerate(mods):
        mx = x + 16 + k * 150
        o.append(modicon(m, mx, y + CH - 42, 30))
        o.append(f'<text x="{mx+38}" y="{y+CH-22}" font-size="13" font-weight="700" fill="{INK}">{m}</text>')
        o.append(f'<text x="{mx+44+len(m)*11}" y="{y+CH-22}" font-size="12.5" fill="{MUT}">{esc(MODNAME[m])}</text>')


# ---------------- canvas ----------------
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
o.append('<style>' + ''.join(css) + '</style>')
o.append(markers([('n', NAVY), ('t', TEAL), ('a', AMB), ('p', PINK), ('r', RED)]))
o.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
o.append(f'<text x="{X0}" y="50" font-size="31" font-weight="800" fill="{INK}">Family Journals MVP: High-Level TO-BE Storyline</text>')
o.append(f'<text x="{X0}" y="80" font-size="17" fill="{MUT}">One manuscript, seven personas: how a paper finds the right home within ACS instead of being lost to another publisher.</text>')

# cast strip
o.append(f'<rect x="{X0}" y="102" width="{W-2*X0}" height="96" rx="16" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>')
o.append(f'<text x="{X0+22}" y="142" font-size="15" font-weight="800" letter-spacing="1.4" fill="{MUT}">PERSONAS</text>')
o.append(f'<text x="{X0+22}" y="164" font-size="15" font-weight="800" letter-spacing="1.4" fill="{MUT}">IN SCOPE</text>')
for k, p in enumerate(['AU', 'PL', 'ED', 'FE', 'PE', 'RV', 'AE']):
    nm, sub, ic, pc = PERSONA[p]
    x = X0 + 150 + k * 200
    o.append(disc(ic, x + 26, 150, 26, pc, f' class="pulse" style="animation-delay:{k*.3:.1f}s"'))
    nl = wrap(nm, 14)
    for j, t in enumerate(nl):
        o.append(f'<text x="{x+62}" y="{146 + j*17 - (8 if len(nl) > 1 else 0)}" font-size="15" font-weight="800" fill="{pc}">{esc(t)}</text>')
    o.append(f'<text x="{x+62}" y="{146 + len(nl)*17 - (8 if len(nl) > 1 else 0)}" font-size="12.5" fill="{MUT}">{esc(sub)}</text>')

# ----- connectors (under the cards) -----
for a, b in [(1, 2), (2, 3), (5, 6), (6, 7), (7, 8)]:
    flow([ST[a], ST[b]], NAVY, 5)
# family path 3 -> 4 -> 5 (A2)
flow([ST[3], ST[4]], TEAL, 5)
flow([(cx(3) + CW, ST[4][1]), (GUT, ST[4][1]), (GUT, ST[5][1]), (cx(3) + CW + 10, ST[5][1])], TEAL, 5, mk='t')
# review-here bypass 3 -> 5 (primary)
flow([(BYX, R1 + CH), (BYX, BYY), (C5X, BYY), (C5X, R2 - 8)], NAVY, 5, mk='n')
# A1: screening fails -> author revises -> back to 1
A1Y, A1H = R1 + CH + 40, 104
a1x = cx(0) + 20
flow([(cx(1) + 60, R1 + CH), (cx(1) + 60, A1Y + A1H / 2), (a1x + 300, A1Y + A1H / 2)], AMB, 3.5, mk='a')
flow([(a1x + 150, A1Y), (a1x + 150, R1 + CH + 8)], AMB, 3.5, mk='a')
# A3: no champion -> PE card (between card 4 and card 5)
pex, pey, pew, peh = cx(3) + 70, R1 + CH + 36, CW - 70, 140
flow([(cx(3) + 120, R1 + CH), (cx(3) + 120, pey - 6)], PINK, 3.5, mk='p')
flow([(cx(3) + 200, pey + peh), (cx(3) + 200, R2 - 8)], PINK, 3.5, mk='p')
# A4: decision says reject / transfer / major revision -> family journals again
A4Y = R1 + CH + 20
flow([(CEN[7][0] + 60, R2), (CEN[7][0] + 60, A4Y), (cx(3) + 40, A4Y), (cx(3) + 40, R1 + CH + 8)], RED, 3.5, dash=True, mk='r')

# ----- cards -----
for c in CH_:
    card(*c)

# A1 card
o.append(f'<rect x="{a1x}" y="{A1Y}" width="300" height="{A1H}" rx="14" fill="#FFF7ED" stroke="{AMB}" stroke-width="2" stroke-dasharray="7 5"/>')
o.append(disc('pen-line', a1x + 30, A1Y + 34, 18, PERSONA['AU'][3]))
o.append(f'<text x="{a1x+58}" y="{A1Y+40}" font-size="16" font-weight="800" fill="{AMB}">Required items missing</text>')
o.append(f'<text x="{a1x+18}" y="{A1Y+72}" font-size="15" fill="{INK}">Author revises and re-uploads,</text>')
o.append(f'<text x="{a1x+18}" y="{A1Y+92}" font-size="15" fill="{INK}">then screening runs again.</text>')
tag(a1x + 300 - 26, A1Y + 4, 'A1', AMB)
# PE card
o.append(f'<rect x="{pex}" y="{pey}" width="{pew}" height="{peh}" rx="14" fill="#FDF2F8" stroke="{PINK}" stroke-width="2" stroke-dasharray="7 5"/>')
o.append(disc('user-cog', pex + 30, pey + 32, 18, PINK))
o.append(f'<text x="{pex+58}" y="{pey+38}" font-size="16" font-weight="800" fill="{PINK}">No editor champions it</text>')
for k, t in enumerate(['PE provides peer review to entice', 'journals and picks reviewers', '(verify with AE?), or:']):
    o.append(f'<text x="{pex+16}" y="{pey+68+k*19}" font-size="14.5" fill="{INK}">{esc(t)}</text>')
o.append(f'<rect x="{pex+16}" y="{pey+peh-34}" width="150" height="26" rx="13" fill="{RED}"/>'
         f'<text x="{pex+91}" y="{pey+peh-16}" text-anchor="middle" font-size="13.5" font-weight="800" fill="#fff">Reject / transfer</text>')
tag(pex + pew - 26, pey + 4, 'A3', PINK)
# path labels
pill(BYX - 2, BYY - 40, 'Review here', NAVY)
tag(GUT - 2, (CEN[4][1] + CEN[5][1]) / 2, 'A2', TEAL)
pill((CEN[7][0] + 60 + cx(3) + 40) / 2 + 40, A4Y - 1, 'Reject, transfer or major revision: offer to family again', RED, 13)
tag(CEN[7][0] + 60, A4Y + 70, 'A4', RED)

# tokens
o.append(f'<g><circle r="19" fill="{NAVY}" stroke="#fff" stroke-width="3"/>{lucide("file-text", -10, -10, 20, "#fff", 2.4)}'
         f'<animateMotion dur="{T}s" repeatCount="indefinite" calcMode="linear" path="{pp}" keyPoints="{pkp}" keyTimes="{pkt}"/></g>')
o.append(f'<g><circle r="16" fill="{TEAL}" stroke="#fff" stroke-width="3"/>{lucide("file-text", -8.5, -8.5, 17, "#fff", 2.4)}'
         f'<animateMotion dur="{T}s" repeatCount="indefinite" calcMode="linear" path="{fp}" keyPoints="{fkp}" keyTimes="{fkt}"/>'
         f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" values="0;0;1;1;0;0" keyTimes="0;0.165;0.17;0.5;0.505;1"/></g>')

# legend
ly = H - 46
o.append(f'<rect x="{X0}" y="{ly-30}" width="{W-2*X0}" height="56" rx="14" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2"/>')
lx = X0 + 22
for t, col, d in [('Primary storyline (review at the journal submitted to)', NAVY, False), ('A2 family journal path', TEAL, False),
                  ('A1, A3, A4 alternate paths', PINK, True)]:
    o.append(f'<path d="M{lx} {ly} H{lx+40}" stroke="{col}" stroke-width="5" {"stroke-dasharray=\"8 6\"" if d else ""}/>')
    o.append(f'<text x="{lx+52}" y="{ly+5}" font-size="14.5" font-weight="600" fill="{INK}">{t}</text>')
    lx += 64 + len(t) * 8.2
o.append(modicon('TR', lx, ly - 15, 30))
o.append(f'<text x="{lx+40}" y="{ly+5}" font-size="14.5" font-weight="600" fill="{INK}">UEP module that supports the step</text>')
o.append('</svg>')
open('FJ_TO_BE_Storyline_animated.svg', 'w').write('\n'.join(o))
print('ok', sum(len(s) for s in o))
