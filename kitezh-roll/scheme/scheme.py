#!/usr/bin/env python3
"""Kitezh Roll, the scheme of forces. Writes scheme.svg with the fonts and the ground inside.
Colours are in palette.json, the ground is drawn by ground.py. Usage: python3 scheme.py [out.svg]"""
import base64, json, math, random, re, sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'scheme.svg'
PAL = json.loads((HERE / 'palette.json').read_text())
GROUND = 'data:image/jpeg;base64,' + base64.b64encode((HERE / 'ground.jpg').read_bytes()).decode()
# HZ is the line of the water, M() turns a point over it
W, H, HZ, MX = 1800, 2400, 1200, 900
defs, body = [], []
uid = [0]
ICON = {
    'curse': '<path d="M6.6 9.4l2.8-2.8M7 4.6l1.5-1.5a3 3 0 0 1 4.3 4.3L11.4 9M9 11.4l-1.5 1.5a3 3 0 0 1-4.3-4.3L4.6 7"/>',
    'eye': '<path d="M1.5 8s2.4-4.3 6.5-4.3S14.5 8 14.5 8 12.1 12.3 8 12.3 1.5 8 1.5 8Z"/><circle cx="8" cy="8" r="1.8"/>',
    'shield': '<path d="M8 1.8l5.2 2v4c0 3.3-2.2 5.4-5.2 6.5-3-1.1-5.2-3.2-5.2-6.5v-4Z"/>',
    'grace': '<circle cx="8" cy="8" r="2.9"/><path d="M8 1.2v1.3M8 13.5v1.3M1.2 8h1.3M13.5 8h1.3M3.2 3.2l.9.9M11.9 11.9l.9.9M12.8 3.2l-.9.9M4.1 11.9l-.9.9"/>',
    'ward': '<circle cx="8" cy="9.6" r="4.4"/><path d="M8 7.6v4M6 9.6h4M5.5 5.6L3.5 1.5M10.5 5.6l2-4.1"/>',
    'swap': '<path d="M2.2 5.6h10.3L9.6 2.7M13.8 10.4H3.5l2.9 2.9"/>',
    'luck': '<path d="M8 1.8l1.9 4 4.3.6-3.1 3 .7 4.3L8 11.7l-3.8 2 .7-4.3-3.1-3 4.3-.6Z"/>',
    'choke': '<path d="M8 2.5v11M1 8h4.2M3.2 5.6L5.6 8l-2.4 2.4M15 8h-4.2M12.8 5.6L10.4 8l2.4 2.4"/>',
    'reroll': '<path d="M13 6.3A5.3 5.3 0 0 0 3.4 4.6M3 9.7a5.3 5.3 0 0 0 9.6 1.7M3.4 1.8v2.8h2.8M12.6 14.2v-2.8H9.8"/>',
    'cleanse': '<path d="M8 1.8C6 4.8 4.2 6.9 4.2 9.5a3.8 3.8 0 0 0 7.6 0C11.8 6.9 10 4.8 8 1.8Z"/><path d="M6.4 10.2a1.7 1.7 0 0 0 1.7 1.5"/>',
    'hold': '<path d="M4 7.2h8v6.6H4Z"/><path d="M5.7 7.2V5a2.3 2.3 0 0 1 4.6 0v2.2M8 9.8v1.6"/>',
    'flask': '<path d="M6.2 1.8h3.6M6.8 1.8v4L3.3 12a1.4 1.4 0 0 0 1.2 2.2h7a1.4 1.4 0 0 0 1.2-2.2L9.2 5.8v-4M4.6 10.2h6.8"/>',
}

def nid(p='i'):
    uid[0] += 1
    return f'{p}{uid[0]}'
def f(x): return f'{x:.1f}'
def add(s): body.append(s)
def pol(cx, cy, r, deg):
    a = math.radians(deg); return cx + r * math.cos(a), cy + r * math.sin(a)
