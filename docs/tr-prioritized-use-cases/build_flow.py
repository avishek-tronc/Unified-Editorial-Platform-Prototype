"""Triage and Routing - high-level end-to-end TO-BE workflow.
Based on the TR AS-IS Process Flow page (3529080847) sections 1 and 5 and the 11-17 workshop use case.
Writes TR_TO_BE_E2E_Workflow.svg; render.js makes the PNG. Style follows editorial-strategy/e2e-workflow."""
import re, os
from content import STAGES

L = os.environ.get('LUCIDE', '/home/user/w/node_modules/lucide-static/icons')
src = open('module_icons.py').read()
C = eval(re.search(r'^C=(\{.*?\})$', src, re.M).group(1))
S = 'stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"'
G = eval('{' + re.search(r'^G=\{\n(.*?)\n\}', src, re.M | re.S).group(1) + '}', {'S': S})


def lucide(name, x, y, s, col='#fff', sw=2.1):
    inner = re.search(r'<svg[^>]*>(.*)</svg>', open(f'{L}/{name}.svg').read(), re.S).group(1)
    return (f'<g transform="translate({x},{y}) scale({s/24})" fill="none" stroke="{col}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{inner}</g>')


def tile(name, x, y, s, col):
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s*.22}" fill="{col}"/>' + lucide(name, x + s*.2, y + s*.2, s*.6)


def mod(code, x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s/96})"><rect width="96" height="96" rx="20" fill="{C[code]}"/>{G[code]}</g>')


W, H = 2480, 1000
CW_, GAP, X0, CY, CH = 232, 52, 200, 246, 440
cx = lambda i: X0 + i * (CW_ + GAP)
SLATE, AMB, BLU, PUR, PNK, GRN, TEAL = '#334155', '#B45309', '#1D4ED8', '#7C3AED', '#BE185D', '#15803D', '#0F766E'

# (title lines, icon, colour, bullets, modules, actor, replaces)
cards = [
    (["Submit once,", "one record"], "upload", TEAL,
     [["Author uploads in", "Publishing Center"], ["Metadata structured", "into one MSC record"], ["Author intent and", "journal choices kept", "UC 58"]],
     ["GR", "SIC"], "Author", "4 systems, split status"),
    (["Upfront", "validation"], "scan-search", AMB,
     [["Generic + journal", "rules engine"], ["Completeness, plagiarism,", "figures, OFAC, funders"], ["Integrity score 1-10", "vs journal threshold"]],
     ["IA", "GR"], "Platform (rules)", "Late checks, manual admin"),
    (["Automated", "acceptance"], "badge-check", SLATE,
     [["Accepted outcome and", "reasons on the record"], ["Status flags: invited,", "transferred, special issue", "UC 50"], ["Only exceptions", "reach a person"]],
     ["IA", "SIC"], "Platform", "A ticket per hit"),
    (["Triage"], "list-ordered", BLU,
     [["Prioritised queue with", "a reason per item", "UC 47"], ["Decision-ready context", "in one view", "UC 48"], ["Scope, fit and related", "research evidence", "UC 49"]],
     ["TR", "OI"], "Editorial Office", "Context over many screens"),
    (["Routing and", "editor assignment"], "user-check", PUR,
     [["Expertise, capacity,", "COI rules", "UC 53-55"], ["Manual, recommended", "or automatic", "UC 56"], ["EE approves score;", "explicit hand-over", "UC 52"]],
     ["TR", "IA"], "Executive Editor", "Manual Assign EE task"),
    (["Peer review"], "users", '#0E7490',
     [["Reviewers proposed", "by expertise and load"], ["Reviews in a shared", "workspace"], ["Integrity results", "already on record"]],
     ["RD", "CW"], "Editors & Reviewers", "Checks during review"),
    (["Editor", "decision"], "gavel", PNK,
     [["Decision support with", "full history"], ["Alternative ACS journals", "assessed", "UC 59-60"], ["Editor keeps the", "decision"]],
     ["TR", "WC"], "Editor (AE / EE)", "Transfer with no destination"),
]
handoff = ["MSC\nrecord", "Score\n6-10", "Accepted", "Queued", "Assigned\neditor", "Reviews"]
phases = [("SUBMISSION", 0, 0, TEAL), ("VALIDATION &amp; ACCEPTANCE", 1, 2, AMB), ("TRIAGE &amp; ROUTING", 3, 4, BLU),
          ("PEER REVIEW &amp; DECISION", 5, 6, PNK)]
esc = lambda t: t.replace('&', '&amp;')

