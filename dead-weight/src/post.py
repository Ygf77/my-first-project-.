"""Finish a generated clip: stepped motion, print dots in the shadows, colour plates that jump apart on hits.
post.py IN.mp4 OUT.mp4 EVENTS.json [--head SECONDS] [--size 1920x1080]"""
import sys, json, subprocess as sp, numpy as np, cv2, argparse
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('events')
ap.add_argument('--head', type=float, default=0); ap.add_argument('--size', default='1920x1080'); a = ap.parse_args()
W, H = map(int, a.size.split('x')); FPS = 24
E = json.load(open(a.events)); cv2.setNumThreads(4)
rd = sp.Popen(['ffmpeg', '-v', 'error', '-ss', str(a.head), '-i', a.src, '-vf', f'scale={W}:{H}:flags=lanczos,fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE)
wr = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', a.out], stdin=sp.PIPE)
k = H / 1080; p = 7.5 * k; yy, xx = np.mgrid[0:H, 0:W].astype('f4')
u, v = (xx + yy) * .7071 / p, (xx - yy) * .7071 / p
DOT = (np.cos(u * 2 * np.pi) + np.cos(v * 2 * np.pi)) * .25 + .5                    # 0..1 screen
inside = lambda t, R: any(x <= t < y for x, y in R)

def warp(im, dx, dy, z=1.):
    M = np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H / 2 * (1 - z) + dy]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def hit(im, n, s, seed):
    """n: frames since the hit, s: strength. Frame 0 is one ink drawing, then the plates fly apart and settle."""
    r = np.random.default_rng(seed * 97 + n // 2)
    if n == 0 and s >= 1:
        g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 2 * k)
        lo, hi = np.percentile(g, [38, 80]); o = np.full_like(im, 0)
        o[:] = E.get('ink', [140, 20, 255]); o[g < lo] = (18, 8, 12); o[g > hi] = (245, 250, 250); return o
    e = s * np.exp(-n / 3.2) * 26 * k; q = r.normal(0, 1, 2) * e * .45
    im = warp(im, *q, 1 + .05 * s * np.exp(-n / 3))
    b, g, rr = cv2.split(im)                                                        # yellow, magenta, cyan plates
    sh = lambda c, dx, dy: warp(c, dx, dy)
    return cv2.merge([sh(b, e, -e * .4), sh(g, -e * .2, e * .7), sh(rr, -e, -e * .3)])

last = None; i = 0
while True:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    im = np.frombuffer(buf, 'u1').reshape(H, W, 3); t = i / FPS
    cut = last is None or np.abs(im[::16, ::16].astype('i2') - last[::16, ::16]).mean() > 38
    hold = inside(t, E['twos']) and i % 2 == 1 and not cut
    if not hold: last = im
    f = last.astype('f4') / 255
    L = f.max(2); m = np.clip((L - .10) / .14, 0, 1) * np.clip((.52 - L) / .22, 0, 1)  # dots live between ink black and light
    d = np.clip((DOT - (.35 + L * .8)) * 5, 0, 1) * m * E.get('dots', .34)
    f = np.clip((f - .5) * 1.07 + .5, 0, 1); g = f.mean(2, keepdims=True); f = np.clip(g + (f - g) * 1.16, 0, 1)
    f *= (1 - d)[..., None]; o = (f * 255).astype('u1')
    for j, (h, s) in enumerate(E['hits']):
        n = i - round(h * FPS)
        if 0 <= n < 12: o = hit(o, n, s, j)
    wr.stdin.write(o.tobytes()); i += 1
wr.stdin.close(); wr.wait(); print(i, 'frames')
