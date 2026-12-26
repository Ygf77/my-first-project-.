"""Every shot in its world: puppet frames + pictures with real depth, light, dust. comp.py RENDERS OUT [name ...]   clips carry 8 mirrored frames before and after for the edit"""
import sys, os, json, cv2, numpy as np, subprocess as sp, glob
HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/../art/'; RD, OUT = sys.argv[1:3]; WANT = sys.argv[3:]; W, H, PAD = 1080, 1920, 8; os.makedirs(OUT, exist_ok=True); cv2.setNumThreads(2)
# name of the shot, first frame in the film, which picture function, its first own frame, its speed. Timed to the song.
CUT = [('curtain', 0), ('city', 36), ('crowd', 72), ('palace', 102), ('sea', 132), ('smile', 156), ('meet', 186), ('old1', 258), ('ask', 306), ('old2', 342), ('masks', 414), ('who', 480), ('old3', 528), ('climb', 552), ('hands', 618), ('mine', 654), ('snip', 720), ('fall', 750), ('broken', 804), ('whole', 828, 'whole', 0, 1.8), ('carve', 858, 'carve', 0, 1.86), ('eyes', 900, 'eyes', 0, 1.3), ('walk', 930, 'walk', 0, .84),
       ('b1', 1008, 'smile', 6, 1), ('b2', 1032, 'palace', 6, 1), ('b3', 1056, 'mine', 30, 1), ('b4', 1080, 'crowd', 0, 1), ('crowd2', 1104), ('world', 1200, 'world', 0, .87), ('title', 1338), ('', 1422)]
TALK = dict(old1=[(.47, .63), (.68, .92), (.94, 1.36)], old2=[(.09, .36), (.55, 1.03), (1.05, 1.40), (1.44, 1.72), (1.75, 2.5)], old3=[(.12, .58)])      # when his jaw moves: the words of the sung take
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); ease = lambda x: (lambda x: x * x * (3 - 2 * x))(np.clip(x, 0, 1)); G = lambda x, s: np.exp(-(x / s) ** 2); bl = lambda a, s: cv2.GaussianBlur(a, (0, 0), s) if s > 0 else a
def small(a, s): return cv2.resize(bl(cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA), s / 4), (W, H), interpolation=cv2.INTER_LINEAR)
IM = {}
def art(n):
    if n not in IM: im = cv2.imread(A + n + '.jpg'); IM[n] = cv2.resize(im, (1152, 2048), interpolation=cv2.INTER_AREA).astype('f4') / 255
    return IM[n]
def depth(n):
    k = n + '_d'
    if k not in IM:
        p = f'{OUT}/../depth_{n}.png'
        if not os.path.exists(p):
            import onnxruntime as ort; o = ort.InferenceSession(os.environ.get('DEPTH', '/tmp/claude-0/s/007198221918/scratchpad/depth/vits.onnx')); g = np.clip(art(n), 0, 1) ** .55; x = cv2.resize(g, (518, 518), interpolation=cv2.INTER_AREA)[..., ::-1]; x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype('f4'); d = o.run(None, {'l_x_': x})[0][0]; l, u = np.percentile(d, [1, 99]); cv2.imwrite(p, (np.clip((d - l) / (u - l), 0, 1) * 255).astype('u1'))
        IM[k] = bl(cv2.resize(cv2.imread(p, 0), (1152, 2048), interpolation=cv2.INTER_CUBIC).astype('f4') / 255, 5)
    return IM[k]
