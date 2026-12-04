"""Editorial Triage Platform - end-to-end workflow across the 8 modules.
Writes Editorial_Triage_E2E_Workflow.svg; render.js makes the PNG."""
import sys, re
sys.path.insert(0, '../editorial-strategy')
src = open('../editorial-strategy/icons.py').read()
C = eval(re.search(r'^C=(\{.*?\})$', src, re.M).group(1))
S = 'stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"'
G = eval('{' + re.search(r'^G=\{\n(.*?)\n\}', src, re.M | re.S).group(1) + '}', {'S': S})

def icon(code, x, y, s):
    k = s / 96
    return (f'<g transform="translate({x},{y}) scale({k})"><rect width="96" height="96" rx="20" '
            f'fill="{C[code]}"/>{G[code]}</g>')

def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

W, H = 2310, 860
CARD_W, GAP, X0, CY, CH = 204, 62, 196, 200, 370
mods = [
 ("GR", "Guidance &amp; Readiness", "Author",
  ["Completeness &amp;", "readiness feedback", "Journal-fit &amp; scope", "guidance", "Transfer", "recommendation"]),
 ("SIC", "Structured Info &amp; Continuity", "Platform",
  ["Content &amp; metadata", "structured as XML", "One manuscript", "record", "Reused across stages", "&amp; journal transfers"]),
 ("IA", "Integrity Assurance", "Editorial Office",
  ["COI &amp; sanctions", "screening", "Plagiarism &amp; image", "manipulation checks", "Citation checks", ""]),
 ("TR", "Triage &amp; Routing", "Editorial Office",
  ["Prioritized editor", "work queues", "Structured manuscript", "context", "Routing by expertise", "&amp; workload"]),
 ("RD", "Reviewer Discovery", "Editor",
  ["Semantic expertise", "matching", "Broad, diverse", "candidate pools", "Balances current", "review load"]),
 ("CW", "Contextual Workspaces", "Editor &amp; Reviewers",
  ["Inline reading &amp;", "annotation", "Structured evaluation", "templates", "Decision support &amp;", "secure collaboration"]),
 ("WC", "Workflow Coordination", "Ops &amp; Vendors",
  ["Journal policies on", "core templates", "Two-way handoffs with", "internal &amp; ext. vendors", "Executes decision", "&amp; transfer"]),
]
handoff = ["Ready\nMSC", "XML\nrecord", "Integrity\nreport", "Assigned\neditor", "Invited\nreviewers", "Reviews &amp;\ndecision"]
phases = [("SUBMISSION", 0, 1, "#0F766E"), ("SCREENING", 2, 2, "#B45309"), ("EDITORIAL TRIAGE", 3, 3, "#1D4ED8"),
          ("PEER REVIEW", 4, 5, "#7C3AED"), ("DECISION &amp; HANDOFF", 6, 6, "#BE185D")]
cx = lambda i: X0 + i * (CARD_W + GAP)

o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter, Arial, sans-serif">',
     '<defs>'
     '<marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#334155"/></marker>'
     '<marker id="aS" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#334155"/></marker>'
     '<marker id="aG" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#15803D"/></marker>'
     '<marker id="aT" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#BE185D"/></marker>'
     '<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity=".12"/></filter>'
     '</defs>',
     f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
     '<text x="40" y="52" font-size="30" font-weight="800" fill="#0f172a">Editorial Triage Platform: End-to-End Workflow across the 8 Modules</text>',
     '<text x="40" y="82" font-size="17" fill="#475569">From author submission to editorial decision and handoff. Operational Intelligence observes every stage and feeds improvements back.</text>']

# phase band
for name, a, b, col in phases:
    x1, x2 = cx(a), cx(b) + CARD_W
    o.append(f'<rect x="{x1}" y="104" width="{x2-x1}" height="30" rx="15" fill="{col}" fill-opacity=".10" stroke="{col}" stroke-opacity=".35"/>')
    o.append(f'<text x="{(x1+x2)/2}" y="124" text-anchor="middle" font-size="13" font-weight="700" letter-spacing="1.5" fill="{col}">{name}</text>')

# transfer loop (WC -> GR) above cards
ly = 160; xg, xw = cx(0) + CARD_W/2 + 40, cx(6) + CARD_W/2 + 40
o.append(f'<path d="M{xw} {CY} V{ly} H{xg} V{CY-4}" fill="none" stroke="#BE185D" stroke-width="2.5" stroke-dasharray="8 6" marker-end="url(#aT)"/>')
o.append(f'<rect x="{(xg+xw)/2-330}" y="{ly-13}" width="660" height="26" rx="13" fill="#fff" stroke="#BE185D" stroke-opacity=".5"/>')
o.append(f'<text x="{(xg+xw)/2}" y="{ly+5}" text-anchor="middle" font-size="14" font-weight="600" fill="#BE185D">Transfer loop: manuscript re-enters at GR for the new journal, SIC record reused (no re-keying)</text>')

