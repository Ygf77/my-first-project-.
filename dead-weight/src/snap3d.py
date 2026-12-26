"""Bullet breaks the chain while the camera swings round it. Blender writes normals, depth and ids; snapink.py draws them.
snap3d.py OUT f0 f1"""
import bpy, sys, numpy as np, math
from mathutils import Vector, Matrix
out, f0, f1 = sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1]); NF = 44; HIT = 13
sc = bpy.context.scene; [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]
R = np.random.default_rng(5)
def link(n=40, m=14, a=.62, b=.34, r=.155, arc=(0, 1)):
    """a stadium-shaped link in the xz plane, or part of one"""
    P = []; L = 2 * a + math.pi * b; tot = 2 * L
    def at(s):
        s %= tot
        if s < 2 * a: return Vector((-a + s, 0, b)), Vector((1, 0, 0))
        s -= 2 * a
        if s < math.pi * b: t = s / b; return Vector((a + b * math.sin(t), 0, b * math.cos(t))), Vector((math.cos(t), 0, -math.sin(t)))
        s -= math.pi * b
        if s < 2 * a: return Vector((a - s, 0, -b)), Vector((-1, 0, 0))
        t = (s - 2 * a) / b; return Vector((-a - b * math.sin(t), 0, -b * math.cos(t))), Vector((-math.cos(t), 0, math.sin(t)))
    full = arc == (0, 1); k = n if full else max(6, int(n * (arc[1] - arc[0]))); V = []; F = []
    for i in range(k if full else k + 1):
        c, t = at((arc[0] + (arc[1] - arc[0]) * i / k) * tot); u = Vector((0, 1, 0)); w = t.cross(u)
        for j in range(m):
            q = 2 * math.pi * j / m; rr = r * (1 + .05 * math.sin(3 * q + i))
            if not full and i in (0, k): rr *= .82 + .3 * R.random()
            V.append(c + (u * math.cos(q) + w * math.sin(q)) * rr + (t * (R.random() - .5) * .2 if not full and i in (0, k) else Vector()))
    rows = k if full else k + 1
    for i in range(k):
        for j in range(m): F.append((i * m + j, i * m + (j + 1) % m, (i + 1) % rows * m + (j + 1) % m, (i + 1) % rows * m + j))
    if not full: F += [tuple(range(m)), tuple(range(k * m, k * m + m))]
    me = bpy.data.meshes.new('l'); me.from_pydata(V, [], F); [setattr(p, 'use_smooth', True) for p in me.polygons]; return me
def obj(me, idx): o = bpy.data.objects.new('o', me); sc.collection.objects.link(o); o.pass_index = idx; o.rotation_mode = 'QUATERNION'; return o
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
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.pixel_filter_type = 'BOX'; sc.cycles.filter_width = .01
sc.render.resolution_x, sc.render.resolution_y = 2880, 1620; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.render.use_persistent_data = True

# one emissive material carries it all: R = nx + 4 id, G = (ny+1)/2 + 2 floor(200 distance), B = nz
mat = bpy.data.materials.new('m'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); A = lambda t, **k: (lambda n: [setattr(n, a, b) for a, b in k.items()] and n or n)(nt.nodes.new(t))
def M(op, x, y):
    n = A('ShaderNodeMath', operation=op)
    for q, v in enumerate((x, y)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[q].default_value = v
        else: nt.links.new(v, n.inputs[q])
    return n.outputs[0]
geo, sep, oi, cd, comb, em, mo = A('ShaderNodeNewGeometry'), A('ShaderNodeSeparateXYZ'), A('ShaderNodeObjectInfo'), A('ShaderNodeCameraData'), A('ShaderNodeCombineXYZ'), A('ShaderNodeEmission'), A('ShaderNodeOutputMaterial')
nt.links.new(geo.outputs['Normal'], sep.inputs[0])
nt.links.new(M('ADD', sep.outputs[0], M('MULTIPLY', oi.outputs['Object Index'], 4)), comb.inputs[0])
nt.links.new(M('ADD', M('MULTIPLY', M('ADD', sep.outputs[1], 1), .5), M('MULTIPLY', M('FLOOR', M('MULTIPLY', cd.outputs['View Distance'], 200), None), 2)), comb.inputs[1])
nt.links.new(sep.outputs[2], comb.inputs[2]); nt.links.new(comb.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], mo.inputs[0])
for m_ in bpy.data.meshes: m_.materials.append(mat)
w_ = bpy.data.worlds.new('w'); w_.use_nodes = True; w_.node_tree.nodes['Background'].inputs[1].default_value = 0; sc.world = w_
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
