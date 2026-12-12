"""Render one 96px PNG icon per consolidated use case (module colour + white lucide glyph) into icons/UEP-UC-<n>.png.
Needs lucide-static from npm at $LUCIDE (default /home/user/w/node_modules/lucide-static/icons)."""
import os, re, json, subprocess
from derive import rows
from consolidated import MODULES
COL = {m[0]: m[4] for m in MODULES}
L = os.environ.get('LUCIDE', '/home/user/w/node_modules/lucide-static/icons')
os.makedirs('icons', exist_ok=True)
jobs = []
for r in rows():
    inner = re.search(r'<svg[^>]*>(.*)</svg>', open(f'{L}/{r["icon"]}.svg').read(), re.S).group(1)
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96">'
           f'<rect width="96" height="96" rx="22" fill="{COL[r["mod"]]}"/>'
           f'<g transform="translate(22,22) scale(2.1667)" fill="none" stroke="#fff" stroke-width="2.1" '
           f'stroke-linecap="round" stroke-linejoin="round">{inner}</g></svg>')
    p = os.path.abspath(f'icons/UEP-UC-{r["sl"]}.svg'); open(p, 'w').write(out); jobs.append([p, p[:-4] + '.png'])
json.dump(jobs, open('/tmp/icon_jobs.json', 'w'))
subprocess.run(['node', '-e', """
const {chromium}=require('playwright');const jobs=require('/tmp/icon_jobs.json');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:96,height:96}});
for(const [s,o] of jobs){await p.goto('file://'+s);await p.screenshot({path:o,omitBackground:true});}await b.close();})();"""], check=True)
print(len(jobs))
