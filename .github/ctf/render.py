"""SVG components for the profile. The CTF bot calls board() and scoreboard() after every capture.

Every component comes in two widths: 960 (desktop) and 480 (phones, served via <picture>).
Content is always drawn visible; animation is decoration only (shape morph, glitch, pulse),
so nothing depends on an animation having run.
"""
from xml.sax.saxutils import escape
import math

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
BG, CARD, LINE = "#0a0808", "#191412", "#3d302a"
TXT, SUB, DIM = "#f1dfd8", "#d8c2ba", "#a08d85"
COL = {"lav": "#ffb596", "grn": "#d2c78f", "pch": "#ff7a5c", "yel": "#ffd27a", "sky": "#ffdbcd"}
RM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def cookie(cx, cy, r, a, n, steps=180):
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        rr = r + a * math.cos(n * t)
        pts.append(f"{cx + rr * math.cos(t):.1f} {cy + rr * math.sin(t):.1f}")
    return "M" + " L".join(pts) + " Z"


def morph(cx, cy, r, fill, dur=7):
    """Material 3 Expressive style shape morph: cookie -> flower -> circle -> soft square, forever."""
    forms = [(r * .11, 8), (r * .2, 4), (0, 1), (r * .07, 6)]
    ds = [cookie(cx, cy, r, a, n, 72) for a, n in forms]
    kt = ";".join(f"{i / len(forms):.3f}" for i in range(len(forms) + 1))
    ks = ";".join(["0.45 0 0.2 1"] * len(forms))
    return (f'<path d="{ds[0]}" fill="{fill}"><animate attributeName="d" values="{";".join(ds + ds[:1])}" keyTimes="{kt}" '
            f'calcMode="spline" keySplines="{ks}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{dur * 3}s" repeatCount="indefinite"/></path>')


def svg(w, h, label, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label, {chr(34): "&quot;"})}">'
            + (f"<style>{style}{RM}</style>" if style else "") + body + "</svg>")


def _card(c, n, W):
    col = COL[c["color"]]
    nm = escape(c["name"])
    dots = "".join(f'<rect x="{28 + i * 18}" y="113" width="12" height="12" rx="4" fill="{col if i < c["level"] else LINE}"/>' for i in range(3))
    hint = "".join(f'<text x="28" y="{170 + i * 24}" font-family="{SANS}" font-size="16" fill="{SUB}">{escape(t)}</text>' for i, t in enumerate(c["hint"]))
    glitch = (f'<text x="30" y="101" class="g1" font-family="{MONO}" font-size="22" font-weight="700" fill="#FF4D6D">{nm}</text>'
              f'<text x="26" y="101" class="g2" font-family="{MONO}" font-size="22" font-weight="700" fill="#4DD8FF">{nm}</text>') if c["level"] == 3 else ""
    return f'''<rect x="1" y="1" width="{W - 2}" height="266" rx="22" fill="{CARD}" stroke="{LINE}" stroke-width="2"/>
{morph(52, 52, 23, col, 6 + c["level"])}<text x="52" y="58" text-anchor="middle" font-family="{MONO}" font-size="16" font-weight="700" fill="{BG}">{c["n"]}</text>
<rect x="{W - 112}" y="36" width="84" height="32" rx="16" fill="none" stroke="{col}" stroke-opacity=".7"/>
<text x="{W - 70}" y="57" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="{col}">{c["pts"]} pts</text>
{glitch}<text x="28" y="101" font-family="{MONO}" font-size="22" font-weight="700" fill="{TXT}">{nm}</text>
{dots}<text x="88" y="124" font-family="{MONO}" font-size="14" fill="{SUB}">{c["diff"]}</text>
<path d="M28 142 H{W - 28}" stroke="{LINE}"/>{hint}
<circle cx="34" cy="236" r="5" fill="{col if n else DIM}" class="{'pu' if n else ''}"/>
<text x="48" y="241" font-family="{MONO}" font-size="14" fill="{SUB}">{"no solves yet" if n == 0 else f"solved by {n}"}</text>'''


