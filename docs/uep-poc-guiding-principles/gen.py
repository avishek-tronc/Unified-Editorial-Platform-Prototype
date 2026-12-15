"""Build HTML figures + icon pages for the UEP POC Guiding Principles Confluence page."""
import os, re, json

NM = '/tmp/cf/node_modules'
OUT = '/tmp/cf/out'
os.makedirs(OUT, exist_ok=True)
NAVY, BLUE, INK, MUTED, LINE, TINT = '#001E44', '#0032A6', '#1F2937', '#64748B', '#C7D2DE', '#F4F7FB'


def lucide(name, color=BLUE, size=24, sw=2):
    s = open(f'{NM}/lucide-static/icons/{name}.svg').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = s.replace('stroke="currentColor"', f'stroke="{color}"').replace('stroke-width="2"', f'stroke-width="{sw}"')
    s = re.sub(r'width="24"\s+height="24"', f'width="{size}" height="{size}"', s)
    return s


def aws(name, size=40):
    s = open(f'{NM}/aws-icons/icons/architecture-service/{name}.svg').read()
    s = re.sub(r'<\?xml.*?\?>', '', s)
    s = re.sub(r'<svg ', f'<svg width="{size}" height="{size}" ', s, count=1)
    return s


def brand(name, size=36):
    data = json.load(open(f'{NM}/simple-icons/data/simple-icons.json')) if os.path.exists(f'{NM}/simple-icons/data/simple-icons.json') else None
    s = open(f'{NM}/simple-icons/icons/{name}.svg').read()
    hexc = BRAND_HEX.get(name, '333333')
    s = s.replace('<svg ', f'<svg width="{size}" height="{size}" fill="#{hexc}" ', 1)
    return s


BRAND_HEX = {'terraform': '844FBA', 'docker': '2496ED', 'react': '149ECA', 'fastapi': '009688', 'python': '3776AB',
             'postgresql': '4169E1', 'githubactions': '2088FF', 'claude': 'D97757', 'nginx': '009639', 'pytest': '0A9EDC',
             'jira': '0052CC'}

CSS = f"""
*{{box-sizing:border-box}} body{{margin:0;font-family:'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:{INK};background:#fff}}
.wrap{{padding:28px 32px;width:1200px}}
h1{{font-size:22px;color:{NAVY};margin:0 0 4px}} .sub{{color:{MUTED};font-size:14px;margin-bottom:22px}}
"""


def page(body, w=1200):
    return f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="wrap" id="fig" style="width:{w}px">{body}</div></body></html>'


# ---------- Figure 1: guiding principles ----------
PRINC = [
    ('layers', 'Framework first, use case second', 'Shared code lives in the framework. A use case is a workflow, a prompt and an output schema.'),
    ('laptop', 'Local first, then AWS', 'Full stack in Docker Compose with LocalStack, MinIO, Postgres and a mock model. AWS runs the same images.'),
    ('target', 'Build only the "Now" column', 'Each capability starts at its "Now" level. "Later" items stay interfaces until a use case needs them.'),
    ('file-cog', 'Workflows are configuration', 'Solution, version, runtime, retrieval and human review are YAML in git. New agent = new YAML + prompt.'),
    ('gauge', 'Evaluation from day one', 'Golden set, LLM judge and metrics run in CI, so every prompt or model change is scored.'),
    ('shield-check', 'Manuscripts stay in the boundary', 'No manuscript text in logs. KMS encryption, Guardrails for PII, data stays in the account.'),
    ('code-xml', 'Infrastructure as code only', 'Every resource from Terraform: DEV is rebuilt or destroyed at will; Stage is the same modules.'),
]


