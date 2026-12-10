"""Shared drawing helpers for the Family Journals TO-BE figures (same look as the TR/IA/OI pages)."""
import os, re, base64

L = os.environ.get('LUCIDE', '/home/user/w/node_modules/lucide-static/icons')
HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUT = '#0f172a', '#475569'
HUMAN, AUTO, END, START, DEC = '#1D4ED8', '#7C3AED', '#B91C1C', '#15803D', '#0f172a'
FONT = "Inter, 'Segoe UI', Arial, sans-serif"

# personas in scope: key -> (name, sub, lucide icon, colour)
PERSONA = {
    'AU': ('Author', 'submits the paper', 'pen-line', '#0E7490'),
    'PL': ('Platform', 'automated steps', 'bot', AUTO),
    'ED': ('Assigned Editor', 'journal submitted to', 'user-check', HUMAN),
    'FE': ('Family Journal Editors', 'one per family journal', 'users', '#0F766E'),
    'PE': ('Production Editor (PE)', 'safety net', 'user-cog', '#BE185D'),
    'RV': ('Reviewers', 'editor- or PE-picked', 'glasses', '#B45309'),
    'AE': ('Associate Editor (AE)', 'final decision', 'gavel', '#1e3a8a'),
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
