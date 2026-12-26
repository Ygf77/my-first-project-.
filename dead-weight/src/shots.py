"""Split the finished picture into shots with handles (the shot runs on, mirrored, past its cut) for the EffectCraft edit. shots.py BASE.mp4 OUTDIR"""
import sys, os, json, subprocess as sp, numpy as np
from concurrent.futures import ThreadPoolExecutor
B, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); PAD = 8
CUT = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../comp/cuts.json'))
def one(i):
    a, b = CUT[i], CUT[i + 1]; n = b - a; r = np.arange(-PAD, n + PAD); m = np.abs(r); m = np.where(m >= n, 2 * n - 1 - m, m).clip(0, n - 1); f = f'{O}/{i:02d}.mp4'
    d = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-ss', f'{(a - .4) / 24 if a else 0:.4f}', '-i', B, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout, 'u1').reshape(-1, 1080, 1920, 3)
    p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,setsar=1', '-c:v', 'libx264', '-crf', '11', '-g', '8', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', f], stdin=sp.PIPE)
    for k in m: p.stdin.write(d[min(k, len(d) - 1)].tobytes())
    p.stdin.close(); p.wait(); return i, n, len(d)
for i, n, g in ThreadPoolExecutor(3).map(one, range(len(CUT) - 1)):
    if n != g: print('short', i, n, g)
print(len(CUT) - 1, 'shots')