def principles():
    cards = ''
    for i, (ic, t, d) in enumerate(PRINC, 1):
        cards += f'''<div class="card"><div class="top"><div class="ic">{lucide(ic, '#fff', 26)}</div><div class="num">{i:02d}</div></div>
<div class="t">{t}</div><div class="d">{d}</div></div>'''
    css = f'''<style>.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}}
.card{{border:1px solid {LINE};border-radius:12px;padding:18px;background:#fff;border-top:4px solid {BLUE}}}
.top{{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}}
.ic{{width:48px;height:48px;border-radius:50%;background:{BLUE};display:flex;align-items:center;justify-content:center}}
.num{{font-size:26px;font-weight:700;color:{LINE}}} .t{{font-weight:700;font-size:16px;color:{NAVY};margin-bottom:6px}}
.d{{font-size:13.5px;line-height:1.45;color:#334155}}
.goal{{grid-column:span 1;background:{NAVY};border-radius:12px;padding:20px;color:#fff;display:flex;flex-direction:column;justify-content:center}}
.goal .g1{{font-size:13px;opacity:.75;text-transform:uppercase;letter-spacing:.08em}} .goal .g2{{font-size:18px;font-weight:700;margin-top:6px;line-height:1.35}}</style>'''
    goal = '<div class="goal"><div class="g1">Outcome</div><div class="g2">One reusable AI framework, proven on MSC Summary, ready for the next five agents</div></div>'
    body = css + '<h1>Seven principles for building the Base AI Framework</h1><div class="sub">Every design and delivery choice in the POC is checked against these</div>' + f'<div class="grid">{cards}{goal}</div>'
    open(f'{OUT}/fig1.html', 'w').write(page(body))


# ---------- Figure 2: framework scope ----------
CAPS = [
    ('log-in', 'Entry and controls', ['Async API: 202 + run_id', 'Presigned upload', 'Cognito JWT, correlation ID'], 'Polling / SSE, A2A connector'),
    ('refresh-cw', 'Incremental processing', ['Result reuse', 'Key = doc hash + workflow + prompt version'], 'Change detection, planner'),
    ('cpu', 'Runtime and execution', ['Sequential runner', 'SQS claim, retries, DLQ', 'Run states'], 'Parallel runner, LangGraph'),
    ('brain', 'Intelligence services', ['Bedrock Converse adapter + mock', 'Versioned prompts', 'Guardrails'], 'Model router, Knowledge Bases'),
    ('plug', 'Integration', ['S3 documents, Aurora records', 'python-docx parsing', 'EventBridge events to TR'], 'MCP tools, enterprise adapters'),
    ('scale', 'Result and governance', ['Output contract: result, rationale, sources, confidence', 'Run log, token + cost metrics'], 'Audit trail, policy enforcement'),
]
AGENTS = [('file-text', 'MSC Summary', True), ('shield-check', 'Validation & Integrity', False), ('book-open', 'Journal Fitment', False),
          ('arrow-right-left', 'Transfer', False), ('user-check', 'Editor Auto Assignment', False), ('users', 'Reviewer Look-up', False)]
AWS = [('AmazonAPIGateway', 'API Gateway'), ('AmazonCognito', 'Cognito'), ('AmazonElasticContainerService', 'ECS on EC2'),
       ('AmazonSimpleQueueService', 'SQS + DLQ'), ('AmazonSimpleStorageService', 'S3'), ('AmazonAurora', 'Aurora PostgreSQL'),
       ('AmazonBedrock', 'Bedrock'), ('AmazonEventBridge', 'EventBridge'), ('AmazonCloudWatch', 'CloudWatch'), ('AWSXRay', 'X-Ray'),
       ('AWSKeyManagementService', 'KMS')]
TECH = [('python', 'Python'), ('fastapi', 'FastAPI'), ('react', 'React'), ('postgresql', 'pgvector'), ('docker', 'Docker'),
        ('terraform', 'Terraform'), ('githubactions', 'CI'), ('pytest', 'pytest'), ('claude', 'Claude')]


