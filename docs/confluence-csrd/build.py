"""Build Confluence storage XML for the CSRD page from the CSRD docx.
Usage: python3 -I build.py <csrd.docx> <out.xml>"""
import sys, html
from docx import Document
from docx.oxml.ns import qn

FIG = {'rId12': ('CSRD-Figure1-Proposed-Solution-Architecture.png'),
       'rId13': ('CSRD-Figure2-AWS-Services-by-Layer.png'),
       'rId14': ('CSRD-Figure3-Deployment-Architecture.png')}
BLUE, LABEL = '#0032A6', '#F4F7FB'
esc = lambda s: html.escape(s, quote=False)

def runs_html(p):
    out = []
    for r in p.iter(qn('w:r')):
        t = ''.join(x.text or '' for x in r.iter(qn('w:t')))
        if not t: continue
        rpr = r.find(qn('w:rPr'))
        b = rpr is not None and rpr.find(qn('w:b')) is not None and rpr.find(qn('w:b')).get(qn('w:val')) not in ('0', 'false')
        out.append(f'<strong>{esc(t)}</strong>' if b else esc(t))
    s = ''.join(out).replace('</strong><strong>', '')
    return s

def ptext(p): return ''.join(x.text or '' for x in p.iter(qn('w:t')))

def linkify(s):
    s = s.strip()
    if s.startswith('https://'):
        return f'<a href="{esc(s)}">{esc(s)}</a>'
    return s

def cell_paras(tc):
    return [p for p in tc.iter(qn('w:p'))]

def fill(tc):
    sh = tc.find('.//' + qn('w:shd'))
    return sh.get(qn('w:fill')) if sh is not None else None

def panel(tc, title, bg, border):
    paras = cell_paras(tc)
    body = []
    for p in paras:
        t = ptext(p).strip()
        if t.startswith(title): t = t[len(title):].strip()
        if t: body.append(f'<p>{esc(t)}</p>')
    return (f'<ac:structured-macro ac:name="panel" ac:schema-version="1">'
            f'<ac:parameter ac:name="title">{title.title()}</ac:parameter>'
            f'<ac:parameter ac:name="bgColor">{bg}</ac:parameter>'
            f'<ac:parameter ac:name="titleBGColor">{border}</ac:parameter>'
            f'<ac:parameter ac:name="titleColor">#FFFFFF</ac:parameter>'
            f'<ac:parameter ac:name="borderColor">{border}</ac:parameter>'
            f'<ac:parameter ac:name="borderStyle">solid</ac:parameter>'
            f'<ac:rich-text-body>{"".join(body)}</ac:rich-text-body></ac:structured-macro>')

def kv_table(tbl):
    rows = []
    for tr in tbl.iter(qn('w:tr')):
        tcs = tr.findall(qn('w:tc'))
        label = ptext(tcs[0]).strip()
        paras = cell_paras(tcs[1])
        if label.startswith('Is this an existing'):
            val = '<p>&#9744; Yes&#160;&#160;&#160; &#9745; No</p><p><em>If yes, please identify current server names:</em> n/a</p>'
        elif len(paras) > 1:
            val = '<ul>' + ''.join(f'<li><p>{runs_html(p)}</p></li>' for p in paras if ptext(p).strip()) + '</ul>'
        else:
            v = ptext(tcs[1]).strip()
            if '@' in v and ' ' not in v:
                val = f'<p><a href="mailto:{esc(v)}">{esc(v)}</a></p>'
            else:
                val = f'<p>{linkify(v) if v.startswith("https") else runs_html(paras[0]).strip()}</p>' if v else '<p></p>'
        rows.append(f'<tr><th data-highlight-colour="{LABEL}"><p><strong>{esc(label)}</strong></p></th><td>{val}</td></tr>')
    return ('<table data-table-width="1000" data-layout="default"><colgroup><col style="width: 300px;" /><col style="width: 700px;" /></colgroup><tbody>'
            + ''.join(rows) + '</tbody></table>')

def grid_table(tbl, rowspan_first=False, total_row=False, widths=None):
    trs = list(tbl.iter(qn('w:tr')))
    data = [[ (tc, ptext(tc).strip()) for tc in tr.findall(qn('w:tc'))] for tr in trs]
    out = []
    hdr = ''.join(f'<th data-highlight-colour="{BLUE}"><p><strong><span style="color: rgb(255,255,255);">{esc(t)}</span></strong></p></th>' for _, t in data[0])
    out.append(f'<tr>{hdr}</tr>')
    body = data[1:]
    # rowspan for first column (layer groups)
    spans = {}
    if rowspan_first:
        i = 0
        while i < len(body):
            j = i + 1
            while j < len(body) and body[j][0][1] == '': j += 1
            spans[i] = j - i; i = j
    for i, row in enumerate(body):
        cells = []
        is_total = total_row and i == len(body) - 1
        for k, (tc, t) in enumerate(row):
            if rowspan_first and k == 0:
                if i not in spans: continue
                rs = f' rowspan="{spans[i]}"' if spans[i] > 1 else ''
                cells.append(f'<td{rs} data-highlight-colour="{LABEL}"><p><strong>{esc(t)}</strong></p></td>')
                continue
            txt = f'<strong>{esc(t)}</strong>' if is_total else esc(t)
            hl = f' data-highlight-colour="{LABEL}"' if is_total else ''
            cells.append(f'<td{hl}><p>{txt}</p></td>')
        out.append('<tr>' + ''.join(cells) + '</tr>')
    cg = ''
    if widths:
        cg = '<colgroup>' + ''.join(f'<col style="width: {w}px;" />' for w in widths) + '</colgroup>'
    return f'<table data-table-width="1000" data-layout="default">{cg}<tbody>' + ''.join(out) + '</tbody></table>'