o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter, Arial, sans-serif">',
     '<defs>'
     + ''.join(f'<marker id="m{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="{z}" markerHeight="{z}" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
               for k, c, z in [("a", SLATE, 7), ("s", SLATE, 6), ("t", PNK, 7), ("r", AMB, 7), ("p", PUR, 7), ("g", GRN, 6), ("d", '#B91C1C', 7)]) +
     '<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity=".12"/></filter>'
     '</defs>',
     f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
     '<text x="40" y="52" font-size="30" font-weight="800" fill="#0f172a">Triage and Routing: High-Level End-to-End TO-BE Workflow</text>',
     '<text x="40" y="82" font-size="17" fill="#475569">Validate once at upload, accept automatically, then triage and route by rules in one flow from Publishing Center to DOTS. '
     'UC numbers refer to the use case table above.</text>']

for name, a, b, col in phases:
    x1, x2 = cx(a), cx(b) + CW_
    o.append(f'<rect x="{x1}" y="104" width="{x2-x1}" height="30" rx="15" fill="{col}" fill-opacity=".10" stroke="{col}" stroke-opacity=".35"/>')
    o.append(f'<text x="{(x1+x2)/2}" y="124" text-anchor="middle" font-size="13" font-weight="700" letter-spacing="1.5" fill="{col}">{name}</text>')
ox = cx(6) + CW_
o.append(f'<rect x="{ox+64}" y="104" width="200" height="30" rx="15" fill="{GRN}" fill-opacity=".10" stroke="{GRN}" stroke-opacity=".35"/>')
o.append(f'<text x="{ox+164}" y="124" text-anchor="middle" font-size="13" font-weight="700" letter-spacing="1.5" fill="{GRN}">OUTCOME</text>')

sy = CY + 150  # main flow line
# start node
o.append(f'<g filter="url(#sh)"><rect x="34" y="{sy-70}" width="134" height="140" rx="18" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.5"/></g>')
o.append(lucide('file-up', 79, sy - 58, 44, SLATE, 1.8))
for k, t in enumerate(["Author", "uploads", "manuscript"]):
    o.append(f'<text x="101" y="{sy+16+k*20}" text-anchor="middle" font-size="15" font-weight="700" fill="#0f172a">{t}</text>')
o.append(f'<line x1="168" y1="{sy}" x2="{X0-4}" y2="{sy}" stroke="{SLATE}" stroke-width="2.5" marker-end="url(#ma)"/>')

for i, (tl, ic, col, bl, mods, actor, repl) in enumerate(cards):
    x = cx(i)
    o.append(f'<g filter="url(#sh)"><rect x="{x}" y="{CY}" width="{CW_}" height="{CH}" rx="16" fill="#fff" stroke="{col}" stroke-width="2"/></g>')
    o.append(f'<path d="M{x} {CY+16} a16 16 0 0 1 16 -16 h{CW_-32} a16 16 0 0 1 16 16 v114 h-{CW_} z" fill="{col}" fill-opacity=".09"/>')
    o.append(tile(ic, x + 16, CY + 16, 56, col))
    o.append(f'<circle cx="{x+CW_-26}" cy="{CY+28}" r="15" fill="{col}"/><text x="{x+CW_-26}" y="{CY+33}" text-anchor="middle" font-size="15" font-weight="800" fill="#fff">{i+1}</text>')
    # module chips
    for k, m in enumerate(mods):
        mx = x + 84 + k * 54
        o.append(mod(m, mx, CY + 22, 22))
        o.append(f'<text x="{mx+26}" y="{CY+38}" font-size="12" font-weight="700" fill="{C[m]}">{m}</text>')
    for k, t in enumerate(tl):
        o.append(f'<text x="{x+16}" y="{CY+92+k*21 + (10 if len(tl)==1 else 0)}" font-size="18" font-weight="800" fill="#0f172a">{esc(t)}</text>')
    by = CY + 140
    for b in bl:
        o.append(f'<circle cx="{x+21}" cy="{by-5}" r="3.5" fill="{col}"/>')
        k = 0
        for line in b:
            if line.startswith('UC '):
                w = 10 + len(line) * 7.4
                o.append(f'<rect x="{x+32}" y="{by-13+k*18}" width="{w}" height="18" rx="9" fill="{col}" fill-opacity=".13"/>')
                o.append(f'<text x="{x+32+w/2}" y="{by+k*18}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{col}">{line}</text>')
            else:
                o.append(f'<text x="{x+32}" y="{by+k*18}" font-size="14" fill="#334155">{esc(line)}</text>')
            k += 1
        by += 18 * k + 16
    # replaces strip
    ry = CY + CH - 92
    o.append(f'<line x1="{x+14}" y1="{ry}" x2="{x+CW_-14}" y2="{ry}" stroke="#e2e8f0"/>')
    o.append(f'<text x="{x+16}" y="{ry+20}" font-size="11" font-weight="700" letter-spacing=".8" fill="#94a3b8">REPLACES (AS-IS)</text>')
    o.append(f'<text x="{x+16}" y="{ry+39}" font-size="13" fill="#64748b" text-decoration="line-through">{esc(repl)}</text>')
    o.append(f'<rect x="{x+14}" y="{CY+CH-40}" width="{CW_-28}" height="28" rx="14" fill="{col}" fill-opacity=".12"/>')
    o.append(f'<text x="{x+CW_/2}" y="{CY+CH-21}" text-anchor="middle" font-size="13" font-weight="600" fill="{col}">{esc(actor)}</text>')
    if i < 6:
        ax = x + CW_
        o.append(f'<line x1="{ax+3}" y1="{sy}" x2="{ax+GAP-4}" y2="{sy}" stroke="{SLATE}" stroke-width="2.5" marker-end="url(#ma)"/>')
        for k, t in enumerate(handoff[i].split('\n')):
            o.append(f'<text x="{ax+GAP/2}" y="{sy-30+k*14}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#64748b">{t}</text>')

