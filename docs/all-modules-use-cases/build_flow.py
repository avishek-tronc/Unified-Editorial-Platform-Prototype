"""Overall functional workflow across the 8 modules (Figure ALL-1) for page 3533275158.
Writes UEP_Overall_Functional_Workflow.svg (static, colour-coded by module, path type and outcome; no animation). Numbers in brackets are the consolidated use case Sl. No# on the page."""
import re
from xml.sax.saxutils import escape as E
from consolidated import MODULES

COL = {m[0]: m[4] for m in MODULES}
NAME = {m[0]: m[1] for m in MODULES}
W, H = 1840, 1580
MAIN = "#0F172A"
OUT = {"Accept": "#15803D", "Revise": "#0891B2", "Reject / withdraw": "#B91C1C", "Transfer": "#1D4ED8"}
MARK = {}
INK, MUT = "#0F172A", "#475569"
o = []
cur = [None]


def grp(cls):
    if cur[0]: o.append('</g>')
    cur[0] = cls
    o.append(f'<g class="{cls}">')


def t(x, y, s, size=15, fill=INK, w="normal", anchor="start", italic=False):
    o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{anchor}"'
             f'{" font-style=\"italic\"" if italic else ""}>{E(s)}</text>')


def rect(x, y, w, h, fill, stroke, rx=12, sw=2, dash=None):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'
             f'{f" stroke-dasharray=\"{dash}\"" if dash else ""}/>')


def path(d, col=MAIN, dash=None, sw=None, head=True):
    sw = sw or (3 if col == MAIN and not dash else 2.6)
    mid = MARK.setdefault(col, f'ah{len(MARK)}')
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"{f" stroke-dasharray=\"{dash}\"" if dash else ""}'
             f'{f" marker-end=\"url(#{mid})\"" if head else ""}/>')


def icon(m, x, y, s):
    svg = open(f'modicons/{m}.svg').read()
    inner = re.search(r'<svg[^>]*>(.*)</svg>', svg, re.S).group(1)
    o.append(f'<svg x="{x}" y="{y}" width="{s}" height="{s}" viewBox="0 0 96 96">{inner}</svg>')


def light(hexc, a=0.09):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02X%02X%02X' % tuple(round(255 - (255 - c) * a) for c in (r, g, b))


def card(m, x, y, w, h, verb, lines, n):
    rect(x, y, w, h, light(COL[m], .07), COL[m], sw=2.5)
    o.append(f'<path d="M{x} {y + 12} a12 12 0 0 1 12 -12 h{w - 24} a12 12 0 0 1 12 12 v38 h-{w} z" fill="{COL[m]}"/>')
    icon(m, x + 10, y + 7, 36)
    t(x + 54, y + 23, f'{n}. {NAME[m]} ({m})', 15, "#FFFFFF", "bold")
    t(x + 54, y + 42, verb, 14, "#FFFFFF")
    for i, l in enumerate(lines):
        yy = y + 76 + i * 27
        o.append(f'<circle cx="{x + 18}" cy="{yy - 5}" r="4" fill="{COL[m]}"/>')
        t(x + 30, yy, l, 15)


def diamond(cx, cy, hw, hh, l1, l2=None):
    o.append(f'<path d="M{cx} {cy - hh} L{cx + hw} {cy} L{cx} {cy + hh} L{cx - hw} {cy} Z" fill="#FEF9C3" stroke="#A16207" stroke-width="2.2"/>')
    if l2:
        t(cx, cy - 3, l1, 14, INK, "bold", "middle"); t(cx, cy + 15, l2, 14, INK, "bold", "middle")
    else:
        t(cx, cy + 5, l1, 14, INK, "bold", "middle")


def lab(x, y, s, col="#334155", anchor="middle"):
    w = len(s) * 7.4 + 12
    x0 = x - w / 2 if anchor == "middle" else x
    rect(x0, y - 15, w, 21, "#FFFFFF", "#CBD5E1", rx=6, sw=1)
    t(x0 + w / 2, y, s, 13, col, "bold", "middle")


