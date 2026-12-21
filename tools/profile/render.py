"""Stalin Kay adaptation of Giorgi Kobaidze's MIT-licensed README renderer.

Continuous console, panel SVGs, glow and chromatic header adapted from
georgekobaidze/georgekobaidze at 03f4c9fbc753e1627ba4c7fbbe9d5290e51f19c4.
See LICENSE. This adaptation uses only local, static public profile data.
"""
import base64, html, io, pathlib, re

from functools import lru_cache
import argparse
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "assets"
FONT_DIR = HERE / "fonts"
RED, MAGENTA, YELLOW = "#E4002B", "#EA27C2", "#FFCD00"
W, M = 880, 16            # slice width, transparent side margin (room for the glow)
FL, FR = M, W - M         # frame left / right
X = 52                    # text left edge
e = html.escape

# Seconds from each SVG's load. Matching offsets make the linked README slices
# read as one session; no external script or dependency on a replay plugin.
TIMING = {
    "type": .14, "name": .58, "intro": .79, "intro_step": .16, "cursor": 1.20,
    "links": 1.39, "primary": 1.51, "social": 1.65, "link_step": .07,
    "projects": 1.88, "cards": 2.05, "card_step": .12,
    "stack": 2.60, "stack_rows": 2.78, "stack_step": .12, "footer": 3.29,
}



def visible(markup):
    """The characters a piece of SVG markup actually displays (so the font subset never misses one)."""
    return html.unescape(re.sub(r"<[^>]+>", "", markup))


@lru_cache(maxsize=3)
def font_at_weight(weight):
    font = TTFont(FONT_DIR / "Exo2.ttf", recalcTimestamp=False)
    instantiateVariableFont(font, {"wght": weight}, inplace=True, updateFontNames=True)
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()

def faces(text, weights=(400, 700)):
    text += "0123456789"
    out = []
    for w in weights:
        f = TTFont(io.BytesIO(font_at_weight(w)), recalcTimestamp=False)
        o = subset.Options(); o.flavor = "woff"; o.layout_features = []
        s = subset.Subsetter(o); s.populate(text=text); s.subset(f)
        b = io.BytesIO(); f.flavor = "woff"; f.save(b)
        out.append(f"@font-face{{font-family:'Exo 2';font-weight:{w};src:url(data:font/woff;base64,"
                   f"{base64.b64encode(b.getvalue()).decode()}) format('woff')}}")
    return "".join(out)


BASE_CSS = f"""text{{font-family:'Exo 2',sans-serif;font-size:15px}}
.dim{{fill:#ABABB1}}.cy{{fill:{YELLOW}}}.fg{{fill:#D0D0D4}}.gr{{fill:{YELLOW}}}.wh{{fill:#F9F9FA}}
@keyframes fadein{{from{{opacity:0;transform:translateX(-6px)}}to{{opacity:1;transform:none}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
.ln{{animation:fadein .28s ease-out both}}
.cursor{{animation:blink 1.05s step-end 3}}
.dot{{animation:pulse 2s ease-in-out 2}}"""

DEFS = f"""<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{RED}" stroke-opacity=".13"/></pattern>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="g" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="4"/></filter>"""


def slice_svg(h, body, *, title, desc, text, top=False, bottom=False, css="", defs="", weights=(400, 700)):
    assert h % 40 == 0, h
    y0 = M if top else 0
    y1 = h - M if bottom else h
    rails = f"M{FL} {y0}V{y1}M{FR} {y0}V{y1}"
    if top:
        rails += f"M{FL} {y0}H{FR}"
    if bottom:
        rails += f"M{FL} {y1}H{FR}"
    gy0 = y0 if top else -40
    gy1 = y1 if bottom else h + 40
    glow = f"M{FL} {gy0}V{gy1}M{FR} {gy0}V{gy1}" + (f"M{FL} {y0}H{FR}" if top else "") + (f"M{FL} {y1}H{FR}" if bottom else "")
    corners = ""
    if top:
        corners += f'<path d="M{FL-7} {y0+18}V{y0-7}H{FL+18}"/><path d="M{FR-18} {y0-7}H{FR+7}V{y0+18}"/>'
    if bottom:
        corners += f'<path d="M{FL-7} {y1-18}V{y1+7}H{FL+18}"/><path d="M{FR-18} {y1+7}H{FR+7}V{y1-18}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-labelledby="t d">
