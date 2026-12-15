"""Figure UEP-FA-3: UEP functional capability map (TR Figure 3 style, module colour-coded).
python3 build_capmap.py && node render.js UEP_FA3_Capability_Map.svg UEP-FA3-Capability-Map.png W H"""
from lib import lucide, modicon, esc, wrap, FONT
from content import MOD, ORDER, CAP, FOUND


def rng(ucs):
    ucs = sorted(ucs); out = []; s = p = ucs[0]
    for n in ucs[1:]:
        if n == p + 1: p = n; continue
        out.append(f'{s}' if s == p else f'{s}-{p}'); s = p = n
    out.append(f'{s}' if s == p else f'{s}-{p}')
    return ', '.join(out)

W = 2400
NAVY = '#1E3A8A'
o = []
o.append(f'<text x="30" y="62" font-size="46" font-weight="800" fill="{NAVY}">Unified Editorial Platform — Functional Capability Map</text>')

# business capabilities frame
fy = 96
g = 22; gw = (W - 60 - 40 - 3 * g) / 4
TW, TH, TG = (gw - 24 - 2 * 10) / 3, 112, 10
gh = 70 + 2 * TH + TG + 18
fh = 70 + 2 * gh + g + 22
o.append(f'<rect x="30" y="{fy}" width="{W-60}" height="{fh}" rx="22" fill="none" stroke="{NAVY}" stroke-width="3.5" stroke-dasharray="12 9"/>')
o.append(f'<text x="{W/2}" y="{fy+46}" text-anchor="middle" font-size="32" font-weight="800" font-style="italic" fill="#0f172a">Business Capabilities (8 UEP modules, 126 use cases)</text>')
for i, m in enumerate(ORDER):
    name, col, _, (a, b), _ = MOD[m]
    x = 50 + (i % 4) * (gw + g); y = fy + 70 + (i // 4) * (gh + g)
    o.append(f'<rect x="{x}" y="{y}" width="{gw}" height="{gh}" rx="16" fill="{col}" fill-opacity=".06" stroke="{col}" stroke-width="3"/>')
    o.append(modicon(m, x + 14, y + 12, 44))
    o.append(f'<text x="{x+68}" y="{y+34}" font-size="23" font-weight="800" font-style="italic" fill="{col}">{esc(name)}</text>')
    o.append(f'<text x="{x+68}" y="{y+56}" font-size="15" font-weight="600" fill="#475569">{m} · UEP-UC {a}-{b}</text>')
    for j, (cn, ucs, _) in enumerate(CAP[m]):
        tx = x + 12 + (j % 3) * (TW + TG); ty = y + 68 + (j // 3) * (TH + TG)
        o.append(f'<rect x="{tx}" y="{ty}" width="{TW}" height="{TH}" rx="6" fill="{col}"/>')
        ls = wrap(cn, 17)
        for k, s in enumerate(ls):
            o.append(f'<text x="{tx+TW/2}" y="{ty+40+k*22-(len(ls)-1)*11}" text-anchor="middle" font-size="18" font-style="italic" fill="#fff">{esc(s)}</text>')
        chip = 'UC ' + rng(ucs)
        cw = 14 + len(chip) * 8.4
        o.append(f'<rect x="{tx+TW/2-cw/2}" y="{ty+TH-32}" width="{cw}" height="24" rx="12" fill="#fff"/>')
        o.append(f'<text x="{tx+TW/2}" y="{ty+TH-15}" text-anchor="middle" font-size="14" font-weight="800" fill="{col}">{chip}</text>')

# USES arrows
uy = fy + fh + 14
for k in range(4):
    x = W * (k + 1) / 5 - 30
    o.append(f'<path d="M{x} {uy} v52" stroke="{NAVY}" stroke-width="7"/><path d="M{x-15} {uy+44} L{x} {uy+66} L{x+15} {uy+44} Z" fill="{NAVY}"/>')
    o.append(f'<text x="{x+26}" y="{uy+46}" font-size="28" font-weight="800" font-style="italic" fill="{NAVY}">USES</text>')

# foundational capabilities
fy2 = uy + 84
n = len(FOUND); g2 = 16; cw = (W - 60 - 40 - (n - 1) * g2) / n
fh2 = 70 + 74 + 4 * 52 + 22 + 20
o.append(f'<rect x="30" y="{fy2}" width="{W-60}" height="{fh2}" rx="22" fill="none" stroke="#475569" stroke-width="3" stroke-dasharray="12 9"/>')
o.append(f'<text x="{W/2}" y="{fy2+46}" text-anchor="middle" font-size="32" font-weight="800" font-style="italic" fill="#0f172a">Foundational Capabilities (shared platform)</text>')
for i, (gname, ic, items) in enumerate(FOUND):
    x = 50 + i * (cw + g2); y = fy2 + 70
    o.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{fh2-90}" rx="14" fill="#E0E7FF" stroke="#A5B4FC" stroke-width="2.5"/>')
    o.append(lucide(ic, x + cw / 2 - 15, y + 10, 30, NAVY, 2.2))
    o.append(f'<text x="{x+cw/2}" y="{y+66}" text-anchor="middle" font-size="22" font-weight="800" font-style="italic" fill="{NAVY}">{gname}</text>')
    for j, it in enumerate(items):
        iy = y + 84 + j * 52
        o.append(f'<rect x="{x+12}" y="{iy}" width="{cw-24}" height="42" fill="#fff" stroke="{NAVY}" stroke-width="2"/>')
        o.append(f'<text x="{x+cw/2}" y="{iy+28}" text-anchor="middle" font-size="17" font-style="italic" fill="{NAVY}">{esc(it)}</text>')
H = fy2 + fh2 + 50
o.append(f'<text x="{W-30}" y="{H-18}" text-anchor="end" font-size="17" fill="#475569">Badges show the UEP use cases each capability delivers (UEP-UC-1 to UEP-UC-126, Editorial Strategy - All Modules page). '
         f'Module colours match the module pages.</text>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">'
       f'<rect width="{W}" height="{H}" fill="#fff"/>' + ''.join(o) + '</svg>')
open('UEP_FA3_Capability_Map.svg', 'w').write(svg)
print(W, int(H))