def band(m, y, h, title, items):
    rect(40, y, W - 80, h, light(COL[m], .1), COL[m], sw=2)
    icon(m, 54, y + (h - 52) / 2, 52)
    t(120, y + 30, title, 17, COL[m], "bold")
    colw = (W - 80 - 90) / len(items)
    for i, (a, b) in enumerate(items):
        x = 120 + i * colw
        rect(x, y + 42, colw - 12, h - 52, "#FFFFFF", light(COL[m], .45), rx=8, sw=1.2)
        t(x + (colw - 12) / 2, y + 63, a, 14, INK, "bold", "middle")
        t(x + (colw - 12) / 2, y + 82, b, 13, MUT, "normal", "middle")


o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="Segoe UI, Helvetica, Arial, sans-serif">')
o.append('<defs>/*MARKERS*/</defs>')
rect(0, 0, W, H, "#FFFFFF", "#FFFFFF", rx=0)

grp("s0")
t(40, 46, "Unified Editorial Platform: overall functional workflow across the 8 modules", 28, INK, "bold")
t(40, 76, "Built from the consolidated use cases on this page. Numbers in brackets are the use case Sl. No#. "
          "Colours: each module has its own colour; arrows and outcomes are colour-coded as in the legend at the bottom.", 15, MUT)

# ---- CW participant layer
grp("s1")
rect(40, 100, W - 80, 112, light(COL["CW"], .1), COL["CW"], sw=2)
icon("CW", 54, 128, 52)
t(120, 128, "6. Contextual Workspaces (CW): one role-appropriate workspace per participant [75-93]", 17, COL["CW"], "bold")
roles = [("Author", "prepare, submit, revise [78-79, 90]"), ("Editor / EO", "queue, context, decide [75, 83-84]"),
         ("Reviewer", "assignment, report [86-88]"), ("PIO", "integrity report, quarantine [25, 44]"),
         ("Staff / Admin", "coordination, repair [76, 111]"), ("Analyst", "dashboards, insight [113]")]
cw = (W - 80 - 90) / len(roles)
for i, (a, b) in enumerate(roles):
    x = 120 + i * cw
    rect(x, 142, cw - 12, 58, "#FFFFFF", light(COL["CW"], .5), rx=8, sw=1.2)
    t(x + (cw - 12) / 2, 165, a, 15, INK, "bold", "middle")
    t(x + (cw - 12) / 2, 187, b, 13, MUT, "normal", "middle")

# ---- Row 1: GR -> IA -> concern? -> TR -> right journal? -> transfer
grp("s2")
rect(155, 228, 340, 34, "#F1F5F9", "#64748B", rx=17, sw=1.5)
t(325, 250, "Author submits, or accepts an invitation [96]", 13, INK, "bold", "middle")
path("M325 262 L325 278")
card("GR", 170, 280, 310, 190, "Prepare and get ready", [
    "Applicable expectations [2-3]", "File, data, metadata checks [4-5]",
    "Findings and Author control [6-7]", "Readiness status for Editors [11]"], 1)
path("M480 375 L558 375"); lab(519, 360, "Submit")

grp("s3")
card("IA", 560, 280, 310, 190, "Screen integrity", [
    "Screen at lifecycle events [31]", "Similarity, image, data, refs, AI [34-38]",
    "Identity, COI, sanctions [33, 39-40]", "Paper-mill devices, watch-lists [29, 32]"], 3)
path("M870 375 L898 375")
diamond(965, 375, 66, 50, "Integrity", "concern?")
path("M965 425 L965 503"); lab(965, 470, "Yes")
rect(820, 505, 290, 104, "#FFFFFF", COL["IA"], sw=2.2, dash="7 5")
icon("IA", 830, 515, 30)
t(868, 535, "Quarantine and PIO review", 15, COL["IA"], "bold")
for i, l in enumerate(["Quarantine, Restricted Accept [41-42]", "Report, confirm, escalate [44, 47]",
                       "Release, or Publisher Rejects"]):
    t(834, 560 + i * 20, l, 13.5)