def scope():
    ag = ''
    for ic, n, now in AGENTS:
        cls = 'ag now' if now else 'ag'
        tag = '<span class="pill">POC</span>' if now else '<span class="pill later">Phase 2-3</span>'
        ag += f'<div class="{cls}"><div style="display:flex;gap:8px;align-items:center">{lucide(ic, "#fff" if now else MUTED, 20)}<span>{n}</span></div>{tag}</div>'
    caps = ''
    for i, (ic, n, nows, later) in enumerate(CAPS, 1):
        lis = ''.join(f'<li>{x}</li>' for x in nows)
        caps += f'''<div class="cap"><div class="ch"><div class="cic">{lucide(ic, BLUE, 22)}</div><div><div class="cn">{i}</div><div class="ct">{n}</div></div></div>
<div class="lbl">Now (POC)</div><ul>{lis}</ul><div class="later"><b>Later:</b> {later}</div></div>'''
    awsh = ''.join(f'<div class="lg">{aws(f, 38)}<span>{n}</span></div>' for f, n in AWS)
    tech = ''.join(f'<div class="lg">{brand(f, 30)}<span>{n}</span></div>' for f, n in TECH)
    css = f'''<style>.band{{border-radius:12px;padding:14px 16px;margin-bottom:12px}}
.bl{{font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:{MUTED};margin-bottom:10px}}
.sol{{background:{TINT};border:1px solid {LINE}}} .agents{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}}
.ag{{display:flex;flex-direction:column;align-items:flex-start;justify-content:space-between;gap:8px;min-height:92px;border:1px dashed {LINE};border-radius:10px;padding:10px;font-size:13.5px;font-weight:600;color:{MUTED};background:#fff;flex-wrap:wrap}}
.ag.now{{background:{BLUE};border:1px solid {BLUE};color:#fff}} .pill{{font-size:10.5px;padding:2px 7px;border-radius:9px;background:#fff;color:{BLUE};font-weight:700;}}
.pill.later{{background:{TINT};color:{MUTED};border:1px solid {LINE}}}
.fw{{border:2px solid {BLUE};background:#fff}} .caps{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}}
.reg{{margin-top:10px;background:{NAVY};color:#fff;border-radius:8px;padding:8px 12px;font-size:13px;display:flex;gap:10px;align-items:center}}
.cap{{border:1px solid {LINE};border-radius:10px;padding:12px;background:#fff}} .ch{{display:flex;gap:10px;align-items:center;margin-bottom:8px}}
.cic{{width:40px;height:40px;border-radius:10px;background:#E8EEFB;display:flex;align-items:center;justify-content:center;flex:none}}
.cn{{font-size:11px;color:{MUTED};font-weight:700}} .ct{{font-size:14px;font-weight:700;color:{NAVY};line-height:1.2}}
.lbl{{font-size:10.5px;font-weight:700;color:{BLUE};text-transform:uppercase;letter-spacing:.06em}}
ul{{margin:4px 0 8px;padding-left:16px;font-size:12.5px;line-height:1.4;color:#334155}} li{{margin-bottom:2px}}
.later{{font-size:11.5px;color:{MUTED};border-top:1px dashed {LINE};padding-top:6px}}
.found{{background:#FFF8F0;border:1px solid #F5D7B5}} .logos{{display:flex;flex-wrap:wrap;gap:6px 4px}}
.lg{{display:flex;flex-direction:column;align-items:center;gap:4px;width:96px;font-size:11.5px;color:#334155;text-align:center}}
.tech{{background:#fff;border:1px solid {LINE}}}</style>'''
    body = css + '<h1>Six framework capabilities, built at the "Now" level, carry the first use case</h1>' \
        '<div class="sub">MSC Summary is the only solution in the POC; the next five agents reuse the same core</div>' \
        f'<div class="band sol"><div class="bl">AI solutions (use cases)</div><div class="agents">{ag}</div></div>' \
        f'<div class="band fw"><div class="bl" style="color:{BLUE}">Base AI Framework: six capabilities</div><div class="caps">{caps}</div>' \
        f'<div class="reg">{lucide("git-branch", "#fff", 18)}<span><b>Workflow + prompt registries (YAML in git)</b> tie the modules together: the worker reads the workflow and runs its steps through the runtime</span></div></div>' \
        f'<div class="band found"><div class="bl">AWS DEV foundation (Terraform managed, private VPC, VPC endpoints)</div><div class="logos">{awsh}</div></div>' \
        f'<div class="band tech"><div class="bl">Stack and tooling</div><div class="logos">{tech}</div></div>'
    open(f'{OUT}/fig2.html', 'w').write(page(body))