<title id="t">{e(title)}</title>
<desc id="d">{e(desc)}</desc>
<style>
{faces(text + visible(body), weights)}
{BASE_CSS}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
{DEFS}
{defs}
</defs>
<path d="{glow}" fill="none" stroke="{RED}" stroke-width="3" opacity=".52" filter="url(#glow)"/>
<rect x="{FL}" y="{y0}" width="{FR-FL}" height="{y1-y0}" fill="#08080B"/>
<rect x="{FL}" y="{y0}" width="{FR-FL}" height="{y1-y0}" fill="url(#grid)"/>
{body}
<path d="{rails}" fill="none" stroke="{RED}" stroke-width="1.2"/>
<g fill="none" stroke="{RED}" stroke-width="2">{corners}</g>
</svg>
'''


def heading(y, name, counter):
    return f'''<text x="{X}" y="{y}" font-weight="700" fill="{RED}" filter="url(#g)" opacity=".8" style="font-size:42px">~/</text>
<text x="{X}" y="{y}" font-weight="700" style="font-size:42px"><tspan class="cy">~/</tspan><tspan class="wh">{e(name)}</tspan></text>
<text x="{FR-36}" y="{y}" text-anchor="end" letter-spacing="2" fill="#6e7681" style="font-size:26px">{e(counter)}</text>
<line x1="{X}" y1="{y+14}" x2="{FR-36}" y2="{y+14}" stroke="{RED}" stroke-opacity=".4"/>
<line x1="{X}" y1="{y+14}" x2="{X+120}" y2="{y+14}" stroke="{RED}" stroke-width="2"/>
<line x1="{X}" y1="{y+14}" x2="{X+120}" y2="{y+14}" stroke="{RED}" stroke-width="3" filter="url(#g)"/>'''


def stagger(rows, y0, lh, delay0=0.15, step=0.12):
    """rows: markup strings with {y}, or None for a small spacer. Returns (markup, next_y)."""
    out, y, i = [], y0, 0
    for r in rows:
        if r is None:
            y += 14; continue
        i += 1
        out.append(f'<g class="ln" style="animation-delay:{delay0 + i*step:.2f}s">' + r.replace("{y}", str(y)) + "</g>")
        y += lh
    return "\n".join(out), y




# ─────────────────────────────── header ───────────────────────────────
def build_header():
    bar_left, bar_right = "STALIN KAY / " + EDITION.upper(), "PROFILE"
    name = "STALIN KAY"
    lines = ["I build apps for iPhone, iPad,", "Mac, and Android."]
    text = bar_left + bar_right + name + "$ whoami>>" + "".join(lines)
    h = 360
    css = f"""@keyframes type{{from{{width:0}}to{{width:140px}}}}
@keyframes gm{{0%,65%,100%{{transform:translate(0,0)}}75%{{transform:translate(5px,-1px)}}82%{{transform:translate(-3px,1px)}}91%{{transform:translate(2px,0)}}}}
@keyframes gc{{0%,65%,100%{{transform:translate(0,0)}}75%{{transform:translate(-5px,1px)}}82%{{transform:translate(4px,-1px)}}91%{{transform:translate(-2px,0)}}}}
.typing{{animation:type .39s steps(8,end) {TIMING["type"]:.2f}s both}}
.name{{animation:fadein .20s ease-out {TIMING["name"]:.2f}s both}}

.gm{{animation:gm 1.75s ease-in-out {TIMING["name"]+.16:.2f}s 1}}.gc{{animation:gc 1.75s ease-in-out {TIMING["name"]+.16:.2f}s 1}}"""
    defs = f"""<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" fill-opacity=".15"/></pattern>
<filter id="tglow" x="-5%" y="-40%" width="110%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="sglow" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="3"/></filter>
<clipPath id="typeclip"><rect class="typing" x="{X}" y="80" width="140" height="30"/></clipPath>"""
    dotx = FR - 173
    role = "Software Engineer · Marketer · Music Producer"
    rows = [f'<text class="fg" style="font-size:35px" x="{X}" y="{{y}}"><tspan class="cy">&gt;&gt;</tspan> {e(lines[0])}</text>',
            f'<text class="fg" style="font-size:35px" x="{X}" y="{{y}}"><tspan class="cy">&gt;&gt;</tspan> {e(lines[1])}</text>']
    desc_lines, _ = stagger(rows, 268, 28, delay0=TIMING["intro"]+.06, step=TIMING["intro_step"])
    body = f'''<rect x="{FL}" y="{M}" width="{FR-FL}" height="34" fill="{RED}" fill-opacity=".08"/>
