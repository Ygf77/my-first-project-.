"""Covers: the mind half iron, half gold. cover.py IRON_DIR  -> cover-9x16.jpg, cover-16x9.jpg"""
import sys, os, cv2, numpy as np, skia
HERE = os.path.dirname(os.path.abspath(__file__)); IR = sys.argv[1]; src = open(HERE + '/mind.py').read(); sys.argv = ['x', 'x']; __file__ = HERE + '/mind.py'; exec(src[:src.index("io = lambda x")])
r = np.random.default_rng(5); GOLD = np.array([.30, .74, 1.], 'f4'); edge = lambda y: 985 + (y - 566) * -.22
keep = np.zeros((1152, 2048), 'f4'); fly = []
for i, (q, a, box, c) in enumerate(CELL):
    d = c[0] - edge(c[1])
    if d < 0: keep = np.maximum(keep, a)
    elif d < 330 and r.random() < .62: fly.append((i, d))
side = np.clip((xx - edge(yy)) / 260 + .5, 0, 1); side = side * side * (3 - 2 * side); bg = B * side[..., None] + A * (1 - side[..., None]); k = np.clip(keep, 0, 1); inside = np.clip(M, 0, 1)
im = bg * (1 - inside[..., None]) + B * inside[..., None]; sh = cv2.GaussianBlur(k, (0, 0), 16) * (1 - k); im = im * (1 - .75 * sh * inside)[..., None]
near = np.exp(-np.clip(edge(yy) - xx, 0, None) / 330); ir = A * 1.18; cr = ED * np.clip(near * 1.6, 0, 1); im = im * (1 - k[..., None]) + ir * k[..., None]
rim = np.clip(k - cv2.erode(k, np.ones((5, 5))), 0, 1) * np.clip((xx - edge(yy) + 260) / 120, 0, 1); gl = (cr * k + rim); im += (gl * 1.5 + cv2.GaussianBlur(gl, (0, 0), 9) * 1.5 + cv2.GaussianBlur(gl, (0, 0), 40) * 2.2)[..., None] * GOLD
for i, d in sorted(fly, key=lambda z: z[1]):   # the pieces that are already on their way
    q, a, (x0, y0, x1, y1), c = CELL[i]; e = d / 330; s = (.95 - .38 * e) * (1 + .5 * (r.random() < .12)); T = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), float(r.normal(0, 38) * (.3 + e)), s); T[0, 2] += 60 + 330 * e ** 1.2 + r.normal(0, 30); T[1, 2] += (c[1] - 520) * .55 * e + r.normal(0, 40); w = lambda z: cv2.warpAffine(z, T, (2048, 1152)); m = w(a.astype('f4')); p = w((A * a[..., None]).astype('f4')) * (.75 + .5 * r.random()); ed = np.clip(m - cv2.erode(m, np.ones((5, 5))), 0, 1); z = cv2.GaussianBlur(m, (0, 0), 10) * .5; im = im * (1 - z)[..., None]; im = im * (1 - m[..., None]) + p + ed[..., None] * GOLD * 1.2
def rgba(j, f): q = cv2.imread(f'{IR}/{j}/{f:05d}.png', -1).astype('f4') / 255; ys, xs = np.where(q[..., 3] > .02); return q[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def lay(o, p, cx, y, w, gain=1., dark=.8, bottom=False):
    s = w / p.shape[1]; p = cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); h, w = p.shape[:2]; y = int(y - (h if bottom else 0)); x = int(cx - w / 2); X0, Y0, X1, Y1 = max(0, x), max(0, y), min(o.shape[1], x + w), min(o.shape[0], y + h); q = p[Y0 - y:Y1 - y, X0 - x:X1 - x]; a = np.zeros(o.shape[:2], 'f4'); a[Y0:Y1, X0:X1] = q[..., 3]; o *= (1 - dark * np.clip(cv2.GaussianBlur(a, (0, 0), 26) * 1.3, 0, 1))[..., None]; o *= (1 - .9 * cv2.dilate(a, np.ones((7, 7))))[..., None]; c = np.zeros_like(o); c[Y0:Y1, X0:X1] = np.clip((q[..., :3] - .10) * gain * 1.12, 0, 1.3); a = np.clip(a, 0, 1)[..., None]; o[:] = o * (1 - a) + c * a; g = np.clip(c * a - .7, 0, 1); o += cv2.GaussianBlur(g, (0, 0), 22) * 1.1
def text(o, s, cx, y, sz, font, tr=0, col=(1, .95, .86)):
    H_, W_ = o.shape[:2]; f = skia.Font(skia.Typeface.MakeFromFile(f'{HERE}/../comp/fonts/{font}.ttf'), sz); ws = [f.measureText(c) + tr for c in s]; x = cx - (sum(ws) - tr) / 2; sf = skia.Surface(W_, H_); cv = sf.getCanvas(); cv.clear(0)
    for c, w in zip(s, ws): cv.drawString(c, x, y, f, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); x += w
    a = sf.makeImageSnapshot().toarray()[..., 3].astype('f4') / 255; o *= (1 - .7 * np.clip(cv2.GaussianBlur(a, (0, 0), 14) * 2, 0, 1))[..., None]; o[:] = o * (1 - a[..., None]) + a[..., None] * np.array(col[::-1], 'f4'); o += cv2.GaussianBlur(a, (0, 0), 18)[..., None] * GOLD * .5
def finish(o, name, tone):
    n = cv2.GaussianBlur(r.normal(0, 1, o.shape[:2]).astype('f4'), (0, 0), .7) * .018; o = np.where(o > .86, .86 + .14 * (1 - np.exp(-(o - .86) / .14)), o) + n[..., None]; cv2.imwrite(f'{HERE}/../{name}', (np.clip(o, 0, 1) * 255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 95])
T = rgba('title', 1462); T[..., 3] *= np.clip(np.arange(len(T)) / (len(T) * .26), 0, 1)[:, None] ** 1.3
im *= (np.clip(yy / 150, 0, 1) * np.clip((1152 - yy) / 190, 0, 1) * np.clip(xx / 90, 0, 1) * np.clip((2048 - xx) / 90, 0, 1))[..., None] ** 1.4 * (1 - inside[..., None]) + inside[..., None]
def scene(W_, H_, z, cx, cy, f0, f1):
    """the picture at size z with the mind's middle at cx, cy; f0..f1 where it sinks into black at the foot"""
    m = np.float32([[z, 0, cx - 1010 * z], [0, z, cy - 540 * z]]); o = cv2.warpAffine(im.astype('f4'), m, (W_, H_), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); Y = np.arange(H_, dtype='f4')[:, None, None]; o *= .06 + .94 * (1 - np.clip((Y - f0) / (f1 - f0), 0, 1) ** 1.2); o *= .25 + .75 * np.clip(Y / (H_ * .16), 0, 1) if H_ > W_ else 1; return o
o = scene(1080, 1920, .79, 530, 770, 1060, 1330); lay(o, T, 540, 1560, 940, 1.25, bottom=True); text(o, 'CLOSE YOUR HEART. OPEN YOUR MIND.', 540, 1618, 36, 'Cinzel-700', 5); finish(o, 'cover-9x16.jpg', 0)
o = scene(1920, 1080, .93, 965, 478, 600, 1060); lay(o, T, 960, 1035, 800, 1.3, bottom=True); finish(o, 'cover-16x9.jpg', 0)
