"""Shared colour coding for the 8 module workflow figures (static, no animation).
Same path palette as the All Modules overall workflow (Figure ALL-1)."""

INK, MUT = '#0f172a', '#475569'
P = {  # path type -> (colour, dash, legend label)
    'main':     ('#0F172A', '',      'Main manuscript path'),
    'config':   ('#64748B', '3 5',   'Configuration applies'),
    'proceed':  ('#15803D', '',      'Ready / released: proceeds'),
    'hold':     ('#B45309', '',      'Concern: hold or quarantine'),
    'rework':   ('#0891B2', '8 6',   'Correction / revision loop'),
    'transfer': ('#1D4ED8', '8 6',   'Transfer to another journal'),
    'renew':    ('#7C3AED', '8 6',   'Replenish / renew loop'),
    'reopen':   ('#BE185D', '8 6',   'Re-opens an earlier stage'),
    'handoff':  ('#475569', '2 5',   'Handoff to another module'),
    'exchange': ('#7C3AED', '',      'Exchange between participants'),
    'stop':     ('#B91C1C', '',      'Rejected / stopped'),
}


def markers():
    return ''.join(
        f'<marker id="p_{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" '
        f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for k, (c, _, _) in P.items())


def path(o, d, kind='main', sw=None, head=True):
    c, dash, _ = P[kind]
    sw = sw or (3 if kind == 'main' else 2.6)
    da = f' stroke-dasharray="{dash}"' if dash else ''
    mk = f' marker-end="url(#p_{kind})"' if head else ''
    o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}"{da} stroke-linejoin="round"{mk}/>')


def badge(o, cx, cy, n, col, mvp, r=17, fs=16):
    """Filled number = MVP use case; white with coloured ring = after MVP."""
    if mvp:
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}"/>')
        o.append(f'<text x="{cx}" y="{cy+fs*.37}" text-anchor="middle" font-size="{fs}" font-weight="800" fill="#fff">{n}</text>')
    else:
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r-1.5}" fill="#fff" stroke="{col}" stroke-width="3"/>')
        o.append(f'<text x="{cx}" y="{cy+fs*.37}" text-anchor="middle" font-size="{fs}" font-weight="800" fill="{col}">{n}</text>')


def _ranges(nums):
    nums = sorted(nums); out = []; s = p = nums[0]
    for n in nums[1:]:
        if n == p + 1: p = n; continue
        out.append(f'{s}' if s == p else f'{s}-{p}'); s = p = n
    out.append(f'{s}' if s == p else f'{s}-{p}')
    return ', '.join(out)


def legend(o, y, x0, x1, stages, uc, paths, extra=(), stage_idx=6):
    """Draws the legend box from y; returns its height. stages: dict code -> (name, colour);
    uc: content.UC rows (n, ..., MVP at [4], stage code at [stage_idx]); paths: kinds used."""
    by = {}
    for u in uc: by.setdefault(u[stage_idx], []).append(u[0])
    st = sorted([(k, v[0], v[1]) for k, v in stages.items() if k in by], key=lambda r: min(by[r[0]]))
    per = 4 if len(st) > 4 else len(st)
    cw = (x1 - x0 - 130) / per
    rows_st = (len(st) + per - 1) // per
    pw = (x1 - x0 - 130) / 4
    rows_p = (len(paths) + 3) // 4
    h = 22 + rows_st * 30 + 14 + rows_p * 30 + 14 + 30 + 14
    o.append(f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="{h}" rx="14" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>')
    yy = y + 34
    o.append(f'<text x="{x0+18}" y="{yy}" font-size="15" font-weight="800" fill="{INK}">Stages</text>')
    for i, (k, name, col) in enumerate(st):
        cx = x0 + 120 + (i % per) * cw; cy = yy + (i // per) * 30
        o.append(f'<rect x="{cx}" y="{cy-15}" width="20" height="20" rx="5" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-width="2.5"/>')
        o.append(f'<text x="{cx+28}" y="{cy}" font-size="14" font-weight="700" fill="{col}">{name.replace("&", "&amp;")}'
                 f'<tspan font-weight="400" fill="{MUT}">  ({_ranges(by[k])})</tspan></text>')
    yy += rows_st * 30 + 14
    o.append(f'<line x1="{x0+18}" y1="{yy-22}" x2="{x1-18}" y2="{yy-22}" stroke="#e2e8f0"/>')
    o.append(f'<text x="{x0+18}" y="{yy}" font-size="15" font-weight="800" fill="{INK}">Paths</text>')
    for i, k in enumerate(paths):
        k, lbl = k if isinstance(k, tuple) else (k, P[k][2])
        px = x0 + 120 + (i % 4) * pw; py = yy + (i // 4) * 30 - 5
        path(o, f'M{px} {py} H{px+46}', k)
        o.append(f'<text x="{px+58}" y="{py+5}" font-size="14" fill="{INK}">{lbl}</text>')
    yy += rows_p * 30 + 14
    o.append(f'<line x1="{x0+18}" y1="{yy-22}" x2="{x1-18}" y2="{yy-22}" stroke="#e2e8f0"/>')
    o.append(f'<text x="{x0+18}" y="{yy}" font-size="15" font-weight="800" fill="{INK}">Markers</text>')
    nm = sum(1 for u in uc if str(u[4]).upper().startswith('Y'))
    mx = x0 + 120
    badge(o, mx + 12, yy - 5, 'n', '#334155', True, 12, 13)
    o.append(f'<text x="{mx+32}" y="{yy}" font-size="14" fill="{INK}">MVP use case ({nm})</text>')
    mx += 220
    badge(o, mx + 12, yy - 5, 'n', '#334155', False, 12, 13)
    o.append(f'<text x="{mx+32}" y="{yy}" font-size="14" fill="{INK}">After MVP ({len(uc)-nm})</text>')
    mx += 200
    o.append(f'<path d="M{mx+12} {yy-19} L{mx+30} {yy-5} L{mx+12} {yy+9} L{mx-6} {yy-5} Z" fill="#fff" stroke="{INK}" stroke-width="2"/>')
    o.append(f'<text x="{mx+40}" y="{yy}" font-size="14" fill="{INK}">Decision</text>')
    mx += 140
    for col, dash, lbl in extra:
        o.append(f'<rect x="{mx}" y="{yy-16}" width="24" height="20" rx="5" fill="#fff" stroke="{col}" stroke-width="2"'
                 f'{f" stroke-dasharray=\"{dash}\"" if dash else ""}/>')
        o.append(f'<text x="{mx+32}" y="{yy}" font-size="14" fill="{INK}">{lbl}</text>')
        mx += 48 + len(lbl) * 7.4
    return h
