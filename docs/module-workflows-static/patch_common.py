import re, sys
f = sys.argv[1]; s = open(f).read()
if 'uepstyle' not in s:
    s = re.sub(r'(from content import [^\n]+\n)', r"\1import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))\nfrom uepstyle import path as P, badge, legend, markers\nMVP = {u[0]: u[4] == 'YES' for u in UC}\n", s, count=1)
    pat = re.compile(r"    o\.append\(f'<circle cx=\"\{x\+26\}\" cy=\"\{([^}]+)\}\" r=\"17\" fill=\"\{col\}\"/>'\)\n    o\.append\(f'<text x=\"\{x\+26\}\" y=\"\{[^}]+\}\" text-anchor=\"middle\" font-size=\"(\d+)\" font-weight=\"800\" fill=\"#fff\">\{n\}</text>'\)")
    s, k = pat.subn(lambda m: f"    badge(o, x + 26, {m.group(1)}, n, col, MVP[n], fs={m.group(2)})", s)
    print('badges', k)
    s, k = re.subn(r"\]\) \+ '</defs>'\)", "]) + markers() + '</defs>')", s); print('defs', k)
open(f, 'w').write(s)