def image(fn):
    return (f'<ac:image ac:align="center" ac:layout="center" ac:width="1000" ac:alt="{fn}">'
            f'<ri:attachment ri:filename="{fn}" /></ac:image>')

def caption(p):
    t = ptext(p)
    a, _, b = t.partition('. ')
    return (f'<p style="text-align: center;"><span style="color: rgb(107,119,140);"><em><strong>{esc(a)}.</strong> {esc(b)}</em></span></p>')

def main(src, dst):
    d = Document(src)
    out = []
    tcount = 0
    in_list = False
    body = d.element.body
    for el in body.iterchildren():
        tag = el.tag.split('}')[1]
        if tag == 'p':
            ppr = el.find(qn('w:pPr'))
            st = ppr.find(qn('w:pStyle')).get(qn('w:val')) if ppr is not None and ppr.find(qn('w:pStyle')) is not None else ''
            t = ptext(el).strip()
            if st != 'ListBullet1' and in_list:
                out.append('</ul>'); in_list = False
            blips = [b.get(qn('r:embed')) for b in el.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}blip')]
            if blips:
                out.append(image(FIG[blips[0]])); continue
            if st == 'Eyebrow':
                out.append(f'<p><span style="color: rgb(0,50,166);"><strong>{esc(t).replace("•", "&#183;")}</strong></span></p>')
            elif st == 'Title1':
                out.append(f'<h1>{esc(t)}</h1>')
            elif st == 'Subtitle1':
                out.append(f'<p><span style="color: rgb(107,119,140);"><em>{esc(t)}</em></span></p>')
                out.append('<ac:structured-macro ac:name="toc" ac:schema-version="1"><ac:parameter ac:name="maxLevel">2</ac:parameter><ac:parameter ac:name="minLevel">2</ac:parameter></ac:structured-macro>')
            elif st == 'Heading11':
                out.append(f'<h2>{esc(t)}</h2>')
            elif st == 'Heading21':
                out.append(f'<h3>{esc(t)}</h3>')
            elif st == 'CaptionSmall':
                out.append(caption(el))
            elif st == 'ListBullet1':
                if not in_list: out.append('<ul>'); in_list = True
                out.append(f'<li><p>{runs_html(el).strip()}</p></li>')
            elif st == 'Small' or not t:
                continue
            else:
                out.append(f'<p>{runs_html(el).strip()}</p>')
        elif tag == 'tbl':
            tcount += 1
            tcs = list(el.iter(qn('w:tc')))
            first = ptext(tcs[0]).strip()
            f = fill(tcs[0])
            if first.startswith('PURPOSE'):
                out.append(panel(tcs[0], 'PURPOSE', '#EAF2FB', BLUE))
            elif first.startswith('HOST CAPACITY'):
                out.append(panel(tcs[0], 'HOST CAPACITY', '#EAF2FB', BLUE))
            elif first.startswith('ASSUMPTIONS'):
                out.append(panel(tcs[0], 'ASSUMPTIONS', '#E8F4EC', '#2E7D4F'))
            elif f == 'F4F7FB':
                out.append(kv_table(el))
            elif first == 'Layer':
                out.append(grid_table(el, rowspan_first=True, widths=[170, 300, 530]))
            elif first == 'Service':
                out.append(grid_table(el, total_row=True, widths=[260, 600, 140]))
            elif first == 'ECS service':
                out.append(grid_table(el, widths=[180, 220, 220, 380]))
            else:
                out.append(grid_table(el))
    if in_list: out.append('</ul>')
    xml = ''.join(out)
    # source note
    xml = ('<ac:structured-macro ac:name="info" ac:schema-version="1"><ac:rich-text-body><p>Source: <em>CSRD_for_Unified_Editorial_Platform-POC_v3.docx</em> (7 Dec 2026). '
           'The Word document is the reference copy; this page mirrors its 8 sections, 3 figures and tables.</p></ac:rich-text-body></ac:structured-macro>') + xml
    open(dst, 'w').write(xml)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
