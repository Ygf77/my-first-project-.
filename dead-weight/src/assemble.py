"""Cut takes together before finishing. assemble.py EDL.json OUT.mp4 WORK
EDL: {"src": {"A": path}, "cuts": [[src, in, out, look?]]}; look: "up" sharpen a small take, "crimson" also move its pinks to the ballroom's red."""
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
def one(k):
    i, (s, a, b, *l) = k; l = l[0] if l else ''
    v = {'': 'scale=1920:1080:flags=lanczos', 'up': UP, 'crimson': UP + f',lut3d={W}/c.cube'}[l]; d = round((b - a) * 24) / 24
    f = f'{W}/{i:02d}.mkv'
    sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.4f}', '-i', E['src'][s], '-t', f'{d:.4f}', '-vf', v + ',fps=24,setsar=1', '-af', f'aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{d:.4f},afade=t=in:d=0.008,afade=t=out:st={d - .012:.4f}:d=0.012',
            '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', f], check=True); return f, d
from concurrent.futures import ThreadPoolExecutor
R = list(ThreadPoolExecutor(3).map(one, enumerate(E['cuts'])))
open(W + '/l.txt', 'w').write(''.join(f"file '{f}'\n" for f, _ in R)); t = 0
sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', W + '/l.txt', '-c', 'copy', out], check=True)
for (f, d), c in zip(R, E['cuts']): print(f'{t:6.2f}  {d:5.2f}  {c}'); t += d
print('total', round(t, 2))