# ---------- Figure 3: delivery timeline ----------
ROWS = [  # key, label, icon, start, end, kind
    ('prep', 'WS6 approvals, Terraform', 'terraform', '2026-12-15', '2026-12-23', 'bar'),
    ('build', 'WS1-WS5 local build', 'hammer', '2026-12-15', '2026-12-23', 'bar'),
    ('local', 'Local end to end', 'laptop', '2026-12-23', '2026-12-23', 'gate'),
    ('holiday', 'Holiday buffer', 'tree-palm', '2026-12-24', '2027-01-01', 'buffer'),
    ('deploy', 'DEV apply and smoke test', 'cloud-upload', '2027-01-04', '2027-01-08', 'bar'),
    ('live', 'DEV live', 'rocket', '2027-01-08', '2027-01-08', 'gate'),
    ('golden', 'Golden set run', 'flask-conical', '2027-01-11', '2027-01-15', 'bar'),
    ('calib', 'Calibrate, throughput', 'gauge', '2027-01-13', '2027-01-20', 'bar'),
    ('gonogo', 'POC result, go / no-go', 'flag', '2027-01-22', '2027-01-22', 'key'),
    ('close', 'Close-out or hand over', 'calendar-check', '2027-01-25', '2027-02-05', 'bar'),
]


def timeline():
    import datetime as dt
    d = lambda s: dt.date.fromisoformat(s)
    lo, hi = d('2026-12-14'), d('2027-02-08')
    L, W = 300, 700  # chart left, width
    X = lambda s: L + (d(s) - lo).days / (hi - lo).days * W
    rh, y0 = 46, 70
    H = y0 + rh * len(ROWS) + 20
    mon = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    fmt = lambda s: f'{d(s).day} {mon[d(s).month - 1]}'
    svg = [f'<svg width="1140" height="{H}" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI,Roboto,Arial">']
    # phase bands
    phases = [('Build locally', '2026-12-14', '2026-12-24', '#E8EEFB'), ('Buffer', '2026-12-24', '2027-01-04', '#F1F5F9'),
              ('Deploy, run, calibrate', '2027-01-04', '2027-01-25', '#E6F4EA'), ('Close-out', '2027-01-25', '2027-02-08', '#FFF4E5')]
    for n, a, b, c in phases:
        svg.append(f'<rect x="{X(a)}" y="8" width="{X(b) - X(a)}" height="24" rx="6" fill="{c}"/><text x="{(X(a) + X(b)) / 2}" y="25" text-anchor="middle" font-size="12.5" font-weight="700" fill="{NAVY}">{n}</text>')
    wk = lo
    while wk <= hi:
        x = X(wk.isoformat())
        svg.append(f'<line x1="{x}" x2="{x}" y1="52" y2="{H - 10}" stroke="#E5E9F0"/><text x="{x}" y="48" text-anchor="middle" font-size="12" fill="{MUTED}">{fmt(wk.isoformat())}</text>')
        wk += dt.timedelta(days=7)
    gx = X('2027-01-22')
    svg.append(f'<line x1="{gx}" x2="{gx}" y1="52" y2="{H - 10}" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="5 4"/>')
    for i, (k, lab, ic, a, b, kind) in enumerate(ROWS):
        y = y0 + i * rh + rh / 2
        if i % 2 == 0:
            svg.append(f'<rect x="0" y="{y - rh / 2}" width="1140" height="{rh}" fill="#FAFBFD"/>')
    # re-draw gridlines would be hidden by zebra; draw zebra first instead
    zebra = [s for s in svg if 'fill="#FAFBFD"' in s]
    svg = [svg[0]] + zebra + [s for s in svg[1:] if s not in zebra]
    for i, (k, lab, ic, a, b, kind) in enumerate(ROWS):
        y = y0 + i * rh + rh / 2
        icon = brand(ic, 20) if ic == 'terraform' else lucide(ic, BLUE if kind != 'buffer' else MUTED, 20)
        icon = icon.replace('<svg', f'<svg x="16" y="{y - 10}"', 1)
        svg.append(icon)
        weight = 700 if kind in ('key', 'gate') else 500
        svg.append(f'<text x="48" y="{y + 5}" font-size="14.5" font-weight="{weight}" fill="{MUTED if kind == "buffer" else INK}">{lab}</text>')
        if a == b:
            c = BLUE if kind == 'key' else NAVY
            s = 11 if kind == 'key' else 9
            svg.append(f'<path d="M{X(a)} {y - s}l{s} {s}l-{s} {s}l-{s} -{s}z" fill="{c}"/>')
            svg.append(f'<text x="{X(a) + s + 8}" y="{y + 5}" font-size="13" font-weight="700" fill="{c}">{fmt(a)}</text>')
        else:
            fill, stroke = ('#E2E8F0', '#94A3B8') if kind == 'buffer' else ('#C9D7F5', BLUE)
            dash = ' stroke-dasharray="4 3"' if kind == 'buffer' else ''
            svg.append(f'<rect x="{X(a)}" y="{y - 9}" width="{X(b) - X(a)}" height="18" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.25"{dash}/>')
            txt = f'{fmt(a)} to {fmt(b)}'
            if X(b) + 150 < gx or X(a) > gx:
                svg.append(f'<text x="{X(b) + 10}" y="{y + 5}" font-size="12.5" fill="{MUTED}">{txt}</text>')
            else:
                svg.append(f'<text x="{X(a) - 10}" y="{y + 5}" text-anchor="end" font-size="12.5" fill="{MUTED}">{txt}</text>')
    svg.append('</svg>')
    legend = f'''<div style="display:flex;gap:22px;font-size:12.5px;color:{MUTED};margin-top:6px">
<span><svg width="26" height="12"><rect x="1" y="1" width="24" height="10" rx="5" fill="#C9D7F5" stroke="{BLUE}"/></svg> Work</span>
<span><svg width="14" height="14"><path d="M7 0l7 7l-7 7l-7-7z" fill="{NAVY}"/></svg> Gate</span>
<span><svg width="14" height="14"><path d="M7 0l7 7l-7 7l-7-7z" fill="{BLUE}"/></svg> POC result</span>
<span><svg width="26" height="12"><rect x="1" y="1" width="24" height="10" rx="5" fill="#E2E8F0" stroke="#94A3B8" stroke-dasharray="4 3"/></svg> Buffer, no critical-path work</span></div>'''
    body = '<h1>POC result and go / no-go on 22 Jan 2027</h1><div class="sub">Proposed re-baseline: local build runs while AWS DEV is provisioned; if DEV is ready earlier, every later date moves up</div>' + ''.join(svg) + legend
    open(f'{OUT}/fig3.html', 'w').write(page(body))


