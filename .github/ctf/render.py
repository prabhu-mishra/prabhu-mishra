"""SVG components for the profile. The CTF bot calls board() and scoreboard() after every capture."""
from xml.sax.saxutils import escape
import math

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
BG, CARD, LINE = "#15121B", "#1D1924", "#3A3442"
TXT, SUB, DIM = "#E6E0E9", "#CAC4D0", "#8E8799"
COL = {"lav": "#CFBCFF", "grn": "#3DDC84", "pch": "#FFB4A9", "yel": "#F2C94C", "sky": "#8FD0FF"}


def cookie(cx, cy, r, a, n, steps=180):
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        rr = r + a * math.cos(n * t)
        pts.append(f"{cx + rr * math.cos(t):.1f} {cy + rr * math.sin(t):.1f}")
    return "M" + " L".join(pts) + " Z"


def morph(cx, cy, r, fill, dur=7, extra=""):
    """Material 3 Expressive style shape morph: cookie -> flower -> circle -> soft square, forever."""
    forms = [(r * .11, 8), (r * .2, 4), (0, 1), (r * .07, 6)]
    ds = [cookie(cx, cy, r, a, n, 72) for a, n in forms]
    vals = ";".join(ds + ds[:1])
    kt = ";".join(f"{i / len(forms):.3f}" for i in range(len(forms) + 1))
    ks = ";".join(["0.45 0 0.2 1"] * len(forms))
    return (f'<path d="{ds[0]}" fill="{fill}" {extra}><animate attributeName="d" values="{vals}" keyTimes="{kt}" '
            f'calcMode="spline" keySplines="{ks}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{dur * 3}s" repeatCount="indefinite"/></path>')


def svg(w, h, label, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label, {chr(34): "&quot;"})}">'
            + (f"<style>{style}</style>" if style else "") + body + "</svg>")


def board(challenges, solves):
    """Challenge cards with live solve counts. solves: {challenge_id: count}"""
    cards, x = [], 0
    for c in challenges:
        col = COL[c["color"]]
        n = solves.get(c["id"], 0)
        dots = "".join(f'<rect x="{x + 28 + i * 18}" y="112" width="12" height="12" rx="4" fill="{col if i < c["level"] else LINE}"/>' for i in range(3))
        hint = "".join(f'<text x="{x + 28}" y="{168 + i * 23}" font-family="{SANS}" font-size="15" fill="{SUB}">{escape(t)}</text>' for i, t in enumerate(c["hint"]))
        solved = "no solves yet" if n == 0 else f"solved by {n}"
        glitch = c["level"] == 3
        nm = escape(c["name"])
        title = (f'<g class="gl"><text x="{x + 30}" y="101" font-family="{MONO}" font-size="21" font-weight="700" fill="#FF4D6D" class="g1">{nm}</text>'
                 f'<text x="{x + 26}" y="101" font-family="{MONO}" font-size="21" font-weight="700" fill="#4DD8FF" class="g2">{nm}</text></g>') if glitch else ""
        cards.append(f'''<g class="card" style="animation-delay:{len(cards) * .18:.2f}s"><rect x="{x + 1}" y="1" width="298" height="268" rx="22" fill="{CARD}" stroke="{LINE}" stroke-width="2"/>
{morph(x + 52, 52, 23, col, 6 + len(cards))}<text x="{x + 52}" y="58" text-anchor="middle" font-family="{MONO}" font-size="16" font-weight="700" fill="{BG}">{c["n"]}</text>
<rect x="{x + 196}" y="36" width="80" height="32" rx="16" fill="none" stroke="{col}" stroke-opacity=".7"/>
<text x="{x + 236}" y="57" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="{col}">{c["pts"]} pts</text>
{title}<text x="{x + 28}" y="101" font-family="{MONO}" font-size="21" font-weight="700" fill="{TXT}">{nm}</text>
{dots}<text x="{x + 92}" y="123" font-family="{MONO}" font-size="12" fill="{DIM}">{c["diff"]}</text>
<path d="M{x + 28} 140 H{x + 272}" stroke="{LINE}"/>{hint}
<circle cx="{x + 34}" cy="240" r="5" fill="{col if n else DIM}" class="{'pu' if n else ''}"/>
<text x="{x + 48}" y="245" font-family="{MONO}" font-size="13" fill="{SUB}">{solved}</text></g>''')
        x += 330
    label = "CTF challenges: " + "; ".join(f'{c["n"]}. {c["name"]}, {c["pts"]} points, {c["diff"]}. Hint: {" ".join(c["hint"])}' for c in challenges)
    style = (".card{animation:up .7s cubic-bezier(.2,.8,.2,1) backwards}@keyframes up{from{opacity:0;transform:translateY(14px)}}"
             ".g1,.g2{opacity:0}.g1{animation:j1 4.2s steps(1) infinite}.g2{animation:j2 4.2s steps(1) infinite}"
             "@keyframes j1{0%,88%,100%{opacity:0;transform:none}89%{opacity:.9;transform:translate(3px,-1px)}92%{opacity:.9;transform:translate(-2px,1px)}95%{opacity:0}}"
             "@keyframes j2{0%,88%,100%{opacity:0;transform:none}90%{opacity:.9;transform:translate(-3px,1px)}93%{opacity:.9;transform:translate(2px,0)}96%{opacity:0}}"
             ".pu{animation:pu 1.6s ease-in-out infinite}@keyframes pu{50%{opacity:.3}}"
             "@media (prefers-reduced-motion:reduce){.card,.g1,.g2,.pu{animation:none}}")
    return svg(960, 270, label, "".join(cards), style)


