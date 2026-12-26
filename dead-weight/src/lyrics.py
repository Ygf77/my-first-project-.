"""Paint lyric words into the film: they ride the camera move and hide behind what stands in front of them.
lyrics.py IN.mkv OUT.mkv WORDS.json [--only t0 t1 STILLS_DIR]
word: {t, in, out, x, y, h, w?, rot, col, on: [colours the word may cover], tol, tilt}   x, y, h, w are fractions of the frame"""
import sys, json, subprocess as sp, numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1920, 1080, 24; HERE = os.path.dirname(os.path.abspath(__file__)); cv2.setNumThreads(4)
src, out, words = sys.argv[1:4]; J = json.load(open(words)); only = sys.argv[5:8] if '--only' in sys.argv else None
INK = np.array([14, 8, 16], 'f4'); hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (4, 2, 0)], 'f4')
yy, xx = np.mgrid[0:H, 0:W].astype('f4')

def art(w):
    """letters as three masks on a canvas around the origin: fill, ink outline, dots"""
    fs = 400; f = ImageFont.truetype(HERE + '/../fonts/Anton.ttf', fs); p = 90; b = f.getbbox(w['t']); im = Image.new('L', (b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p)); ImageDraw.Draw(im).text((p - b[0], p - b[1]), w['t'], 255, f)
    a = np.asarray(im, 'f4') / 255; h, n = a.shape; r = np.random.default_rng(len(w['t']) * 7 + int(w['in'] * 100))
    for i in range(3): a = np.clip((cv2.GaussianBlur(a, (0, 0), 2) + cv2.resize(r.normal(0, 1, (h // 9, n // 9)).astype('f4'), (n, h)) * .035 - .5) * 6 + .5, 0, 1)      # a hand-cut edge
    ln = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))); ln = cv2.GaussianBlur(ln, (0, 0), 1.2)
    y, x = np.mgrid[0:h, 0:n].astype('f4'); s = (np.cos((x + y) / 17 * 4.44) + np.cos((x - y) / 17 * 4.44)) * .25 + .5; d = np.clip((s - 1.15 + (y - p) / (h - 2 * p) * .95) * 7, 0, 1) * a
    return a, ln, d, (h - 2 * p), (n - 2 * p), (n / 2, h / 2)

def place(w, A, k, M):
    a, ln, d, ah, aw, c = A; sy = w['h'] * H / ah; sx = w['w'] * W / aw if 'w' in w else sy; k *= 1
    t = np.radians(w.get('rot', 0)); sh = -.16 + w.get('tilt', 0); R = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]) @ np.array([[1, sh], [0, 1]]) @ np.diag([sx * k, sy * k])
    T = np.eye(3); T[:2, :2] = R; T[:2, 2] = np.array([w['x'] * W, w['y'] * H]) - R @ np.array(c); return M @ T

def shift(m, x, y): return cv2.warpAffine(m, np.float32([[1, 0, x], [0, 1, y]]), (W, H))

def key(im, w):
    if 'on' not in w: return 1
    sm = cv2.resize(cv2.medianBlur(cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA), 5), (W, H)).astype('f4'); lab = cv2.cvtColor((sm / 255), cv2.COLOR_BGR2LAB); m = np.zeros((H, W), 'f4')
    for c in w['on']: m = np.maximum(m, (np.sqrt((((lab - cv2.cvtColor((hexc(c) / 255)[None, None].astype('f4'), cv2.COLOR_BGR2LAB)[0, 0]) * np.array([.6, 1, 1], 'f4')) ** 2).sum(-1)) < w.get('tol', 26)).astype('f4'))
    e = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, e(w.get('close', 21))), cv2.MORPH_OPEN, e(13)); return cv2.GaussianBlur(m, (0, 0), 1.5)

def move(p, q, m):
    """how the picture behind the word moved from p to q"""
    P = cv2.goodFeaturesToTrack(p, 400, .01, 9, mask=m)
    if P is None or len(P) < 12: return np.eye(3)
    Q, st, _ = cv2.calcOpticalFlowPyrLK(p, q, P, None, winSize=(31, 31), maxLevel=4); g = st.ravel() == 1
    if g.sum() < 10: return np.eye(3)
    M, inl = cv2.estimateAffinePartial2D(P[g], Q[g], ransacReprojThreshold=2.5)
    if M is None or inl.sum() < 8: return np.eye(3)
    s = np.hypot(M[0, 0], M[1, 0]); return np.vstack([M, [0, 0, 1]]) if .85 < s < 1.18 and np.hypot(M[0, 2] + M[0, 0] * 480 + M[0, 1] * 270 - 480, M[1, 2] + M[1, 0] * 480 + M[1, 1] * 270 - 270) < 70 else np.eye(3)

for w in J: w['A'] = art(w); w['M'] = np.eye(3); w['f0'] = round(w['in'] * FPS); w['f1'] = round(w['out'] * FPS)
t0 = float(only[0]) if only else 0; n0 = round(t0 * FPS); cmd = ['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', src] + (['-t', str(float(only[1]) - t0)] if only else []) + ['-vf', 'scale=1920:1080', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
rd = sp.Popen(cmd, stdout=sp.PIPE)
if not only: wr = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], stdin=sp.PIPE)
S2 = np.diag([2., 2, 1]); prev = None; i = n0
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    im = np.frombuffer(b, 'u1').reshape(H, W, 3); sm = cv2.cvtColor(cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); f = im.astype('f4'); cut = prev is None or np.abs(sm.astype('f4') - prev).mean() > 34
    for w in J:
        if not w['f0'] <= i < w['f1']: continue
        n = i - w['f0']; K = key(im, w)
        if n and not cut and w.get('track', 1): w['M'] = S2 @ move(prev, sm, None if np.isscalar(K) else (cv2.resize(cv2.dilate(K, np.ones((25, 25))), (960, 540)) > .3).astype('u1') * 255) @ np.linalg.inv(S2) @ w['M']
        k = [1.75, 1.22, .94, 1.03][n] if n < 4 else 1 + .0016 * (n - 4); T = place(w, w['A'], k, w['M']); wp = lambda m: cv2.warpPerspective(m, T, (W, H), flags=cv2.INTER_LINEAR if k * w['h'] > .3 else cv2.INTER_AREA)
        a, ln, d = (wp(m) for m in w['A'][:3]); e = (26 if n < 2 else 7 + 14 * np.exp(-n / 3)) * (w['h'] / .3) ** .5; r = np.random.default_rng(i // 2); jx, jy = r.normal(0, 1.1, 2); a, ln, d = (shift(m, jx, jy) for m in (a, ln, d)); c = hexc(w['col'])
        g = lambda m: (m * K)[..., None]
        for col, x, y in ((np.array([255, 235, 0], 'f4'), -e, e * .25), (np.array([140, 0, 255], 'f4'), e, -e * .1)): m = g(shift(ln, x, y)); f = f * (1 - m) + col * m
        m = g(ln); f = f * (1 - m) + INK * m; m = g(a); f = f * (1 - m) + c * m; m = g(d) * .85; f = f * (1 - m) + (c * .45 + np.array([120, 0, 200], 'f4') * .4) * m
    prev = sm; o = np.clip(f, 0, 255).astype('u1')
    if only:
        if (i - n0) % 6 == 4: cv2.imwrite(f'{only[2]}/{i / FPS:06.2f}.jpg', cv2.resize(o, (640, 360), interpolation=cv2.INTER_AREA))
    else: wr.stdin.write(o.tobytes())
    i += 1
if not only: wr.stdin.close(); wr.wait()
print(i - n0, 'frames')
