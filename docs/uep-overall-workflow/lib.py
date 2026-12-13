"""Shared drawing helpers for the UEP Overall Workflow Definition figures (same look as the module pages)."""
import os, re, base64

L = os.environ.get('LUCIDE', '/home/user/work/node/node_modules/lucide-static/icons')
HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUT = '#0f172a', '#475569'
HUMAN, AUTO, END, START, DEC = '#1D4ED8', '#7C3AED', '#B91C1C', '#15803D', '#0f172a'
FONT = "Inter, 'Segoe UI', Arial, sans-serif"

# personas in scope: key -> (name, sub, lucide icon, colour)
PERSONA = {
    'AU': ('Author', 'and co-authors', 'pen-line', '#0E7490'),
    'PL': ('UEP Platform', 'automated services', 'bot', AUTO),
    'PIO': ('Publishing Integrity Office', 'integrity review', 'shield-alert', '#92400E'),
    'EO': ('Editorial Office', 'JOA and staff', 'clipboard-list', '#475569'),
    'ED': ('Handling Editor', 'triage and decision', 'user-check', HUMAN),
    'RV': ('Reviewers', 'and co-reviewers', 'glasses', '#B45309'),
    'RJ': ('Receiving Journal Editor', 'transfer destination', 'building-2', '#0F766E'),
    'AN': ('Analyst', 'operational insight', 'chart-line', '#15803D'),
    'PR': ('Production', 'downstream teams', 'package-check', '#334155'),
}
# UEP modules: code -> (name, colour)
MOD = {
    'GR': ('Guidance & Readiness', '#0F766E'), 'SIC': ('Structured Information & Continuity', '#334155'),
    'IA': ('Integrity Assurance', '#B45309'), 'TR': ('Triage & Routing', '#1D4ED8'),
    'RD': ('Reviewer Discovery', '#7C3AED'), 'CW': ('Contextual Workspaces', '#0E7490'),
    'WC': ('Workflow Coordination', '#BE185D'), 'OI': ('Operational Intelligence', '#15803D'),
}


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def lucide(name, x, y, s, col='#fff', sw=2.2):
    inner = re.search(r'<svg[^>]*>(.*)</svg>', open(f'{L}/{name}.svg').read(), re.S).group(1)
    return (f'<g transform="translate({x},{y}) scale({s/24})" fill="none" stroke="{col}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{inner}</g>')


def tile(name, x, y, s, col, extra=''):
    return (f'<g{extra}><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s*.24}" fill="{col}"/>'
            + lucide(name, x + s*.2, y + s*.2, s*.6) + '</g>')


def disc(name, cx, cy, r, col, extra=''):
    return (f'<g{extra}><circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}"/>'
            + lucide(name, cx - r*.58, cy - r*.58, r*1.16) + '</g>')


def modicon(code, x, y, s):
    # module logo SVGs carry a large c2pa metadata block; strip it to keep the figure small
    svg = open(f'{HERE}/modicons/{code}.svg').read()
    svg = re.sub(r'<metadata>.*?</metadata>', '', svg, flags=re.S)
    svg = svg.replace(' xmlns:c2pa="http://c2pa.org/manifest"', '')
    inner = re.search(r'<svg[^>]*>(.*)</svg>', svg, re.S).group(1)
    return f'<g transform="translate({x},{y}) scale({s/96})">{inner}</g>'


def wrap(t, n):
    out, cur = [], ''
    for w in t.split():
        if cur and len(cur) + 1 + len(w) > n:
            out.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
    out.append(cur)
    return out


def markers(pairs):
    return '<defs>' + ''.join(
        f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for k, c in pairs) + '</defs>'
