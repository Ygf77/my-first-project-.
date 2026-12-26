"""Paint the porcelain mask: the face she was given. mask.py -> art/mask.png"""
import cv2, numpy as np, skia, os
HERE = os.path.dirname(os.path.abspath(__file__)); N = 1400; R = np.random.default_rng(3)
X = lambda x: (.5 + x * .465) * N; M = int(N * 1.56); Y = lambda z: (.5 - z * .4925) * M     # the face is taller than it is wide
s = skia.Surface(N, M); c = s.getCanvas(); c.clear(skia.Color(238, 234, 226))
P = lambda col, w=0, blur=0, a=1.: skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*col, a), Style=skia.Paint.kStroke_Style if w else skia.Paint.kFill_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur) if blur else None)
INK = (.045, .035, .045); RED = (.62, .035, .04)
for q in (-1, 1):
    c.drawCircle(X(q * .52), Y(-.22), 78, P(RED, blur=22, a=.95)); c.drawCircle(X(q * .52), Y(-.22), 52, P((.70, .05, .05), blur=12)); c.drawOval(skia.Rect.MakeXYWH(X(q * .40) - 82, Y(.13) - 70, 164, 140), P((.80, .84, .92), blur=16, a=.6))
    e = skia.Path(); e.moveTo(X(q * .40) - 96, Y(.075)); e.quadTo(X(q * .40) - 80, Y(.275), X(q * .40), Y(.275)); e.quadTo(X(q * .40) + 80, Y(.275), X(q * .40) + 96, Y(.075)); e.quadTo(X(q * .40), Y(.035), X(q * .40) - 96, Y(.075)); e.close(); c.drawPath(e, P((.97, .97, .96))); c.save(); c.clipPath(e, doAntiAlias=True); c.drawCircle(X(q * .40), Y(.135), 47, P(INK)); c.drawCircle(X(q * .40), Y(.135), 37, P((.10, .07, .06))); c.drawCircle(X(q * .40) + 11, Y(.165), 12, P((1, 1, 1))); c.restore()
    l = skia.Path(); l.moveTo(X(q * .40) - 101, Y(.062)); l.quadTo(X(q * .40) - 85, Y(.288), X(q * .40), Y(.288)); l.quadTo(X(q * .40) + 85, Y(.288), X(q * .40) + 101, Y(.062)); c.drawPath(l, P(INK, 17))
    b = skia.Path(); b.moveTo(X(q * .15), Y(.40)); b.quadTo(X(q * .42), Y(.52), X(q * .70), Y(.36)); b.quadTo(X(q * .42), Y(.455), X(q * .16), Y(.36)); b.close(); c.drawPath(b, P(INK)); c.drawPath(b, P(INK, 12))
m = skia.Path(); m.moveTo(X(-.42), Y(-.36)); m.quadTo(X(0), Y(-.50), X(.42), Y(-.36)); m.quadTo(X(.22), Y(-.655), X(0), Y(-.655)); m.quadTo(X(-.22), Y(-.655), X(-.42), Y(-.36)); m.close(); c.drawPath(m, P((.05, .015, .02))); c.save(); c.clipPath(m, doAntiAlias=True); t = skia.Path(); t.moveTo(X(-.40), Y(-.33)); t.quadTo(X(0), Y(-.47), X(.40), Y(-.33)); t.quadTo(X(0), Y(-.60), X(-.40), Y(-.33)); c.drawPath(t, P((.96, .95, .92))); c.restore(); c.drawPath(m, P(RED, 17))
im = s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[..., :3].astype('f4') / 255
n = sum(cv2.resize(R.random((k, k)).astype('f4'), (N, M), interpolation=cv2.INTER_CUBIC) / 2 ** i for i, k in enumerate((8, 20, 60, 200))); n = (n - n.mean()) / n.std(); im *= (1 + .022 * n)[..., None]                  # old glaze
v = cv2.Subdiv2D((0, 0, N, M)); [v.insert((float(a), float(b))) for a, b in R.uniform(5, N - 5, (1300, 2)) * [1, M / N * .998]]; k = np.zeros((M, N), 'f4'); [cv2.polylines(k, [f.astype('i4')], True, 1., 1, cv2.LINE_AA) for f in v.getVoronoiFacetList([])[0]]; k *= np.clip(cv2.resize(R.normal(0, 1, (9, 9)).astype('f4'), (N, M), interpolation=cv2.INTER_CUBIC), 0, 1); im *= (1 - .22 * k)[..., None]
cv2.imwrite(HERE + '/../art/mask.png', (np.clip(im, 0, 1) * 255).astype('u1'))