# outcomes
outs = [("Accept", "to DOTS / Operations", GRN, sy - 120, "package-check"),
        ("Revise", "re-enters at validation", AMB, sy - 20, "file-pen"),
        ("Reject", "returned to author", '#B91C1C', sy + 80, "circle-x"),
        ("Transfer", "to a mapped journal", PNK, sy + 180, "arrow-right-left")]
for t, s, col, y, ic in outs:
    o.append(f'<path d="M{ox+3} {sy} C{ox+34} {sy} {ox+30} {y} {ox+60} {y}" fill="none" stroke="{SLATE}" stroke-width="2" marker-end="url(#ms)"/>')
    o.append(f'<rect x="{ox+64}" y="{y-32}" width="200" height="64" rx="14" fill="{col}" fill-opacity=".09" stroke="{col}" stroke-width="1.5"/>')
    o.append(lucide(ic, ox + 76, y - 13, 26, col, 2))
    o.append(f'<text x="{ox+112}" y="{y-4}" font-size="16" font-weight="700" fill="{col}">{t}</text>')
    o.append(f'<text x="{ox+112}" y="{y+16}" font-size="12.5" fill="#334155">{s}</text>')

# loops above the cards
ly1, ly2 = 160, 192
xr = ox + 264
# revise -> validation (card 2)
x2c = cx(1) + CW_ / 2
o.append(f'<path d="M{xr} {sy-20} H{xr+22} V{ly2} H{x2c} V{CY-4}" fill="none" stroke="{AMB}" stroke-width="2.2" stroke-dasharray="8 6" marker-end="url(#mr)"/>')
o.append(f'<rect x="{x2c+70}" y="{ly2-12}" width="420" height="24" rx="12" fill="#fff" stroke="{AMB}" stroke-opacity=".5"/>')
o.append(f'<text x="{x2c+280}" y="{ly2+5}" text-anchor="middle" font-size="13" font-weight="600" fill="{AMB}">Revision loop: revised MSC re-enters at validation (no Full Check)</text>')
# transfer -> triage (card 4)
x4c = cx(3) + CW_ / 2
o.append(f'<path d="M{xr} {sy+180} H{xr+44} V{ly1} H{x4c} V{CY-4}" fill="none" stroke="{PNK}" stroke-width="2.5" stroke-dasharray="8 6" marker-end="url(#mt)"/>')
TL = "Transfer loop (UC 58-62): 3-5 mapped journals proposed or the Author picks; PE approves; same record moves; receiving journal decides"
tw = len(TL) * 7.6 + 30
o.append(f'<rect x="{x4c+60}" y="{ly1-13}" width="{tw}" height="26" rx="13" fill="#fff" stroke="{PNK}" stroke-opacity=".5"/>')
o.append(f'<text x="{x4c+60+tw/2}" y="{ly1+5}" text-anchor="middle" font-size="13.5" font-weight="600" fill="{PNK}">{TL}</text>')

# exits below cards
ey = CY + CH + 56
def exitbox(i, text, col, mk, w=CW_):
    x = cx(i)
    o.append(f'<line x1="{x+CW_/2}" y1="{CY+CH+2}" x2="{x+CW_/2}" y2="{ey-24}" stroke="{col}" stroke-width="2.2" stroke-dasharray="6 5" marker-end="url(#{mk})"/>')
    o.append(f'<rect x="{x}" y="{ey-22}" width="{w}" height="{44 if len(text)==2 else 26}" rx="12" fill="{col}" fill-opacity=".08" stroke="{col}" stroke-opacity=".6"/>')
    for k, t in enumerate(text):
        o.append(f'<text x="{x+w/2}" y="{ey-4+k*17}" text-anchor="middle" font-size="13" font-weight="600" fill="{col}">{esc(t)}</text>')