def M(y): return 2 * HZ - y
def mix(a, b, t):
    a = [int(a[i:i+2], 16) for i in (1, 3, 5)]; b = [int(b[i:i+2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(a, b))

# ------------------------------------------------------------------ fonts and colours
T = dict(PAL, fname='SC', fdesc='CGI', flabel='CGI', em_name=.66, em_desc=.45, wdesc=600, ink='#3a2410', paper='#eadab4')

def fonts_css():
    files = {
        'AS': [('alegreya-sans-700-cyrillic.woff2', 700, 'normal', 'woff2'), ('alegreya-sans-700-latin.woff2', 700, 'normal', 'woff2')],
        'CGI': [('CormorantGaramond-Italicwght.ttf', '300 700', 'italic', 'truetype')],
        'SC': [('CormorantSC-Bold.ttf', 700, 'normal', 'truetype')],
    }
    out = []
    for fam in files:
        for name, w, st, fmt in files[fam]:
            data = base64.b64encode((HERE / 'fonts' / name).read_bytes()).decode()
            out.append(f"@font-face{{font-family:'{fam}';src:url(data:font/{'woff2' if fmt == 'woff2' else 'ttf'};base64,{data}) format('{fmt}');font-weight:{w};font-style:{st}}}")
    return '\n'.join(out)

def fam(key):
    k = T[key]; st = 'italic' if k == 'CGI' else 'normal'
    return f"font-family:'{k}','AS',serif;font-style:{st}"

STYLE = f"""
text{{font-feature-settings:'lnum'}}
.nm{{{fam('fname')};font-weight:700;text-anchor:middle;letter-spacing:.5px}}
.ds{{{fam('fdesc')};font-weight:{T['wdesc']};text-anchor:middle}}
.lb{{{fam('flabel')};font-weight:700;letter-spacing:2px}}
.ui{{font-family:'AS',sans-serif;font-weight:700}}
"""

def text(x, y, s, size, cls, fill, maxw=None, em=None, extra=''):
    tl = ''
    if maxw and em and len(s) * size * em > maxw:
        tl = f' textLength="{f(maxw)}" lengthAdjust="spacingAndGlyphs"'
    add(f'<text class="{cls}" x="{f(x)}" y="{f(y)}" font-size="{f(size)}" fill="{fill}"{tl} {extra}>{s}</text>')

def icon(name, cx, cy, size, color, sw=1.8):
    s = size / 16
    add(f'<g transform="translate({f(cx-size/2)} {f(cy-size/2)}) scale({s:.4f})" fill="none" stroke="{color}" stroke-width="{sw}" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</g>')

defs.append(f"""
<filter id="b6" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="b20" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="20"/></filter>
<filter id="b60" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="60"/></filter>
<clipPath id="up"><rect x="0" y="0" width="{W}" height="{HZ}"/></clipPath>
<clipPath id="dn"><rect x="0" y="{HZ}" width="{W}" height="{H-HZ}"/></clipPath>
<clipPath id="card"><rect x="24" y="24" width="{W-48}" height="{H-48}" rx="40"/></clipPath>
""")
defs.append(f'<symbol id="logo" viewBox="0 0 100 100">{(HERE / "logo.svgfrag").read_text()}</symbol>')

# ------------------------------------------------------------------ layout (fixed)
TOP = {'pole': (MX, 250, 160), 'luck': (MX, 640, 104), 'grace': (215, 380, 112), 'shield': (470, 800, 112),
       'cleanse': (1585, 380, 112), 'ward': (1330, 800, 112)}
NEUT = {'flask': (342, HZ, 88), 'swap': (1458, HZ, 88)}
ROLL_R = 200
LIGHT = {'luck': ('#ffc27d', 'luck', 'УДАЧА', 'вдох мира'), 'grace': ('#ffe07f', 'grace', 'БЛАГОДАТЬ', 'дар старше просьбы'),
         'shield': ('#a6c9fb', 'shield', 'ЩИТ', 'что есть, пребудет'), 'cleanse': ('#9fe3cf', 'cleanse', 'ОЧИЩЕНИЕ', 'предел снят'),
         'ward': ('#b4e5a4', 'ward', 'ОБЕРЕГ', 'узы хранят')}
DARK = {'luck': ('#f3a6c3', 'choke', 'УДУШЕНИЕ', 'выдох мира'), 'grace': ('#e6a6ff', 'eye', 'СГЛАЗ', 'вина старше дела'),
        'shield': ('#ff9c7a', 'reroll', 'ПЕРЕБРОС', 'что было, того нет'), 'cleanse': ('#cdb2f8', 'curse', 'ПРОКЛЯТИЕ', 'предел положен'),
        'ward': ('#8fe0dc', 'hold', 'УДЕРЖАНИЕ', 'узы держат')}

# ------------------------------------------------------------------ the tree and the water
CR = random.Random(21)
def poly(pts, close=False): return 'M' + 'L'.join(f'{f(x)},{f(y)}' for x, y in pts) + ('Z' if close else '')

def limb_shape(pts, w0, w1):
    a, b = [], []; n = len(pts) - 1
    for i, (x, y) in enumerate(pts):
        xa, ya = pts[max(0, i - 1)]; xb, yb = pts[min(n, i + 1)]
        L = math.hypot(xb - xa, yb - ya) or 1; nx, ny = -(yb - ya) / L, (xb - xa) / L
        w = (w0 + (w1 - w0) * (i / n) ** .7) / 2
        a.append((x + nx * w, y + ny * w)); b.append((x - nx * w, y - ny * w))
    return a, b

def tree():
    """The crown; the very same limbs turned over the water are the roots."""
    limbs = [((892, 960), (800, 720), (560, 640), (318, 448), 30, 5), ((886, 1000), (790, 850), (680, 905), (588, 842), 22, 4),
             ((896, 940), (800, 800), (690, 560), (772, 400), 24, 4)]
    up, leaves, thin = [], [], []
    roots = []
    for p0, c1, c2, p3, w0, w1 in limbs:
        pts = cubic(p0, c1, c2, p3, 50); a, b = limb_shape(pts, w0, w1)
        up.append(poly(a) + poly(b))
        mid = [((x0 * 2 + x1) / 3, (y0 * 2 + y1) / 3) for (x0, y0), (x1, y1) in zip(a, b)]
        thin.append(poly(mid[3:34]))
        for k in range(11, 49, 4):
            side = 1 if (k // 4) % 2 else -1
            x, y = pts[k]; xa, ya = pts[k - 1]; base = math.degrees(math.atan2(y - ya, x - xa))
            L = CR.uniform(55, 105) * (1.15 - k / 90); ang = base + side * CR.uniform(38, 58)
            tw = [(x, y)]; cx, cy, an = x, y, ang
            for s in range(12):
                cx, cy = pol(cx, cy, L / 12, an); an -= side * CR.uniform(1, 6); tw.append((cx, cy))
            thin.append(poly(tw)); roots.append(poly(tw))
            for s in (4, 6, 8, 10, 12):
                lx, ly = tw[s]; la = an + (55 if s % 4 else -55) * (0 if s == 12 else 1)
                t = pol(lx, ly, 13, la); q1 = pol(lx, ly, 8, la + 30); q2 = pol(lx, ly, 8, la - 30)
                leaves.append(f'M{f(lx)},{f(ly)}Q{f(q1[0])},{f(q1[1])} {f(t[0])},{f(t[1])}Q{f(q2[0])},{f(q2[1])} {f(lx)},{f(ly)}')
            for s in (5, 8, 10):
                lx, ly = tw[s]; la = an + side * (34 if s != 8 else -34); fk = [(lx, ly)]
                for _ in range(5): lx, ly = pol(lx, ly, 8, la); la += CR.uniform(-16, 16); fk.append((lx, ly))
                roots.append(poly(fk))
    trunk = poly(cubic((868, 905), (884, 850), (884, 800), (880, 748), 12)) + poly(cubic((878, 905), (890, 850), (890, 800), (888, 748), 12))
    draw_tree(up, trunk, thin, roots, leaves)

def noise(x, y):
    a = math.sin(x * .0061 + y * .0043 + 1.3) + .6 * math.sin(x * .0094 - y * .0078 + .4)
    b = math.sin(y * .0067 - x * .0052 + 2.1) + .6 * math.sin(y * .0088 + x * .0081 + 4.0)
    return a, b
def warp(x, y, k=1.0):
    """The further from the water, the less of the figure's order is left."""
    d = max(0, (y - HZ) / 1000); amp = 92 * k * d ** .9
    a, b = noise(x, y); return x + amp * a, y + amp * b * min(1, d * 4)
def turn(d, k, mir=False):
    def s(m):
        x, y = float(m[1]), float(m[2]); x, y = warp(W - x if mir else x, H - y, k); return f'{f(x)},{f(y)}'
    return re.sub(r'(-?[\d.]+),(-?[\d.]+)', s, d)
def draw_tree(up, trunk, thin, roots, leaves):
    I, I2 = PAL['tree'], PAL['root']
    # a soft shade under the tree, so that it stands on any ground
    for mir in (False, True):
        t = f'translate({W} 0) scale(-1 1)' if mir else 'translate(0 0)'
        add(f'<g fill="none" stroke="{T["halo"]}" stroke-linecap="round" filter="url(#treeshade)"><g transform="{t}"><path d="{"".join(up)}{trunk}" stroke-width="11" stroke-opacity=".4"/><path d="{"".join(thin)}{"".join(leaves)}" stroke-width="6" stroke-opacity=".3"/></g>'
            f'<path d="{turn("".join(up) + trunk, .3, mir)}" stroke-width="13" stroke-opacity=".55"/><path d="{turn("".join(roots), .3, mir)}" stroke-width="6" stroke-opacity=".42"/></g>')
    defs.append('<filter id="treeshade" color-interpolation-filters="sRGB" filterUnits="userSpaceOnUse" x="0" y="0" width="1800" height="2400"><feGaussianBlur stdDeviation="5"/></filter>')
    for mir in (False, True):
        t = f'translate({W} 0) scale(-1 1)' if mir else 'translate(0 0)'
        add(f'<g fill="none" stroke="{I}" stroke-linecap="round"><g transform="{t}"><path d="{"".join(up)}{trunk}" stroke-width="2.4" stroke-opacity=".95"/><path d="{"".join(thin)}" stroke-width="1.6" stroke-opacity=".9"/><path d="{"".join(leaves)}" stroke-width="1.2" stroke-opacity=".92" fill="'+PAL["leaf"]+f'" fill-opacity=".5"/></g>'
            f'<path d="{turn("".join(up) + trunk, .3, mir)}" stroke="{I2}" stroke-width="2.4" stroke-opacity=".95"/><path d="{turn("".join(roots), .3, mir)}" stroke="{I2}" stroke-width="1.6" stroke-opacity=".85"/></g>')

def water():
    add(f'<path d="M40,{HZ}H{W-40}" stroke="{PAL["tree"]}" stroke-width="2" stroke-opacity=".75"/>')


def flow(gid, cols):
    """One colour flowing from the top of the sheet to its bottom."""
    st = ''.join(f'<stop offset="{i / (len(cols) - 1):.3f}" stop-color="{c}"/>' for i, c in enumerate(cols))
    defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{H}">{st}</linearGradient>')
def background():
    flow('treeflow', PAL['treeflow']); flow('netflow', PAL['netflow'])
    add(f'<image href="{GROUND}" x="0" y="0" width="{W}" height="{H}"/>')
    tree()
    water()


def node_text(cx, cy, r, ic, name, desc, icol, ncol, dcol):
    k = r / 108
    icon(ic, cx, cy - 36 * k, 58 * k, icol, 1.8)
    text(cx, cy + 22 * k, name, 26 * k, 'nm', ncol, maxw=2 * r * .82, em=T['em_name'])
    text(cx, cy + 50 * k, desc, 18.5, 'ds', dcol, maxw=2 * r * .8, em=T['em_desc'])

def light_node(cx, cy, r, col, ic, name, desc):
    I = T['ink']
    add(f'<circle cx="{cx}" cy="{cy}" r="{r+8}" fill="none" stroke="{PAL["tree"]}" stroke-opacity=".8" stroke-width="1.6"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{mix(col, T["paper"], .5)}" stroke="{I}" stroke-width="2.8"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="{r-8}" fill="none" stroke="{I}" stroke-opacity=".6" stroke-width="1" stroke-dasharray="2 4"/>')
    node_text(cx, cy, r, ic, name, desc, I, I, I)

def dark_node(cx, cy, r, col, ic, name, desc):
    I = T['ink']
    add(f'<circle cx="{cx}" cy="{cy}" r="{r+8}" fill="none" stroke="{PAL["tree"]}" stroke-opacity=".8" stroke-width="1.6"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAL['dark'].get(name, PAL['dark']['base'])}" stroke="{mix(col, PAL['dark']['rim'], PAL['dark']['rim_mix'])}" stroke-width="{PAL['dark'].get('rim_w', 2.8)}"/>')
    cid = nid('c'); defs.append(f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r-3}"/></clipPath>')
    hd = ''.join(f'M{cx - r + k * 7},{cy + r}l{-2 * r * .55},{-2 * r}' for k in range(0, int(2 * r / 7) + 40))
    add(f'<path d="{hd}" stroke="#e9d3a8" stroke-opacity=".07" stroke-width="1.2" clip-path="url(#{cid})"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="{r-8}" fill="none" stroke="{mix(col, "#e9d3a8", .4)}" stroke-opacity=".8" stroke-width="1.4"/>')
    node_text(cx, cy, r, ic, name, desc, mix(col, '#f0dcb0', .35), '#f3e4c2', mix(col, '#f0dcb0', .45))

def neutral_node(cx, cy, r, col, ic, name, desc):
    up = mix('#8fe0dc', T['paper'], .6)
    dnc = PAL['dark']['half']
    rim = PAL['dark']['rim']
    cid = nid('c'); defs.append(f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>')
    add(f'<g clip-path="url(#{cid})"><rect x="{cx-r}" y="{cy-r}" width="{2*r}" height="{r}" fill="{up}"/><rect x="{cx-r}" y="{cy}" width="{2*r}" height="{r}" fill="{dnc}"/></g>')
    add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{rim}" stroke-width="3"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="{r+8}" fill="none" stroke="{rim}" stroke-opacity=".6" stroke-width="1.2"/>')
    k = r / 108
    icon(ic, cx, cy - 58 * k, 44 * k, T['ink'], 1.8)
    text(cx, cy - 16 * k, name, 26 * k, 'nm', T['ink'], maxw=2 * r * .78, em=T['em_name'])
    text(cx, cy + 34 * k, desc, 17, 'ds', '#cdeee8', maxw=2 * r * .8, em=T['em_desc'])
    text(cx, cy + 62 * k, 'ни свет, ни тьма', 15, 'ds', '#e9d3a8', maxw=2 * r * .7, em=T['em_desc'])

def arc_text(cx, cy, rr, s, top, size, color, span=118, spacing=2, cls='lb'):
    pid = nid('p')
    if top:
        p0, p1 = pol(cx, cy, rr, -90 - span), pol(cx, cy, rr, -90 + span)
        d = f'M{f(p0[0])},{f(p0[1])}A{rr},{rr} 0 {1 if span > 90 else 0},1 {f(p1[0])},{f(p1[1])}'
    else:
        p0, p1 = pol(cx, cy, rr, 90 + span), pol(cx, cy, rr, 90 - span)
        d = f'M{f(p0[0])},{f(p0[1])}A{rr},{rr} 0 {1 if span > 90 else 0},0 {f(p1[0])},{f(p1[1])}'
    defs.append(f'<path id="{pid}" d="{d}"/>')
    add(f'<text class="{cls}" font-size="{size}" fill="{color}" letter-spacing="{spacing}" stroke="{T["halo"]}" stroke-width="3.5" paint-order="stroke"><textPath href="#{pid}" startOffset="50%" text-anchor="middle">{s}</textPath></text>')

def pole_light(cx, cy, r):
    add(f'<circle cx="{cx}" cy="{cy}" r="{r+46}" fill="#ffbe55" opacity=".3" filter="url(#b60)"/><circle cx="{cx}" cy="{cy}" r="{r+14}" fill="#ffd98a" opacity=".42" filter="url(#b20)"/>')
    gid = nid('g'); defs.append(f'<radialGradient id="{gid}" cx=".5" cy=".4" r=".65"><stop offset="0" stop-color="#fffdf2"/><stop offset=".55" stop-color="#ffe8a0"/><stop offset="1" stop-color="#f0b850"/></radialGradient>')
    rim = T['ink']
    add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})" stroke="{rim}" stroke-width="4"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="{r+16}" fill="none" stroke="{rim}" stroke-opacity=".6" stroke-width="1.5"/>')
    sy = cy - 50
    for k in range(24):
        a = k * 15; x0, y0 = pol(cx, sy, 36, a); x1, y1 = pol(cx, sy, 62 if k % 2 == 0 else 50, a)
        add(f'<path d="M{f(x0)},{f(y0)}L{f(x1)},{f(y1)}" stroke="#c8862a" stroke-width="3.5" stroke-linecap="round"/>')
    add(f'<circle cx="{cx}" cy="{sy}" r="28" fill="#ffd45e" stroke="#c8862a" stroke-width="3.5"/>')
    I = '#3a2408'
    text(cx, cy + 40, 'БЛАГОСЛОВЕНИЕ', 30, 'nm', I, maxw=2 * r * .88, em=T['em_name'])
    text(cx, cy + 74, 'СВЕТЛОЯРА', 27, 'nm', I, maxw=2 * r * .8, em=T['em_name'])
    text(cx, cy + 106, 'свет не видит тьмы', 21, 'ds', I, maxw=2 * r * .6, em=T['em_desc'])
    arc_text(cx, cy, r + 34, 'ИЗ ОДНОГО – ВСЁ', True, 18, T['head_up'])
    add(body.pop().replace(f'stroke="{T["halo"]}" stroke-width="3.5"', f'stroke="{T["halo"]}" stroke-width="4" stroke-opacity=".6"'))

def pole_dark(cx, cy, r):
    tint = PAL['tint']
    add(f'<circle cx="{cx}" cy="{cy}" r="{r+50}" fill="{tint}" opacity=".5" filter="url(#b60)"/><circle cx="{cx}" cy="{cy}" r="{r+14}" fill="{tint}" opacity=".5" filter="url(#b20)"/>')
    cid = nid('c'); defs.append(f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>')
    add(f'<g clip-path="url(#{cid})"><circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAL["dark"]["pole"]}"/>')
    dcol = '#c97a5a'
    add('</g>')
    rim = PAL['dark']['rim']
    add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{rim}" stroke-width="4"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="{r+16}" fill="none" stroke="{rim}" stroke-opacity=".6" stroke-width="1.5"/>')
    halo = ' stroke="#07040f" stroke-width="6" paint-order="stroke"'
    sy = cy - 50
    add(f'<circle cx="{cx}" cy="{sy}" r="34" fill="#e9b070" opacity=".35" filter="url(#b6)"/>')
    for k in range(24):
        a = k * 15; x0, y0 = pol(cx, sy, 36, a); x1, y1 = pol(cx, sy, 62 if k % 2 == 0 else 50, a)
        add(f'<path d="M{f(x0)},{f(y0)}L{f(x1)},{f(y1)}" stroke="#c9a06a" stroke-width="3.5" stroke-linecap="round"/>')
    add(f'<circle cx="{cx}" cy="{sy}" r="28" fill="#030201" stroke="#f0d6a2" stroke-width="3.5"/>')
    text(cx, cy + 40, 'КРУГОВЕРТЬ', 30, 'nm', '#fff', maxw=2 * r * .88, em=T['em_name'], extra=halo)
    text(cx, cy + 74, 'ЧЕРНОМИРЬЯ', 27, 'nm', '#fff', maxw=2 * r * .8, em=T['em_name'], extra=halo)
    text(cx, cy + 106, 'тьма видит свет', 21, 'ds', dcol, maxw=2 * r * .6, em=T['em_desc'], extra=halo)
    arc_text(cx, cy, r + 34, 'ИЗ ВСЕГО – ОДНО', False, 18, T['head_dn'])

def roll(cx, cy, r):
    up = '#f4ead0'
    dnc = PAL['dark']['half']
    rim = PAL['dark']['rim']
    add(f'<circle cx="{cx}" cy="{cy}" r="{r+50}" fill="#fff" opacity=".18" filter="url(#b20)"/>')
    cid = nid('c'); defs.append(f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>')
    add(f'<g clip-path="url(#{cid})"><rect x="{cx-r}" y="{cy-r}" width="{2*r}" height="{r}" fill="{up}"/><rect x="{cx-r}" y="{cy}" width="{2*r}" height="{r}" fill="{dnc}"/></g>')
    add(f'<circle cx="{cx}" cy="{cy}" r="{r+20}" fill="none" stroke="{up}" stroke-width="40" clip-path="url(#up)"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="{r+20}" fill="none" stroke="{dnc}" stroke-width="40" clip-path="url(#dn)"/>')
    for rr in (r, r + 40):
        add(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{rim}" stroke-width="3"/>')
    arc_text(cx, cy, r + 13, 'ПЕРВОСУТЬ · КАК ВВЕРХУ, ТАК И ВНИЗУ', True, 20, T['ink'], span=84)
    add(body.pop().replace(f'stroke="{T["halo"]}" stroke-width="3.5"', 'stroke="none"'))
    arc_text(cx, cy, r + 27, 'ВЫПАВШЕЕ БЫЛО ВПИСАНО ПРЕЖДЕ', False, 19, '#f1e6ff', span=84)
    add(body.pop().replace(f'stroke="{T["halo"]}" stroke-width="3.5"', 'stroke="none"'))
    for k in range(20):
        a = -90 + 18 * k + 9; x, y = pol(cx, cy, r + 62, a)
        col = T['head_up'] if y < cy else T['head_dn']
        add(f'<text class="ui" x="{f(x)}" y="{f(y)}" dy="6" font-size="16" text-anchor="middle" fill="{col}" transform="rotate({f(a+90)} {f(x)} {f(y)})">{k+1}</text>')
    for k in range(100):
        a = -90 + 3.6 * k; x0, y0 = pol(cx, cy, r + 44, a); x1, y1 = pol(cx, cy, r + (50 if k % 5 else 54), a)
        add(f'<path d="M{f(x0)},{f(y0)}L{f(x1)},{f(y1)}" stroke="{T["head_up"] if y0 < cy else T["head_dn"]}" stroke-opacity=".7" stroke-width="1.6"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="122" fill="#fff" opacity=".4" filter="url(#b20)"/>')
    add(f'<use href="#logo" x="{cx-152}" y="{cy-152}" width="304" height="304"/>')   # the middle of the die is the middle of the sheet

# ------------------------------------------------------------------ the lines: thin, every force tied to those it acts on
def seg(a, b, ra, rb, pad=4):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
    return (x0 + ux * (ra + pad), y0 + uy * (ra + pad)), (x1 - ux * (rb + pad), y1 - uy * (rb + pad))

def net():
    pairs = [('pole', 'grace'), ('pole', 'cleanse'), ('pole', 'luck'), ('grace', 'shield'), ('cleanse', 'ward'),
             ('luck', 'shield'), ('luck', 'ward'), ('grace', 'luck'), ('cleanse', 'luck')]
    for flip, col in ((False, T['net_up']), (True, T['net_dn'])):
        d = []
        for a, b in pairs:
            (xa, ya, ra), (xb, yb, rb) = TOP[a], TOP[b]
            if flip: ya, yb = M(ya), M(yb)
            p, q = seg((xa, ya), (xb, yb), ra, rb, 10)
            d.append(f'M{f(p[0])},{f(p[1])}L{f(q[0])},{f(q[1])}')
        for k, nk in (('shield', 'flask'), ('ward', 'swap')):
            (xa, ya, ra), (xb, yb, rb) = TOP[k], NEUT[nk]
            if flip: ya = M(ya)
            p, q = seg((xa, ya), (xb, yb), ra, rb, 10)
            d.append(f'M{f(p[0])},{f(p[1])}L{f(q[0])},{f(q[1])}')
        add(f'<path d="{"".join(d)}" fill="none" stroke="{col}" stroke-opacity=".6" stroke-width="2"/>')
    # the rhombus of fate: the flask and the swap tied to both mass flasks
    d = []
    for nk in ('flask', 'swap'):
        x, y, r = NEUT[nk]
        for py in (250, M(250)):
            p, q = seg((x, y), (MX, py), r, 160, 12); d.append(f'M{f(p[0])},{f(p[1])}L{f(q[0])},{f(q[1])}')
    add(f'<path d="{"".join(d)}" fill="none" stroke="{T["net_up"]}" stroke-opacity=".45" stroke-width="1.6" stroke-dasharray="8 7"/>')

def head(x, y, ang, col, size=17):
    p1, p2 = pol(x, y, size, ang + 180 - 24), pol(x, y, size, ang + 180 + 24)
    add(f'<path d="M{f(x)},{f(y)}L{f(p1[0])},{f(p1[1])}L{f(p2[0])},{f(p2[1])}Z" fill="{col}"/>')

def dia(x, y, col, s=7):
    add(f'<path d="M{f(x)},{f(y-s)}L{f(x+s)},{f(y)}L{f(x)},{f(y+s)}L{f(x-s)},{f(y)}Z" fill="{col}"/>')

def grad(x0, y0, x1, y1, a, b):
    gid = nid('lg')
    defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{f(x0)}" y1="{f(y0)}" x2="{f(x1)}" y2="{f(y1)}"><stop offset=".35" stop-color="{a}"/><stop offset=".65" stop-color="{b}"/></linearGradient>')
    return gid

def vlabel(x, cy, s, flip, side):
    """A small caption standing along a vertical line, on the given side of it."""
    xx = x + side * 17
    add(f'<text class="lb" x="{f(xx)}" y="{f(cy)}" font-size="16" fill="{T["label"]}" text-anchor="middle" stroke="{T["halo"]}" stroke-opacity=".72" stroke-width="4" stroke-linejoin="round" paint-order="stroke" '
        f'transform="rotate({90 if flip else -90} {f(xx)} {f(cy)})" dy="5">{s}</text>')

def lane(key, kind, s, label_y, side):
    x, y, r = TOP[key]
    y0, y1 = y + r + 12, M(y) - r - 12
    gid = grad(x, y0, x, y1, T['line_up'], T['line_dn'])
    flip = x > MX
    if kind == 'arrow':
        add(f'<path d="M{x},{y0}V{y1-14}" stroke="url(#{gid})" stroke-width="2.6"/>')
        head(x, y1, 90, T['line_dn'])
        dia(x, y0, T['line_up'], 5)
    else:
        add(f'<path d="M{x},{y0}V{y1}" stroke="url(#{gid})" stroke-width="2.6" stroke-dasharray="14 6 2 6"/>')
        dia(x, y0, T['line_up']); dia(x, y1, T['line_dn'])
    vlabel(x, label_y, s, flip, side if not flip else -side)

def cubic(p0, c1, c2, p3, n=60):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3*p0[0] + 3*u*u*t*c1[0] + 3*u*t*t*c2[0] + t**3*p3[0], u**3*p0[1] + 3*u*u*t*c1[1] + 3*u*t*t*c2[1] + t**3*p3[1]))
    return out

def sweep(p0, c1, c2, p3, s, a, b):
    pts = cubic(p0, c1, c2, p3)
    ang = math.degrees(math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0]))
    gid = grad(p0[0], p0[1], p3[0], p3[1], a, b)
    d = 'M' + 'L'.join(f'{f(x)},{f(y)}' for x, y in pts[:-1])
    add(f'<path d="{d}" fill="none" stroke="url(#{gid})" stroke-width="2.6"/>')
    head(pts[-1][0], pts[-1][1], ang, b)
    pid = nid('p'); defs.append(f'<path id="{pid}" d="{d}"/>')
    add(f'<text class="lb" font-size="16" fill="{T["label"]}" stroke="{T["halo"]}" stroke-opacity=".72" stroke-width="4" stroke-linejoin="round" paint-order="stroke" dy="22">'
        f'<textPath href="#{pid}" startOffset="50%" text-anchor="middle">{s}</textPath></text>')

def lines():
    net()
    p = TOP['pole']
    gid = grad(MX, p[1] + p[2], MX, M(p[1]) - p[2], T['line_up'], T['line_dn'])
    add(f'<path d="M{MX},{p[1]+p[2]+8}V{M(p[1])-p[2]-8}" stroke="url(#{gid})" stroke-width="2.6"/>')
    lane('grace', 'mirror', 'ВСЁ ВОЗДАЁТСЯ ПО ПОРЯДКУ ВРЕМЕНИ', HZ, -1)
    lane('shield', 'arrow', 'РАЗДОР – ПРАВДА ВЕЩЕЙ', HZ, 1)
    lane('cleanse', 'arrow', 'ПУТЬ ВВЕРХ И ПУТЬ ВНИЗ – ОДИН', HZ, -1)
    lane('ward', 'mirror', 'СКРЫТАЯ СВЯЗЬ СИЛЬНЕЕ ЯВНОЙ', HZ, 1)
    ly, lr = TOP['luck'][1], TOP['luck'][2]
    s0, e0 = pol(MX, p[1], p[2] + 12, 120), pol(MX, M(ly), lr + 10, 198)
    c1, c2 = (560, 760), (545, 1560)
    sweep(s0, c1, c2, e0, 'ЖИВУТ СМЕРТЬЮ ДРУГ ДРУГА', T['line_up'], T['line_up'])
    pr = lambda q: (W - q[0], 2 * HZ - q[1])
    sweep(pr(s0), pr(c1), pr(c2), pr(e0), 'УМИРАЮТ ЖИЗНЬЮ ДРУГ ДРУГА', T['line_dn'], T['line_dn'])

# ------------------------------------------------------------------ draw
add('<g clip-path="url(#card)">')
background()
lines()
pole_light(*TOP['pole']); pole_dark(MX, M(TOP['pole'][1]), TOP['pole'][2])
for k, (col, ic, nm, ds) in LIGHT.items():
    x, y, r = TOP[k]; light_node(x, y, r, col, ic, nm, ds)
for k, (col, ic, nm, ds) in DARK.items():
    x, y, r = TOP[k]; dark_node(x, M(y), r, col, ic, nm, ds)
neutral_node(*NEUT['flask'], '#5fbfb8', 'flask', 'ФЛАСКА', 'пять в одном')
neutral_node(*NEUT['swap'], '#5fbfb8', 'swap', 'ОБМЕН', 'твоё станет моим')
roll(MX, HZ, ROLL_R)
# header, legend, pillars, the two words
hx = 100
add(f'<use href="#logo" x="{hx}" y="{hx-6}" width="56" height="56"/>')
text(hx + 70, hx + 36, 'Китеж Roll', 34, 'nm', T['title'], extra='style="text-anchor:start"')
text(W - hx, hx + 36, 'СХЕМА СИЛ', 24, 'lb', T['head_up'], extra='text-anchor="end"')
lx, ly = hx, hx + 84
head(lx + 18, ly, 0, T['line_up'], 18); add(f'<path d="M{lx},{ly}H{lx+6}" stroke="{T["line_up"]}" stroke-width="2.6"/>')
text(lx + 32, ly + 6, 'одно гасит другое', 18, 'ds', T['head_up'], extra='style="text-anchor:start"')
dia(lx + 210, ly, T['line_up'])
text(lx + 226, ly + 6, 'одно в двух лицах', 18, 'ds', T['head_up'], extra='style="text-anchor:start"')
for x, t in ((342, 'СТОЛП ЗАЩИТЫ'), (1458, 'СТОЛП СВОБОДЫ')):
    text(x, 232, t, 24, 'lb', T['head_up'], extra='text-anchor="middle" letter-spacing="4"')
for x, t in ((342, 'СТОЛП НАПАДЕНИЯ'), (1458, 'СТОЛП ОКОВ')):
    text(x, M(232) + 16, t, 24, 'lb', T['head_dn'], extra='text-anchor="middle" letter-spacing="4"')
sx = 70
for x, rot in ((sx, 90), (W - sx, -90)):
    for word, y, col, anchor in ((('СВЕТ' if rot == 90 else 'ПОРЯДОК'), HZ - 50, T['head_up'], 'end' if rot == 90 else 'start'), (('ТЬМА' if rot == 90 else 'ХАОС'), HZ + 50, T['head_dn'], 'start' if rot == 90 else 'end')):
        add(f'<text class="lb" x="{x}" y="{y}" font-size="24" fill="{col}" letter-spacing="6" text-anchor="{anchor}" transform="rotate({rot} {x} {y})">{word}</text>')
add('</g>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
       f'<style>{fonts_css()}{STYLE}</style><rect width="{W}" height="{H}" fill="#07051a"/><defs>{"".join(defs)}</defs>{"".join(body)}</svg>')
OUT.write_text(svg, encoding='utf-8')
print(OUT, len(svg))
