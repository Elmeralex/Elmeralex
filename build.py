"""Draws the profile graphics (assets/*.svg). Run: python build.py
Text is converted to outlines, so it looks the same on every device."""
import base64, math, random, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
F = {k: TTFont(f"C:/Windows/Fonts/{v}") for k, v in
     dict(name="FRADMCN.TTF", demi="FRADM.TTF", book="FRABK.TTF").items()}

WALL, DEEP, LIT = "#38202a", "#22141a", "#a4585c"
CREAM, ROSE, DUST, LINE = "#fff0e2", "#dba79f", "#c99a95", "#7c4a50"
AMBER = "#f2b872"

def width(s, font, size, track=0):
    f = F[font]; k = size / f["head"].unitsPerEm; c = f.getBestCmap()
    return sum(f["hmtx"][c[ord(ch)]][0] * k + track for ch in s)

def text(s, font, size, x, y, fill, anchor="start", track=0, extra=""):
    f = F[font]; k = size / f["head"].unitsPerEm; c = f.getBestCmap(); gs = f.getGlyphSet()
    w = width(s, font, size, track)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for ch in s:
        g = c[ord(ch)]
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += f["hmtx"][g][0] * k + track
    return f'<path d="{pen.getCommands()}" fill="{fill}" {extra}/>'

def panes(cols, rows, w, h, gap):
    return "".join(f'<rect x="{c*(w+gap)}" y="{r*(h+gap)}" width="{w}" height="{h}"/>'
                   for c in range(cols) for r in range(rows))

def branch(x0, y0, ang, length, n, leaf, seed, curl=.5):
    """A stem with alternating pointed leaves, as one silhouette."""
    rnd = random.Random(seed); out = []; pts = []; x, y, a = x0, y0, math.radians(ang)
    for i in range(n + 1):
        pts.append((x, y, a)); a += math.radians(curl * 60 / n)
        x += math.cos(a) * length / n; y += math.sin(a) * length / n
    out.append('<path d="M' + " L".join(f"{p[0]:.0f} {p[1]:.0f}" for p in pts) +
               '" fill="none" stroke="#000" stroke-width="6" stroke-linecap="round"/>')
    for i, (px, py, pa) in enumerate(pts[1:], 1):
        L = leaf * (1.1 - .5 * i / n) * rnd.uniform(.85, 1.15); W = L * .27
        side = 1 if i % 2 else -1
        d = math.degrees(pa) + (0 if i == n else side * rnd.uniform(42, 66))
        out.append(f'<path transform="translate({px:.0f} {py:.0f}) rotate({d:.0f})" '
                   f'd="M0 0C{L*.25:.0f} {-W:.0f} {L*.7:.0f} {-W:.0f} {L:.0f} 0C{L*.7:.0f} {W:.0f} {L*.25:.0f} {W:.0f} 0 0"/>')
    return "".join(out)

def duck(x, y, w):
    """The pixel duck from the link checker app (duck.png), bobbing to its music."""
    data = base64.b64encode(open(os.path.join(HERE, "duck.png"), "rb").read()).decode()
    return f'<image class="duck" x="{x}" y="{y}" width="{w}" height="{w*395/360:.0f}" href="data:image/png;base64,{data}"/>'

def note(x, y, cls):
    """Pixel-art music note."""
    p = 6
    cells = [(2,0),(3,0),(4,1),(2,1),(2,2),(2,3),(2,4),(1,4),(0,5),(1,5),(2,5),(0,6),(1,6)]
    return (f'<g class="note {cls}" fill="{AMBER}">' +
            "".join(f'<rect x="{x+a*p}" y="{y+b*p}" width="{p+.4}" height="{p+.4}"/>' for a, b in cells) + "</g>")

BOB = """.duck{animation:bob 1.2s steps(1) infinite}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(5px)}}"""

STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

