"""Figure UEP-FA-1: UEP high-level functional architecture (layered, TR Figure 1 style, all 8 modules).
python3 build_arch.py && node render.js UEP_FA1_Functional_Architecture.svg UEP-FA1-Functional-Architecture.png 2400 H"""
from lib import lucide, modicon, esc, wrap, FONT
from content import MOD, ORDER, CAP, PERSONA, EXPERIENCE, SERVICES, INTEGRATIONS

W = 2400
LX, LW = 20, 270           # layer label column
X0, X1 = LX + LW + 24, W - 20
NAVY = '#12445C'
o = []


def rng(ucs):
    """[1,2,3,5] -> '1-3, 5'"""
    ucs = sorted(ucs); out = []; s = p = ucs[0]
    for n in ucs[1:]:
        if n == p + 1: p = n; continue
        out.append(f'{s}' if s == p else f'{s}-{p}'); s = p = n
    out.append(f'{s}' if s == p else f'{s}-{p}')
    return ', '.join(out)


def label(y, h, title, sub):
    o.append(f'<rect x="{LX}" y="{y}" width="{LW}" height="{h}" rx="12" fill="{NAVY}"/>')
    ty = y + h / 2 - (10 if sub else -8)
    lines = wrap(title, 20)
    ty -= (len(lines) - 1) * 13
    for i, l in enumerate(lines):
        o.append(f'<text x="{LX+22}" y="{ty+i*27}" font-size="23" font-weight="700" fill="#fff">{esc(l)}</text>')
    if sub:
        o.append(f'<text x="{LX+22}" y="{ty+(len(lines)-1)*27+30}" font-size="17" fill="#cbd5e1">{esc(sub)}</text>')


def sep(y):
    o.append(f'<line x1="{X0}" y1="{y}" x2="{X1}" y2="{y}" stroke="#7aa0b0" stroke-width="2.5" stroke-dasharray="7 7"/>')


def row_boxes(y, h, items, fill, stroke, icon_col, kind='box'):
    n = len(items); g = 14
    bw = (X1 - X0 - g * (n - 1)) / n
    for i, it in enumerate(items):
        x = X0 + i * (bw + g)
        rx = h / 2 if kind == 'pill' else 12
        o.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
        yield x, bw, it


y = 20
# ---- Personas
H = 112
label(y, H, 'Personas', 'who acts')
for x, bw, k in row_boxes(y, H, list(PERSONA), '#f8fafc', '#cbd5e1', None, 'pill'):
    name, sub, ic, col = PERSONA[k][:4]
    o.append(f'<circle cx="{x+bw/2}" cy="{y+32}" r="21" fill="{col}"/>' + lucide(ic, x + bw / 2 - 12, y + 20, 24))
    ls = wrap(name, 16)
    for i, l in enumerate(ls):
        o.append(f'<text x="{x+bw/2}" y="{y+76+i*22 - (len(ls)-1)*8}" text-anchor="middle" font-size="18.5" font-weight="700" fill="#0f172a">{esc(l)}</text>')
y += H + 18; sep(y); y += 18

# ---- Experience layer
H = 96
label(y, H, 'Experience layer', 'where they work')
for x, bw, (name, ic) in row_boxes(y, H, EXPERIENCE, '#eef5fc', '#c7d7ea', None):
    o.append(lucide(ic, x + bw / 2 - 13, y + 10, 26, '#1D4ED8', 2.2))
    ls = wrap(name, 20)
    for i, l in enumerate(ls):
        o.append(f'<text x="{x+bw/2}" y="{y+66+i*21 - (len(ls)-1)*4}" text-anchor="middle" font-size="19" font-weight="600" fill="#0f172a">{esc(l)}</text>')
y += H + 18; sep(y); y += 18

# ---- UEP capability modules (4 x 2)
g = 16; bw = (X1 - X0 - 3 * g) / 4; RH = 42; HH = 66
bh = HH + 6 * RH + 22
H = 2 * bh + g
label(y, H, 'UEP capability modules', 'what UEP does')
for i, m in enumerate(ORDER):
    name, col, _, (a, b), _ = MOD[m]
    x = X0 + (i % 4) * (bw + g); yy = y + (i // 4) * (bh + g)
    o.append(f'<rect x="{x}" y="{yy}" width="{bw}" height="{bh}" rx="14" fill="#fff" stroke="{col}" stroke-width="3"/>')
    o.append(f'<path d="M{x} {yy+14} a14 14 0 0 1 14 -14 h{bw-28} a14 14 0 0 1 14 14 v{HH-14} h{-bw} z" fill="{col}"/>')
    o.append(modicon(m, x + 12, yy + 11, 44))
    o.append(f'<rect x="{x+12}" y="{yy+11}" width="44" height="44" rx="9" fill="none" stroke="#fff" stroke-width="2"/>')
    o.append(f'<text x="{x+68}" y="{yy+30}" font-size="20" font-weight="700" fill="#fff">{esc(name)}</text>')
    o.append(f'<text x="{x+68}" y="{yy+54}" font-size="16" fill="#fff" opacity=".9">{m} · UEP-UC {a}-{b} · {b-a+1} use cases</text>')
    for j, (cn, ucs, _) in enumerate(CAP[m]):
        cy = yy + HH + 14 + j * RH
        chip = rng(ucs)
        cw = 16 + 9.4 * len(chip)
        o.append(f'<rect x="{x+14}" y="{cy}" width="{cw}" height="30" rx="7" fill="{col}" fill-opacity=".13"/>')
        o.append(f'<text x="{x+14+cw/2}" y="{cy+21}" text-anchor="middle" font-size="16" font-weight="700" fill="{col}">{chip}</text>')
        o.append(f'<text x="{x+14+cw+12}" y="{cy+21}" font-size="18" fill="#0f172a">{esc(cn)}</text>')
y += H + 18; sep(y); y += 18

# ---- Shared platform services
H = 96
label(y, H, 'Shared platform services', 'how it runs')
for x, bw2, (name, ic) in row_boxes(y, H, SERVICES, '#f3f0fb', '#d6cdee', None):
    o.append(lucide(ic, x + bw2 / 2 - 13, y + 10, 26, '#6D28D9', 2.2))
    ls = wrap(name, 20)
    for i, l in enumerate(ls):
        o.append(f'<text x="{x+bw2/2}" y="{y+66+i*21 - (len(ls)-1)*4}" text-anchor="middle" font-size="19" fill="#0f172a">{esc(l)}</text>')
y += H + 18; sep(y); y += 18

# ---- Integrations
H = 104
label(y, H, 'Integrations', 'outside UEP')
for x, bw2, (kind, name, ic) in row_boxes(y, H, INTEGRATIONS, '#fbf7f0', '#e7dcc8', None):
    o.append(lucide(ic, x + 16, y + 14, 24, '#92400E', 2.2))
    o.append(f'<text x="{x+48}" y="{y+33}" font-size="15" letter-spacing="1.5" fill="#78716c">{kind}</text>')
    ls = wrap(name, 26)
    for i, l in enumerate(ls):
        o.append(f'<text x="{x+bw2/2}" y="{y+68+i*23 - (len(ls)-1)*8}" text-anchor="middle" font-size="19" fill="#0f172a">{esc(l)}</text>')
y += H + 20

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{y}" viewBox="0 0 {W} {y}" font-family="{FONT}">'
       f'<rect width="{W}" height="{y}" fill="#fff"/>' + ''.join(o) + '</svg>')
open('UEP_FA1_Functional_Architecture.svg', 'w').write(svg)
print(W, y)
