import sys, html
sys.path.insert(0, '.')
from content import TRACKS
e = html.escape
cols = []
for code, name, color, when, eta, tasks in TRACKS:
    boxes = []
    for n, t, subs, _ in tasks:
        lis = ''.join(f'<li>{e(s)}</li>' for s in subs)
        boxes.append(f'<div class="task" style="border-left-color:{color}"><div class="th"><span class="num" style="background:{color}">{n}</span>{e(t)}</div><ul>{lis}</ul></div>')
    cols.append(f'''<div class="lane"><div class="hdr" style="background:{color}"><div class="code">Track {code}</div><div class="name">{e(name)}</div></div>
<div class="when" style="color:{color}">{e(when)}</div><div class="tasks">{'<div class="down">&#9660;</div>'.join(boxes)}</div>
<div class="gate" style="border-color:{color};color:{color}">Exit: ETA {e(eta)}</div></div>''')
body = '<div class="arrow">&#10148;</div>'.join(cols)
page = f'''<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;font-family:Arial,Helvetica,sans-serif;background:#fff;color:#1d2433}}
.wrap{{width:1760px;padding:28px 30px}}
h1{{margin:0 0 4px;font-size:30px;color:#0033A0}} .sub{{color:#5b6b7f;font-size:17px;margin-bottom:22px}}
.row{{display:flex;align-items:stretch}} .lane{{flex:1;display:flex;flex-direction:column;background:#F4F7FC;border:1px solid #B4C7E7;border-radius:10px;overflow:hidden}}
.arrow{{display:flex;align-items:center;font-size:34px;color:#0033A0;padding:0 8px}}
.hdr{{color:#fff;padding:12px 16px;height:96px;box-sizing:border-box}} .code{{font-size:13px;letter-spacing:1px;text-transform:uppercase;opacity:.85}} .name{{font-size:21px;font-weight:bold;margin-top:2px}}
.when{{font-size:14px;font-weight:bold;padding:10px 16px 4px}}
.tasks{{padding:6px 14px 10px;flex:1}}
.task{{background:#fff;border:1px solid #D5DEEE;border-left:5px solid;border-radius:6px;padding:10px 12px}}
.th{{font-weight:bold;font-size:16px;display:flex;align-items:center;gap:8px}}
.num{{display:inline-flex;align-items:center;justify-content:center;min-width:26px;height:26px;border-radius:13px;color:#fff;font-size:13px}}
ul{{margin:6px 0 0 0;padding-left:20px;font-size:13.5px;line-height:1.4;color:#33415c}}
.down{{text-align:center;color:#8aa0c8;font-size:13px;line-height:18px}}
.gate{{margin:0 14px 14px;border:1.5px dashed;border-radius:6px;padding:7px 10px;font-size:13.5px;font-weight:bold;text-align:center;background:#fff}}
.foot{{margin-top:16px;font-size:13.5px;color:#5b6b7f}}
</style></head><body><div class="wrap">
<h1>MSC Summary POC: primary tasks and sub-tasks</h1>
<div class="sub">Eleven tasks from the deck's provisioning and execution levers, grouped into four tracks that run in sequence</div>
<div class="row">{body}</div>
<div class="foot">Numbers match levers 1–11 on the deck slide "Workflow steps for Environment provisioning and use case execution" and the SL NO# in the status tracking table. Deck phases: Prepare 1–3, Build 4–6, Execute 7–10, Close 11. Final result 18 Dec 2026; decommission or hand over to POC 2–3 by 8 Jan 2027.</div>
</div></body></html>'''
open(sys.argv[1], 'w').write(page)
