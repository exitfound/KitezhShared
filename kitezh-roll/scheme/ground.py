"""The ground of the scheme, the cosmos. One colour flows through the whole sheet, the orbits mirror over the water.
Colours are in palette.json. Usage: python3 ground.py [out.jpg] [scale, 2 is 3600x4800]. Needs numpy and opencv."""
import json
import numpy as np, cv2, sys
W, H, HZ = 1800, 2400, 1200
S = int(sys.argv[2]) if len(sys.argv) > 2 else 2
Y, X = (np.mgrid[0:H * S, 0:W * S].astype(np.float32) + .5) / S
XM = np.abs(X - 900); YM = np.where(Y < HZ, Y, H - Y); UP = (Y < HZ)
RM = np.hypot(XM, YM - 250); TH = np.arctan2(XM, YM - 250)          # 0 is straight down towards the water
C = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def line(d, w=1.1): return np.clip((w - np.abs(d)) * S + .5, 0, 1)
def sym(m): m = np.maximum(m, m[:, ::-1]); return np.where(UP, m, m[::-1])
NODES = [(900, 250, 160), (900, 640, 104), (215, 380, 112), (1585, 380, 112), (470, 800, 112), (1330, 800, 112)]
hold = np.zeros((H, W), np.float32)
for x, y, r in NODES:
    for yy in (y, H - y): cv2.circle(hold, (x, yy), r + 34, 1, -1)
for x, r in ((342, 88), (1458, 88), (900, 250)): cv2.circle(hold, (x, HZ), r + 34, 1, -1)
for x, y, w, h in ((270, 128, 190, 36), (262, 184, 180, 20), (342, 224, 124, 22), (1458, 224, 124, 22), (1628, 128, 90, 22), (342, 2176, 144, 22), (1458, 2176, 100, 22)):
    cv2.rectangle(hold, (x - w, y - h), (x + w, y + h), 1, -1)
hold = cv2.resize(cv2.GaussianBlur(hold, (0, 0), 26), (W * S, H * S), interpolation=cv2.INTER_LINEAR)
def stars(n, seed, y0, y1, lit=(.35, 1), gap=60):
    q = np.random.default_rng(seed); m = np.zeros((H * S, W * S), np.float32); pts = []
    for _ in range(n * 40):
        if len(pts) >= n: break
        x, y = q.uniform(14, 892), q.uniform(y0, y1)
        if all((x - a) ** 2 + (y - b) ** 2 > gap ** 2 for a, b in pts[-400:]): pts.append((x, y))
    for x, y in pts: spark(m, x, y, q.choice((2.2, 3, 4.5), p=(.6, .3, .1)), q.uniform(*lit))
    return sym(m)
def spark(m, x, y, r, v):
    x0, x1, y0, y1 = int(max(0, x - r * 3)), int(min(W, x + r * 3 + 2)), int(max(0, y - r * 3)), int(min(H, y + r * 3 + 2))
    x0, x1, y0, y1 = x0 * S, x1 * S, y0 * S, y1 * S
    dx, dy = np.abs(X[y0:y1, x0:x1] - x), np.abs(Y[y0:y1, x0:x1] - y); s = np.clip(1 - (np.sqrt(dx / (r * 2)) + np.sqrt(dy / (r * 2))), 0, 1) * 2.4 + np.clip((r * .42 - np.hypot(dx, dy)) * S + .5, 0, 1)
    m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], np.clip(s, 0, 1) * v)

def cosmos():
    ln = np.zeros((H * S, W * S), np.float32)
    for i, r in enumerate((262, 360, 458, 556, 654, 752, 850, 948)): ln = np.maximum(ln, line(RM - r, 1.2 if i % 2 == 0 else .7) * (.9 if i % 2 == 0 else .55))
    n = 180; k = np.round(TH / (2 * np.pi) * n); d = np.sin(TH - k * 2 * np.pi / n) * RM; ln = np.maximum(ln, line(d, .7) * ((RM > 654) & (RM < np.where(k % 5 == 0, 678, 666))) * .8)
    rc = np.hypot(XM, YM - HZ); 
    for r in (360, 372, 560): ln = np.maximum(ln, line(rc - r, .8) * .6)
    for r, a in ((360, 40), (458, 64), (556, 22), (654, 75), (752, 48), (850, 30), (948, 58)):
        x, y = 900 - r * np.sin(np.radians(a)), 250 + r * np.cos(np.radians(a)); p = np.hypot(XM - (900 - x), YM - y); ln = np.where(p < 11, 0, ln); ln = np.maximum(ln, np.maximum(line(p - 9, 1.1), np.clip((4.2 - p) * S + .5, 0, 1)))
    return np.clip(ln + stars(260, 9, 12, 1190, gap=34) * .9, 0, 1)


def lab(c):
    c = np.asarray(c, np.float64) / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    l = c @ np.array(((.4122214708, .2119034982, .0883024619), (.5363325363, .6806995451, .2817188376), (.0514459929, .1073969566, .6299787005)))
    return np.cbrt(l) @ np.array(((.2104542553, 1.9779984951, .0259040371), (.793617785, -2.428592205, .7827717662), (-.0040720468, .4505937099, -.808675766)))
def rgb(o):
    l = (o @ np.array(((1, 1, 1), (.3963377774, -.1055613458, -.0894841775), (.2158037573, -.0638541728, -1.291485548)))) ** 3
    c = l @ np.array(((4.0767416621, -1.2684380046, -.0041960863), (-3.3077115913, 2.6097574011, -.7034186147), (.2309699292, -.3413193965, 1.707614701)))
    c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255
def ramp(cols, s=170):
    """colours spread evenly from top to bottom, mixed the way the eye does it and smoothed once more"""
    o = np.stack([lab(C(c)) for c in cols]); y = np.linspace(0, H, len(cols)); a = np.stack([np.interp(np.arange(H), y, o[:, j]) for j in range(3)], -1)
    p = np.pad(a, ((600, 600), (0, 0)), 'edge'); g = np.exp(-.5 * (np.arange(-600, 601) / s) ** 2); g /= g.sum(); return np.stack([np.interp(Y[:, 0] - .5, np.arange(H), col) for col in rgb(np.stack([np.convolve(p[:, j], g, 'valid') for j in range(3)], -1)).T], -1).astype(np.float32)[:, None, :]
from pathlib import Path
t = json.loads((Path(__file__).parent / 'palette.json').read_text()); ln = cosmos(); calm = 1 - .72 * np.clip(hold, 0, 1)
img = np.repeat(ramp(t['ground']), W * S, 1) * (1.06 - .24 * sm(250, 1000, XM))[..., None]
for cy, c, k in ((250, t['sun'], .34), (2150, t['ember'], .36)): a = (k * np.exp(-(np.hypot(X - 900, Y - cy) / 430) ** 1.5))[..., None]; img = img * (1 - a) + C(c) * a
a = np.clip(ln * .4 * calm, 0, 1)[..., None]; img = img * (1 - a) + ramp(t['lines']) * a
img += np.random.default_rng(1).normal(0, 1.2, (H * S, W * S, 1)); out = np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]
OUT = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).parent / 'ground.jpg')
ok, buf = cv2.imencode(Path(OUT).suffix, out, [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444] if OUT.endswith('.jpg') else []); Path(OUT).write_bytes(buf.tobytes()); print(out.shape, len(buf))
