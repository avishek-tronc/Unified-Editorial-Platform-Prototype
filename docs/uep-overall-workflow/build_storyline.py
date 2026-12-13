"""UEP Overall Workflow Definition: high-level end-to-end storyline across all personas, as an ANIMATED SVG
(CSS keyframes + SMIL only, no JS, so it plays when Confluence shows the attachment as an image).
Writes UEP_TO_BE_Storyline_animated.svg; render.js makes a static PNG of the first frame."""
from lib import *

W, H = 1840, 1322
T = 22.0                                   # animation cycle, seconds
CW, CH, GAP, X0 = 316, 252, 34, 42
R1 = 262
R2 = R1 + CH + 250
cx = lambda i: X0 + i * (CW + GAP)
NAVY, RED, GREEN = '#1e3a8a', END, '#15803D'
ALT = {'A1': '#0D9488', 'A2': '#92400E', 'A3': '#1D4ED8', 'A4': '#C2410C', 'A5': '#9333EA', 'A6': '#0891B2', 'A7': '#DB2777'}
SHORT = {'AU': 'Author', 'PL': 'Platform', 'PIO': 'PIO', 'EO': 'Editorial Office', 'ED': 'Editor', 'RV': 'Reviewers',
         'RJ': 'Receiving editor', 'PR': 'Production', 'AN': 'Analyst'}
MODSHORT = {'GR': 'Readiness', 'SIC': 'Continuity', 'IA': 'Integrity', 'TR': 'Routing', 'RD': 'Reviewers',
            'CW': 'Workspaces', 'WC': 'Coordination', 'OI': 'Insight'}

# chapter: (no, title, personas, modules, text, column, row, accent)
CH_ = [
    (1, 'Prepare with guidance', ['AU'], ['GR', 'CW'], 'The Author prepares in one workspace, sees only the requirements that apply now and gets readiness feedback early.', 0, 0, NAVY),
    (2, 'Submit once', ['AU', 'PL'], ['SIC', 'GR'], 'Readiness checks pass and one persistent manuscript record is created, reused by every later step.', 1, 0, NAVY),
    (3, 'Screen for integrity', ['PL', 'PIO'], ['IA'], 'Similarity, image, reference, COI and sanctions checks run; concerns go to the PIO before editors see them.', 2, 0, NAVY),
    (4, 'Triage and assign', ['ED', 'EO'], ['TR', 'OI'], 'A prioritised queue with reasons; the editor is assigned on expertise, real capacity and COI.', 3, 0, NAVY),
    (5, 'Choose the route', ['ED', 'RJ'], ['TR'], 'Send to review here, desk reject, or transfer to a better-fit ACS journal with nothing re-entered.', 4, 0, NAVY),
    (6, 'Find reviewers', ['PL', 'ED'], ['RD', 'IA'], 'Ranked, explained, conflict-checked candidates; the editor selects primary and alternate reviewers.', 4, 1, NAVY),
    (7, 'Invite and coordinate', ['PL', 'RV'], ['WC'], 'Invitations, deadlines and reminders run by rule; stalled work is flagged to whoever can fix it.', 3, 1, NAVY),
    (8, 'Review in context', ['RV', 'ED'], ['CW'], 'Reviewers and editors read, annotate, consult and report in role-aware workspaces.', 2, 1, NAVY),
    (9, 'Decide and communicate', ['ED', 'AU'], ['CW', 'WC'], 'Accept, revise or reject from one view of reports and evidence; the decision is sent from templates.', 1, 1, NAVY),
    (10, 'Publish and learn', ['PR', 'AN'], ['SIC', 'OI'], 'Content and history go to production without re-entry; OI shows flow, backlog and capacity end to end.', 0, 1, GREEN),
]
POS = {c[0]: (cx(c[5]), R1 if c[6] == 0 else R2) for c in CH_}
ST = {n: (x + CW - 32, y + 28) for n, (x, y) in POS.items()}     # token stop: right end of the card header