path("M1110 545 L1215 545 L1215 472", COL["IA"], dash="7 5"); lab(1160, 538, "Release", COL["IA"])

grp("s4")
path("M1031 375 L1058 375"); lab(1045, 352, "No")
card("TR", 1060, 280, 310, 190, "Triage and assign editor", [
    "Prioritised queue with reasons [51]", "Decision-ready context, fit [52-53]",
    "Assign, reassign with context [54-55]", "Author intent preserved [56]"], 4)
path("M1370 375 L1398 375")
diamond(1462, 375, 62, 50, "Right", "journal?")
path("M1524 375 L1548 375"); lab(1536, 352, "No")
rect(1550, 290, 240, 170, "#FFFFFF", COL["TR"], sw=2.2, dash="7 5")
icon("TR", 1560, 300, 30); icon("SIC", 1594, 300, 30)
t(1632, 321, "Transfer", 15, COL["TR"], "bold")
for i, l in enumerate(["Suggest destinations [57]", "Routing models [58]", "Carry identity, context [20]",
                       "Author responds [90]", "Receiving journal decides [59]"]):
    t(1562, 352 + i * 22, l, 13.5)
path("M1670 460 L1670 498 L1300 498 L1300 472", COL["TR"], dash="7 5"); lab(1590, 492, "Receiving journal triages", COL["TR"])

# ---- Row 2 (right to left): RD -> WC -> CW
grp("s5")
path("M1462 425 L1462 745 L1372 745"); lab(1462, 625, "Yes")
card("RD", 1060, 650, 310, 190, "Discover and select reviewers", [
    "Context and discovery [62-66]", "Verify suggestions, eligibility [67, 69]",
    "Rank and explain [70]", "Editor selects + alternates [71-72]"], 5)
path("M1060 745 L872 745"); lab(966, 732, "Selected set")

grp("s6")
card("WC", 560, 650, 310, 190, "Invite and run review", [
    "Invite by rule or manually [102]", "Deadlines and reminders [103]",
    "Track every invitation status [102]", "Start tasks when ready [97]"], 7)
path("M800 840 L800 870 L1300 870 L1300 842", COL["RD"], dash="7 5")
lab(1050, 876, "Declines: replenish [73]", COL["RD"])
path("M560 745 L482 745"); lab(521, 732, "Reports")

grp("s7")
card("CW", 170, 650, 310, 190, "Review and evaluate", [
    "Reviewer view and report [86]", "Review models, co-reviewers [87]",
    "Evidence, consultation [83-84]", "Decision preparation [83]"], 6)
path("M325 840 L325 898")

# ---- Row 3: decision + outcomes
grp("s8")
diamond(325, 955, 80, 55, "Editorial", "decision")
path("M405 955 L1570 955", head=False)
outs = [("Accept", "WC", "Hand to production [108]", "Authoritative data, no re-entry"),
        ("Revise", "CW", "Author revises [90]", "GR reassesses what changed [8]"),
        ("Reject / withdraw", "WC", "Close tasks, keep record [107]", "Stop requests and reminders"),
        ("Transfer", "TR", "Route to another journal", "Context carried by SIC [20]")]
for i, (k, m, a, b) in enumerate(outs):
    x = 470 + i * 320
    path(f"M{x + 140} 955 L{x + 140} 978", OUT[k])
    lab(x + 140, 968, k, OUT[k])
    rect(x, 980, 280, 66, light(OUT[k], .12), OUT[k], sw=2.5)
    o.append(f'<rect x="{x}" y="980" width="10" height="66" rx="3" fill="{OUT[k]}"/>')
    icon(m, x + 16, 988, 26)
    t(x + 50, 1004, a, 14, INK, "bold"); t(x + 50, 1028, b, 13, MUT)