# ---------- small icons for tables ----------
ICONS = {
    'ws1': ('lucide', 'boxes'), 'ws2': ('lucide', 'database'), 'ws3': ('lucide', 'webhook'), 'ws4': ('brand', 'react'),
    'ws5': ('lucide', 'activity'), 'ws6': ('brand', 'terraform'), 'ws7': ('lucide', 'flask-conical'),
    'st1': ('lucide', 'hammer'), 'st2': ('brand', 'terraform'), 'st3': ('lucide', 'cloud-upload'), 'st4': ('lucide', 'flask-conical'),
    'st5': ('lucide', 'gauge'), 'st6': ('lucide', 'flag'), 'st7': ('lucide', 'calendar-check'),
}


def icons():
    html = ''
    for k, (t, n) in ICONS.items():
        inner = brand(n, 34) if t == 'brand' else lucide(n, BLUE, 34)
        html += f'<div class="i" id="{k}" style="width:64px;height:64px;border-radius:14px;background:#E8EEFB;display:flex;align-items:center;justify-content:center;margin:6px">{inner}</div>'
    open(f'{OUT}/icons.html', 'w').write(f'<html><body style="margin:0;display:flex;flex-wrap:wrap;background:#fff">{html}</body></html>')
    json.dump(list(ICONS), open(f'{OUT}/icons.json', 'w'))


principles(); scope(); timeline(); icons()
print('ok')
