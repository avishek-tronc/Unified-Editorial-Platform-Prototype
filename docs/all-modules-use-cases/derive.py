"""Derive ratings, dependencies and flags for the consolidated rows from the module page use cases (modules/<CODE>.py)."""
import importlib.util, os, re
from consolidated import ROWS, MODULES, PROPOSED
HERE = os.path.dirname(os.path.abspath(__file__))
CODES = [m[0] for m in MODULES]
def _load(m):
    s = importlib.util.spec_from_file_location('mod_' + m, f'{HERE}/modules/{m}.py'); mod = importlib.util.module_from_spec(s); s.loader.exec_module(mod); return mod
SRC = {m: {u[0]: u for u in _load(m).UC} for m in CODES}
PR = ["Must Have", "Should Have", "Could Have", "Nice to Have"]
CX = ["High", "Medium", "Low"]

def merge_deps(owner, deps):
    groups, keys = {}, {}
    for d in deps:
        for item in [x.strip() for x in d.split(';') if x.strip()]:
            if item in ('None', 'None (foundation)'): continue
            m = re.match(r'^(.*?)\s*\((.*)\)$', item)
            head, par = (m.group(1), [p.strip() for p in m.group(2).split(',')]) if m else (item, [])
            if head == owner: continue
            if head.startswith('All modules'): head, par = 'All modules', []
            key = head.lower().split(' /')[0]
            if key not in keys: keys[key] = head
            g = groups.setdefault(keys[key], [])
            for p in par:
                if p not in g: g.append(p)
    return '; '.join(h + (f' ({", ".join(p)})' if p else '') for h, p in groups.items()) or 'None'

def rows():
    out = []
    for i, (own, title, cov, icon) in enumerate(ROWS, 1):
        src = [SRC[m][n] for m, n in cov]
        pri = min((u[2] for u in src), key=PR.index)
        cpx = min((u[3] for u in src), key=CX.index)
        mvp = 'YES' if any(u[4] == 'YES' for u in src) else 'NO'
        dep = merge_deps(own, [u[5] for u in src])
        prop = any(n in PROPOSED[m] for m, n in cov)
        cross = sorted({m for m, _ in cov if m != own}, key=CODES.index)
        out.append(dict(sl=i, mod=own, title=title, cov=cov, icon=icon, pri=pri, cpx=cpx, mvp=mvp, dep=dep, prop=prop, cross=cross))
    return out

if __name__ == '__main__':
    for r in rows(): print(r['sl'], r['mod'], r['pri'][0], r['cpx'][0], r['mvp'][0], 'P' if r['prop'] else '-', r['cross'], '|', r['dep'])
