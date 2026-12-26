"""Bullet breaks the chain while the camera swings round it. Blender writes normals, depth and ids; snapink.py draws them.
snap3d.py OUT f0 f1"""
import bpy, sys, numpy as np, math
from mathutils import Vector, Matrix
out, f0, f1 = sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1]); NF = 44; HIT = 13
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from kit3d import *
P = 1.27; K = 7; Lk = link(); chain = [obj(Lk, 1 + abs(i) % 2) for i in range(-K, K + 1) if i]
halves = [obj(link(arc=(.03, .42)), 3), obj(link(arc=(.5, .93)), 3)]; whole = obj(Lk, 3)
def shard():
    me = bpy.data.meshes.new('s'); v = [Vector(R.normal(0, 1, 3)).normalized() * (.05 + .13 * R.random()) for _ in range(6)]
    import bmesh; bm = bmesh.new(); [bm.verts.new(q) for q in v]; bmesh.ops.convex_hull(bm, input=bm.verts); bm.to_mesh(me); return me
sh = [(obj(shard(), 4), Vector(R.normal(0, 1, 3) + np.array([0, 1.5, .4])) * 1.5, Vector(R.normal(0, 1, 3)).normalized(), R.uniform(4, 14)) for _ in range(46)]
prof = [(-1.15, 0), (-1.15, .40), (-1.02, .43), (-.95, .43), (-.93, .36), (-.86, .36), (-.84, .41), (.18, .41), (.2, .375), (.5, .35), (.8, .27), (1.0, .16), (1.1, .06), (1.12, 0)]
V, F, m = [], [], 40
for x, r in prof: V += [(r * math.cos(2 * math.pi * j / m), x, r * math.sin(2 * math.pi * j / m)) for j in range(m)]
for i in range(len(prof) - 1): F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
me = bpy.data.meshes.new('b'); me.from_pydata(V, [], F); [setattr(p, 'use_smooth', True) for p in me.polygons]; bul = obj(me, 5); bul.scale = (.62,) * 3
# two loose strands after the break, each a rope of nodes under a sudden pull
X = np.array([[i * P, 0., 0.] for i in range(-K - 1, K + 2)]); Xp = X.copy(); hist = [X.copy()]
def slow(f):                                                          # film time: full speed, near stop at the hit, then slow
    t = 0
    for k in range(f): t += (1 if k < HIT - 1 else .20 if k < HIT + 17 else .55) / 24
    return t
T0 = slow(HIT); sub = 600; sim = {}; tt = 0.; c = K + 1; 
for n in range(int((slow(NF) - T0) * sub) + 2):
    sim[n] = X.copy(); v = (X - Xp) * .9985; Xp = X.copy(); X = X + v; X[:, 2] -= 5 / sub ** 2
    if n < 22:
        for s in (-1, 1):
            for q in (1, 2, 3): X[c + s * q] += np.array([s * .7, .55 * (1 if s > 0 else .6), s * .5 + .25]) / q * .0022
    for _ in range(12):
        X[0], X[-1] = [-(K + 1) * P, 0, 0], [(K + 1) * P, 0, 0]
        for i in range(2 * K + 2):
            if i in (c - 1, c): continue
            d = X[i + 1] - X[i]; L = np.linalg.norm(d); d *= (L - P) / L / 2; X[i] += d; X[i + 1] -= d
def place(o, p, d, roll):
    d = Vector(d).normalized(); y = Vector((0, 1, 0)); z = d.cross(y).normalized(); y = z.cross(d)
    M = Matrix((d, y, z)).transposed(); o.location = p; o.rotation_quaternion = (M @ Matrix.Rotation(roll, 3, 'X')).to_quaternion()

finish()

for f in range(NF):
    t = slow(f) - T0; hit = t >= 0; Y = sim[max(0, int(t * sub))] if hit else np.array([[i * P, 0., 0.] for i in range(-K - 1, K + 2)])
    if f < f0 or f >= f1: continue
    n = 0
    for i in range(-K, K + 1):
        if not i: continue
        j = i + c; a = Y[j - 1] if j - 1 != c or not hit else Y[j]; b = Y[j + 1] if j + 1 != c or not hit else Y[j]
        place(chain[n], Y[j], b - a if np.linalg.norm(b - a) > .1 else np.array([1, 0, 0]), math.pi / 2 * (i % 2) + .35 * math.sin(i * 2.1)); n += 1
    whole.hide_render = hit; place(whole, (0, 0, 0), (1, 0, 0), .2)
    for s, h in zip((1, -1), halves): h.hide_render = not hit; h.location = (s * 2.2 * t, 2.4 * t, s * 2.9 * t); h.rotation_quaternion = Matrix.Rotation(s * 5 * t, 3, Vector((.4, .3, 1)).normalized()).to_quaternion() 
    for o, v, ax, w in sh: o.hide_render = not hit; o.location = v * t * 1.9 + Vector((0, 0, -2.5 * t * t)); o.rotation_quaternion = Matrix.Rotation(w * t, 3, ax).to_quaternion(); o.scale = (min(1, .3 + 9 * max(t, 0)),) * 3
    by = (t * 15 if not hit else t * 5.5) - .72; bul.location = (0, by, .08); bul.rotation_quaternion = Matrix.Rotation(t * 40, 3, 'Y').to_quaternion()
    u = np.clip(f / (NF - 1), 0, 1); e = u * u * (3 - 2 * u); az = math.radians(-62 + 128 * e); el = math.radians(10 + 16 * math.sin(e * math.pi)); D = 6.6 - 1.5 * math.sin(math.pi * min(1, f / 26)) + .6 * e
    tg = Vector((0, .15 + .5 * max(t, 0), .05)); cam.location = tg + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * D
    cam.rotation_euler = ((tg - cam.location).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(math.radians(-13 + 20 * e), 3, 'Z')).to_euler(); cam.data.lens = 33
    sc.render.filepath = f'{out}/{f:03d}.exr'; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
