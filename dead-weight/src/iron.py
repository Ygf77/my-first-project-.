"""The big words, built and lit in Blender: iron on chains, molten gold, a word that breaks. Frames are film frames (24 fps), transparent.
iron.py WORD OUTDIR [step] [scale%]      WORD: weight chain down rise hall title y26 y26b y27"""
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Vector, Matrix, Euler
job, out = sys.argv[1:3]; step = int(sys.argv[3]) if len(sys.argv) > 3 else 1; pct = int(sys.argv[4]) if len(sys.argv) > 4 else 100; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; R = np.random.default_rng(27); HERE = os.path.dirname(os.path.abspath(__file__))
FONT = bpy.data.fonts.load(HERE + '/../comp/fonts/Cinzel-900.ttf'); cl = lambda x: max(0., min(1., x)); E3 = lambda x: 1 - (1 - cl(x)) ** 3
def node(t, k, **v):
    n = t.nodes.new(k)
    for a, b in v.items(): n.inputs[a.replace('_', ' ')].default_value = b
    return n
def metal(col, rough, bump, rust=None, scale=5.):
    m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = 1
    n = node(t, 'ShaderNodeTexNoise', Scale=scale, Detail=9., Roughness=.62); g = t.nodes.new('ShaderNodeTexCoord'); t.links.new(g.outputs['Object'], n.inputs['Vector'])
    c = t.nodes.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position = .42; c.color_ramp.elements[1].position = .66; c.color_ramp.elements[0].color = (*col, 1); c.color_ramp.elements[1].color = (*(rust or col), 1); t.links.new(n.outputs[0], c.inputs[0]); t.links.new(c.outputs[0], b.inputs['Base Color'])
    r = node(t, 'ShaderNodeMapRange'); r.inputs['To Min'].default_value = rough * .6; r.inputs['To Max'].default_value = rough * 1.5; t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Roughness'])
    u = node(t, 'ShaderNodeBump', Strength=bump, Distance=.03); t.links.new(n.outputs[0], u.inputs['Height']); t.links.new(u.outputs[0], b.inputs['Normal']); return m
def molten():
    """gold with fire still running in it; HEAT cools it"""
    m = metal((1., .56, .13), .24, .35, (.95, .40, .07), 3.); t = m.node_tree; b = t.nodes['Principled BSDF']; n = node(t, 'ShaderNodeTexNoise', Scale=2.6, Detail=6., Distortion=1.4); g = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); t.links.new(g.outputs['Object'], mp.inputs[0]); t.links.new(mp.outputs[0], n.inputs['Vector'])
    c = t.nodes.new('ShaderNodeValToRGB'); e = c.color_ramp.elements; e[0].position = .46; e[0].color = (0, 0, 0, 1); e[1].position = .72; e[1].color = (1., .75, .28, 1); k = c.color_ramp.elements.new(.56); k.color = (1., .16, .01, 1); t.links.new(n.outputs[0], c.inputs[0]); t.links.new(c.outputs[0], b.inputs['Emission Color']); return m, b.inputs['Emission Strength'], mp.inputs['Location']
def light(p, col, w, size=3., aim=(0, 0, 0)):
    d = bpy.data.lights.new('l', 'AREA'); d.energy = w; d.color = col; d.size = size; o = bpy.data.objects.new('l', d); o.location = p; o.rotation_euler = (Vector(aim) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); return o
def sky(a, b, k):
    w = bpy.data.worlds.new('w'); w.use_nodes = True; s.world = w; t = w.node_tree; g = t.nodes.new('ShaderNodeTexCoord'); n = node(t, 'ShaderNodeTexNoise', Scale=1.7, Detail=2.); c = t.nodes.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position = .40; c.color_ramp.elements[1].position = .62; c.color_ramp.elements[0].color = (*a, 1); c.color_ramp.elements[1].color = (*b, 1)
    t.links.new(g.outputs['Generated'], n.inputs['Vector']); t.links.new(n.outputs[0], c.inputs[0]); q = [z for z in t.nodes if z.type == 'BACKGROUND'][0]; q.inputs[1].default_value = k; t.links.new(c.outputs[0], q.inputs[0])