<line x1="{FL}" y1="{M+34}" x2="{FR}" y2="{M+34}" stroke="{RED}" stroke-opacity=".5"/>
<text x="{FL+16}" y="{M+22}" letter-spacing="1" class="cy" style="font-size:24px">{e(bar_left)}</text>
<text x="{FR-20}" y="{M+22}" letter-spacing="1" class="dim" text-anchor="end" style="font-size:24px">{e(bar_right)}</text>
<circle class="dot" cx="{dotx}" cy="{M+18}" r="4" fill="{YELLOW}"/>
<circle class="dot" cx="{dotx}" cy="{M+18}" r="4" fill="{YELLOW}" filter="url(#sglow)"/>
<g clip-path="url(#typeclip)"><text x="{X}" y="102" class="dim" style="font-size:32px"><tspan class="gr">$</tspan> whoami</text></g>
<g class="name" font-weight="800" letter-spacing="2" style="font-size:82px">
<text x="{X}" y="172" fill="{RED}" opacity=".55" filter="url(#tglow)" style="font-size:82px">{name}</text>
<g class="gm"><text x="{X+4}" y="172" fill="{MAGENTA}" opacity=".88" style="font-size:82px">{name}</text></g>
<g class="gc"><text x="{X-4}" y="172" fill="{YELLOW}" opacity=".95" style="font-size:82px">{name}</text></g>
<text x="{X}" y="172" fill="#F9F9FA" style="font-size:82px">{name}</text>
</g>
<g class="ln" style="animation-delay:{TIMING["intro"]-.04:.2f}s"><text x="{X}" y="211" fill="{YELLOW}" font-weight="700" style="font-size:21px">Software Engineer · Marketer</text><text x="{X}" y="237" fill="{YELLOW}" font-weight="700" style="font-size:21px">Music Producer</text></g>
{desc_lines}
<g class="ln" style="animation-delay:{TIMING["cursor"]:.2f}s">
<text x="{X}" y="329" class="gr">$</text>
<rect class="cursor" x="{X+18}" y="317" width="10" height="17" fill="{RED}"/>
<rect class="cursor" x="{X+18}" y="317" width="10" height="17" fill="{RED}" filter="url(#sglow)"/>
</g>
<rect x="{FL}" y="{M+35}" width="{FR-FL}" height="{h-M-35}" fill="url(#scan)"/>'''
    return slice_svg(h, body, title="Stalin Kay",
                     desc=role + ". I build apps for iPhone, iPad, Mac, and Android.",
                     text=text, top=True, css=css, defs=defs, weights=(400, 700, 800))


# ─────────────────────────────── footer ───────────────────────────────
def build_footer():
    h = 80
    body = f'''<g class="ln" style="animation-delay:{TIMING["footer"]:.2f}s"><text x="{X}" y="37" font-weight="700" style="font-size:23px" class="gr">$</text>