def board(challenges, solves, mobile=False):
    """Challenge cards with live solve counts. solves: {challenge_id: count}"""
    if mobile:
        W, H = 480, len(challenges) * 284 - 16
        pos = [(0, i * 284) for i in range(len(challenges))]
        cw = 480
    else:
        W, H, cw = 960, 268, 300
        pos = [(i * 330, 0) for i in range(len(challenges))]
    body = "".join(f'<g transform="translate({x} {y})">{_card(c, solves.get(c["id"], 0), cw)}</g>' for c, (x, y) in zip(challenges, pos))
    style = (".g1,.g2{opacity:0}.g1{animation:j1 4.2s steps(1) infinite}.g2{animation:j2 4.2s steps(1) infinite}"
             "@keyframes j1{0%,88%,100%{opacity:0;transform:none}89%{opacity:.9;transform:translate(3px,-1px)}92%{opacity:.9;transform:translate(-2px,1px)}95%{opacity:0}}"
             "@keyframes j2{0%,88%,100%{opacity:0;transform:none}90%{opacity:.9;transform:translate(-3px,1px)}93%{opacity:.9;transform:translate(2px,0)}96%{opacity:0}}"
             ".pu{animation:pu 1.6s ease-in-out infinite}@keyframes pu{50%{opacity:.3}}")
    label = "CTF challenges: " + "; ".join(f'{c["n"]}. {c["name"]}, {c["pts"]} points, {c["diff"]}, {solves.get(c["id"], 0)} solves. Hint: {" ".join(c["hint"])}' for c in challenges)
    return svg(W, H, label, body, style)


def scoreboard(ranked, total, mobile=False):
    """ranked: [(login, {"flags": [...], "points": int})] best first."""
    W = 480 if mobile else 960
    head = f'''<text x="32" y="52" font-family="{MONO}" font-size="20" font-weight="700" fill="{TXT}">Hall of hackers</text>
<circle class="p" cx="{W - 198}" cy="46" r="5" fill="{COL["grn"]}"/><text x="{W - 32}" y="51" text-anchor="end" font-family="{MONO}" font-size="14" fill="{SUB}">live · bot-updated</text>
<path d="M32 76 H{W - 32}" stroke="{LINE}"/>'''
    if not ranked:
        H = 228
        body = f'''<rect class="ants" x="32" y="100" width="{W - 64}" height="96" rx="16" fill="none" stroke="#6b574e" stroke-width="1.5" stroke-dasharray="6 6"/>
<text x="{W / 2}" y="142" text-anchor="middle" font-family="{SANS}" font-size="19" font-weight="600" fill="{TXT}">Nobody has broken in yet.</text>
<text x="{W / 2}" y="170" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{SUB}">first blood is still up for grabs</text>'''
        label = "Hall of hackers: nobody has broken in yet."
    else:
        rows, medal = [], [COL["yel"], "#C7C3CF", COL["pch"]]
        for i, (user, s) in enumerate(ranked[:10]):
            y = 104 + i * 56
            name = user if len(user) <= (16 if mobile else 30) else user[:15] + "…"
            full = len(s["flags"]) == total
            pip0 = W - (200 if mobile else 320)
            pips = "".join(f'<rect x="{pip0 + k * 22}" y="{y + 9}" width="14" height="14" rx="4" fill="{COL["grn"] if k < len(s["flags"]) else LINE}"/>' for k in range(total))
            tag = f'<text x="{86 + (len(name) + 1) * 10.4 + 12:.0f}" y="{y + 22}" font-family="{MONO}" font-size="14" fill="{COL["yel"]}">full clear</text>' if full and not mobile else ""
            rows.append(f'''{f'<rect x="20" y="{y - 8}" width="{W - 40}" height="48" rx="14" fill="#2c2421"/>' if i == 0 else ""}
<circle cx="56" cy="{y + 16}" r="15" fill="{medal[i] if i < 3 else LINE}"/><text x="56" y="{y + 21}" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="{BG if i < 3 else TXT}">{i + 1}</text>
<text x="86" y="{y + 22}" font-family="{MONO}" font-size="17" font-weight="700" fill="{COL["yel"] if full and mobile else TXT}">@{escape(name)}</text>{tag}
{pips}<text x="{W - 32}" y="{y + 22}" text-anchor="end" font-family="{MONO}" font-size="17" font-weight="700" fill="{COL["lav"]}">{s["points"]}</text>''')
        H = 104 + min(len(ranked), 10) * 56 + 12
        body = "".join(rows)
        label = "Hall of hackers: " + "; ".join(f'{i + 1}. {u}, {len(s["flags"])} of {total} flags, {s["points"]} points' for i, (u, s) in enumerate(ranked[:10]))
    frame = f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="{CARD}" stroke="{LINE}" stroke-width="2"/>'
    style = ".p{animation:p 1.6s ease-in-out infinite}@keyframes p{50%{opacity:.25}}.ants{animation:ants 1s linear infinite}@keyframes ants{to{stroke-dashoffset:-12}}"
    return svg(W, H, label, frame + head + body, style)
