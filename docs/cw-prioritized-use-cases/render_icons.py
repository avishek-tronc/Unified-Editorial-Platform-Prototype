"""Render one 96px PNG icon per use case (stage colour + white lucide glyph) into icons/.
Needs lucide-static from npm at $LUCIDE (default /home/user/w/node_modules/lucide-static/icons)."""
import os, re, json, subprocess
from content import UC, STAGES
L = os.environ.get('LUCIDE', '/home/user/w/node_modules/lucide-static/icons')
os.makedirs('icons', exist_ok=True)
jobs = []
for sl, t, *_, st, ic, _r, _ro in UC + [('Workflow', '', '', '', '', '', 'WS', 'app-window', '', '')]:
    svg = open(f'{L}/{ic}.svg').read()
    inner = re.search(r'<svg[^>]*>(.*)</svg>', svg, re.S).group(1)
    col = STAGES[st][1]
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96">'
           f'<rect width="96" height="96" rx="22" fill="{col}"/>'
           f'<g transform="translate(22,22) scale(2.1667)" fill="none" stroke="#fff" stroke-width="2.1" '
           f'stroke-linecap="round" stroke-linejoin="round">{inner}</g></svg>')
    p = os.path.abspath(f'icons/CW-UseCase-{sl}.svg'); open(p, 'w').write(out)
    jobs.append([p, p[:-4] + '.png'])
json.dump(jobs, open('/tmp/icon_jobs.json', 'w'))
subprocess.run(['node', '-e', """
const {chromium}=require('playwright');const jobs=require('/tmp/icon_jobs.json');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:96,height:96}});
for(const [s,o] of jobs){await p.goto('file://'+s);await p.screenshot({path:o,omitBackground:true});}await b.close();})();"""], check=True)
print(len(jobs))