exitbox(1, ["Score 1-5: returned to author", "with an itemised report"], '#B91C1C', 'md')
exitbox(2, ["Exceptions only: confirmed", "OFAC match to ACS Legal"], '#B91C1C', 'md')
# reassign loop on card 5
x5 = cx(4)
o.append(f'<path d="M{x5+CW_-40} {CY+CH+2} V{ey+30} H{x5+40} V{CY+CH+6}" fill="none" stroke="{PUR}" stroke-width="2.2" stroke-dasharray="6 5" marker-end="url(#mp)"/>')
o.append(f'<rect x="{x5+4}" y="{ey-14}" width="{CW_-8}" height="36" rx="12" fill="#fff" stroke="{PUR}" stroke-opacity=".6"/>')
o.append(f'<text x="{x5+CW_/2}" y="{ey-1}" text-anchor="middle" font-size="12.5" font-weight="600" fill="{PUR}">Declined / unavailable:</text>')
o.append(f'<text x="{x5+CW_/2}" y="{ey+15}" text-anchor="middle" font-size="12.5" font-weight="600" fill="{PUR}">reassign with context (UC 57)</text>')

# governance band
gy, gh = ey + 64, 118
o.append(f'<rect x="{X0}" y="{gy}" width="{ox+264-X0}" height="{gh}" rx="16" fill="{GRN}" fill-opacity=".07" stroke="{GRN}" stroke-width="2"/>')
o.append(tile('shield-ellipsis' if os.path.exists(f'{L}/shield-ellipsis.svg') else 'settings', X0 + 18, gy + 18, 56, GRN))
o.append(f'<text x="{X0+92}" y="{gy+40}" font-size="21" font-weight="800" fill="{GRN}">Setup and governance across the flow</text>')
o.append(f'<text x="{X0+92}" y="{gy+64}" font-size="14.5" fill="#334155">One record and one status: score, outcome, assignment and audit trail stay on the manuscript.</text>')
o.append(f'<text x="{X0+92}" y="{gy+84}" font-size="14.5" fill="#334155">Operational Intelligence feeds routing evidence back into the rules.</text>')
for k, m in enumerate(["SIC", "OI"]):
    o.append(mod(m, X0 + 92 + k * 62, gy + 92, 18))
    o.append(f'<text x="{X0+114+k*62}" y="{gy+106}" font-size="12" font-weight="700" fill="{C[m]}">{m}</text>')
pills = [("settings", "Journal stages, roles and rights", "UC 51"), ("undo-2", "Correct or undo a wrong route", "UC 63"),
         ("history", "Full routing audit history", "UC 64"), ("chart-line", "Routing time, quality, transfers", "UC 65")]
px, py = cx(3) - 10, gy + 18
for k, (ic, t, u) in enumerate(pills):
    xx, yy = px + (k % 2) * 520, py + (k // 2) * 44
    o.append(f'<rect x="{xx}" y="{yy}" width="500" height="36" rx="18" fill="#fff" stroke="{GRN}" stroke-opacity=".6"/>')
    o.append(lucide(ic, xx + 12, yy + 8, 20, GRN, 2))
    o.append(f'<text x="{xx+42}" y="{yy+23}" font-size="14" font-weight="600" fill="#0f172a">{esc(t)}</text>')
    o.append(f'<rect x="{xx+430}" y="{yy+9}" width="56" height="18" rx="9" fill="{GRN}" fill-opacity=".13"/>')
    o.append(f'<text x="{xx+458}" y="{yy+22}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{GRN}">{u}</text>')

# legend
ly = gy + gh + 36
items = [(SLATE, "", "Main TO-BE flow"), (AMB, "8 6", "Revision loop"), (PNK, "8 6", "Transfer loop"),
         (PUR, "6 5", "Reassignment"), ('#B91C1C', "6 5", "Exit / exception")]
lx = X0
for col, da, t in items:
    o.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+44}" y2="{ly}" stroke="{col}" stroke-width="2.5" stroke-dasharray="{da}"/>')
    o.append(f'<text x="{lx+54}" y="{ly+5}" font-size="14" fill="#475569">{t}</text>')
    lx += 90 + len(t) * 8
o.append(f'<text x="{W-40}" y="{ly+5}" text-anchor="end" font-size="13" fill="#94a3b8">Proposed for discussion. An authorized editor makes every scientific and editorial decision.</text>')
o.append('</svg>')
open('TR_TO_BE_E2E_Workflow.svg', 'w').write('\n'.join(o))
print('ok', ly + 30)
