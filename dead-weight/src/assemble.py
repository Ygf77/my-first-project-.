"""Cut takes together before finishing. assemble.py EDL.json OUT.mkv WORK EVENTS.json
EDL: {"src": {"A": path}, "cuts": [[src, in, out, look?, {speed, crop, audio, len, vol}?]], "hits": [[src, time, strength]], "smooth": [[src, in, out]]}; look: "up" sharpen a small take, "crimson" also move its pinks to the ballroom's red."""
import sys, json, subprocess as sp, numpy as np, os
E = json.load(open(sys.argv[1])); out, W = sys.argv[2:4]; os.makedirs(W, exist_ok=True)
def lut(path):
    import cv2
    n = 33; g = np.linspace(0, 1, n, dtype='f4'); b, gg, r = np.meshgrid(g, g, g, indexing='ij'); im = np.stack([r, gg, b], -1).reshape(1, -1, 3)
    h = cv2.cvtColor(im, cv2.COLOR_RGB2HSV); H, s, v = h[..., 0].copy(), h[..., 1], h[..., 2]
    w = np.clip((H - 286) / 14, 0, 1) * np.clip((362 - H) / 10, 0, 1) * np.clip((s - .25) / .2, 0, 1)
    h[..., 0] = H + (342 + (H - 322) * .25 - H) * w; h[..., 1] = np.clip(s * (1 + .15 * w), 0, 1); h[..., 2] = np.clip((v - .5) * (1 + .12 * w) + .5 - .06 * w, 0, 1)
    o = cv2.cvtColor(h, cv2.COLOR_HSV2RGB).reshape(-1, 3)
    open(path, 'w').write(f'LUT_3D_SIZE {n}\n' + '\n'.join('%.5f %.5f %.5f' % tuple(p) for p in np.clip(o, 0, 1)))
lut(W + '/c.cube')
UP = 'scale=1920:1080:flags=lanczos,unsharp=9:9:1.1:5:5:0,unsharp=3:3:0.7,eq=contrast=1.06'
def pace(c):                                                          # speed, or whatever makes the shot last "len" seconds
    o = c[4] if len(c) > 4 else {}; return (c[2] - c[1]) / o['len'] if 'len' in o else o.get('speed', 1)
def one(k):
    i, (s, a, b, *l) = k; o = l[1] if len(l) > 1 else {}; l = l[0] if l else ''; q = pace(k[1]); au = o.get('audio', a)
    v = {'': 'scale=1920:1080:flags=lanczos', 'up': UP, 'crimson': UP + f',lut3d={W}/c.cube'}[l]; v = (f"crop={o['crop']}," if 'crop' in o else '') + v; d = round((b - a) / q * 24) / 24
    f = f'{W}/{i:02d}.mkv'; P = E['src'][s]
    sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.4f}', '-i', P, '-ss', f'{au:.4f}', '-i', P, '-map', '0:v', '-map', '1:a', '-t', f'{d:.4f}', '-vf', f'setpts=PTS/{q},' + v + ',fps=24,setsar=1',
            '-af', f'volume={o.get("vol", 1)},' + ','.join(f'atempo={x}' for x in ([.5, q / .5] if q < .5 else [q])) + f',aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{d:.4f},afade=t=in:d=0.012,afade=t=out:st={d - .02:.4f}:d=0.02',
            '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', f], check=True); return f, d
from concurrent.futures import ThreadPoolExecutor
R = list(ThreadPoolExecutor(3).map(one, enumerate(E['cuts']))); n = len(R)
sp.run(['ffmpeg', '-v', 'error', '-y'] + [x for f, _ in R for x in ('-i', f)] + ['-filter_complex', ''.join(f'[{i}:v][{i}:a]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a]', '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', out], check=True)
# hits and smooth stretches are written in source time; turn them into film time for post.py
t = 0; hits = []; smooth = []
for (f, d), (s, a, b, *l) in zip(R, E['cuts']):
    q = pace([s, a, b, *l]); print(f'{t:7.3f}  {d:6.3f}  {s} {a}-{b} x{q:.2f}')
    hits += [[round(t + (x - a) / q, 3), g] for r, x, g in E.get('hits', []) if r == s and a <= x < b]
    smooth += [[t + max(0, (x - a) / q), t + min(d, (y - a) / q)] for r, x, y in E.get('smooth', []) if r == s and x < b and y > a]; t += d
twos = []; p = 0
for x, y in sorted(smooth): twos += [[p, x]] if x > p else []; p = max(p, y)
json.dump({'twos': twos + [[p, t + 1]], 'dots': E.get('dots', .2), 'hits': hits}, open(sys.argv[4], 'w')); print('total', round(t, 2), hits)