def view(im, cx=.5, cy=.5, z=1., d=None, ax=0., ay=0., rot=0.):
    """look at the point cx, cy of a picture at size z; d, ax, ay: things near us slide more"""
    k = 1.0667 / z; c, s = np.cos(rot), np.sin(rot); X, Y = (xx - W / 2) * k, (yy - H / 2) * k; u = (c * X - s * Y + cx * 1152).astype('f4'); v = (s * X + c * Y + cy * 2048).astype('f4')
    if d is not None: q = cv2.remap(d, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .5; u = (u - q * ax).astype('f4'); v = (v - q * ay).astype('f4')
    return cv2.remap(im, u, v, cv2.INTER_CUBIC if z > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
PC = {}
def pup(name, f, on=2):
    f = int(f) // on * on; F = PC.setdefault(name, sorted(int(os.path.basename(p)[:-4]) for p in glob.glob(f'{RD}/{name}/*.png'))); f = min(F, key=lambda q: abs(q - f)); a = cv2.imread(f'{RD}/{name}/{f:03d}.png', -1).astype('f4') / 255; a[..., :3] *= a[..., 3:]; return cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
def move(p, z=1., dx=0., dy=0., ox=W / 2, oy=H / 2): return cv2.warpAffine(p, np.float32([[z, 0, ox - ox * z + dx], [0, z, oy - oy * z + dy]]), (W, H), flags=cv2.INTER_LINEAR)
over = lambda b, p, tint=(1, 1, 1): b * (1 - np.clip(p[..., 3:], 0, 1)) + np.maximum(p[..., :3], 0) * np.array(tint, 'f4')
R = np.random.default_rng(7); DU = R.uniform(0, 1, (260, 5)).astype('f4')
def dust(t, dens=120, sp=.012, big=False):
    o = np.zeros((H, W), 'f4'); m = np.zeros((H, W), 'f4')
    for i, (x, y, g, ph, zz) in enumerate(DU[:dens]): X = (x + .03 * np.sin(t * .5 + ph * 6) + .01 * np.sin(t * 1.3 + ph * 20)) % 1 * W; Y = (y - t * sp * (1 + 2 * zz) + .02 * np.sin(t * .4 + ph * 9)) % 1 * H; tw = .5 + .5 * np.sin(t * 2 + ph * 30); cv2.circle(m if zz > .86 else o, (int(X * 8), int(Y * 8)), int((1.1 + 1.3 * zz) * 8), float(g * (.35 + .65 * tw)), -1, cv2.LINE_AA, 3)
    return bl(o, .8) + bl(m, 9) * 7
def beam(cx, top, w0, w1, a=1.): c = cx + (yy / H - .0) * top; return np.exp(-np.abs((xx / W - c) / (w0 + (w1 - w0) * yy / H)) ** 3).astype('f4') * a
WARM = np.array([.42, .72, 1.], 'f4'); COLD = np.array([1., .62, .30], 'f4'); GOLD = np.array([.28, .70, 1.], 'f4')
def lit(o, b, t, dens=120, col=WARM, k=.10, du=.55): return o + b[..., None] * col * k + (dust(t, dens) * (b * .9 + .06))[..., None] * col * du
def glow(o, th=.62, k=.55): h = np.clip(o - th, 0, 1); return o + (small(h, 16) * .6 + small(h, 60) * .5) * k
def vig(o, k=.45, cx=.5, cy=.5): return o * (1 - k * np.clip(np.hypot((xx / W - cx) * 1.0, (yy / H - cy) * .82) * 1.75 - .42, 0, 1) ** 1.3)[..., None]
SET = dict(city=('set', 0, 0, 1.), palace=('palace', .006, .012, 1.0), sea=('sea', .006, .008, 1.))
def dance(n, f, t):
    a, dx, dy, z = SET[n]; p = pup('dance', f); b = view(art(a), .5, .5, 1.); b = b * (1.12 if n != 'palace' else 1.05); p = move(p, 1., dx * W, dy * H); o = over(b, p, (1, 1, 1) if n != 'sea' else (1.10, 1.03, .95)); return lit(o, beam(.51, 0, .04, .17, .85) * np.clip(1.1 - yy / H * .7, 0, 1), t, 110)
def curtain(f, t, n):
    k = ease((t - .15) / 1.05); im = art('stage'); y0, y1 = int(.487 * 2048), int(.868 * 2048); o = im.copy(); w, h = 1152, y1 - y0; inn = cv2.resize(dance('city', f, t)[int(.10 * H):int(.955 * H)], (int(1152 * .70), int(1152 * .70 * (.855 * H) / W))); ih, iw = inn.shape[:2]; back = np.zeros((h, w, 3), 'f4'); ox = (w - iw) // 2; q = inn[ih - h:, :] if ih >= h else cv2.resize(inn, (iw, h)); bl_ = cv2.GaussianBlur(cv2.resize(q, (w, h)), (0, 0), 30) * .45; back[:] = bl_; ex = np.clip(np.minimum(np.arange(iw), np.arange(iw)[::-1]) / 60., 0, 1)[None, :, None]; back[:, ox:ox + iw] = back[:, ox:ox + iw] * (1 - ex) + q * ex; fd = np.clip((h - np.arange(h)) / 70., 0, 1)[:, None, None]; back = back * fd + im[y0:y1] * (1 - fd) * np.array([.8, .8, .8]); band = im[y0:y1]; g = .515; X = np.arange(w) / w; L = g * (1 - .84 * k); R_ = 1 - (1 - g) * (1 - .84 * k); u = np.where(X < L, X / max(L, 1e-3) * (g - .035), np.where(X > R_, 1 - (1 - X) / max(1 - R_, 1e-3) * (1 - g - .035), -1)).astype('f4'); fold = 1 + .20 * k * np.sin(u * 120)
    ux, vy = np.meshgrid(u * w, np.arange(h, dtype='f4')); cur = cv2.remap(band, ux.astype('f4'), vy.astype('f4'), cv2.INTER_LINEAR) * fold[None, :, None]; m = (u >= 0).astype('f4'); m = cv2.GaussianBlur(np.tile(m, (h, 1)), (0, 0), 2.0)[..., None]; e = np.clip(cv2.GaussianBlur(np.tile((u >= 0).astype('f4'), (h, 1)), (0, 0), 24), 0, 1)[..., None]; band2 = back * (1 - .55 * e) * (1 - m) + cur * m; ft = np.clip((np.arange(h) / h - .955) / .02, 0, 1)[:, None, None]; o[y0:y1] = band2 * (1 - ft * .0); return lit(view(o, .5, .60 + .02 * k, 1.12 + .22 * ease(t / 1.5)), beam(.51, 0, .03, .12, .7), t, 90)
def crowd(f, t, n, off=False):
    o = view(art('crowd'), .5, (.60 - .04 * t) if not off else .60 - .010 * t, 1.10 + (.10 if not off else .075) * t, depth('crowd'), 26 * np.sin(t * .9), -14 * t); fl = 1 + .05 * np.sin(t * 9) + .03 * np.sin(t * 23); o = o * fl * 1.08
    if off: q = np.floor(t * 2) / 2 + .5 * np.clip((t * 2 % 1) * 6, 0, 1); o = o * (1 - .94 * np.clip((q - .35 - np.clip(yy / H, 0, 1) * 3.05) / .16, 0, 1))[..., None]
    return lit(o, beam(.5, 0, .3, .5, .5), t, 90, k=.03, du=.4)
def smile(f, t, n): b = bl(view(art('set'), .5, .30, 1.9), 13) * .85; return lit(over(b, pup('smile', f)), beam(.5, 0, .2, .4, .7), t, 60, k=.05)
LAMP = lambda t: 1 + .06 * np.sin(t * 7.3) + .05 * np.sin(t * 12.1 + 1) + .03 * np.sin(t * 21)
OLD = None
def old(z, cx, cy, t, name, tilt=0.):
    """the old puppet, his head tilting and his jaw speaking. returns premultiplied, on black"""
    global OLD
    if OLD is None: OLD = cv2.resize(cv2.imread(A + 'old_cut.png', -1), (1152, 2048)).astype('f4') / 255; OLD[..., :3] *= OLD[..., 3:]
    t = int(t * 12) / 12.; k = 1 / z; u = ((xx - cx) * k + 640).astype('f4'); v = ((yy - cy) * k + 800).astype('f4'); br = 3.2 * np.sin(t * 1.5) * np.clip((1250 - v) / 700, 0, 1); v = v - br
    m = np.clip(1 - np.hypot((u - 600) / 330, (v - 300) / 420) ** 4, 0, 1); a = tilt + .012 * np.sin(t * 1.1); px, py = 660, 640; du, dv = u - px, v - py; u2 = np.cos(a * m) * du - np.sin(a * m) * dv + px; v2 = np.sin(a * m) * du + np.cos(a * m) * dv + py
    j = 0.
    for x, y in TALK.get(name, []):
        if x <= t <= y: j = max(j, (.35 + .65 * abs(np.sin((t - x) * 11.3))) * min(1, (t - x) / .08 + .3, (y - t) / .08 + .3))
    jm = G(u2 - 568, 125) * np.clip((v2 - 428) / 10, 0, 1) * np.clip((700 - v2) / 90, 0, 1); gap = G(u2 - 560, 52) * G(v2 - (437 + 9 * j), 5 + 11 * j) * min(1, j * 1.6); v2 = v2 - 20 * j * jm; o = cv2.remap(OLD, u2.astype('f4'), v2.astype('f4'), cv2.INTER_CUBIC if z > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT); o[..., :3] *= (1 - .92 * np.clip(gap, 0, 1))[..., None]; return o
def relight(o, cx, w, fl, warm=1.): g = np.clip((xx - cx) / w, 0, 1)[..., None]; o = o.copy(); o[..., :3] *= ((1 - g) * np.array([1.0, .74, .60]) + g * np.array([.62, .92, 1.30]) * fl * warm); return o
def shade(b, m, dx, y, k=.75): s = small(cv2.warpAffine(m, np.float32([[1, 0, dx], [0, .10, y - y * .10]]), (W, H)), 16); return b * (1 - k * np.clip(s, 0, 1))[..., None]
def meet(f, t, n):
    z = 1 + .075 * ease(t / 2.9); fl = LAMP(t); b = np.clip(view(art('backstage'), .5, .5, 1., depth('backstage'), 16 * (t - 1.2), 0) * 1.25, 0, 1); p = move(pup('meet', f), 1.36, 265 - 229 * 1.36 - (W / 2 - W / 2 * 1.36), 1640 - 1455 * 1.36 - (H / 2 - H / 2 * 1.36)); o_ = relight(old(.405, 652, 1148, t, 'meet', .03 * ease((t - 1.6) / .6)), 560, 330, fl); b = shade(shade(b, o_[..., 3], -26, 1640), p[..., 3], -26, 1640); o = over(over(b, o_), p); g = np.exp(-(((xx - 842) / 300) ** 2 + ((yy - 1395) / 300) ** 2)); o = o + g[..., None] * np.array([.05, .16, .30]) * fl
    return move(lit(o, beam(.42, -.05, .05, .12, .6), t, 90, COLD, .05, .4), z, 0, 0, 560, 1250)
def old1(f, t, n): fl = LAMP(t + 4); b = np.clip(bl(view(art('backstage'), .66, .54, 1.75, depth('backstage'), 14 * t, 0), 7) * 1.2, 0, 1); o_ = relight(old(.98 + .03 * t, 560, 1130, t, n, -.05 + .05 * ease((t - .1) / .5)), 420, 700, fl); return lit(over(b, o_), beam(.8, 0, .3, .4, .5), t, 70, WARM, .035)
def old2(f, t, n): fl = LAMP(t + 9); z = 1.62 + .16 * ease(t / 3.); b = np.clip(bl(view(art('backstage'), .72, .50, 2.3, depth('backstage'), 10 * t, 0), 13) * 1.15, 0, 1); o_ = relight(old(z, 640, 1500 + 60 * ease(t / 3.), t, n, .02 - .05 * ease((t - .7) / .5)), 420, 760, fl, 1.05); return lit(over(b, o_), beam(.8, 0, .3, .4, .5), t, 60, WARM, .035)
def old3(f, t, n): fl = LAMP(t + 13); z = 1.72; b = np.clip(bl(view(art('backstage'), .72, .46, 2.3), 13) * 1.1, 0, 1); o_ = relight(old(z, 640, 1560, t, n, .10 * ease((t - .05) / .5)), 420, 760, fl); return lit(over(b, o_), beam(.7, 0, .3, .4, .6), t, 60, WARM, .035)
def ask(f, t, n): fl = LAMP(t + 6); b = np.clip(bl(view(art('backstage'), .34, .46, 1.8, depth('backstage'), 12 * t, 0), 10) * 1.15, 0, 1); return lit(over(b, pup('ask', f), (1, 1, 1 + .06 * (fl - 1))), beam(.3, 0, .2, .3, .6), t, 60, COLD, .04)
def masks(f, t, n): o = view(art('backstage'), .80 - .02 * t, .50 + .06 * t, 2.0 + .10 * t, depth('backstage'), 46 * (t - 1.5), 0) * 1.55; sw = np.clip(G(yy / H - (.15 + .30 * t), .30), 0, 1)[..., None]; return lit(o * (.42 + .9 * sw), beam(.5, .1, .2, .5, .7), t, 100, WARM, .05)
def who(f, t, n): k = ease((t - .55) / .9); b = np.clip(view(art('above'), .5, .47 - .09 * k, 1.35) * 2.4, 0, 1) * .8; return lit(over(bl(b, 3), pup('who', f), (1.15, 1.2, 1.25)), beam(.5, 0, .10, .30, .8), t, 90, WARM, .09)
def climb(f, t, n):
    k = (t / 2.5) ** 2 * 2.5; b = np.clip(view(art('above'), .5, .60 - .38 * ease(t / 2.4), 1.15 + 1.1 * ease(t / 2.5), depth('above'), 0, 50 * t, .10 * np.sin(t * 1.5)) * 2.6, 0, 1); o = b * .85
    for i in range(9):   # the five strings and their neighbours, rushing by
        x = W * (.5 + (i - 4) * (.050 + .018 * t) + .02 * np.sin(t * 2 + i)); d = 1 + .5 * ((i * 7) % 5) / 4; ln = np.zeros((H, W), 'f4'); cv2.line(ln, (int(W / 2 + (x - W / 2) * .25), 0), (int(x + (x - W / 2) * .9), H), 1., int(2 * d), cv2.LINE_AA); fl = .35 + .65 * (np.sin((yy / H * 5 + k * 9 + i * 1.7) * 2.2) * .5 + .5) ** 3; o = o + (bl(ln, .8 + .6 * (i % 2)) * fl)[..., None] * np.array([.42, .60, .78]) * .8
    s = np.zeros((H, W), 'f4'); r = np.random.default_rng(3)
    for i in range(60): x, y, v = r.uniform(0, W), r.uniform(0, H), r.uniform(.6, 1.6); y = (y + k * H * v) % (H + 200) - 100; L = int(14 + 90 * min(1, t / 1.6) * v); cv2.line(s, (int(x), int(y)), (int(x + (x - W / 2) * L / H), int(y + L)), float(.5 * v), 2, cv2.LINE_AA)
    return o + bl(s, 1.2)[..., None] * GOLD * .55 + small((G(np.hypot(xx - W / 2, (yy + 60) * .8), 520) * (.25 + .5 * ease(t / 2.4))).astype('f4'), 40)[..., None] * GOLD * .5
def hands(f, t, n): o = view(art('hands'), .5, .27 + .40 * ease((t - .45) / 1.0), 1.32 - .12 * ease(t / 1.5), depth('hands'), 20 * (t - .7), 0) * 1.75; return lit(o, beam(.5, 0, .25, .45, .8), t, 110, WARM, .035)
def mine(f, t, n): b = np.clip(view(art('above'), .5, .43, 1.25) * 1.6, 0, 1) * np.clip(1.15 - yy / H * 1.25, .02, 1)[..., None]; return lit(over(b, pup('mine', f), (1.05, 1.1, 1.15)), beam(.5, 0, .10, .34, 1.), t, 130, WARM, .12)
def dark(z=1., cy=.5): b = view(art('set'), .5, cy, z); g = b.mean(2, keepdims=True); return (g * .75 + b * .25) * np.array([.42, .26, .20], 'f4')
def snip(f, t, n):
    b = bl(dark(1.5, .42), 9); o = lit(over(b, pup('snip', f, 1), (1.15, 1.25, 1.35)), beam(.5, 0, .10, .30, .8), t, 110, WARM, .08)
    for a in (.10, .22, .34, .46, .70): o = o + np.exp(-max(0, t - a) * 26) * (t >= a - .02) * np.array([.75, .9, 1.]) * (.22 if a < .7 else .5)
    return o
def fall(f, t, n): b = dark(1.04 + .05 * t, .56); sp_ = G(np.hypot((xx / W - .5) * 1.0, (yy / H - .80) * 3.4), .36)[..., None] * np.array([.10, .22, .34]); return lit(over(shade(b + sp_ * .9, move(pup('fall', f), 1., 0, .232 * H * ease(t / .9))[..., 3], 0, .815 * H, .6), move(pup('fall', f), 1., 0, .232 * H * ease(t / .9)), (1.12, 1.2, 1.3)), beam(.5, 0, .10, .36, .8), t, 130, WARM, .06)
def broken(f, t, n): o = view(art('broken'), .53, .44, 1.35 + .16 * t, depth('broken'), 26 * (t - 1), 0); return lit(o * 1.35, beam(.72, -.35, .05, .16, .8), t, 150, GOLD, .10, .8)
def whole(f, t, n): b = bl(view(art('bench'), .5, .53, 1.12 + .02 * t, depth('bench'), 14 * t, 0), 2.5); q = move(pup('whole', f), 1., 0, .050 * H); return lit(over(shade(b, q[..., 3], 0, .84 * H, .5), q), beam(.55, 0, .06, .16, .9), t, 170, GOLD, .10, .8)
def carve(f, t, n): b = bl(view(art('bench'), .52 - .02 * t, .34, 1.8, depth('bench'), 20 * t, 0), 9); return lit(over(b, pup('carve', f)), beam(.62, -.1, .10, .26, .9), t, 200, GOLD, .10, .9)
def eyes(f, t, n): b = bl(view(art('bench'), .5, .30, 2.1 + .05 * t), 14); return lit(over(b, pup('eyes', f)), beam(.55, 0, .16, .34, .8), t, 160, GOLD, .08, .8)
def walk(f, t, n): b = view(art('set'), .5, .5, 1.); k = np.clip(1 - .30 * t, .2, 1); o = over(b * k * 1.05, pup('walk', f)); return lit(o, beam(.51, 0, .05, .20, .8 * k), t, 120)
def worldy(f, t, n):
    k = ease(t / 4.7); z = 3.3 * (1.06 / 3.3) ** k; cx = .56 + (.5 - .56) * k; cy = .85 + (.5 - .85) * k; w = art('world'); o = view(w, cx, cy, z, depth('world'), 10 * np.sin(t * .5), 0); p = pup('free', (t * 24) % 23); ph = 300 / 2048; fx, fy = .775, .945; Z = z / 1.0667; X = W / 2 + (fx - cx) * 1152 * Z; Y = H / 2 + (fy - cy) * 2048 * Z; s = 285 * Z / (H * 4.1 / 16.8); foot = H / 2 + 2.6 / 16.8 * H; q = cv2.warpAffine(p, np.float32([[s, 0, X - W / 2 * s], [0, s, Y - foot * s]]), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR); q[..., :3] *= np.array([.50, .62, .78]); sh = cv2.warpAffine(q[..., 3], np.float32([[1, .9, -.9 * Y], [0, .16, Y * .84]]), (W, H)); o = o * (1 - .45 * bl(sh, 3 * s + 1))[..., None]; o = over(o, q)
    r = np.random.default_rng(5); B = np.zeros((H, W), 'f4')
    for i in range(16): bx, by, v = r.uniform(-.2, 1.), r.uniform(.10, .46), r.uniform(.02, .05); x = W / 2 + (bx + v * t - cx) * 1152 * Z; y = H / 2 + (by - .004 * t - cy) * 2048 * Z; a = (4 + 5 * v * 20) * Z; fl = np.sin(t * 9 + i); [cv2.line(B, (int(x), int(y)), (int(x + q_ * a), int(y - a * .45 * fl)), .75, 2, cv2.LINE_AA) for q_ in (-1, 1)]
    o = o * (1 - bl(B, .7) * .8)[..., None]; sx, sy = W / 2 + (.51 - cx) * 1152 * Z, H / 2 + (.545 - cy) * 2048 * Z; return lit(o + (G(np.hypot(xx - sx, yy - sy), 520 * Z) * (.07 + .13 * k))[..., None] * np.array([.45, .78, 1.]), np.ones((H, W), 'f4') * .5, t, 90, GOLD, .0, .35)
def title(f, t, n): b = bl(view(art('world'), .5, .30 - .01 * t, 1.25 + .02 * t), 5); b = b * np.array([.30, .26, .30]) * (1 - .5 * G(yy / H - .45, .5))[..., None]; p = pup('title', f); p = move(p, 1.0, 0, 40); b = b * (1 - .7 * small(p[..., 3], 30))[..., None]; return lit(over(b, p, (.66, .74, .80)), beam(.52, 0, .20, .5, .8), t, 220, GOLD, .05, .9) * float(1 - ease((t - 3.1) / .4))
FN = dict(curtain=curtain, city=lambda f, t, n: dance('city', f + 36, t + 1.5), palace=lambda f, t, n: dance('palace', f + 102, t + 4), sea=lambda f, t, n: dance('sea', f + 132, t + 5), crowd=crowd, crowd2=lambda f, t, n: crowd(f, t, n, True), smile=smile, meet=meet, old1=old1, old2=old2, old3=old3, ask=ask, masks=masks, who=who, climb=climb, hands=hands, mine=mine, snip=snip, fall=fall, broken=broken, whole=whole, carve=carve, eyes=eyes, walk=walk, world=worldy, title=title)
V = dict(world=.18, title=.25, curtain=.2, crowd=.3)
def frame(n, f): o = FN[n](f, f / 24., n); return np.clip(vig(glow(np.clip(o, 0, 4)), V.get(n, .42)), 0, 1)
if __name__ == '__main__':
    if WANT and WANT[0] == 'still':
        for q in WANT[1:]: n, f = q.split(':'); cv2.imwrite(f'{OUT}/{n}_{int(f):03d}.jpg', cv2.resize((frame(n, int(f)) * 255).astype('u1'), (540, 960), interpolation=cv2.INTER_AREA))
        sys.exit()
    for i, e in enumerate(CUT[:-1]):
        n, a = e[:2]; fn, f0, v = e[2:] if len(e) > 2 else (n, 0, 1)
        if WANT and n not in WANT: continue
        N = CUT[i + 1][1] - a; fr = []; p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,setsar=1', '-c:v', 'libx264', '-crf', '12', '-g', '8', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', f'{OUT}/{i:02d}.mp4'], stdin=sp.PIPE)
        for f in range(N): fr.append((frame(fn, f0 + f * v) * 255).astype('u1'))
        for k in range(-PAD, N + PAD): m = abs(k); m = 2 * N - 1 - m if m >= N else m; p.stdin.write(fr[min(max(m, 0), N - 1)].tobytes())
        p.stdin.close(); p.wait(); print(n, N)
