"""Ink the passes of snap3d.py or stairs3d.py like the film. snapink.py EXR_DIR OUT_DIR [forge]"""
import sys, glob, os, numpy as np, cv2, OpenEXR
from concurrent.futures import ProcessPoolExecutor
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); cv2.setNumThreads(1); FORGE = 'forge' in sys.argv; HIT = 10 ** 6 if FORGE else 13
H, W = 1620, 2880; yy, xx = np.mgrid[0:H, 0:W].astype('f4')
COL = {1: ((104, 68, 58), (62, 36, 40), (24, 14, 22), (176, 120, 96)), 2: ((92, 60, 54), (54, 32, 38), (22, 12, 20), (160, 108, 90)), 3: ((126, 74, 58), (74, 38, 42), (28, 14, 24), (206, 140, 104)),
       4: ((255, 46, 136), (120, 20, 110), (40, 8, 50), (255, 220, 60)), 5: ((238, 170, 36), (176, 98, 14), (72, 34, 10), (255, 244, 176)),
       6: ((255, 150, 30), (240, 74, 16), (150, 20, 20), (255, 246, 190))}   # light, half, dark, spark
def forge(f, r):
    """black heat haze: dotted orange glow from below, embers drifting up"""
    g = np.clip((yy / H - .30) / .70, 0, 1) ** 1.5; dots = (np.cos(xx / 15 * 2 * np.pi) * np.cos(yy / 15 * 2 * np.pi)) * .5 + .5
    k = np.clip((g * 1.25 - dots * .55) * 4, 0, 1)[..., None]; im = np.array([26, 14, 10], 'f4') * (1 - k) + (np.array([20, 60, 226], 'f4') + np.array([10, 90, 29], 'f4') * g[..., None]) * k
    q = np.random.default_rng(8)
    for _ in range(170):
        x, y, v, z = q.random(4); yy0 = (y - f / 24 * (.25 + v * .8)) % 1; x0 = x + .012 * np.sin(f / 5 + z * 9); s = 3 + 9 * z * z
        cv2.line(im, (int(x0 * W), int(yy0 * H)), (int(x0 * W + s * .6), int(yy0 * H + s * (2 + 3 * v))), (70, 190, 255) if z > .4 else (30, 110, 250), max(2, int(s * .6)), cv2.LINE_AA)
    return im
if FORGE:                                                                       # cold light from above, fire from below, as in the forge picture
    COL[1] = ((38, 150, 176), (14, 66, 88), (6, 12, 20), (150, 236, 240)); COL[2] = ((30, 122, 150), (12, 52, 74), (6, 10, 18), (130, 220, 230))