o = []
css = ['text{font-family:' + FONT + '}',
       '.ants{stroke-dasharray:10 12;animation:ants 1.2s linear infinite}',
       '@keyframes ants{to{stroke-dashoffset:-22}}',
       '.pulse{animation:pulse 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}',
       '@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.08)}}',
       '.blink{animation:blink 1.6s ease-in-out infinite}',
       '@keyframes blink{0%,100%{opacity:1}50%{opacity:.45}}']


def plen(pts):
    return [0] + [sum(abs(pts[i+1][0]-pts[i][0]) + abs(pts[i+1][1]-pts[i][1]) for i in range(k)) for k in range(1, len(pts))]


def motion(pts, stops, t0, t1, dwell):
    L = plen(pts); tot = L[-1]
    idx = sorted(stops.values())
    travel = (t1 - t0) - dwell * len(idx)
    dist = [L[idx[k+1]] - L[idx[k]] for k in range(len(idx) - 1)]
    kp, kt, t, at = [0.0], [0.0], t0, {}
    for k, i in enumerate(idx):
        at[i] = (t, t + dwell)
        kp.append(L[i] / tot); kt.append(min(t + dwell, 1)); t += dwell
        if k < len(dist):
            t += travel * dist[k] / sum(dist)
            kp.append(L[idx[k+1]] / tot); kt.append(t)
    kt[-1] = t1
    if t1 < 1:
        kp.append(1.0); kt.append(1.0)
    pairs = []
    for p, q in zip(kp, kt):
        if pairs and abs(pairs[-1][1] - q) < 1e-9:
            pairs[-1] = (p, q); continue
        pairs.append((p, q))
    path = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
    return path, ';'.join(f'{p:.4f}' for p, _ in pairs), ';'.join(f'{q:.4f}' for _, q in pairs), at


# primary token: 1 -> 5 along row 1, down the right gutter to 6, then 6 -> 10 along row 2
GUT = cx(4) + CW + 22
prim = [ST[1], ST[2], ST[3], ST[4], ST[5], (GUT, ST[5][1]), (GUT, ST[6][1]), ST[6], ST[7], ST[8], ST[9], ST[10]]
stops = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 7, 7: 8, 8: 9, 9: 10, 10: 11}
pp, pkp, pkt, pat = motion(prim, stops, 0, .97, .068)
for n, i in stops.items():
    a, b = pat[i]
    a1, b1 = max(a - .005, 0) * 100, min(b + .02, 1) * 100
    kf = f'0%{{opacity:0}}{a1:.2f}%{{opacity:0}}{a*100+1:.2f}%{{opacity:1}}{b1-1:.2f}%{{opacity:1}}{b1:.2f}%{{opacity:0}}100%{{opacity:0}}'
    if a == 0:
        kf = f'0%{{opacity:1}}{b1-1:.2f}%{{opacity:1}}{b1:.2f}%{{opacity:0}}100%{{opacity:0}}'
    css.append(f'@keyframes hl{n}{{{kf}}} .hl{n}{{opacity:0;animation:hl{n} {T}s linear infinite}}')


def line(pts, col, w=4, cls='', dash='', mk=''):
    d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
    a = f' class="{cls}"' if cls else ''
    da = f' stroke-dasharray="{dash}"' if dash else ''
    m = f' marker-end="url(#{mk})"' if mk else ''
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{da}{a}{m}/>')


def flow(pts, col, w=4, dash=False, mk=''):
    line(pts, col, w, dash='9 7' if dash else '', mk=mk)
    line(pts, '#fff', w * .45, cls='ants')


def pill(x, y, t, col, fs=13, fill=False):
    w = len(t) * fs * .57 + 22
    o.append(f'<rect x="{x-w/2}" y="{y-fs+2}" width="{w}" height="{fs+12}" rx="{(fs+12)/2}" fill="{col if fill else "#fff"}" stroke="{col}" stroke-width="1.6"/>')
    o.append(f'<text x="{x}" y="{y+5}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{"#fff" if fill else col}">{esc(t)}</text>')