# start node
sy = CY + CH/2
o.append(f'<g filter="url(#sh)"><rect x="34" y="{sy-70}" width="130" height="140" rx="18" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.5"/></g>')
o.append(f'<g transform="translate(77,{sy-55})" fill="none" stroke="#334155" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"><path d="M4 0h22l12 12v30H4z"/><path d="M26 0v12h12"/><path d="M12 22h18M12 30h18"/></g>')
o.append(f'<text x="99" y="{sy+16}" text-anchor="middle" font-size="15" font-weight="700" fill="#0f172a">Author</text>')
o.append(f'<text x="99" y="{sy+36}" text-anchor="middle" font-size="15" font-weight="700" fill="#0f172a">submits</text>')
o.append(f'<text x="99" y="{sy+56}" text-anchor="middle" font-size="15" font-weight="700" fill="#0f172a">manuscript</text>')
o.append(f'<line x1="164" y1="{sy}" x2="{X0-4}" y2="{sy}" stroke="#334155" stroke-width="2.5" marker-end="url(#a)"/>')

# cards
for i, (code, name, actor, bl) in enumerate(mods):
    x, col = cx(i), C[code]
    o.append(f'<g filter="url(#sh)"><rect x="{x}" y="{CY}" width="{CARD_W}" height="{CH}" rx="16" fill="#fff" stroke="{col}" stroke-width="2"/></g>')
    o.append(f'<path d="M{x} {CY+16} a16 16 0 0 1 16 -16 h{CARD_W-32} a16 16 0 0 1 16 16 v86 h-{CARD_W} z" fill="{col}" fill-opacity=".09"/>')
    o.append(icon(code, x + 16, CY + 16, 58))
    o.append(f'<circle cx="{x+CARD_W-26}" cy="{CY+26}" r="15" fill="{col}"/><text x="{x+CARD_W-26}" y="{CY+31}" text-anchor="middle" font-size="15" font-weight="800" fill="#fff">{i+1}</text>')
    o.append(f'<text x="{x+86}" y="{CY+66}" font-size="24" font-weight="800" fill="{col}">{code}</text>')
    words = name.split(' ')
    # wrap name in 2 lines
    l1, l2 = '', ''
    for w_ in words:
        if len((l1 + ' ' + w_).replace('&amp;', '&')) <= 17 and not l2: l1 = (l1 + ' ' + w_).strip()
        else: l2 = (l2 + ' ' + w_).strip()
    o.append(f'<text x="{x+16}" y="{CY+130}" font-size="17" font-weight="700" fill="#0f172a">{l1}</text>')
    if l2: o.append(f'<text x="{x+16}" y="{CY+151}" font-size="17" font-weight="700" fill="#0f172a">{l2}</text>')
    by = CY + 182
    for j in range(0, 6, 2):
        if not bl[j]: continue
        o.append(f'<circle cx="{x+21}" cy="{by-5}" r="3.5" fill="{col}"/>')
        o.append(f'<text x="{x+32}" y="{by}" font-size="14" fill="#334155">{bl[j]}</text>')
        if bl[j+1]: o.append(f'<text x="{x+32}" y="{by+18}" font-size="14" fill="#334155">{bl[j+1]}</text>')
        by += 46
    o.append(f'<rect x="{x+14}" y="{CY+CH-42}" width="{CARD_W-28}" height="28" rx="14" fill="{col}" fill-opacity=".12"/>')
    o.append(f'<text x="{x+CARD_W/2}" y="{CY+CH-23}" text-anchor="middle" font-size="13" font-weight="600" fill="{col}">{actor}</text>')
    if i < 6:
        ax = x + CARD_W
        o.append(f'<line x1="{ax+3}" y1="{sy}" x2="{ax+GAP-4}" y2="{sy}" stroke="#334155" stroke-width="2.5" marker-end="url(#a)"/>')
        for k, t in enumerate(handoff[i].split('\n')):
            o.append(f'<text x="{ax+GAP/2}" y="{sy-30+k*14}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#64748b">{t}</text>')

# outcomes
ox = cx(6) + CARD_W
outs = [("Accept", "to production vendor", "#15803D", sy - 110), ("Revise / Reject", "back to author", "#B45309", sy), ("Transfer", "to sister journal", "#BE185D", sy + 110)]
for t, s, col, y in outs:
    o.append(f'<path d="M{ox+3} {sy} C{ox+30} {sy} {ox+30} {y} {ox+56} {y}" fill="none" stroke="#334155" stroke-width="2" marker-end="url(#aS)"/>')
    o.append(f'<rect x="{ox+60}" y="{y-30}" width="190" height="60" rx="14" fill="{col}" fill-opacity=".09" stroke="{col}" stroke-width="1.5"/>')
    o.append(f'<text x="{ox+155}" y="{y-6}" text-anchor="middle" font-size="16" font-weight="700" fill="{col}">{t}</text>')
    o.append(f'<text x="{ox+155}" y="{y+15}" text-anchor="middle" font-size="13" fill="#334155">{s}</text>')
