"""Storage-format helpers shared by the page generators."""
import json, re
from xml.sax.saxutils import escape as E

def st(colour, title):
    return (f'<ac:structured-macro ac:name="status" ac:schema-version="1">'
            f'<ac:parameter ac:name="colour">{colour}</ac:parameter>'
            f'<ac:parameter ac:name="title">{title}</ac:parameter></ac:structured-macro>')
BUILT, PARTIAL, NEXT = st('Green','BUILT'), st('Yellow','PARTIAL'), st('Grey','NEXT')

def md(s):
    """Tiny markup: **bold**, `code`; escapes the rest."""
    s = E(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'`(.+?)`', r'<code>\1</code>', s)
    return s
def p(s): return f'<p>{md(s)}</p>'
def li(s, sub=None):
    return f'<li><p>{md(s)}</p>' + (ol(sub) if sub else '') + '</li>'
def ol(items): return '<ol>' + ''.join(i if i.startswith('<li') else li(i) for i in items) + '</ol>'
def ul(items): return '<ul>' + ''.join(li(i) for i in items) + '</ul>'
def a(url, text): return f'<a href="{url}">{E(text)}</a>'
def cell(x, th=False):
    t = 'th' if th else 'td'
    if isinstance(x, list): body = ''.join(x if isinstance(x, str) and x.startswith('<') else p(i) for i in x) if not all(isinstance(i,str) and i.startswith('<') for i in x) else ''.join(x)
    else: body = f'<p>{x}</p>' if x.startswith('<ac:') else (x if x.startswith('<') else p(x))
    return f'<{t}>{body}</{t}>'
def table(head, rows):
    h = '<tr>' + ''.join(f'<th><p><strong>{E(c)}</strong></p></th>' for c in head) + '</tr>'
    b = ''.join('<tr>' + ''.join(cell(c) for c in r) + '</tr>' for r in rows)
    return f'<table data-layout="full-width"><tbody>{h}{b}</tbody></table>'