def go(p):
    f = int(os.path.basename(p)[:3]); c = {k: v.pixels for k, v in OpenEXR.File(p, separate_channels=True).channels().items()}
    g = lambda q: next(np.asarray(v, 'f4') for k, v in c.items() if k.endswith(q))
    X, Y, Q = g('R'), g('G'), g('B'); I = np.rint(X / 4).astype(int); q = np.floor((Y + 1e-3) / 2); Z = np.where(I > 0, q / 200, 60).astype('f4')
    N = np.stack([X - 4 * I, (Y - 2 * q) * 2 - 1, Q], -1); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-3)
    Z = np.minimum(Z, 60); on = I > 0; r = np.random.default_rng(f // 2)
    if FORGE: im = forge(f, r)
    else:
        im = np.full((H, W, 3), (241, 241, 244), 'f4')                              # paper
        n = cv2.GaussianBlur(r.normal(0, 1, (H // 4, W // 4)).astype('f4'), (0, 0), 6); im += cv2.resize(n, (W, H))[..., None] * 9
        line = np.zeros((H, W), 'u1'); cx, cy = W * .5, H * .5                       # pencil rays, redrawn every second frame
        for _ in range(90 if f >= HIT else 46):
            a = r.uniform(0, 2 * np.pi); q = r.uniform(.42, .95) * W; w = q + r.uniform(.05, .3) * W
            cv2.line(line, (int(cx + q * np.cos(a)), int(cy + q * np.sin(a) * .62)), (int(cx + w * np.cos(a)), int(cy + w * np.sin(a) * .62)), int(r.uniform(60, 190)), int(r.integers(1, 4)), cv2.LINE_AA)
        im = im * (1 - line[..., None] / 255 * .75) + 60 * line[..., None] / 255 * .75
    if HIT <= f < HIT + 9:                                                       # comic burst behind the break
        for k, (cl, sc_) in enumerate((((40, 210, 255), 1.), ((150, 30, 255), .72), ((250, 250, 250), .42))):
            u = (f - HIT + 1.6) / 10; rad = W * .40 * sc_ * (1 - (1 - min(1, u * 2.2)) ** 3) * (1 - max(0, (f - HIT - 5) / 4) * .9); nn = 26; pts = []
            for j in range(nn * 2): a = np.pi * j / nn + .07 * r.normal(); q = rad * ((1 + .35 * r.random()) if j % 2 == 0 else .52); pts.append((cx + q * np.cos(a), cy + q * np.sin(a)))
            m = np.zeros((H, W), 'u1'); cv2.fillPoly(m, [np.array(pts, 'i4')], 255, cv2.LINE_AA); m = m[..., None] / 255
            if k == 1: m = m * np.where((np.cos(xx / 9) * np.cos(yy / 9))[..., None] > -.15, 1, .25)
            im = im * (1 - m) + np.array(cl, 'f4') * m
    L = np.array([-.45, -.55, .72]); L /= np.linalg.norm(L); d = (N * L).sum(-1); up = N[..., 2]
    scr = (np.cos((xx + yy) * .7071 / 10.5 * 2 * np.pi) + np.cos((xx - yy) * .7071 / 10.5 * 2 * np.pi)) * .25 + .5
    hat = .5 + .5 * np.cos((xx * .82 - yy * .57) / 9 * 2 * np.pi + np.sin(yy / 37) * .8)
    tex = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (512, 512)).astype('f4'), (0, 0), 2.2, borderType=cv2.BORDER_REFLECT); tex /= tex.std()
    rust = tex[((N[..., 0] * 170 + I * 97) % 512).astype(int), ((N[..., 2] * 60 + N[..., 1] * 210) % 512).astype(int)]
    for k, (a, b, e, s) in COL.items():
        m = I == k
        if not m.any(): continue
        a, b, e, s = (np.array(q, 'f4')[::-1] for q in (a, b, e, s)); o = np.where((d > .28)[..., None], a, b)
        o = np.where(((d > .02) & (d <= .28) & (scr > .52))[..., None], a * .55 + b * .45, o); o = np.where((d < -.12)[..., None], e, o)
        o = np.where(((d >= -.12) & (d < .12) & (hat > .72))[..., None], e, o); o = np.where((d > (.93 if k != 5 else .86))[..., None], s, o)
        if k <= 3: o = np.where((rust > 1.45)[..., None], b * .7 + e * .3, o); o = np.where(((rust < -1.75) & (d > .1))[..., None], s * .7 + a * .3, o)
        rim = (up < -.35) & (d < .1); o = np.where(rim[..., None], np.array([20, 96, 250], 'f4') if FORGE else o * .5 + np.array([190, 30, 210], 'f4') * .5 if k != 5 else o * .5 + np.array([40, 60, 220], 'f4') * .5, o); im[m] = o[m]
    ed = np.zeros((H, W), 'f4')
    for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
        sh = lambda q: np.roll(q, (dy, dx), (0, 1)); ed = np.maximum(ed, ((I != sh(I)) | (np.abs(Z - sh(Z)) > .06 * np.minimum(Z, sh(Z)))).astype('f4')); ed = np.maximum(ed, (((N * sh(N)).sum(-1) < .55) & on & sh(on)) * .8)
    ed[:3] = ed[-3:] = 0; ed[:, :3] = ed[:, -3:] = 0
    wob = 3.2 + 2.2 * cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H // 6, W // 6)).astype('f4'), (0, 0), 9), (W, H)) * 9
    dist = cv2.distanceTransform((ed < .5).astype('u1'), cv2.DIST_L2, 5); ink = np.clip(np.clip(wob, 1.6, 6.5) - dist + .5, 0, 1); im = im * (1 - ink[..., None]) + np.array([26, 12, 16], 'f4') * ink[..., None]
    im = np.clip(im, 0, 255)
    e = 22 * np.exp(-max(0, f - HIT) / 7) if f >= HIT else 0                    # plates out of register
    if e > .5:
        sf = lambda q, x, y: cv2.warpAffine(q, np.float32([[1, 0, x], [0, 1, y]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        im = np.stack([sf(im[..., 0], e, -e * .4), sf(im[..., 1], -e * .3, e * .7), sf(im[..., 2], -e, -e * .3)], -1)
    cv2.imwrite(f'{out}/{f:03d}.png', cv2.resize(im.astype('u1'), (1920, 1080), interpolation=cv2.INTER_AREA)); return f
if __name__ == '__main__': print(list(ProcessPoolExecutor(4).map(go, sorted(glob.glob(src + '/*.exr')))))