def word(txt, size, mats, depth=.16, track=1.0, gap=None):
    """one object per letter, origin at its own middle; returns [(object, home)]. gap = (index, extra)"""
    L = []; x = 0
    def adv(ch):
        c = bpy.data.curves.new('a', 'FONT'); c.font = FONT; c.size = size; c.body = ch; o = bpy.data.objects.new('a', c); s.collection.objects.link(o); bpy.context.view_layer.update(); w = o.dimensions.x; bpy.data.objects.remove(o); return w
    for i, ch in enumerate(txt):
        if ch == ' ': x += size * .32; continue
        if gap and i == gap[0]: x += gap[1]
        c = bpy.data.curves.new(ch, 'FONT'); c.font = FONT; c.size = size; c.body = ch; c.extrude = depth; c.bevel_depth = size * .016; c.bevel_resolution = 3; c.resolution_u = 14; o = bpy.data.objects.new(ch, c); s.collection.objects.link(o); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v = np.array([q.co for q in me.vertices]); lo, hi = v.min(0), v.max(0); mid = (lo + hi) / 2; me.transform(Matrix.Translation(-Vector(mid))); me.materials.clear(); [me.materials.append(m) for m in mats]
        if len(mats) > 1:
            for p in me.polygons: p.material_index = 0 if p.normal.z > .93 else 1
        me.shade_smooth(); me.set_sharp_from_angle(angle=.6); o = bpy.data.objects.new(ch, me); s.collection.objects.link(o); L.append([o, Vector((x + (hi[0] - lo[0]) / 2, mid[1] - size * .36, 0)), (hi - lo)]); x += (hi[0] - lo[0]) + size * .075 * track
    w = x - size * .075 * track
    for q in L: q[1].x -= w / 2
    return L, w
def link_mesh(a=.62, b=.34, r=.15, n=36, m=12):
    P = []; F = []; tot = 4 * a + 2 * math.pi * b
    for i in range(n):
        q = i / n * tot
        if q < 2 * a: c = Vector((-a + q, b, 0)); d = Vector((1, 0, 0))
        elif q < 2 * a + math.pi * b: h = (q - 2 * a) / b; c = Vector((a + b * math.sin(h), b * math.cos(h), 0)); d = Vector((math.cos(h), -math.sin(h), 0))
        elif q < 4 * a + math.pi * b: c = Vector((a - (q - 2 * a - math.pi * b), -b, 0)); d = Vector((-1, 0, 0))
        else: h = (q - 4 * a - math.pi * b) / b; c = Vector((-a - b * math.sin(h), -b * math.cos(h), 0)); d = Vector((-math.cos(h), math.sin(h), 0))
        u = Vector((0, 0, 1)); w = d.cross(u)
        for j in range(m): k = 2 * math.pi * j / m; P.append(c + (u * math.cos(k) + w * math.sin(k)) * r)
    for i in range(n):
        for j in range(m): F.append((i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j))
    me = bpy.data.meshes.new('link'); me.from_pydata(P, [], F); me.shade_smooth(); return me
def chain(n, mat, k): me = link_mesh(); me.materials.append(mat); O = [bpy.data.objects.new('k', me) for _ in range(n)]; [s.collection.objects.link(o) for o in O]; [setattr(o, 'scale', (k, k, k)) for o in O]; return O
def lay(O, f, k):
    """links along a path f(distance) -> point; every other link turned a quarter"""
    for i, o in enumerate(O): q = i * k * 1.42; p = f(q); d = (f(q + .05) - f(q - .05)).normalized(); o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('X', 'Z') @ Euler((math.pi / 2 * (i % 2) + .25, 0, 0)).to_quaternion()
