"""Lay the song under the film: sections moved to the cuts, silence before the bullet, music down under speech, hits added.
mix.py RAW.mkv OUT.wav"""
import sys, subprocess as sp, numpy as np, os
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; D = 54.9167; N = int(D * SR); HERE = os.path.dirname(os.path.abspath(__file__)) + '/../song/'; R = np.random.default_rng(27)
rd = lambda p: np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').reshape(-1, 2).astype('f8')
LATE = int(.02506 * SR)                                                    # the separated files start this much after the song
V, M, F = rd(HERE + 'vocals.mp3')[LATE:], rd(HERE + 'music.mp3')[LATE:], rd(sys.argv[1])[:N]; F = np.pad(F, ((0, N - len(F)), (0, 0)))
flt = lambda x, f, k='low', o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0); T = lambda d: np.arange(int(d * SR)) / SR; dB = lambda v: 10 ** (v / 20)
mus = np.zeros((N + SR * 4, 2)); voc = mus.copy(); fx = mus.copy(); wet = mus.copy()
def lay(bus, src, a, b, at, g=0, fi=.012, fo=.03):
    """seconds a..b of src, starting at film time at"""
    x = src[int(a * SR):int(b * SR)].copy(); n = len(x); e = np.ones(n); i, o = int(fi * SR), int(fo * SR); e[:i] = np.linspace(0, 1, i); e[-o:] *= np.cos(np.linspace(0, np.pi / 2, o)); j = int(at * SR); bus[j:j + n] += x * e[:, None] * dB(g)
A, C, E = -.1667, 4.4167, 7.9167                                           # film time minus song time: verse, bridge, summit; all on the beat
lay(mus, M, .1667, 19.93, 0); lay(voc, V, 7.5, 18.2, 7.5 + A)
lay(mus, M, .5, 3.6, 23.36, -3, .25, .4)                                   # after the bullet: only the dark low note
lay(mus, M, 22, 32, 22 + C, 0, .02, .02); lay(voc, V, 22.4, 24.72, 22.4 + C, 1.5, .03, .06); lay(voc, V, 28.9, 32.33, 28.9 + C, 0, .03, .12)   # "close the heart, open the mind" is hers to say
lay(mus, M, 28.5, 32, 32 + C, 0, .02, .02)                                 # the climb once more, under the forge
lay(mus, M, 32, 47, 32 + E); lay(voc, V, 32.35, 39.5, 32.35 + E, 1, .04, .2); lay(voc, V, 39.8, 41.1, 39.8 + E, 1, .02, .3)
lay(mus, M, .1667, 3.4, 51.6, 1, .5, .3)                                   # the heartbeat comes back
def hit(t, g, low=1.):
    d = T(2.4); x = np.sin(2 * np.pi * (31 * d + 9 * (1 - np.exp(-d * 7)))) * np.exp(-d * 1.9) * 1.3 * low + flt(R.normal(0, 1, len(d)), 2400) * np.exp(-d * 12) * .7 + sum(np.sin(2 * np.pi * h * d + h) * np.exp(-d * (3.5 + h / 260)) for h in (173, 287, 431, 611, 907)) * .07; x = np.tanh(1.8 * x)
    j = int(t * SR); s = np.stack([x, x], 1) * dB(g); fx[j:j + len(s)] += s[:len(fx) - j]; wet[j:j + len(s)] += s[:len(fx) - j] * .3
def rise(a, b, g):
    d = T(b - a); q = (d / (b - a)) ** 2.6; x = (flt(R.normal(0, 1, len(d)), [400, 8000], 'band') * .5 + np.sin(2 * np.pi * (70 * d + 260 * (b - a) * (d / (b - a)) ** 3 / 3)) * .35) * q; o = int(.01 * SR); x[-o:] *= np.linspace(1, 0, o); j = int(a * SR); fx[j:j + len(x)] += np.stack([x, np.roll(x, 400)], 1) * dB(g)
def whip(t, g): d = T(.34); x = flt(R.normal(0, 1, len(d)), [700, 6500], 'band') * np.sin(np.pi * d / .34) ** 3; p = np.linspace(.2, .8, len(d)); j = int((t - .2) * SR); fx[j:j + len(d)] += np.stack([x * (1 - p), x * p], 1) * dB(g) * 1.6
for t, g in ((.23, -14), (7.63, -10), (8.67, -8), (11.26, -9), (15.19, -7), (17.35, -11), (19.77, -5), (23.13, -1), (26.42, -9), (29.07, -8), (33.44, -9), (36.44, -11), (40.417, -5), (40.917, -7), (41.417, -4), (46.03, -9), (53.0, -8)): hit(t, g)
rise(7.7, 8.333, -10); rise(21.6, 23.12, -7); rise(25.3, 26.4167, -9); rise(38.6, 39.9167, -8); rise(46.4, 47.88, -10)
for t in (9.33, 11.83, 13.33, 16.33, 27.92, 29.92, 32.42, 35.92, 42.92, 43.42, 43.92, 44.42, 44.92, 45.42, 47.42, 51.67): whip(t, -16)
say = [(1.25, 2.35), (4.3, 5.4), (5.0, 5.6), (5.8, 8.3), (18.25, 19.7), (19.9, 21.45), (23.4, 24.7), (24.9, 26.35), (29.95, 32.2), (37.0, 38.75), (39.2, 39.75), (48.9, 49.55), (49.85, 51.5), (53.45, 54.35), (2.3, 3.4), (3.35, 4.0)]
def curve(w, depth, a=.12, r=.3):
    g = np.zeros(N + SR * 4)
    for x, y in w: i, j = int((x - a) * SR), int((y + r) * SR); n = np.clip(np.minimum((np.arange(max(i, 0), j) / SR - (x - a)) / a, ((y + r) - np.arange(max(i, 0), j) / SR) / r), 0, 1); g[max(i, 0):j] = np.maximum(g[max(i, 0):j], n)
    return dB(depth * g)[:, None]
ir = R.normal(0, 1, (int(2.2 * SR), 2)) * np.exp(-T(2.2) * 3)[:, None]; ir = flt(ir, 4800); ir /= np.sqrt((ir ** 2).sum(0)); j = int(19.4 * SR); wet[j:int(19.77 * SR)] += mus[j:int(19.77 * SR)] * .35
j = int(48.4 * SR); wet[j:int(49.02 * SR)] += voc[j:int(49.02 * SR)] * .3
rev = np.stack([fftconvolve(wet[:, c], ir[:, c])[:len(wet)] for c in (0, 1)], 1) * .5
sung = [(8.4, 16.9), (26.8, 29.2), (33.4, 36.8), (40.4, 42.2), (43.1, 47.3), (47.8, 48.8)]; K = curve(sung, -9)        # film noises make room for the singing
film = np.pad(flt(F, 70, 'high'), ((0, SR * 4), (0, 0))) * K
mix = (mus * dB(-1.5) * curve(say, -9) * curve(sung[1:], -3) + voc * dB(3) + fx * .55 + rev + film * dB(3.5))[:N]; mix = np.tanh(mix * .85); z = int(.12 * SR); mix[-z:] *= np.linspace(1, 0, z)[:, None]
wavfile.write(sys.argv[2], SR, (mix / np.abs(mix).max() * .89 * 32767).astype('i2'))
h = SR // 2; r = 20 * np.log10(np.sqrt((mix[:len(mix) // h * h].reshape(-1, h, 2) ** 2).mean((1, 2))) + 1e-6)
for i in range(0, len(r), 12): print(f'{i / 2:5.1f}', ' '.join('%4d' % v for v in r[i:i + 12]))
