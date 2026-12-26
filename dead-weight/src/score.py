"""Score and hits for the film, written with numpy. score.py EVENTS.json SECONDS OUT.wav
events: sections [[start, end, kind]] with kind chase | dread | hush | rise | bright; hits [[t, strength]]"""
import sys, json, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
E = json.load(open(sys.argv[1])); D = float(sys.argv[2]); SR = 48000; N = int(D * SR) + SR * 3
R = np.random.default_rng(27); mix = np.zeros((N, 2)); wet = np.zeros((N, 2)); BPM = E.get('bpm', 150); B = 60 / BPM
f0 = lambda n: 440 * 2 ** ((n - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR
flt = lambda x, f, k='low', o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
def add(x, t, g=1., pan=0., rev=0.):
    i = int(t * SR); n = min(len(x), N - i)
    if n <= 0 or i < 0: return
    s = x[:n, None] * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * g * 1.414
    mix[i:i + n] += s; wet[i:i + n] += s * rev
def kick(): t = T(.42); return np.tanh(2.2 * np.sin(2 * np.pi * (46 * t + 5.2 * (1 - np.exp(-t * 34)))) * np.exp(-t * 8)) 
def snare(): t = T(.26); return np.tanh(1.6 * (flt(R.normal(0, 1, len(t)), [900, 7500], 'band') * np.exp(-t * 17) + .6 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 26)))
def hat(d=.05): t = T(d); return flt(R.normal(0, 1, len(t)), 7500, 'high') * np.exp(-t * 70)
def bass(n, d, drive=3.):
    t = T(d); p = 2 * np.pi * f0(n) * t; x = np.sign(np.sin(p)) * .5 + np.sin(p) + .5 * np.sin(p * 1.007 * 2)
    return np.tanh(drive * flt(x, 240 + 900 * E.get('open', .5), 'low', 3)) * np.minimum(1, t * 200) * np.minimum(1, (d - t) * 40)
def brass(n, d):
    t = T(d); x = sum(((f0(n) * c * t) % 1) - .5 for c in (1, 1.004, .996, 2.003))
    e = np.minimum(1, t * 14) * np.exp(-t * 1.1) * np.minimum(1, (d - t) * 6); y = flt(x, 520, 'low', 2) + .5 * flt(x, 1800, 'low', 1) * np.exp(-t * 3)
    return np.tanh(1.5 * y) * e
def pad(ns, d, cut=1400):
    t = T(d); x = sum(((f0(n) * c * t + R.random()) % 1) - .5 for n in ns for c in (.997, 1, 1.004)); return flt(x, cut, 'low', 2) / len(ns) * np.minimum(1, t / .8) * np.minimum(1, (d - t) / .8)
def boom(s):
    t = T(2.6); x = np.sin(2 * np.pi * (30 * t + 9 * (1 - np.exp(-t * 7)))) * np.exp(-t * 1.7); c = flt(R.normal(0, 1, len(t)), 2600, 'low') * np.exp(-t * 11)
    m = sum(np.sin(2 * np.pi * h * t + h) * np.exp(-t * (3 + h / 300)) for h in (173, 287, 431, 611, 907)) * .12
    return np.tanh(1.9 * (x * 1.2 + c * .5 + m)) * s
def riser(d): t = T(d); q = (t / d) ** 2.4; return flt(R.normal(0, 1, len(t)), [500, 9000], 'band') * q * .5 + np.sin(2 * np.pi * (110 * t + 330 * d * (t / d) ** 3 / 3)) * q * .25
ROOT = [38, 38, 41, 36]                                               # D D F C
for a, b, kind in E['sections']:
    q = int(np.ceil(a / B * 4 - 1e-6)); 
    while q * B / 4 < b - .02:
        t = q * B / 4; s = q % 16; bar = q // 16; r = ROOT[bar % 4]
        if kind in ('chase', 'bright'):
            if s in (0, 6, 8, 14): add(kick(), t, .8)
            if s in (4, 12): add(snare(), t, .42, 0, .15)
            if s % 2 == 0: add(hat(.05 if s % 4 else .09), t, .16, .35 * (-1) ** (s // 2))
            if s not in (4, 12): add(bass(r - (12 if s % 8 == 0 else 0) + (12 if s in (3, 11) else 0), B / 4 * .92), t, .26)
            if s == 0 and kind == 'chase': add(brass(r + 12, B * 3.6), t, .34, -.2, .4); add(brass(r + 19, B * 3.6), t, .22, .25, .4)
        if kind == 'dread' and s in (0, 3): add(kick(), t, .5)          # a heart
        if kind == 'bright' and s % 2 == 0:
            n = r + 36 + [0, 7, 12, 16 if r != 38 else 15, 19, 12, 7, 12][s // 2]; tt = T(.5); add(np.sin(2 * np.pi * f0(n) * tt + 1.5 * np.sin(4 * np.pi * f0(n) * tt) * np.exp(-tt * 9)) * np.exp(-tt * 7), t, .13, .5 * np.sin(q), .5)
        q += 1
    if kind == 'dread': add(pad([26, 38, 39], b - a, 420), a, .5, 0, .3)
    if kind == 'bright':
        t = a
        while t < b: n = ROOT[int(t / B / 4) % 4]; d = min(B * 4 + .4, b - t + .4); add(pad([n + 12, n + 19, n + 24, n + (28 if n != 38 else 27), n + 31], d, 2600), t, .5, 0, .5); t += B * 4
    if kind == 'rise': add(riser(b - a), a, .5, 0, .2)
for t, s in E['hits']: add(boom(s), t, .75, 0, .35)
ir = R.normal(0, 1, (int(1.9 * SR), 2)) * np.exp(-np.arange(int(1.9 * SR)) / SR * 3.4)[:, None]; ir[:, 0] = flt(ir[:, 0], 5200); ir[:, 1] = flt(ir[:, 1], 5200); ir /= np.sqrt((ir ** 2).sum(0))
mix += np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * .5
g = np.ones(N)
for a, b, kind in E['sections']:
    if kind == 'hush': i, j = int(a * SR), int(b * SR); g[i:j] = 0; r = int(.12 * SR); g[max(0, i - r):i] = np.linspace(1, 0, min(r, i))
mix = np.tanh(mix * g[:, None] * .8)[:int(D * SR)]; mix /= np.abs(mix).max() / .9; z = int(.05 * SR); mix[-z:] *= np.linspace(1, 0, z)[:, None]
wavfile.write(sys.argv[3], SR, (mix * 32767).astype('i2')); print('ok', mix.shape)