<rect class="cursor" x="{X+24}" y="19" width="11" height="21" fill="{RED}" style="animation-delay:{TIMING["footer"]:.2f}s"/></g>'''
    return slice_svg(h, body, title="End of profile", desc="", text="$", bottom=True)



# ────────────────────────────── projects ──────────────────────────────
HW = W // 2   # half-slice width (440); phase follows the slice origin


def half_slice(h, side, body, *, title, desc, text, weights=(400, 700), segment=HW, origin=None):
    """Left or right half of a full-width row; only its outer side has a rail."""
    assert h % 40 == 0
    left, right = side == "L", side == "R"
    rx = FL if left else segment - M
    bx0 = FL if left else 0
    bx1 = segment - M if right else segment
    origin = (0 if left else HW) if origin is None else origin
    defs = DEFS.replace('id="grid"', f'id="grid" x="{(-origin) % 40}"')
    glow = f'<path d="M{rx} -40V{h+40}" fill="none" stroke="{RED}" stroke-width="3" opacity=".52" filter="url(#glow)"/>' if left or right else ""
    rail = f'<path d="M{rx} 0V{h}" fill="none" stroke="{RED}" stroke-width="1.2"/>' if left or right else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{segment}" height="{h}" viewBox="0 0 {segment} {h}" role="img" aria-labelledby="t d">
<title id="t">{e(title)}</title>
<desc id="d">{e(desc)}</desc>
<style>
{faces(text + visible(body), weights)}
{BASE_CSS}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
{defs}
</defs>
{glow}
<rect x="{bx0}" y="0" width="{bx1-bx0}" height="{h}" fill="#08080B"/>
<rect x="{bx0}" y="0" width="{bx1-bx0}" height="{h}" fill="url(#grid)"/>
{body}
{rail}
</svg>
'''

PROJECTS = (
    ("achieve", "ACHIEVE", "Business growth", ("Find ideas to grow", "your business."), "https://achieve.stalinkay.com/"),
    ("font-wizard", "Font Wizard Pro", "iPhone / iPad", ("Find and organize", "your fonts."), "https://achieve.stalinkay.com/posts/font-wizard-pro-is-back/"),
    ("planners", "ICA Planners", "PDF planners", ("Make a plan and", "review your progress."), "https://store.stalinkay.com/ica/"),
    ("guide", "ICA Guide", "Free guide", ("Choose a goal and", "plan your first step."), "https://store.stalinkay.com/ica/method-guide/"),
)
PRIMARY = (("bio", "Bio", "https://bio.stalinkay.com/"), ("business", "Business website", "https://www.stalinkay.com/"))
SOCIAL = (("x", "X", "https://x.com/stalinkay"), ("threads", "Threads", "https://www.threads.com/@stalinkay"),
          ("linkedin", "LinkedIn", "https://na.linkedin.com/in/stalinkay"), ("instagram", "Instagram", "https://www.instagram.com/stalinkay"))

def section(name, n):
    body = f'<g class="ln" style="animation-delay:{TIMING[name]:.2f}s">' + heading(46, name, n) + "</g>"
    return slice_svg(80, body, title=name, desc="", text=name+n)

def arrow(x, y):
    return f'<path d="M{x} {y+13}l13-13M{x+2} {y}h11v11" fill="none" stroke="{YELLOW}" stroke-width="2"/>'

def clipped_panel(x, y, w, h):
    cut = 13
    path = f"M{x} {y}H{x+w-cut}L{x+w} {y+cut}V{y+h}H{x+cut}L{x} {y+h-cut}Z"
    return f'''<path d="{path}" fill="#111115" stroke="{RED}" stroke-opacity=".52"/>
<path d="M{x+w-cut} {y}l{cut} {cut}" stroke="{RED}" stroke-width="2"/>'''

