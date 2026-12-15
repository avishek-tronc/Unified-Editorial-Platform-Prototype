"""Icons + hero strip for the Editorial Strategy page restyle (15 Dec 2026).
Run: LUCIDE=<lucide-static>/icons python3 build_icons.py  -> out/*.svg, then render with render.js."""
import os, re, base64
L = os.environ['LUCIDE']; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out')

def glyph(name):
    s = open(f'{L}/{name}.svg').read()
    return re.search(r'<svg[^>]*>(.*)</svg>', s, re.S).group(1)

def tile(name, col, size=96):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 96 96">'
            f'<rect width="96" height="96" rx="20" fill="{col}"/>'
            f'<g transform="translate(18 18) scale(2.5)" fill="none" stroke="#fff" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-linejoin="round">{glyph(name)}</g></svg>')

ICONS = {
    'ES-Link-Requirements': ('folder-open', '#1E40AF'),
    'ES-Link-Envisioned':   ('workflow', '#0F766E'),
    'ES-Link-AllModules':   ('layers-3', '#7C3AED'),
    'ES-Link-OverallFlow':  ('route', '#B45309'),
    'ES-Link-FuncArch':     ('network', '#BE185D'),
    'ES-WS-Functional':     ('clipboard-list', '#1D4ED8'),
    'ES-WS-Technical':      ('server-cog', '#0F766E'),
    'ES-WS-AIPOC':          ('brain-circuit', '#7C3AED'),
    'ES-WS-Data':           ('database', '#B45309'),
    'ES-WS-Delivery':       ('calendar-check', '#BE123C'),
    'ES-Stat-Modules':      ('boxes', '#1E3A8A'),
    'ES-Stat-UseCases':     ('list-checks', '#0F766E'),
    'ES-Stat-Consolidated': ('target', '#7C3AED'),
    'ES-Stat-Owners':       ('users', '#B45309'),
}

MODS = [('GR', 'Guidance &amp; Readiness'), ('SIC', 'Structured Info &amp; Continuity'), ('IA', 'Integrity Assurance'),
        ('TR', 'Triage &amp; Routing'), ('RD', 'Reviewer Discovery'), ('CW', 'Contextual Workspaces'),
        ('WC', 'Workflow Coordination')]
COL = {'GR': '#0F766E', 'SIC': '#334155', 'IA': '#B45309', 'TR': '#1D4ED8', 'RD': '#7C3AED', 'CW': '#0E7490',
       'WC': '#BE185D', 'OI': '#15803D'}

def modicon(code):
    s = open(os.path.join(HERE, 'modicons', f'{code}.svg')).read()
    s = re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S)
    return 'data:image/svg+xml;base64,' + base64.b64encode(s.encode()).decode()

def strip():
    W, H = 1800, 400
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="Inter, Segoe UI, Arial, sans-serif">',
         '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F0FDF4"/>'
         '<stop offset="1" stop-color="#ECFEFF"/></linearGradient>'
         '<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
         '<path d="M0 0L10 5L0 10z" fill="#94A3B8"/></marker></defs>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="url(#bg)" stroke="#BBF7D0" stroke-width="2"/>',
         '<text x="40" y="58" font-size="30" font-weight="800" fill="#0F172A">Unified Editorial Platform</text>',
         '<text x="40" y="92" font-size="19" fill="#475569">Eight modules, one manuscript journey: from author submission to editorial decision and handoff</text>']
    n = len(MODS); x0, gap = 40, 26; tw = (W - 2 * x0 - gap * (n - 1)) / n; ty = 124; th = 168
    for i, (c, name) in enumerate(MODS):
        x = x0 + i * (tw + gap); col = COL[c]
        o.append(f'<rect x="{x}" y="{ty}" width="{tw}" height="{th}" rx="16" fill="#fff" stroke="{col}" stroke-width="2.5"/>')
        o.append(f'<rect x="{x}" y="{ty}" width="{tw}" height="8" rx="4" fill="{col}"/>')
        o.append(f'<circle cx="{x+22}" cy="{ty+30}" r="13" fill="{col}"/><text x="{x+22}" y="{ty+35}" font-size="14" '
                 f'font-weight="800" fill="#fff" text-anchor="middle">{i+1}</text>')
        o.append(f'<image href="{modicon(c)}" x="{x+tw/2-30}" y="{ty+20}" width="60" height="60"/>')
        o.append(f'<text x="{x+tw/2}" y="{ty+110}" font-size="24" font-weight="800" fill="{col}" text-anchor="middle">{c}</text>')
        words = name.replace('&amp;', '&').split(' '); l1, l2 = [], []
        for w in words: (l1 if len(' '.join(l1 + [w])) <= 22 and not l2 else l2).append(w)
        l1 = [w.replace('&', '&amp;') for w in l1]; l2 = [w.replace('&', '&amp;') for w in l2]
        o.append(f'<text x="{x+tw/2}" y="{ty+136}" font-size="15.5" fill="#334155" text-anchor="middle">{" ".join(l1)}</text>')
        if l2: o.append(f'<text x="{x+tw/2}" y="{ty+156}" font-size="15.5" fill="#334155" text-anchor="middle">{" ".join(l2)}</text>')
        if i < n - 1:
            ax = x + tw + 3
            o.append(f'<path d="M{ax} {ty+th/2} h{gap-8}" stroke="#94A3B8" stroke-width="3" marker-end="url(#ar)"/>')
    by = ty + th + 22; c = 'OI'
    o.append(f'<rect x="{x0}" y="{by}" width="{W-2*x0}" height="56" rx="14" fill="{COL[c]}" fill-opacity=".10" stroke="{COL[c]}" stroke-width="2"/>')
    o.append(f'<image href="{modicon(c)}" x="{x0+12}" y="{by+8}" width="40" height="40"/>')
    o.append(f'<circle cx="{W-x0-34}" cy="{by+28}" r="13" fill="{COL[c]}"/><text x="{W-x0-34}" y="{by+33}" font-size="14" font-weight="800" fill="#fff" text-anchor="middle">8</text>')
    o.append(f'<text x="{x0+66}" y="{by+36}" font-size="19" fill="#14532D"><tspan font-weight="800">OI  Operational Intelligence</tspan>'
             f'<tspan fill="#334155">   observes every stage end to end and feeds improvements back into the platform</tspan></text>')
    o.append('</svg>')
    return '\n'.join(o)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k, (g, c) in ICONS.items(): open(f'{OUT}/{k}.svg', 'w').write(tile(g, c))
    open(f'{OUT}/ES-Module-Strip.svg', 'w').write(strip())