path("M930 1046 L930 1062 L120 1062 L120 400 L168 400", OUT["Revise"], dash="7 5")
lab(400, 1068, "Revision loop back to readiness", OUT["Revise"])
path("M1710 1013 L1815 1013 L1815 400 L1792 400", OUT["Transfer"], dash="7 5")

# ---- Bands: WC, SIC, OI
grp("s9")
band("WC", 1090, 112, "7. Workflow Coordination (WC): orchestrates every step above [94-112]", [
    ("Configured processes", "one model, journal variants [94-95]"), ("Tasks and handoffs", "prerequisites, delegation [97, 100-101]"),
    ("Service requests", "complete, current results [99]"), ("Communications", "templates, reminders [103-104]"),
    ("Returns and routing", "resume on right version [105-106]"), ("Exceptions and recovery", "detect, correct, approve [109-110]")])
band("SIC", 1214, 112, "2. Structured Information & Continuity (SIC): one authoritative manuscript record [13-24]", [
    ("Content and metadata", "structured model, identifiers [13-14]"), ("Identity and links", "one identity, related records [15]"),
    ("Lifecycle history", "every module writes to it [16]"), ("Versions and changes", "authoritative state, changes [17-18]"),
    ("Provenance and trust", "derived data contestable [23-24]"), ("Serve and carry", "modules, transfer, production [20-21]")])
band("OI", 1338, 112, "8. Operational Intelligence (OI): learns from events across all modules [113-126]", [
    ("Data foundation", "analyst role, every element [113-114]"), ("Flow and time", "end-to-end, WIP, waiting [115-116]"),
    ("Risk and exceptions", "bottlenecks, SLAs, signals [117]"), ("Capacity and workload", "editors and reviewers [118]"),
    ("Funnel and automation", "reviewers, AI effects [121, 123]"), ("Compare and experiment", "valid baselines [124-125]")])
# ---- Legend
SHORT = {"GR": "Guidance", "SIC": "Information", "IA": "Integrity", "TR": "Triage & Routing",
         "RD": "Reviewer Discovery", "CW": "Workspaces", "WC": "Coordination", "OI": "Intelligence"}
grp("legend")
rect(40, 1466, W - 80, 100, "#F8FAFC", "#CBD5E1", sw=1.5)
t(58, 1492, "Modules", 14, INK, "bold")
for i, (m, name, *_ ) in enumerate(MODULES):
    x = 140 + i * 205
    icon(m, x, 1475, 24)
    t(x + 30, 1493, f"{m}  {SHORT[m]}", 13, COL[m], "bold")
t(58, 1544, "Paths", 14, INK, "bold")
items = [(MAIN, None, "Main manuscript path"), (COL["IA"], "7 5", "Integrity hold / release"),
         (OUT["Transfer"], "7 5", "Transfer loop"), (OUT["Revise"], "7 5", "Revision loop"), (COL["RD"], "7 5", "Replenishment")]
for i, (c, d, lbl) in enumerate(items):
    x = 140 + i * 200
    path(f"M{x} 1539 L{x + 44} 1539", c, dash=d)
    t(x + 54, 1544, lbl, 12.5, INK)
x = 1180
for k in OUT:
    rect(x, 1527, 22, 22, light(OUT[k], .12), OUT[k], rx=4, sw=2.5)
    t(x + 30, 1544, k, 12.5, OUT[k], "bold"); x += 30 + len(k) * 8 + 24
o.append('</g>')
o.append('</svg>')
raw = '\n'.join(o)
static = raw.replace('/*MARKERS*/', ''.join(f'<marker id="{v}" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L10,5 L0,10 z" fill="{k}"/></marker>' for k, v in MARK.items()))
open('UEP_Overall_Functional_Workflow.svg', 'w').write(static)

print('ok')