def build_card(p, i):
    p_id, name, tag, lines, url = p
    x, w = (X if i % 2 == 0 else 10), 378
    labelw = 24 + len(tag) * 13
    desc = " ".join(lines)
    font = 40 if p_id == "font-wizard" else 48
    tx = x+18
    body = f'''<g class="ln" style="animation-delay:{TIMING["cards"]+i*TIMING["card_step"]:.2f}s">
{clipped_panel(x, 8, w, 181)}
<text x="{tx}" y="59" font-weight="800" fill="#F9F9FA" style="font-size:{font}px">{e(name)}</text>
{arrow(x+w-33,41)}
<rect x="{tx}" y="72" width="{labelw}" height="34" fill="none" stroke="{YELLOW}" stroke-opacity=".64"/>
<text x="{tx+9}" y="97" font-weight="700" fill="{YELLOW}" style="font-size:24px">{e(tag)}</text>
<text x="{tx}" y="139" class="fg" style="font-size:34px">{e(lines[0])}</text>
<text x="{tx}" y="174" class="fg" style="font-size:34px">{e(lines[1])}</text>
</g>'''
    return half_slice(200, "L" if i%2==0 else "R", body, title=name, desc=desc,
                      text=name+tag+desc, weights=(400,700,800))

def build_link_button(k, buttons, size, gap):
    phase = (1.78 if buttons==SOCIAL[2:] else TIMING["social"]) if buttons[0] in SOCIAL else TIMING["primary"]
    _, label, url = buttons[k]
    seg = W // len(buttons)
    x = X + k*(size+gap) - seg*k
    side = "L" if k == 0 else "R" if k == len(buttons)-1 else "-"
    font = 36 if seg==440 else 28
    body = f'''<g class="ln" style="animation-delay:{phase+k*TIMING["link_step"]:.2f}s">
{clipped_panel(x, 8, size, 60)}
<text x="{x+15}" y="47" font-weight="700" class="wh" style="font-size:{font}px">{e(label)}</text>
{arrow(x+size-41,33) if seg==440 else ""}
</g>'''
    return half_slice(80, side, body, title=label, desc=label, text=label, segment=seg, origin=k*seg)

STACK = (
    ("Languages", ("Swift", "Objective-C", "JavaScript", "TypeScript", "Python", "Kotlin", "Dart")),
    ("App frameworks", ("SwiftUI", "UIKit", "Flutter", "Jetpack Compose", "React Native", "NitroUI")),
    ("Apple SDKs", ("StoreKit", "SwiftData")),
    ("Databases", ("SQLite", "MariaDB", "PostgreSQL", "Convex")),
    ("Web frontend", ("React", "Tailwind CSS", "Vite", "Zola")),
    ("Backend & infrastructure", ("Appwrite", "Ansible", "Docker Compose", "Traefik")),
    ("Build & release", ("GitLab CI", "Fastlane")),
)

def stack_description():
    return "Tech stack. " + " ".join(f"{c}: {', '.join(items)}." for c, items in STACK)