def scoreboard(ranked, total):
    """ranked: [(login, {"flags": [...], "points": int})] best first."""
    style = (".p{animation:p 1.6s ease-in-out infinite}@keyframes p{50%{opacity:.25}}"
             ".ants{animation:ants 1s linear infinite}@keyframes ants{to{stroke-dashoffset:-12}}"
             ".row{animation:row .6s cubic-bezier(.2,.8,.2,1) backwards}@keyframes row{from{opacity:0;transform:translateX(-16px)}}"
             "@media (prefers-reduced-motion:reduce){.p,.ants,.row{animation:none}}")
    head = f'''<rect x="1" y="1" width="958" height="{{H}}" rx="22" fill="{CARD}" stroke="{LINE}" stroke-width="2"/>
<text x="32" y="52" font-family="{MONO}" font-size="20" font-weight="700" fill="{TXT}">Hall of hackers</text>
<circle class="p" cx="770" cy="45" r="5" fill="{COL["grn"]}"/><text x="928" y="51" text-anchor="end" font-family="{MONO}" font-size="13" fill="{SUB}">live · bot-updated</text>
<path d="M32 76 H928" stroke="{LINE}"/>'''
    if not ranked:
        H = 230
        body = f'''<rect class="ants" x="32" y="100" width="896" height="98" rx="16" fill="none" stroke="#5A5266" stroke-width="1.5" stroke-dasharray="6 6"/>
<text x="480" y="143" text-anchor="middle" font-family="{SANS}" font-size="19" font-weight="600" fill="{TXT}">Nobody has broken in yet.</text>
<text x="480" y="172" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{SUB}">first blood is still up for grabs</text>'''
        label = "Hall of hackers: nobody has broken in yet."
    else:
        rows, medal = [], [COL["yel"], "#C7C3CF", COL["pch"]]
        for i, (user, s) in enumerate(ranked[:10]):
            y = 104 + i * 56
            rc = medal[i] if i < 3 else LINE
            pips = "".join(f'<rect x="{640 + k * 22}" y="{y + 9}" width="14" height="14" rx="4" fill="{COL["grn"] if k < len(s["flags"]) else LINE}"/>' for k in range(total))
            crown = f'<text x="{86 + (len(user) + 1) * 10.4 + 14}" y="{y + 22}" font-family="{MONO}" font-size="13" fill="{COL["yel"]}">full clear</text>' if len(s["flags"]) == total else ""
            rows.append(f'''<g class="row" style="animation-delay:{i * .12:.2f}s">{f'<rect x="24" y="{y - 8}" width="912" height="48" rx="14" fill="#241E2E"/>' if i == 0 else ""}
<circle cx="56" cy="{y + 16}" r="15" fill="{rc}"/><text x="56" y="{y + 21}" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="{BG if i < 3 else TXT}">{i + 1}</text>
<text x="86" y="{y + 22}" font-family="{MONO}" font-size="17" font-weight="700" fill="{TXT}">@{escape(user)}</text>{crown}
{pips}<text x="928" y="{y + 22}" text-anchor="end" font-family="{MONO}" font-size="17" font-weight="700" fill="{COL["lav"]}">{s["points"]}</text></g>''')
        H = 104 + min(len(ranked), 10) * 56 + 16
        body = "".join(rows)
        label = "Hall of hackers: " + "; ".join(f'{i + 1}. {u}, {len(s["flags"])} of {total} flags, {s["points"]} points' for i, (u, s) in enumerate(ranked[:10]))
    return svg(960, H, label, head.replace("{H}", str(H - 2)) + body, style)