def shards(o, k, seed):
    r = np.random.default_rng(seed); P = [o.data.copy()]
    for _ in range(k):
        i = int(np.argmax([np.ptp(np.array([v.co for v in m.vertices]), axis=0)[:2].prod() for m in P])); m = P.pop(i); v = np.array([q.co for q in m.vertices]); c = (v.min(0) + v.max(0)) / 2 + r.normal(0, .05, 3); a = r.uniform(0, math.pi); d = Vector((math.cos(a), math.sin(a), r.normal(0, .25)))
        for sd in (1, -1):
            b = bmesh.new(); b.from_mesh(m); g = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=c, plane_no=d, clear_outer=sd > 0, clear_inner=sd < 0); e = [x for x in g['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
            if e: bmesh.ops.triangle_fill(b, edges=e, use_beauty=True)
            q = bpy.data.meshes.new('p'); b.to_mesh(q); b.free(); [q.materials.append(x) for x in m.materials if x.name not in [z.name for z in q.materials]]
            if len(q.vertices) > 3: P.append(q)
    L = []
    for m in P: v = np.array([q.co for q in m.vertices]); c = Vector((v.min(0) + v.max(0)) / 2); m.transform(Matrix.Translation(-c)); p = bpy.data.objects.new('p', m); s.collection.objects.link(p); L.append((p, c))
    return L
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 40; cam.location = (0, 0, 9)     # 8.1 x 4.56 units at z = 0
IRON = dict(col=(.33, .33, .36), rough=.27, bump=.8, rust=(.17, .055, .025)); wob = lambda t, a, f, p=0: a * math.sin(t * f + p); frames = None
def drop(t, h, bounce=.10):
    """falls h, stops dead on the chain, gives a little"""
    T = .15; return h * (1 - (t / T) ** 2) if t < T else -bounce * math.exp(-(t - T) * 7) * math.sin((t - T) * 24)
if job == 'weight':
    A, Z = 824, 866; sky((.0, .01, .02), (.75, .50, .16), 1.2); m = metal(**IRON); light((3, 3, 5), (1, .72, .30), 700); light((-5, 1, 2), (.2, .75, 1), 520); light((0, 5, -1), (1, .8, .5), 420); light((0, -3, 4), (.5, .6, 1), 90); L, wd = word('WEIGHT', 1.55, [m], .22); C = [chain(16, m, .20) for _ in (0, 1)]
    def pose(f):
        t = (f - 825) / 24; o = max(0, (f - 859) / 24); y = -1.02 + drop(t, 5.2, .16) - o * o * 60; sw = Euler((0, wob(t, .05, 2.2), wob(t, .035, 7) * math.exp(-t * 2.4) - .015 - o * 1.2)); B = Matrix.Translation((0, y, .5 + .25 * t)) @ sw.to_matrix().to_4x4()
        for i, (ob, h, d) in enumerate(L): ob.matrix_world = B @ Matrix.Translation(h) @ Euler((.10 + wob(t, .05, 9, i) * math.exp(-t * 3), 0, 0)).to_matrix().to_4x4()
        for k, c in enumerate(C): p = B @ Vector(((-1, 1)[k] * (wd / 2 - .32), .50, 0)); up = 9 * o; lay(c, lambda q, p=p, k=k: p + Vector((.0, q + up, -.1)) + Vector((wob(q + t * 5, .03, 2, k), 0, 0)), .20)
elif job == 'chain':
    A, Z = 390, 419; sky((.10, .0, .02), (.75, .05, .13), 1.0); m = metal((.24, .20, .22), .30, .55, (.34, .08, .08)); light((2, 4, 5), (1, .25, .35), 900); light((-5, -1, 3), (.5, .35, 1), 420); light((0, -4, 2), (1, .1, .25), 420); L, wd = word('CHAIN', 1.7, [m], .22); C = chain(40, metal((.62, .58, .60), .2, .3, (.25, .12, .10)), .235)
    def pose(f):
        t = (f - 391) / 24; e = E3(t / .4); B = Matrix.Translation((0, -.72 - .35 * t, -2.5 * (1 - e) + .9 * t)) @ Euler((-.75 * (1 - e) + .10, .22 - .30 * t, .05 - .10 * t)).to_matrix().to_4x4()
        for i, (ob, h, d) in enumerate(L): ob.matrix_world = B @ Matrix.Translation(h + Vector((0, wob(t, .05, 4, i * 1.3), wob(t, .08, 3, i)))) @ Euler((wob(t, .10, 3, i), wob(t, .12, 2.6, i * 2), wob(t, .04, 3.4, i))).to_matrix().to_4x4()
        g = E3((t + .05) / .5) * 11.5
        def path(q, x0=-wd / 2 - 1.0): u = (q - 11.5 + g); a = u * 2.2 - t * .8; return B @ Vector((x0 + u * .74, .80 * math.sin(a), .16 + .62 * math.cos(a)))
        lay(C, path, .235)
elif job == 'down':
    A, Z = 1084, 1128; sky((.01, .015, .03), (1., .85, .65), 1.2); m = metal(**IRON); light((3, 3, 5), (1, .85, .6), 760); light((-5, 1, 3), (.35, .6, 1), 520); light((0, 5, -1), (1, .9, .8), 420); L, wd = word('DOWN', 2.05, [m], .26); P = [(p, c, ob, h) for i, (ob, h, d) in enumerate(L) for p, c in shards(ob, 6, i + 3)]; V = [(Vector((c.x + h.x, (c.y + h.y) * 1.3 + 1.0, 0)) * .75 + Vector(R.normal(0, 1, 3)) * .8 + Vector((0, 0, R.uniform(.5, 4))), Vector(R.normal(0, 5, 3))) for p, c, ob, h in P]
    def pose(f):
        t = (f - 1086) / 24; b = max(0, (f - 1106) / 24); y = -.98 + drop(t, 5, .12); M = {}
        for i, (ob, h, d) in enumerate(L): M[ob.name] = Matrix.Translation(h + Vector((0, y + .16 * math.exp(-max(0, t - .15 - i * .02) * 9) * math.sin(max(0, t - .15) * 30 + i), .3 * t))) @ Euler((.08, 0, wob(1, .05, 1, i * 2))).to_matrix().to_4x4(); ob.hide_render = True
        k = 1 - math.exp(-b * 3.2)
        for (p, c, ob, h), (v, w) in zip(P, V): p.matrix_world = M[ob.name] @ Matrix.Translation(c + v * k * .75 + Vector((0, -4.5 * b * b, 0))) @ Euler([a * b for a in w]).to_matrix().to_4x4()
elif job == 'rise':
    A, Z = 966, 1016; sky((.10, .02, .01), (1., .45, .12), 1.0); m, heat, loc = molten(); light((0, -3, 4), (1, .45, .12), 900); light((-5, 3, 3), (.35, .7, 1), 420); light((5, 3, 3), (1, .3, .5), 420); light((0, 5, -2), (1, .85, .5), 500); L, wd = word('RISE', 2.6, [m], .34, 1.0, (2, 1.40))
    def pose(f):
        t = (f - 968) / 24; kick = sum(.16 * math.exp(-(f - k) / 24 * 9) for k in (970, 983, 994) if f >= k); o = cl((f - 1003) / 11) ** 2; heat.default_value = 1.1 + 9 * math.exp(-max(0, t) * 3.2) + 10 * kick; loc.default_value = (0, -t * .8, 0)
        for i, (ob, h, d) in enumerate(L): e = 1 - (1 - cl((t - abs(i - 1.5) * .025) / .26)) ** 4; sd = -1 if i < 2 else 1; ob.matrix_world = Matrix.Translation(h + Vector((sd * o * 6.5, .06 - 4.6 * (1 - e) + .14 * t, .5 * t + kick * 2 + o * 5))) @ Euler((-.9 * (1 - e) - .05, -sd * (.30 - .06 * t) - sd * o * .8, sd * -.03)).to_matrix().to_4x4()
elif job == 'hall':
    A, Z = 1146, 1200; sky((.95, .62, .10), (1., .92, .55), 1.0); f_ = metal((.012, .03, .30), .16, .10, (.02, .05, .42)); g_ = metal((1., .62, .16), .16, .12); light((-4, 4, 5), (1, 1, 1), 800); light((5, 1, 3), (1, .8, .4), 500); L, wd = word('RISE', 3.3, [f_, g_], .30, 1.5)
    def pose(f):
        t = (f - 1149) / 24; q = cl(t / 2.0); z = -9.5 * (1 - (1 - q) ** 2.2); o = cl((f - 1186) / 14) ** 2
        for i, (ob, h, d) in enumerate(L): e = 1 - (1 - cl((t - i * .055) / .38)) ** 4; ob.matrix_world = Matrix.Translation(h * (1 + .0 * q) + Vector((0, .30 - 5.5 * (1 - e) - 8 * o, z))) @ Euler((-.5 * (1 - e) + o * 1.2, (i - 1.5) * -.05, 0)).to_matrix().to_4x4()
elif job == 'title':
    A, Z = 1310, 1391; sky((.0, .0, .005), (.22, .25, .34), .8); m = metal(**IRON); K = light((4, 3, 5), (1, .20, .55), 760); J = light((-5, 2, 4), (.1, .85, 1), 760); light((0, 6, -1), (1, .9, .8), 420); W_ = light((-9, 1, 4), (1, .95, .85), 0); L, w1 = word('DEAD', 1.42, [m], .24, 1.6); L2, w2 = word('WEIGHT', 1.42, [m], .24, 1.6); C = [chain(14, m, .19) for _ in range(4)]
    def pose(f):
        for LL, y0, f0, w, ch, top in ((L, .72, 1313, w1, C[:2], 9), (L2, -.86, 1319, w2, C[2:], 1.05)):
            t = (f - f0) / 24; B = Matrix.Translation((0, y0 + drop(t, 5.4, .14), .32 * max(0, (f - 1313) / 24))) @ Euler((0, wob(t, .035, 1.4), wob(t, .03, 6) * math.exp(-max(0, t) * 2.2))).to_matrix().to_4x4()
            for i, (ob, h, d) in enumerate(LL): ob.matrix_world = B @ Matrix.Translation(h) @ Euler((.06 + wob(t, .05, 9, i) * math.exp(-max(0, t) * 3), 0, 0)).to_matrix().to_4x4()
            for k, c in enumerate(ch): p = B @ Vector(((-1, 1)[k] * (w1 / 2 - .36), .46, -.02)); lay(c, lambda q, p=p, k=k: p + Vector((wob(q + t * 4, .02, 2, k), min(q, top), 0 if q < top else -(q - top) * .3)), .19)
        t = (f - 1313) / 24; W_.data.energy = 1500 * math.exp(-((t - 1.35) / .42) ** 2); W_.location = (-9 + 13.3 * t / 1.35 * .7, 1, 4.5); u = cl((f - 1378) / 13); K.data.energy = J.data.energy = 760 * (1 - u) ** 2
elif job == 'y26':   # the old year hangs in the room with him, rusty
    A, Z = 25, 49; sky((.0, .012, .006), (.16, .34, .18), .9); m = metal((.30, .31, .31), .32, .9, (.20, .065, .025)); light((-6, 1, 3), (.25, 1, .35), 760); light((5, 3, 3), (.2, .45, 1), 520); light((0, 5, 1), (.8, .9, .8), 220); L, wd = word('2026', 1.75, [m], .22, 1.2); C = [chain(12, m, .17) for _ in (0, 1)]
    def pose(f):
        t = (f - 27) / 24; B = Matrix.Translation((-1.55, .62 + drop(t, 4.2, .12), .25 * t)) @ Euler((0, wob(t, .05, 2.0), wob(t, .03, 7) * math.exp(-max(0, t) * 2.4))).to_matrix().to_4x4()
        for i, (ob, h, d) in enumerate(L): ob.matrix_world = B @ Matrix.Translation(h) @ Euler((.05 + wob(t, .05, 9, i) * math.exp(-max(0, t) * 3), 0, 0)).to_matrix().to_4x4()
        for k, c in enumerate(C): p = B @ Vector(((-1, 1)[k] * (wd / 2 - .42), .56, 0)); lay(c, lambda q, p=p, k=k: p + Vector((wob(q + t * 5, .03, 2, k), q, -.05)), .17)
elif job == 'y26b':   # "That was 2026."
    A, Z = 582, 636; sky((.35, .36, .42), (1., .98, .95), 1.0); m = metal((.26, .26, .28), .30, .9, (.20, .065, .025)); light((3, 4, 5), (1, .95, .9), 700); light((-5, 1, 3), (.6, .75, 1), 420); L, wd = word('2026', 2.35, [m], .28, 1.1); C = [chain(12, m, .20) for _ in (0, 1)]
    INK = []
    for c_ in ((.0, .75, 1.), (1., .05, .45), (1., .72, .0), (.45, .10, 1.), (.10, .85, .35)): q = bpy.data.materials.new('i'); q.use_nodes = True; q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c_, 1); q.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .4; q.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*c_, 1); q.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .35; INK.append(q)
    P = [(p, c, ob, h) for i, (ob, h, d) in enumerate(L) for p, c in shards(ob, 13, i + 11)]; V = [(Vector((c.x + h.x, (c.y + h.y) * 1.2 + .9, 0)) * 1.25 + Vector(R.normal(0, 1, 3)) * 1.5 + Vector((0, 0, R.uniform(-1, 5))), Vector(R.normal(0, 7, 3))) for p, c, ob, h in P]; IR = [list(p.data.materials) for p, *_ in P]
    def pose(f):
        t = (f - 584) / 24; b = max(0, (f - 599) / 24); B = Matrix.Translation((0, .72 + drop(t, 4.4, .13), 0)) @ Euler((0, wob(t, .04, 2), wob(t, .03, 7) * math.exp(-max(0, t) * 2.4))).to_matrix().to_4x4(); k = (1 - math.exp(-b * 3.0)) * .8
        for i, ((p, c, ob, h), (v, w)) in enumerate(zip(P, V)):
            ob.hide_render = True; p.matrix_world = B @ Matrix.Translation(h + c + v * k + Vector((0, -3.4 * b * b, 0))) @ Euler([a * b for a in w]).to_matrix().to_4x4()
            if i % 5 < 3: p.data.materials[0] = INK[i % 5 + (i // 5) % 3] if b > 0 else IR[i][0]
        for k_, c in enumerate(C): p = B @ Vector(((-1, 1)[k_] * (wd / 2 - .55), .75, 0)); up = 11 * b; lay(c, lambda q, p=p: p + Vector((0, q + up, -.05)), .20)
elif job == 'y27':   # the last digit gives way
    A, Z = 1116, 1168; sky((.02, .01, .01), (.9, .40, .12), 1.0); m = metal(**IRON); g, heat, loc = molten(); light((0, -4, 4), (1, .45, .12), 620); light((-5, 3, 3), (.3, .7, 1), 460); light((4, 4, 4), (1, .8, .5), 560); L, wd = word('2026', 2.75, [m], .30, 1.15); G, _ = word('2027', 2.75, [g], .30, 1.15)
    for i in range(4): G[i][1].x = L[i][1].x
    def pose(f):
        t = (f - 1118) / 24; e = 1 - (1 - cl(t / .26)) ** 4; hit = (f - 1135) / 24; o = cl((f - 1150) / 13) ** 2.4; B = Matrix.Translation((0, .20 - 4.6 * (1 - e) + .10 * t - o * .35, .22 * t + o * 9.5)) @ Euler((-.7 * (1 - e), .10 - .10 * t, 0)).to_matrix().to_4x4(); sh = .10 * math.exp(-max(0, hit) * 9) * math.sin(max(0, hit) * 60) if hit > 0 else 0
        heat.default_value = 1.0 + 9 * math.exp(-max(0, hit) * 2.6); loc.default_value = (0, -t * .7, 0)
        for i, (ob, h, d) in enumerate(L):
            M_ = B @ Matrix.Translation(h + Vector((0, sh, 0)))
            if i == 3: h_ = max(0, hit); M_ = B @ Matrix.Translation(h + Vector((1.1 * h_, -.6 * h_ - 9 * h_ * h_, 2.2 * h_))) @ Euler((2.5 * h_, 0, -3.8 * h_)).to_matrix().to_4x4(); ob.hide_render = hit > .8
            else: ob.hide_render = hit > (2 - i) * .055 + .02
            ob.matrix_world = M_
        for i, (ob, h, d) in enumerate(G):
            if i == 3: d_ = (f - 1132) / 24; ob.hide_render = d_ < 0; ob.matrix_world = B @ Matrix.Translation(h + Vector((0, sh + drop(d_, 5.0, .10), 0)))
            else: ob.hide_render = not hit > (2 - i) * .055 + .02; ob.matrix_world = B @ Matrix.Translation(h + Vector((0, sh, .02)))
elif job == 'lock':   # the chains round the mind; they give when it opens
    A, Z = 1366, 1414; sky((.0, .012, .005), (.20, .55, .26), 1.0); m = metal((.40, .42, .42), .26, .7, (.20, .06, .025)); light((-5, 3, 4), (.3, 1, .45), 760); light((5, -2, 4), (.7, 1, .8), 420); K_ = light((0, 0, 3), (1, .72, .3), 0, 2.); C = [chain(34, m, .36) for _ in range(2)]; RV = [[(Vector(R.normal(0, 1, 3)), Vector(R.normal(0, 6, 3))) for _ in c] for c in C]
    def pose(f):
        t = (f - 1366) / 24; b = max(0, (f - 1392) / 24); sh = .035 * cl((f - 1376) / 14)
        for k, c in enumerate(C):
            sg = (1, -1)[k]; a = Vector((-7.6, -3.3 * sg - .1, 1.0 + .25 * k)); d = Vector((15.2, 6.6 * sg, 0)); n = d.length; lay(c, lambda q: a + d * ((q - 1.0) / n) + Vector((0, sh * math.sin(q * 5 + f * 2.4 + k), .5 * math.exp(-((q - 1.0 - n / 2) / 2.6) ** 2))), .36)
            if b > 0:
                for o, (v, w) in zip(c, RV[k]): e = 1 - math.exp(-b * 3); u = Vector((o.location.x, o.location.y, 0)); o.location = o.location + u.normalized() * (1.3 + 1.6 * abs(v.x)) * e + Vector((v.x * .8, v.y * .8, 2.2 * abs(v.z))) * e + Vector((0, -4.2 * b * b, 0)); o.rotation_quaternion = Euler([x * b for x in w]).to_quaternion() @ o.rotation_quaternion
        K_.data.energy = 1400 * cl((f - 1380) / 12) * math.exp(-b * 5)
s.render.engine = 'CYCLES'; c = s.cycles; c.samples = 16; c.use_denoising = True; c.max_bounces = 4; c.glossy_bounces = 3; c.device = 'CPU'; r = s.render; r.film_transparent = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, pct; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.use_persistent_data = True; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('TH', 4)); s.view_settings.view_transform = 'Standard'; r.image_settings.color_mode = 'RGBA'; r.image_settings.compression = 20; r.fps = 24
O = [o for o in s.objects if o.type in ('MESH', 'LIGHT')]
def key(f):
    pose(f)
    for o in O:
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f)
        if o.type == 'MESH': o.keyframe_insert('scale', frame=f)
OFF = dict(hall=24, title=130).get(job, 0)                                             # these two were timed before the film grew
for f in range(A, Z + 1, step):
    p = f'{out}/{f + OFF:05d}.png'
    if os.path.exists(p): continue
    s.frame_start, s.frame_end = A - 1, Z + 1
    [o.animation_data_clear() for o in O]; key(f - 1); key(f + 1); key(f); s.frame_set(f); pose(f); r.filepath = p; bpy.ops.render.render(write_still=True)
print(job, 'done')