def build_stack():
    # Labeled rows, prompt chevron, and corner-accented chips from the upstream stack panel.
    parts = [f'<g class="ln" style="animation-delay:{TIMING["stack"]:.2f}s">' + heading(46, "tech stack", "03" if EDITION=="github" else "02") + "</g>"]
    y = 78
    fontsize = 19
    font = TTFont(io.BytesIO(font_at_weight(700)))
    cmap, widths = font.getBestCmap(), font["hmtx"].metrics
    advance = lambda word: sum(widths[cmap[ord(c)]][0] for c in word) * fontsize / font["head"].unitsPerEm
    for r, (cat, items) in enumerate(STACK):
        parts.append(f'<g class="ln" style="animation-delay:{TIMING["stack_rows"]+r*TIMING["stack_step"]:.2f}s">')
        parts.append(f'<text x="{X}" y="{y+28}" fill="#D0D0D4" style="font-size:31px">{e(cat)}</text>')
        y += 44
        x = X
        for it in items:
            w = round(advance(it) + 30, 1)
            if x + w > FR-36:
                y += 42
                x = X
            parts.append(f'<rect x="{x:.1f}" y="{y}" width="{w}" height="34" fill="#111115" stroke="{RED}" stroke-opacity=".65"/>')
            parts.append(f'<path d="M{x:.1f} {y+8}V{y}H{x+8:.1f}" fill="none" stroke="{RED}" stroke-width="2"/>')
            parts.append(f'<text x="{x+15:.1f}" y="{y+24}" font-weight="700" class="cy" style="font-size:{fontsize}px">{e(it)}</text>')
            x += w + 10
        parts.append("</g>")
        y += 48
    height = ((y+19)//40 + 1)*40
    desc = stack_description()
    return slice_svg(height, "\n".join(parts), title="Tech stack", desc=desc, text=desc)


EDITION = "github"

def log_card(p, i):
    key, name, tag, lines, url = p
    index = f"{i+1:02d}"
    desc = " ".join(lines)
    delay = TIMING["cards"] + i * TIMING["card_step"]
    body = f'''<g class="ln" style="animation-delay:{delay:.2f}s">
{clipped_panel(X, 9, FR-36-X, 139)}
<text x="{X+18}" y="53" class="cy" font-weight="700" style="font-size:18px">{index}</text>
<text x="{X+80}" y="64" class="wh" font-weight="800" style="font-size:52px">{e(name)}</text>
{arrow(FR-85,45)}
<text x="{X+80}" y="116" class="fg" style="font-size:34px">{e(desc)}</text>
</g>'''
    return slice_svg(160,body,title=name,desc=desc,text=index+name+desc,weights=(400,700,800))

def calmer_type(svg):
    """Keep the terminal hierarchy without oversized type."""
    sizes = {82: 65, 52: 29, 48: 26, 42: 32, 40: 24, 36: 28,
             35: 20, 34: 21, 32: 27, 31: 18, 28: 24,
             27: 23, 26: 20, 25: 21, 24: 19}
    return re.sub(r"font-size:(\d+)px",
                  lambda m: f"font-size:{sizes.get(int(m[1]), int(m[1]))}px", svg)


def slow_motion(svg):
    """Give the terminal sequence more time without changing reduced motion."""
    def scale(match):
        return re.sub(r"(?<![\w.])(?:\d+(?:\.\d+)?|\.\d+)s\b",
                      lambda t: f"{float(t[0][:-1])*1.24:.2f}s", match[0])
    return re.sub(r"\banimation(?:-delay)?\s*:[^;}\"\n]+", scale, svg)


def main():
    global EDITION, OUT
    p = argparse.ArgumentParser()
    preferred = (HERE/"edition.txt").read_text().strip() if (HERE/"edition.txt").exists() else "github"
    p.add_argument("--edition", choices=("github","gitlab"), default=preferred)
    p.add_argument("--out", type=pathlib.Path, default=OUT)
    args = p.parse_args()
    EDITION, OUT = args.edition, args.out
    OUT.mkdir(parents=True, exist_ok=True)
    if EDITION == "gitlab":
        TIMING.update({"stack":1.88,"stack_rows":2.04,"projects":2.58,"cards":2.75,"footer":3.42})
    assets = {"header":build_header(), "links":section("links","01"),
              "projects":section("projects","02" if EDITION=="github" else "03"),
              "stack":build_stack(), "footer":build_footer()}
    renderer = build_card if EDITION=="github" else log_card
    assets.update({p[0]:renderer(p,i) for i,p in enumerate(PROJECTS)})
    groups = ((PRIMARY,378,20),(SOCIAL,164,40)) if EDITION=="github" else (
        (PRIMARY,378,20),(SOCIAL[:2],378,20),(SOCIAL[2:],378,20))
    for buttons, size, gap in groups:
        assets.update({p[0]:build_link_button(i,buttons,size,gap) for i,p in enumerate(buttons)})
    for name, svg in assets.items():
        (OUT/(name+".svg")).write_text(slow_motion(calmer_type(svg)), encoding="utf-8")

if __name__ == "__main__":
    main()