def tag(x, y, t, col):
    o.append(f'<rect x="{x-18}" y="{y-12}" width="36" height="24" rx="7" fill="{col}"/>'
             f'<text x="{x}" y="{y+5}" text-anchor="middle" font-size="13" font-weight="800" fill="#fff">{t}</text>')


def card(n, title, pers, mods, text, col, row, acc):
    x, y = POS[n]
    o.append(f'<rect x="{x-6}" y="{y-6}" width="{CW+12}" height="{CH+12}" rx="22" fill="none" stroke="{acc}" stroke-width="5" class="hl{n}"/>')
    o.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="18" fill="#fff" stroke="{acc}" stroke-width="2"/>')
    o.append(f'<path d="M{x} {y+18} a18 18 0 0 1 18 -18 h{CW-36} a18 18 0 0 1 18 18 v38 h-{CW} z" fill="{acc}"/>')
    o.append(f'<circle cx="{x+30}" cy="{y+28}" r="17" fill="#fff"/><text x="{x+30}" y="{y+34}" text-anchor="middle" font-size="16" font-weight="800" fill="{acc}">{n}</text>')
    o.append(f'<text x="{x+56}" y="{y+35}" font-size="18.5" font-weight="800" fill="#fff">{esc(title)}</text>')
    for k, p in enumerate(pers):
        nm, _, ic, pc = PERSONA[p]
        px = x + 14 + k * 140
        o.append(disc(ic, px + 17, y + 84, 17, pc))
        o.append(f'<text x="{px+40}" y="{y+90}" font-size="14.5" font-weight="700" fill="{pc}">{esc(SHORT[p])}</text>')
    for k, t in enumerate(wrap(text, 35)):
        o.append(f'<text x="{x+16}" y="{y+130+k*20}" font-size="14.5" fill="{INK}">{esc(t)}</text>')
    for k, m in enumerate(mods):
        mx = x + 14 + k * 150
        o.append(modicon(m, mx, y + CH - 42, 30))
        o.append(f'<text x="{mx+38}" y="{y+CH-22}" font-size="13" font-weight="800" fill="{MOD[m][1]}">{m}</text>')
        o.append(f'<text x="{mx+44+len(m)*10}" y="{y+CH-22}" font-size="12.5" fill="{MUT}">{esc(MODSHORT[m])}</text>')


def altbox(x, y, w, h, key, icon, pcol, title, lines, endpill=None):
    col = ALT[key]
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{col}" fill-opacity=".07" stroke="{col}" stroke-width="2" stroke-dasharray="7 5"/>')
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#fff" fill-opacity=".75"/>')
    o.append(disc(icon, x + 28, y + 30, 17, pcol))
    o.append(f'<text x="{x+54}" y="{y+36}" font-size="15" font-weight="800" fill="{col}">{esc(title)}</text>')
    for k, t in enumerate(lines):
        o.append(f'<text x="{x+16}" y="{y+64+k*19}" font-size="13.5" fill="{INK}">{esc(t)}</text>')
    if endpill:
        pw = len(endpill) * 7.6 + 24
        o.append(f'<rect x="{x+16}" y="{y+h-34}" width="{pw}" height="24" rx="12" fill="{RED}"/>'
                 f'<text x="{x+16+pw/2}" y="{y+h-17}" text-anchor="middle" font-size="12.5" font-weight="800" fill="#fff">{esc(endpill)}</text>')
    tag(x + w - 26, y + 2, key, col)


# ---------------- canvas ----------------
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
o.append('<style>' + ''.join(css) + '</style>')
o.append(markers([('n', NAVY)] + list(ALT.items())))
o.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
o.append(f'<text x="{X0}" y="50" font-size="31" font-weight="800" fill="{INK}">UEP Overall Workflow: High-Level TO-BE Storyline</text>')
o.append(f'<text x="{X0}" y="80" font-size="17" fill="{MUT}">One manuscript, every persona, all 8 modules: from the first draft to publication, with the main alternate paths along the way.</text>')