def save(name, w, h, label, css, body, defs=""):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
           f'<title>{label}</title><style>{css}{STILL}</style><defs>'
           f'<clipPath id="r"><rect width="{w}" height="{h}" rx="14"/></clipPath>'
           f'<linearGradient id="w" x2="1" y2="1"><stop stop-color="{WALL}"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>'
           f'{defs}</defs><g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="url(#w)"/>{body}</g></svg>')
    open(os.path.join(HERE, "assets", name), "w", encoding="utf-8").write(svg)
    print(name, len(svg) // 1024, "KB")

# ---------------------------------------------------------------- banner
def banner():
    W, H = 1280, 420
    def words(a, b):
        return (text("Elmeralex", "name", 208, 62, 236, a, track=-2) +
                text("I build AI agents, data pipelines", "book", 40, 70, 308, b) +
                text("and the apps around them.", "book", 40, 70, 356, b))
    css = """
.sun{animation:sun 24s ease-in-out -11s infinite alternate}
.b1{transform-origin:1180px -30px;animation:sway 7s ease-in-out infinite alternate}
.b2{transform-origin:760px -40px;animation:sway 9s ease-in-out -3s infinite alternate}
.b4{transform-origin:560px 460px;animation:sway 10s ease-in-out -2s infinite alternate}
.note{opacity:0;animation:note 4.8s steps(8) infinite}.n2{animation-delay:2.4s}
@keyframes note{0%{opacity:0;transform:translate(0,24px)}20%,60%{opacity:1}100%{opacity:0;transform:translate(18px,-56px)}}
@keyframes sun{from{transform:translateX(-330px)}to{transform:translateX(70px)}}
@keyframes sway{from{transform:rotate(-3deg)}to{transform:rotate(3.5deg)}}"""
    defs = (f'<filter id="s" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="1.6"/></filter>'
            f'<linearGradient id="l" x2="1" y2="1"><stop stop-color="#b5656a"/><stop offset="1" stop-color="#8d4a50"/></linearGradient>'
            f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><g filter="url(#s)">'
            f'<g class="sun" fill="#fff"><g transform="translate(330 -160) skewY(11) skewX(-8)">{panes(4,2,222,222,18)}</g></g>'
            f'<g class="b1">{branch(1180,-30,118,390,9,120,3)}</g>'
            f'<g class="b2">{branch(760,-40,62,230,6,92,8,-.4)}</g>'
            f'<g class="b4">{branch(560,460,-62,250,7,84,11,.5)}</g></g></mask>')
    body = (words(ROSE, DUST) +
            f'<g mask="url(#m)"><rect width="{W}" height="{H}" fill="url(#l)"/>{words(CREAM, CREAM)}</g>' +
            note(1206, 130, "n1") + note(958, 150, "n2") + duck(984, 172, 222))
    save("banner.svg", W, H, "Elmeralex. I build AI agents, data pipelines and the apps around them.", css + BOB, body, defs)

# ---------------------------------------------------------------- cards
CW, CH = 640, 400
def card(name, title, lines, css, art, light, tag=None):
    x, y = light
    glow = (f'<g transform="translate({x} {y}) skewY(13) skewX(-8)" fill="{LIT}" opacity=".34">{panes(2,2,150,120,12)}</g>')
    t = text(title, "name", 50, 36, 296, CREAM)
    t += "".join(text(l, "book", 25, 36, 334 + i * 32, ROSE) for i, l in enumerate(lines))
    if tag: t += text(tag, "book", 22, CW - 36, 294, DUST, "end")
    save(name, CW, CH, f"{title}. {' '.join(lines)}" + (f" {tag}." if tag else ""), css, glow + art + t)

def pill(x, y, w, label, fill=DEEP, col=CREAM, cls=""):
    return (f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="46" rx="8" fill="{fill}" stroke="{LINE}" stroke-width="2"/>'
            + text(label, "book", 24, x + w / 2, y + 31, col, "middle") + '</g>')

def agent():
    ys = (38, 103, 168); art = ""
    names = ("Knowledge search", "Drug labels", "Dose calculator")
    for i, y in enumerate(ys):
        d = f"M226 126C300 126 300 {y+23} 366 {y+23}"
        art += f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="3"/>'
        art += f'<path class="go g{i}" d="{d}" pathLength="100" fill="none" stroke="{AMBER}" stroke-width="5" stroke-linecap="round"/>'
        art += pill(366, y, 232, names[i]) 
        art += f'<rect class="on o{i}" x="366" y="{y}" width="232" height="46" rx="8" fill="none" stroke="{AMBER}" stroke-width="3"/>'
    art += f'<rect x="42" y="80" width="184" height="92" rx="10" fill="{CREAM}"/>'
    art += text("Agent", "name", 46, 134, 141, DEEP, "middle")
    css = """.go{stroke-dasharray:16 200;stroke-dashoffset:17;animation:go 9s linear infinite}.on{opacity:0;animation:on 9s linear infinite}
.g1,.o1{animation-delay:3s}.g2,.o2{animation-delay:6s}
@keyframes go{0%{stroke-dashoffset:17}10%{stroke-dashoffset:-100}20%{stroke-dashoffset:-100}30%,100%{stroke-dashoffset:17}}
@keyframes on{0%,8%{opacity:0}10%,20%{opacity:1}24%,100%{opacity:0}}"""
    card("card-agent.svg", "Dental Clinic Agent",
         ["Picks a tool, reads the result and tries again, up to", "6 steps. If it can't find an answer, it says so."], css, art, (250, -70))

def similar():
    rnd = random.Random(21); pts = []
    while len(pts) < 46:
        p = (rnd.uniform(40, 600), rnd.uniform(34, 226))
        if all(math.dist(p, q) > 34 for q in pts): pts.append(p)
    hubs = [min(pts, key=lambda p: math.dist(p, c)) for c in ((180, 130), (450, 110), (320, 170))]
    art = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="{DUST}" opacity=".75"/>' for x, y in pts)
    for i, h in enumerate(hubs):
        near = sorted((p for p in pts if p != h), key=lambda p: math.dist(p, h))[:5]
        art += f'<g class="q q{i}">' + "".join(
            f'<path d="M{h[0]:.0f} {h[1]:.0f}L{p[0]:.0f} {p[1]:.0f}" stroke="{AMBER}" stroke-width="3"/><circle cx="{p[0]:.0f}" cy="{p[1]:.0f}" r="8" fill="{AMBER}"/>' for p in near)
        art += f'<circle cx="{h[0]:.0f}" cy="{h[1]:.0f}" r="14" fill="{CREAM}"/></g>'
    css = """.q{opacity:0;animation:q 12s ease-in-out infinite}.q1{animation-delay:4s}.q2{animation-delay:8s}
@keyframes q{0%{opacity:0}5%,29%{opacity:1}34%,100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.q0{opacity:1}}"""
    card("card-similar.svg", "Company Similarity",
         ["Reads company updates from a queue, embeds them", "and finds the closest matches with pgvector."], css, art, (60, -90), "Take-home")

def aws():
    art = ""; css = ""
    rnd = random.Random(4)
    for i in range(16):
        y0 = 44 + i * 11.2; ty = 84 if i % 2 else 176
        d = f"M40 {y0:.0f}C120 {y0:.0f} 120 130 176 130S250 {ty} 286 {ty}"
        art += f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.5" opacity=".6"/>'
        art += f'<path class="f" style="animation-delay:-{rnd.uniform(0,2.4):.2f}s" d="{d}" pathLength="100" fill="none" stroke="{AMBER}" stroke-width="4" stroke-linecap="round"/>'
    for y in (84, 176):
        art += f'<rect x="286" y="{y-32}" width="64" height="64" rx="8" fill="{CREAM}"/>'
        art += "".join(f'<rect x="298" y="{y-18+j*15}" width="40" height="6" rx="3" fill="{LIT}"/>' for j in range(3))
    art += text("18 ms", "name", 88, 604, 134, CREAM, "end") + text("average response", "book", 25, 604, 170, ROSE, "end")
    css = """.f{stroke-dasharray:3 200;animation:f 2.4s linear infinite}@keyframes f{from{stroke-dashoffset:3}to{stroke-dashoffset:-100}}"""
    card("card-aws.svg", "Online Store on AWS",
         ["Built for peak sales. Tested with 500 users at once:", "27,791 requests and zero crashes."], css, art, (300, -60), "Group project")

def url():
    v = (("Safe", "#9fc49a"), ("Suspicious", AMBER), ("Dangerous", "#f0877a"))
    art = f'<rect x="60" y="30" width="520" height="62" rx="31" fill="{DEEP}" stroke="{LINE}" stroke-width="2"/>'
    urls = ("github.com", "bit-free-prize.example", "paypa1-login.example")
    for i, ((lab, col), u) in enumerate(zip(v, urls)):
        art += (f'<g class="v v{i}">' + text(u, "book", 30, 92, 71, CREAM) +
                f'<circle cx="540" cy="61" r="11" fill="{col}"/>' +
                text(lab, "name", 84, 60, 186, col) +
                f'<rect x="60" y="212" width="240" height="8" rx="4" fill="{DEEP}"/>'
                f'<rect x="60" y="212" width="{(60,140,226)[i]}" height="8" rx="4" fill="{col}"/></g>')
    art += duck(462, 104, 146)
    css = BOB + """.v{opacity:0;animation:v 10.5s linear infinite}.v1{animation-delay:3.5s}.v2{animation-delay:7s}
@keyframes v{0%{opacity:0}2%,33.3%{opacity:1}34.3%,97%{opacity:0}100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.v2{opacity:1}}"""
    card("card-url.svg", "Link and QR Checker",
         ["Android app that checks a link before you open it,", "with a 325 KB neural network on the phone."], css, art, (170, -40))

banner(); agent(); similar(); aws(); url()