# transfer pill links to loop
o.append(f'<path d="M{ox+250} {sy+110} H{ox+268} V{ly} H{xw+30}" fill="none" stroke="#BE185D" stroke-width="2" stroke-dasharray="8 6"/>')
o.append(f'<line x1="{xw+30}" y1="{ly}" x2="{xw}" y2="{ly}" stroke="#BE185D" stroke-width="2.5" stroke-dasharray="8 6"/>')

# SIC data spine
spy = CY + CH + 32
x_sic = cx(1) + 60
o.append(f'<path d="M{x_sic} {CY+CH+2} V{spy} H{cx(6)+60}" fill="none" stroke="#334155" stroke-width="2.5" stroke-dasharray="3 5" stroke-linecap="round"/>')
for i in range(2, 7):
    o.append(f'<line x1="{cx(i)+60}" y1="{spy}" x2="{cx(i)+60}" y2="{CY+CH+6}" stroke="#334155" stroke-width="2.5" stroke-dasharray="3 5" stroke-linecap="round" marker-end="url(#aS)"/>')
# OI band
oy, oh = spy + 50, 122
for i in range(7):
    o.append(f'<line x1="{cx(i)+150}" y1="{CY+CH+4}" x2="{cx(i)+150}" y2="{oy-4}" stroke="#15803D" stroke-width="2" stroke-dasharray="6 5" marker-end="url(#aG)"/>')
o.append(f'<rect x="{cx(1)+72}" y="{spy+9}" width="548" height="24" rx="12" fill="#fff"/>')
o.append(f'<text x="{cx(1)+82}" y="{spy+26}" font-size="13.5" font-weight="600" fill="#334155">SIC: structured manuscript record (XML) reused by every downstream stage</text>')

o.append(f'<rect x="{X0}" y="{oy}" width="{cx(6)+CARD_W-X0}" height="{oh}" rx="16" fill="#15803D" fill-opacity=".07" stroke="#15803D" stroke-width="2"/>')
o.append(icon("OI", X0 + 18, oy + 18, 58))
o.append(f'<circle cx="{X0+96}" cy="{oy+28}" r="15" fill="#15803D"/><text x="{X0+96}" y="{oy+33}" text-anchor="middle" font-size="15" font-weight="800" fill="#fff">8</text>')
o.append(f'<text x="{X0+122}" y="{oy+36}" font-size="22" font-weight="800" fill="#15803D">OI · Operational Intelligence</text>')
o.append(f'<text x="{X0+122}" y="{oy+62}" font-size="14.5" fill="#334155">Telemetry from every stage gives end-to-end visibility. Spans the whole workflow.</text>')
pills = ["Workflow visibility", "Throughput &amp; bottlenecks", "Controlled A/B testing"]
px = X0 + 122
for p in pills:
    w = 14 + len(p.replace('&amp;', '&')) * 8.2
    o.append(f'<rect x="{px}" y="{oy+76}" width="{w}" height="28" rx="14" fill="#fff" stroke="#15803D" stroke-opacity=".6"/>')
    o.append(f'<text x="{px+w/2}" y="{oy+95}" text-anchor="middle" font-size="13.5" font-weight="600" fill="#15803D">{p}</text>')
    px += w + 12
fx = cx(4) - 20
o.append(f'<text x="{fx}" y="{oy+52}" font-size="15" font-weight="700" fill="#15803D">&#x21BA; Feedback loop</text>')
o.append(f'<text x="{fx}" y="{oy+76}" font-size="14" fill="#334155">Insights tune routing rules (TR), journal policies (WC)</text>')
o.append(f'<text x="{fx}" y="{oy+96}" font-size="14" fill="#334155">and validate new capabilities before rollout.</text>')

# legend
gy = oy + oh + 34
items = [("#334155", "", "Main process flow"), ("#334155", "3 5", "SIC data reuse"), ("#15803D", "6 5", "OI telemetry"), ("#BE185D", "8 6", "Journal transfer loop")]
lx = X0
for col, da, t in items:
    o.append(f'<line x1="{lx}" y1="{gy}" x2="{lx+44}" y2="{gy}" stroke="{col}" stroke-width="2.5" stroke-dasharray="{da}"/>')
    o.append(f'<text x="{lx+54}" y="{gy+5}" font-size="14" fill="#475569">{t}</text>')
    lx += 90 + len(t) * 8
o.append(f'<text x="{W-40}" y="{gy+5}" text-anchor="end" font-size="13" fill="#94a3b8">Numbers follow the module table above (1 GR … 8 OI)</text>')
o.append('</svg>')
open('Editorial_Triage_E2E_Workflow.svg', 'w').write('\n'.join(o))
print('ok', gy + 30)