# cast strip
CAST = ['AU', 'PL', 'PIO', 'EO', 'ED', 'RV', 'RJ', 'PR', 'AN']
o.append(f'<rect x="{X0}" y="102" width="{W-2*X0}" height="104" rx="16" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>')
o.append(f'<text x="{X0+20}" y="146" font-size="14" font-weight="800" letter-spacing="1.4" fill="{MUT}">PERSONAS</text>')
o.append(f'<text x="{X0+20}" y="167" font-size="14" font-weight="800" letter-spacing="1.4" fill="{MUT}">IN SCOPE</text>')
for k, p in enumerate(CAST):
    nm, sub, ic, pc = PERSONA[p]
    x = X0 + 132 + k * 178
    o.append(disc(ic, x + 24, 154, 24, pc, f' class="pulse" style="animation-delay:{k*.27:.2f}s"'))
    nl = wrap(nm, 13)
    for j, t in enumerate(nl):
        o.append(f'<text x="{x+56}" y="{150 + j*16 - (8 if len(nl) > 1 else 0)}" font-size="14" font-weight="800" fill="{pc}">{esc(t)}</text>')
    o.append(f'<text x="{x+56}" y="{150 + len(nl)*16 - (8 if len(nl) > 1 else 0)}" font-size="12" fill="{MUT}">{esc(sub)}</text>')

# ----- primary connectors -----
for a, b in [(1, 2), (2, 3), (3, 4), (4, 5), (6, 7), (7, 8), (8, 9), (9, 10)]:
    flow([ST[a], ST[b]], NAVY, 5)
flow([(cx(4) + CW, ST[5][1]), (GUT, ST[5][1]), (GUT, ST[6][1]), (cx(4) + CW + 10, ST[6][1])], NAVY, 5, mk='n')

# ----- alternate paths between the rows -----
AY, AH = R1 + CH + 46, 150
# A1 readiness correction: card 2 -> box under card 1 -> card 1
a1x = cx(0) + 12
flow([(cx(1) + 50, R1 + CH), (cx(1) + 50, AY + AH / 2), (a1x + CW - 24, AY + AH / 2)], ALT['A1'], 3.5, mk='A1')
flow([(a1x + 140, AY), (a1x + 140, R1 + CH + 8)], ALT['A1'], 3.5, mk='A1')
# A2 integrity hold: card 3 -> box under card 3 -> card 4 (released)
a2x = cx(2) + 12
flow([(cx(2) + 60, R1 + CH), (cx(2) + 60, AY - 6)], ALT['A2'], 3.5, mk='A2')
flow([(a2x + CW - 24, AY + 40), (cx(3) + 50, AY + 40), (cx(3) + 50, R1 + CH + 8)], ALT['A2'], 3.5, mk='A2')
# A3 transfer: card 5 -> box under cards 4/5 -> back to card 4 triage
a3x, a3w = cx(3) + 120, CW + 84
flow([(cx(4) + 150, R1 + CH), (cx(4) + 150, AY - 6)], ALT['A3'], 3.5, mk='A3')
flow([(a3x + 40, AY), (a3x + 40, R1 + CH + 8)], ALT['A3'], 3.5, dash=True, mk='A3')

# ----- alternate paths below row 2 -----
BY, BH = R2 + CH + 40, 120
# A5 replenish: loop on card 7
a5x = cx(3) + 12
flow([(cx(3) + 230, R2 + CH), (cx(3) + 230, BY - 6)], ALT['A5'], 3.5, mk='A5')
flow([(a5x + 60, BY), (a5x + 60, R2 + CH + 8)], ALT['A5'], 3.5, mk='A5')
# A6 revision: card 9 -> box under cards 1/2 -> card 8
a6x, a6w = cx(1) + 12, CW + 300
flow([(cx(1) + 60, R2 + CH), (cx(1) + 60, BY - 6)], ALT['A6'], 3.5, mk='A6')
flow([(a6x + a6w - 30, BY), (a6x + a6w - 30, R2 + CH + 8)], ALT['A6'], 3.5, mk='A6')
# A7 post-publication: card 10 -> box under card 10
flow([(cx(0) + 60, R2 + CH), (cx(0) + 60, BY - 6)], ALT['A7'], 3.5, mk='A7')

