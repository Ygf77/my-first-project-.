"""The iron mind cracks and falls away, the golden one is underneath, and we go in through its door. mind.py OUT.mp4   (72 frames + 8 before and after)"""
import cv2, numpy as np, subprocess as sp, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1920, 1080; R = np.random.default_rng(2027); cv2.setNumThreads(4)
rd = lambda n: cv2.resize(cv2.imread(f'{HERE}/../art/{n}.jpg'), (2048, 1152)).astype('f4') / 255
A, B = rd('mind-locked'), rd('mind-open'); A = A[..., [0, 1, 2]] * np.array([.42, 1., .42], 'f4') * (A[..., :1] > A[..., 2:] + .12) + A * (A[..., :1] <= A[..., 2:] + .12) * np.array([.92, 1.04, .90], 'f4')      # its glow becomes the green of the bullet
g = cv2.cvtColor(A, cv2.COLOR_BGR2GRAY); m = (cv2.GaussianBlur(g, (0, 0), 5) > .20).astype('u1'); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((41, 41))); n, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + st[1:, 4].argmax()).astype('u1'); c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); M = np.zeros_like(m); cv2.drawContours(M, c, -1, 1, -1); M = cv2.GaussianBlur(M.astype('f4'), (0, 0), 1.5)
A = A.astype('f4'); A *= np.clip(cv2.GaussianBlur(M, (0, 0), 60) * 1.5 + .12, 0, 1)[..., None]
yy, xx = np.mgrid[0:1152, 0:2048].astype('f4'); dome = np.sqrt(np.clip(cv2.GaussianBlur(M, (0, 0), 45), 0, 1)); relief = lambda im: dome + .16 * cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 5); DA, DB = relief(A).astype('f4'), relief(B).astype('f4')
def look(im, D, z, ax, ay):   # a camera that moves sideways past something with real depth, then the size of the frame
    k = 1.0667 / z; X, Y = np.meshgrid(np.arange(W, dtype='f4'), np.arange(H, dtype='f4')); u, v = ((X - W / 2) * k + 1024).astype('f4'), ((Y - H / 2) * k + 566).astype('f4'); d = cv2.remap(D, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.remap(im, (u - (d - .5) * ax).astype('f4'), (v - (d - .5) * ay).astype('f4'), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
# cracks: cells round random points, smaller near the door
P = np.concatenate([R.normal(0, 1, (70, 2)) * [230, 170] + [1024, 566], R.uniform(0, 1, (90, 2)) * [2040, 1140]]).clip([3, 3], [2044, 1148]); sd = cv2.Subdiv2D((0, 0, 2048, 1152)); [sd.insert((float(x), float(y))) for x, y in P]; F, C = sd.getVoronoiFacetList([]); CELL = []
for f, c in zip(F, C):
    q = np.clip(f, [0, 0], [2047, 1151]); k = np.zeros((1152, 2048), 'u1'); cv2.fillConvexPoly(k, q.astype('i4'), 1); a = k * M
    if a.sum() > 400: ys, xs = np.where(a > .02); CELL.append((q, a, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1), np.array([xs.mean(), ys.mean()])))
ED = np.zeros((1152, 2048), 'f4')
for q, *_ in CELL:
    pt = q.astype('i4'); [cv2.line(ED, tuple(map(int, pt[i])), tuple(map(int, pt[(i + 1) % len(pt)])), 1., 3, cv2.LINE_AA) for i in range(len(pt))]
ED *= M; ED = cv2.remap(ED, xx + cv2.GaussianBlur(R.normal(0, 1, (1152, 2048)).astype('f4'), (0, 0), 7) * 90, yy + cv2.GaussianBlur(R.normal(0, 1, (1152, 2048)).astype('f4'), (0, 0), 7) * 90, cv2.INTER_LINEAR); r0 = np.hypot(xx - 1024, (yy - 566) * 1.2)
VEL = [((c - [1024, 566]) / 300 + R.normal(0, .35, 2), R.uniform(.5, 2.6), R.normal(0, 1, 3) * 3.2) for *_, c in CELL]; GOLD = np.array([.30, .74, 1.], 'f4')
def shard(o, i, t, z):
    q, a, (x0, y0, x1, y1), c = CELL[i]; v, vz, w = VEL[i]; e = 1 - np.exp(-t * 2.6); p = c + v * 520 * e + np.array([0, 520 * t * t]); zz = 1 - min(.86, vz * .33 * e); rv = cv2.Rodrigues(w * t)[0]; f = 1500.; K = z / 1.0667
    def pj(x, y): s = rv @ np.array([x - c[0], y - c[1], 0.]); d = zz + s[2] / f; return ((p[0] + s[0] - 1024) / d * K + W / 2, (p[1] + s[1] - 566) / d * K + H / 2) if d > .06 else None
    s = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; d = [pj(*k) for k in s]
    if any(k is None for k in d): return
    T = cv2.getPerspectiveTransform(np.float32([(k[0] - x0, k[1] - y0) for k in s]), np.float32(d)); D = np.array(d); X0, Y0 = np.maximum(np.floor(D.min(0)).astype(int), 0); X1, Y1 = np.minimum(np.ceil(D.max(0)).astype(int), [W, H])
    if X1 - X0 < 2 or Y1 - Y0 < 2: return
    T = np.array([[1, 0, -X0], [0, 1, -Y0], [0, 0, 1.]]) @ T; sz = (int(X1 - X0), int(Y1 - Y0)); im = cv2.warpPerspective(A[y0:y1, x0:x1], T, sz, flags=cv2.INTER_LINEAR); al = cv2.warpPerspective(a[y0:y1, x0:x1], T, sz, flags=cv2.INTER_LINEAR); n = abs(rv[2, 2]); ed = np.clip(al - cv2.erode(al, np.ones((5, 5))), 0, 1)
    al = (al * (1 - np.clip((t - .75) / .5, 0, 1)))[..., None]; im = im * (.35 + .9 * n) + ed[..., None] * GOLD * 1.1; o[Y0:Y1, X0:X1] = o[Y0:Y1, X0:X1] * (1 - al) + im * al
def rays(o, k, cx=W / 2, cy=H / 2 - 8):
    s = cv2.resize(np.clip(o - .62, 0, 1).astype('f4'), (480, 270), interpolation=cv2.INTER_AREA); a = 0
    for i in range(24): q = 1 + .045 * i; a = a + cv2.warpAffine(s, np.float32([[q, 0, cx / 4 * (1 - q)], [0, q, cy / 4 * (1 - q)]]), (480, 270)) * .90 ** i
    return o + cv2.resize(cv2.GaussianBlur(a, (0, 0), 2), (W, H), interpolation=cv2.INTER_LINEAR) * .16 * k
io = lambda x: (lambda x: x * x * (3 - 2 * x))(np.clip(x, 0, 1)); BRK = 24
wr = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,setsar=1', '-c:v', 'libx264', '-crf', '11', '-g', '8', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', sys.argv[1]], stdin=sp.PIPE)
for f in range(-8, 80):
    t = f / 24; za = 1.02 + .10 * max(f, -8) / 24
    if f < BRK:
        k = io((f - 7) / 17.); hum = .02 * np.sin(f * 2.1) * k; o = look(A, DA, za + hum, 34 - 46 * t, 10 * np.sin(t * 2)); cr = look((ED * np.clip((k * 900 - r0) / 60, 0, 1)).astype('f4'), DA, za + hum, 34 - 46 * t, 10 * np.sin(t * 2)); gl = cv2.GaussianBlur(cr, (0, 0), 9) * 1.4 + cv2.GaussianBlur(cr, (0, 0), 34) * 1.8
        o = o * (1 + .25 * k) + (cr[..., None] * 1.5 + gl[..., None] * .8) * GOLD
    else:
        t = (f - BRK) / 24; q = np.clip((f - 54) / 18, 0, 1); zb = za - .10 * io(t / .5) + .16 * t + 9 * q ** 3.4; o = look(B, DB, zb, -26 + 40 * t, 8 * np.sin(t * 2)); o = np.clip(o * (.86 + .5 * np.exp(-t * 2.4)), 0, 1.6); b = np.exp(-((np.arange(W) - W / 2) ** 2) / (2 * (90 * zb) ** 2))[None, :, None] * np.exp(-((np.arange(H) - H / 2) ** 2) / (2 * (230 * zb) ** 2))[:, None, None]; o = o + b * GOLD * (.22 + .25 * np.exp(-t * 3) + 1.4 * q ** 2); o = rays(o, 1 + 1.6 * np.exp(-t * 4) + 1.5 * q)
        if t < 1.3: [shard(o, i, t, za) for i in sorted(range(len(CELL)), key=lambda i: VEL[i][1])]
        o = o + np.exp(-t * 11) * np.array([.75, .95, 1.]) * .8 + (q ** 3)[None, None, None] * np.array([.80, .95, 1.])
    wr.stdin.write((np.clip(np.where(o > .85, .85 + .15 * (1 - np.exp(-(o - .85) / .15)), o), 0, 1) * 255).astype('u1').tobytes())
wr.stdin.close(); wr.wait(); print(len(CELL), 'pieces')