for c in CH_:
    card(*c)

altbox(a1x, AY, CW - 24, AH, 'A1', 'pen-line', PERSONA['AU'][3], 'Not ready yet',
       ['The Author fixes only the flagged', 'items or challenges a finding;', 'only what changed is reassessed.'])
altbox(a2x, AY, CW - 24, AH, 'A2', 'shield-alert', PERSONA['PIO'][3], 'Integrity concern',
       ['Quarantined and hidden from editors;', 'the PIO reviews and releases, or:'], 'Reject / escalate')
altbox(a3x, AY, a3w, AH, 'A3', 'building-2', PERSONA['RJ'][3], 'Transfer to another ACS journal',
       ['Plausible journals are suggested from Author intent and fit.', 'If the Author accepts, the receiving editor takes over with',
        'the record, history and reviews, and triage starts there.'], 'Author declines: withdrawn')
altbox(a5x, BY, CW - 24, BH, 'A5', 'glasses', PERSONA['RV'][3], 'Reviewer declines',
       ['The next approved alternate is', 'invited automatically.'])
altbox(a6x, BY, a6w, BH, 'A6', 'pen-line', PERSONA['AU'][3], 'Revise',
       ['The Author responds and submits the revision in the workspace;', 'only the changes are reassessed, then back to review.'])
altbox(cx(0) + 12, BY, CW - 24, BH, 'A7', 'shield-alert', PERSONA['PIO'][3], 'After publication',
       ['PIO review: correction, retraction', 'or expression of concern.'])
# reassignment (A4) as a pill on card 4
pill(cx(3) + CW / 2 + 40, R1 - 16, 'A4: editor declines, reassigned with context', ALT['A4'], 12.5)
pill(cx(4) + CW / 2, R1 - 16, 'or desk reject', RED, 12.5)
pill(GUT - 70, (R1 + CH + R2) / 2 + 20, 'Send to review', NAVY, 13, True)

# token
o.append(f'<g><circle r="19" fill="{NAVY}" stroke="#fff" stroke-width="3"/>{lucide("file-text", -10, -10, 20, "#fff", 2.4)}'
         f'<animateMotion dur="{T}s" repeatCount="indefinite" calcMode="linear" path="{pp}" keyPoints="{pkp}" keyTimes="{pkt}"/></g>')

# legend
ly = H - 40
o.append(f'<rect x="{X0}" y="{ly-30}" width="{W-2*X0}" height="56" rx="14" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2"/>')
lx = X0 + 22
o.append(f'<path d="M{lx} {ly} H{lx+40}" stroke="{NAVY}" stroke-width="5"/>')
o.append(f'<text x="{lx+52}" y="{ly+5}" font-size="14.5" font-weight="600" fill="{INK}">Primary storyline</text>')
lx += 210
for k in ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7']:
    o.append(f'<rect x="{lx}" y="{ly-11}" width="34" height="22" rx="6" fill="{ALT[k]}"/><text x="{lx+17}" y="{ly+4.5}" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">{k}</text>')
    lx += 40
o.append(f'<text x="{lx+6}" y="{ly+5}" font-size="14.5" font-weight="600" fill="{INK}">Alternate paths (same codes as the flowchart)</text>')
lx += 370
o.append(modicon('TR', lx, ly - 15, 30))
o.append(f'<text x="{lx+40}" y="{ly+5}" font-size="14.5" font-weight="600" fill="{INK}">UEP module that supports the step</text>')
lx += 300
o.append(f'<circle cx="{lx+12}" cy="{ly}" r="12" fill="{NAVY}"/>')
o.append(f'<text x="{lx+32}" y="{ly+5}" font-size="14.5" font-weight="600" fill="{INK}">The manuscript, moving through the story</text>')
o.append('</svg>')
open('UEP_TO_BE_Storyline_animated.svg', 'w').write('\n'.join(o))
print('ok', sum(len(s) for s in o))
