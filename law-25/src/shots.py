"""The puppet's shots in Blender, on twos, transparent. shots.py SHOT OUTDIR [part/parts] [scale%] [only frame ...]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from puppet import *; import bmesh
shot, out = sys.argv[1:3]; part, parts = map(int, (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); pct = int(sys.argv[4]) if len(sys.argv) > 4 else 75; only = [int(x) for x in sys.argv[5:]]; os.makedirs(f'{out}/{shot}', exist_ok=True)
s = bpy.context.scene; pi = math.pi; sn = lambda x: math.sin(2 * pi * x); up = lambda x: max(0., sn(x)); cl = lambda x, a=0., b=1.: max(a, min(b, x)); ease = lambda x: (lambda x: x * x * (3 - 2 * x))(cl(x)); E3 = lambda x: 1 - (1 - cl(x)) ** 3; R = np.random.default_rng(25)
def lamp(p, col, w, size, aim=(0, 0, 2.5), spot=None):
    d = bpy.data.lights.new('l', 'SPOT' if spot else 'AREA'); d.energy = w; d.color = col
    if spot: d.spot_size = spot; d.spot_blend = .35; d.shadow_soft_size = size
    else: d.size = size
    o = bpy.data.objects.new('l', d); o.location = p; o.rotation_euler = (Vector(aim) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); return o
W = bpy.data.worlds.new('w'); W.use_nodes = True; s.world = W; bgn = W.node_tree.nodes['Background']
def world(c, k): bgn.inputs[0].default_value = (*c, 1); bgn.inputs[1].default_value = k
def light(kind):
    if kind == 'stage': lamp((.8, -2.5, 12), (1, .74, .46), 5200, .35, (0, 0, 1), .55); lamp((-6, -8, 5), (1, .40, .24), 200, 4); lamp((5, 3, 6), (.35, .5, 1), 700, 2.5); lamp((0, -9, 3), (1, .70, .5), 70, 5); world((.10, .05, .05), .5)
    if kind == 'back': lamp((3.6, .6, 1.6), (1, .55, .20), 430, .5, (0, 0, 2.6)); lamp((-5, 5, 7), (.25, .42, 1), 900, 3); lamp((-3, -8, 5), (.30, .42, .9), 150, 5); lamp((1, -7, 1), (1, .55, .3), 34, 3); world((.01, .02, .06), 1)
    if kind == 'up': lamp((0, 1.5, 13), (1, .74, .40), 5200, .5, (0, 0, 2), .7); lamp((-5, 4, 4), (.25, .42, 1), 420, 3); lamp((-1.5, -8, 3.2), (1, .66, .40), 120, 3); world((.01, .012, .03), 1)
    if kind == 'bench': lamp((1.6, -1.5, 9), (1, .72, .32), 2600, .5, (0, 0, 3.6), .7); lamp((-3, -6, 3.4), (1, .70, .44), 330, 3); lamp((-3, 5, 5), (.40, .45, 1), 520, 2.5); world((.05, .035, .02), 1)
    if kind == 'dawn': lamp((1, 9, 5), (1, .70, .34), 1900, 3); lamp((-6, -6, 6), (.55, .85, 1), 300, 5); lamp((5, -5, 3), (1, .75, .55), 170, 4); world((.35, .30, .22), .8)
def floor(): bpy.ops.mesh.primitive_plane_add(size=80); f = bpy.context.object; f.is_shadow_catcher = True; return f
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam
def look(p, aim, lens=50, roll=0., shift=(0, 0), fstop=None):
    cam.location = p; cam.rotation_euler = ((Vector(aim) - Vector(p)).to_track_quat('-Z', 'Y') @ Euler((0, 0, roll)).to_quaternion()).to_euler(); cam.data.lens = lens; cam.data.shift_x, cam.data.shift_y = shift
def front(p, lens=50, shift=(0, 0)): cam.location = p; cam.rotation_euler = (pi / 2, 0, 0); cam.data.lens = lens; cam.data.shift_x, cam.data.shift_y = shift
def steps(b):
    """the dance: the same two steps for ever. b in beats"""
    q = b / 2; L, R_ = up(q), up(q + .5); return dict(root=(.10 * sn(q), 0, abs(sn(q)) * .07), yaw=.16 * sn(q), lean=(.03, -.10 * sn(q), 0), twist=.22 * sn(q), head=(.06 * sn(b), .16 * sn(q + .1), .25 * sn(q + .05)), l_arm=(.35 + .2 * sn(b), .35 + 1.25 * R_, 0), r_arm=(.35 - .2 * sn(b), .35 + 1.25 * L, 0), l_elb=.35 + 1.1 * R_, r_elb=.35 + 1.1 * L, l_hand=.3 * sn(b), r_hand=-.3 * sn(b), l_leg=(1.0 * L, .06 + .10 * L, 0), r_leg=(1.0 * R_, .06 + .10 * R_, 0), l_knee=.06 + 1.35 * L, r_knee=.06 + 1.35 * R_, l_foot=.4 * L, r_foot=.4 * R_)
def shards(o, k, seed):
    r = np.random.default_rng(seed); P = [o.data.copy()]
    for _ in range(k):
        i = int(np.argmax([np.ptp(np.array([v.co for v in m.vertices]), axis=0).prod() for m in P])); m = P.pop(i); v = np.array([q.co for q in m.vertices]); c = (v.min(0) + v.max(0)) / 2 + r.normal(0, .02, 3); d = Vector(r.normal(0, 1, 3)).normalized()
        for sd in (1, -1):
            b = bmesh.new(); b.from_mesh(m); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=c, plane_no=d, clear_outer=sd > 0, clear_inner=sd < 0); q = bpy.data.meshes.new('p'); b.to_mesh(q); b.free(); [q.materials.append(x) for x in m.materials if x.name not in [z.name for z in q.materials]]
            if len(q.vertices) > 3: P.append(q)
    L = []
    for m in P: v = np.array([q.co for q in m.vertices]); c = Vector((v.min(0) + v.max(0)) / 2); m.transform(Matrix.Translation(-c)); p = bpy.data.objects.new('p', m); s.collection.objects.link(p); a = p.modifiers.new('t', 'SOLIDIFY'); a.thickness = .022; L.append((p, c))
    return L
def carved(P, p=1.):
    """give her the face she made"""
    o, f = newface(); P.o['head'].hide_render = True; f(p); P.new = o; return f
def follow(P): P.new.matrix_world = P.o['head'].matrix_world
def chisel():
    st, t, p = nodes('steel'); p.inputs['Metallic'].default_value = 1; p.inputs['Base Color'].default_value = (.75, .77, .8, 1); p.inputs['Roughness'].default_value = .22; h = lathe('handle', [(0, .62), (.04, .60), (.055, .50), (.04, .36), (.05, .26), (.03, .24)], [wood((.45, .20, .07), (.22, .08, .03), .3, 1, 'dark')]); b = lathe('blade', [(.028, .25), (.024, .06), (.026, .0), (.0, -.03)], [st], 24, 1., .35); return h, b
def nopuppet(P): [setattr(o, 'hide_render', True) for o in list(P.o.values()) + list(P.strings.values())]
N, step, body = 0, 2, None
if shot == 'dance':      # 0..6 s, one take; the scenery changes behind it
    N = 156; P = Puppet(); light('stage'); floor()
    def body(f): P.pose(**steps(f / 12.)); front((0, -17, 5.5), 50, (-.006, -.081))
elif shot == 'smile':    # close on the painted smile while she dances
    N = 30; P = Puppet(); light('stage')
    def body(f): k = steps(f / 12. + 2); k['head'] = (.05 * sn(f / 12.), .20 * sn(f / 24.), .10 * sn(f / 24.)); P.pose(**k); look((.05, -4.4 + f * .022, 3.95), (.02, 0, 3.80), 62)
elif shot == 'meet':     # she has stepped behind the curtain
    N = 66; P = Puppet(); light('back')
    def body(f): t = f / 24; b = sn(t * .5); P.pose(root=(-1.75, 0, 0), yaw=1.05, lean=(.10 + .06 * ease(t / 1.4), 0, 0), head=(.12 + .22 * ease(t / 1.2), .10 * ease((t - .8) / 1), .18), l_arm=(.15 + .03 * b, .12, 0), r_arm=(.25 + .30 * ease((t - .5) / .8), .12, 0), l_elb=.25, r_elb=.45 + .5 * ease((t - .5) / .8), r_hand=.2, l_leg=(.06, .04, 0), r_leg=(-.05, .04, 0)); front((0, -15, 3.0), 50, (0, -.02))
elif shot == 'ask':      # "Didn't you fall?"
    N = 42; P = Puppet(); light('back')
    def body(f): t = f / 24; P.pose(yaw=.62, head=(.05 + .10 * ease(t / .8), .26 * ease((t - .2) / .9), .16), l_arm=(.15, .14, 0), r_arm=(.2, .14, 0), l_elb=.3, r_elb=.3); look((.75, -4.3 + t * .12, 3.75), (.10, 0, 3.72), 60)
elif shot == 'who':      # "Then who is holding mine?" and she looks up
    N = 42; P = Puppet(); light('up')
    def body(f): t = f / 24; k = ease((t - .55) / .8); P.pose(yaw=.10, head=(-.05 - .50 * k, .06 * k, .05), lean=(-.10 * k, 0, 0), l_arm=(.1, .14, 0), r_arm=(.1, .14, 0), l_elb=.2, r_elb=.2); look((-.5, -4.6 + .2 * t, 3.2 - .3 * k), (0, 0, 3.72 + .10 * k), 56)
elif shot == 'mine':     # her own hands hold the bar
    N = 66; P = Puppet(); light('up'); floor(); d = wood((.50, .26, .10), (.25, .10, .04), .4, 1, 'bar'); B1 = lathe('b1', [(0, .95), (.045, .94), (.045, -.94), (0, -.95)], [d], 20); B2 = lathe('b2', [(0, .55), (.045, .54), (.045, -.54), (0, -.55)], [d], 20)
    def body(f):
        t = f / 24; w = .03 * sn(t * .7); z = 4.72 + w; c = Vector((0, -.62, z)); B1.matrix_world = Matrix.Translation(c) @ Euler((0, pi / 2 + .04 * sn(t * .6), 0)).to_matrix().to_4x4(); B2.matrix_world = Matrix.Translation(c) @ Euler((pi / 2, 0, 0)).to_matrix().to_4x4(); k = ease((t - 1.2) / .9)
        P.pose(head=(-.42 + .52 * k, .05 * sn(t * .5), 0), l_arm=(2.55, .30 + w, 0), r_arm=(2.55, .30 - w, 0), l_elb=.38, r_elb=.38, l_hand=.5, r_hand=.5, bar=dict(head=c + Vector((0, .5, 0)), l_hand=c + Vector((.86, 0, 0)), r_hand=c + Vector((-.86, 0, 0)), l_knee=c + Vector((.30, -.1, 0)), r_knee=c + Vector((-.30, -.1, 0)))); look((0, -9.6 + 3.2 * ease(t / 2.6), 6.3 - 1.9 * ease(t / 2.6)), (0, 0, 3.75 + .25 * (1 - ease(t / 2.6))), 46)
elif shot == 'snip':     # the strings go, one after another
    N = 30; step = 1; P = Puppet(); light('up')
    def body(f):
        t = f / 24; T = dict(l_knee=.10, r_knee=.22, l_hand=.34, r_hand=.46, head=.70); P.pose(yaw=.12, head=(-.10 + .45 * ease((t - .72) / .3), .0, .1), l_arm=(.5 - .4 * ease((t - .34) / .25), .5 - .35 * ease((t - .34) / .25), 0), r_arm=(.5 - .4 * ease((t - .46) / .25), .5 - .35 * ease((t - .46) / .25), 0), l_elb=.5, r_elb=.5)
        for k, a in T.items():
            if t > a:
                o = P.strings[k]; q = t - a; p = P.P[k]; o.matrix_world = Matrix.Translation(p) @ Euler((1.1 * math.sin(q * 26 + a * 40) * math.exp(-q * 4) + 1.2 * cl(q / .4), .8 * math.cos(q * 22 + a * 30) * math.exp(-q * 4), 0)).to_matrix().to_4x4() @ Matrix.Diagonal((1.2, 1.2, .55, 1))
        look((-.6, -6.6, 3.4), (0, 0, 3.55), 50)
elif shot in ('fall', 'whole'):   # she comes apart; later every piece finds its way back
    P = Puppet(); light('up' if shot == 'fall' else 'bench'); floor(); N = 66 if shot == 'fall' else 54; K = [k for k in P.o]; P.pose(yaw=.12, head=(.3, 0, .1), strings=0); M0 = {k: P.o[k].matrix_world.copy() for k in K}; Q = {}
    for k in K: v = np.array([x.co for x in P.o[k].data.vertices]); a = R.uniform(-pi, pi); z = M0[k].translation.z; Q[k] = (Vector((R.normal(0, .75), R.normal(-.35, .55), 0)), Euler((pi / 2 * (1 if R.random() < .5 else -1) if np.ptp(v[:, 2]) > .3 else R.uniform(-2, 2), R.uniform(-.3, .3), a)).to_quaternion(), .07 + .02 * R.random() if 'head' not in k else .19, .05 * (1 - z / 4) + .10 * R.random())
    H = shards(P.o['head'], 16, 7) if shot == 'fall' else None; F_ = carved(P, 0.) if shot == 'whole' else None
    def drop(k, t):
        d, q, r, dl = Q[k]; t = max(0, t - dl); M = M0[k]; p0 = M.translation; T = math.sqrt(max(.01, 2 * (p0.z - r) / 14)); q0 = M.to_quaternion(); q0 = q0 if q0.dot(q) >= 0 else -q0
        if t < T: z = p0.z - 7 * t * t; u = t / T
        else: b = t - T; z = r + abs(math.sin(min(b / .32, 1) * pi)) * .16 * min(1, p0.z / 2) + .05 * abs(math.sin(cl((b - .32) / .2) * pi)); u = 1
        return Matrix.Translation(Vector((p0.x, p0.y, z)) + d * E3(t / (T + .35))) @ q0.slerp(q, u * .92 + .08 * cl((t - T) / .5)).to_matrix().to_4x4()
    if shot == 'fall':
        P.o['head'].hide_render = True; HV = [(Vector(R.normal(0, 1, 3)) * 1.0, Vector(R.normal(0, 7, 3)), .05 + .03 * R.random()) for _ in H]
        def body(f):
            t = f / 24
            for k in K:
                if k != 'head': P.o[k].matrix_world = drop(k, t)
            Mh = M0['head']; T = math.sqrt(2 * 3.5 / 14)
            for (p, c), (v, w, r) in zip(H, HV):
                if t < T + .1: q = max(0, t - .1); p.matrix_world = Matrix.Translation((0, -.45 * q / T, -7 * q * q)) @ Mh @ Matrix.Translation(c)
                else: q = t - T - .1; e = 1 - math.exp(-q * 3.2); g = max(r, .32 + c.z * .5 + abs(v.z) * 1.6 * q - 7 * q * q); land = 1 if g <= r else 0; p.matrix_world = Matrix.Translation(Vector((c.x + v.x * 1.1 * e, -.6 + c.y + v.y * .9 * e, g))) @ Euler([x * min(q, .55) for x in w]).to_matrix().to_4x4()
            [setattr(o, 'hide_render', True) for o in P.strings.values()]; look((.2, -8.2 + 1.3 * ease(t / 2.6), 3.6 - .3 * ease(t / 1.0)), (0, -.3, 2.6 - 2.3 * ease(t / .9)), 46)
    else:
        def body(f):
            t = f / 24; P.pose(yaw=.0, head=(0, 0, 0), strings=0); M1 = {k: P.o[k].matrix_world.copy() for k in K}
            for i, k in enumerate(sorted(K, key=lambda k: M0[k].translation.z)):
                a = .10 + i * .040; u = cl((t - a) / .62); e = u * u * (3 - 2 * u); A_ = drop(k, 9); p = A_.translation.lerp(M1[k].translation, e); s_ = math.sin(u * pi); p += Vector((math.cos(i * 1.9 + u * 5) * .75 * s_, math.sin(i * 1.9 + u * 5) * .5 * s_ - .2 * s_, .35 * s_)); q0, q1 = A_.to_quaternion(), M1[k].to_quaternion(); q0 = q0 if q0.dot(q1) >= 0 else -q0; P.o[k].matrix_world = Matrix.Translation(p) @ q0.slerp(q1, e).to_matrix().to_4x4()
            follow(P); [setattr(o, 'hide_render', True) for o in P.strings.values()]; look((-1.6 + 1.2 * t, -9.4, 1.9 + .5 * t), (0, 0, 1.6 + .5 * ease(t / 2)), 46)
elif shot == 'carve':    # stroke by stroke, with her own hand
    N = 78; P = Puppet(); light('bench'); F_ = carved(P, 0.); h, b = chisel(); CH = [bpy.data.objects.new('c', None)]; SV = []; sh = wood((.95, .74, .42), (.80, .55, .25), .5, .5, 'shaving')
    for i in range(70):
        n = 26; w = R.uniform(.012, .03); tr = R.uniform(1.2, 3.4); r0 = R.uniform(.02, .05); V = []; [V.extend([(r0 * (1 + .35 * k / n) * math.cos(tr * 2 * pi * k / n), -w / 2 + .02 * k / n, r0 * (1 + .35 * k / n) * math.sin(tr * 2 * pi * k / n)), (r0 * (1 + .35 * k / n) * math.cos(tr * 2 * pi * k / n), w / 2 + .02 * k / n, r0 * (1 + .35 * k / n) * math.sin(tr * 2 * pi * k / n))]) for k in range(n)]; SV.append((mesh('sv', V, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n - 1)], [sh]), R.uniform(.0, 3.1), R.normal(0, 1, 3), R.normal(0, 5, 3)))
    hits = [.0, .25, .5, .75, 1., 1.25, 1.5, 1.625, 1.75, 1.875, 2., 2.125, 2.25, 2.375, 2.5, 2.625, 2.75]; TG = [(.10, .30), (-.10, .28), (.12, .12), (-.12, .10), (.03, -.02), (-.03, -.08), (.10, -.10), (-.10, -.12), (0, -.17), (.06, -.18), (-.06, -.17), (0, -.25), (.12, .02), (-.12, .0), (.05, .2), (-.05, .2), (0, -.05)]
    def body(f):
        t = f / 24; j = max(i for i, x in enumerate(hits) if x <= t + 1e-6); q = t - hits[j]; n = hits[j + 1] if j + 1 < len(hits) else hits[j] + .25; u = cl(q / (n - hits[j])); F_(cl((j + min(1, q / .08)) / len(hits))); a = TG[j]; c = TG[min(j + 1, len(TG) - 1)]; g = ease((u - .35) / .6); tx, tz = a[0] + (c[0] - a[0]) * g, a[1] + (c[1] - a[1]) * g; back = .05 * math.sin(pi * u) - .035 * math.exp(-q * 30)
        P.pose(head=(.02 - .05 * math.exp(-q * 14), .05 * sn(t * .3), .10 - .20 * t / 3.2), l_arm=(.1, .2, 0), r_arm=(1.75, .42, 0), r_elb=1.55, l_elb=.2, strings=0); follow(P); H_ = P.new.matrix_world; tip = H_ @ Vector((tx, -.215 - back, tz)); d = Vector((-.55, -1.0, .30)).normalized(); M = Matrix.Translation(tip) @ d.to_track_quat('Z', 'X').to_matrix().to_4x4() @ Matrix.Scale(.62, 4); h.matrix_world = M; b.matrix_world = M
        [setattr(o, 'hide_render', True) for o in P.strings.values()]; hd = tip + d * .30
        for k in ('r_hand', 'r_wri', 'r_fa', 'r_elb', 'r_ua'): P.o[k].hide_render = False
        o = P.o; o['r_hand'].matrix_world = Matrix.Translation(hd + Vector((-.02, .0, .10))) @ Euler((.9, .5, .3)).to_matrix().to_4x4(); w_ = o['r_hand'].matrix_world.translation; sp_ = P.o['r_sho'].matrix_world.translation; el = (w_ + sp_) / 2 + Vector((-.36, -.20, -.34)); o['r_wri'].matrix_world = Matrix.Translation(w_); o['r_elb'].matrix_world = Matrix.Translation(el); o['r_ua'].matrix_world = Matrix.Translation(sp_) @ (sp_ - el).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, (sp_ - el).length / P.U, 1)); o['r_fa'].matrix_world = Matrix.Translation(el) @ (el - w_).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, (el - w_).length / P.FA, 1))
        for o_, t0, v, w in SV:
            q = t - t0; o_.hide_render = q < 0 or q > 1.1
            if not o_.hide_render: k = TG[min(range(len(hits)), key=lambda i: abs(hits[i] - t0))]; p = H_ @ Vector((k[0], -.23, k[1])); o_.matrix_world = Matrix.Translation(p + Vector((v[0] * .55 * q, -.35 * abs(v[1]) * q - .1 * q, .75 * abs(v[2]) * q - 1.5 * q * q))) @ Euler([x * q for x in w]).to_matrix().to_4x4()
        look((.18 - .1 * t, -3.5 + .16 * t, 3.86), (-.03, 0, 3.80), 62)
elif shot == 'eyes':     # the new face looks at us
    N = 42; P = Puppet(); light('bench'); F_ = carved(P, 1.)
    def body(f): t = f / 24; P.pose(head=(.26 - .26 * ease(t / .8), 0, -.20 + .20 * ease(t / .9)), strings=0); follow(P); [setattr(o, 'hide_render', True) for o in P.strings.values()]; look((0, -2.75 + .32 * t, 3.84), (0, 0, 3.83), 66)
elif shot == 'walk':     # off the stage, towards us, out of the frame
    N = 66; P = Puppet(vest=(.80, .60, .37)); light('stage'); floor(); lamp((0, -14, 6), (1, .75, .45), 700, 3, (0, -6, 3)); F_ = carved(P, 1.)
    def body(f): t = f / 24; q = t * 1.0; L, R_ = sn(q), sn(q + .5); y = -t * 4.3; P.pose(root=(.04 * sn(q), y, .03 * abs(sn(q))), lean=(.05, 0, 0), twist=.12 * L, head=(-.03, 0, -.08 * L), l_arm=(-.42 * L, .10, 0), r_arm=(-.42 * R_, .10, 0), l_elb=.25 + .15 * up(q + .5), r_elb=.25 + .15 * up(q), l_leg=(.50 * L, .03, 0), r_leg=(.50 * R_, .03, 0), l_knee=.08 + .75 * up(q + .25), r_knee=.08 + .75 * up(q + .75), strings=0); follow(P); [setattr(o, 'hide_render', True) for o in P.strings.values()]; front((0, -17, 4.4), 50, (-.006, -.06))
elif shot == 'free':     # small, outside, in the wind
    N = 24; P = Puppet(vest=(.80, .60, .37)); light('dawn'); F_ = carved(P, 1.)
    def body(f): t = f / 24; P.pose(yaw=pi * .80, lean=(-.03 + .02 * sn(t), .0, 0), head=(-.08 + .03 * sn(t), 0, .12), l_arm=(.10 + .04 * sn(t), .16, 0), r_arm=(.12 - .04 * sn(t), .16, 0), l_elb=.2, r_elb=.2, strings=0); follow(P); [setattr(o, 'hide_render', True) for o in P.strings.values()]; front((0, -14, 2.6), 60, (0, 0))
elif shot == 'title':    # cut from the same birch
    N = 84; light('bench'); lamp((0, -8, 7), (1, .8, .55), 260, 3, (0, 0, 4)); f1 = bpy.data.fonts.load(HERE + '/../comp/fonts/Cinzel-900.ttf'); wd = wood((.86, .66, .40), (.62, .40, .19), .4, 1.3, 'letters'); LT = []
    def line(txt, size, z, t0, st, track=.08, depth=.10):
        x = 0; L = []
        for ch in txt:
            if ch == ' ': x += size * .3; continue
            c_ = bpy.data.curves.new(ch, 'FONT'); c_.font = f1; c_.size = size; c_.body = ch; c_.extrude = depth; c_.bevel_depth = size * .018; c_.bevel_resolution = 2; o = bpy.data.objects.new(ch, c_); s.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v = np.array([q.co for q in me.vertices]); lo, hi = v.min(0), v.max(0); mid = (lo + hi) / 2; me.transform(Matrix.Translation(-Vector(mid))); me.transform(Euler((pi / 2, 0, 0)).to_matrix().to_4x4()); me.materials.clear(); me.materials.append(wd); me.shade_smooth(); me.set_sharp_from_angle(angle=.6); o = bpy.data.objects.new(ch, me); s.collection.objects.link(o); L.append((o, x + (hi[0] - lo[0]) / 2, z + mid[1])); x += hi[0] - lo[0] + size * track
        x -= size * track; [LT.append((o, a - x / 2, b, t0 + i * st, R.normal(0, 1, 3))) for i, (o, a, b) in enumerate(L)]
    line('LAW', .62, 5.35, .0, .05, .16); line('25', 2.55, 3.30, .22, .12, .02, .20); line('RE-CREATE', .60, 2.35, .62, .035); line('YOURSELF', .60, 1.62, .90, .035)
    def body(f):
        t = f / 24
        for o, x, z, a, v in LT: u = E3((t - a) / .55); o.hide_render = t < a; o.matrix_world = Matrix.Translation((x + v[0] * .8 * (1 - u), -2.6 * (1 - u) * abs(v[1]) - .03 * sn(t * .4 + x), z + 1.4 * v[2] * (1 - u))) @ Euler((2.4 * v[1] * (1 - u) + .03 * sn(t * .5 + x), 2.0 * v[0] * (1 - u), 1.6 * v[2] * (1 - u))).to_matrix().to_4x4()
        look((-.7 + .4 * t, -11.2 + .22 * t, 3.4), (0, 0, 3.72), 50)
elif shot == 'cover':    # half the painted smile still on, half already off: the face under it is her own
    N = 1; P = Puppet(); light('bench'); lamp((-3.2, -4.5, 4.6), (1, .92, .84), 90, 1.2, (0, 0, 3.8)); lamp((2.6, 2.2, 4.6), (1, .60, .22), 300, .8, (0, 0, 3.8)); lamp((2.4, -3.6, 3.9), (1, .74, .46), 85, .7, (.05, 0, 3.8)); F_ = carved(P, 1.); SH_ = shards(P.o['head'], 120, 11)
    def body(f):
        P.pose(head=(.02, 0, .04), l_arm=(0, .16, 0), r_arm=(0, .16, 0)); follow(P); H_ = P.o['head'].matrix_world; g = np.random.default_rng(6); [setattr(o, 'hide_render', True) for k_, o in P.strings.items() if k_ != 'head']
        for o, c in SH_:
            v = g.normal(0, 1, 3); e = c.x + .004 + .018 * math.sin(c.z * 23) + (.09 if -.115 < c.z < .035 and c.x > -.062 and c.y < 0 else 0); q = max(0., c.x + .06) / .24; o.modifiers['t'].thickness = .012
            if e < 0: o.matrix_world = H_ @ Matrix.Translation(c * 1.0) @ Matrix.Scale(1.05, 4) @ Matrix.Translation(c * .05)
            elif c.y > .04: o.hide_render = True
            else: o.matrix_world = H_ @ Matrix.Translation(c + Vector((.20 + .26 * q + .06 * v[0], -.10 - .22 * q, .10 * v[1] + c.z * .55 + .05))) @ Euler([x * (.5 + 1.1 * q) for x in v]).to_matrix().to_4x4() @ Matrix.Scale(.85, 4)
        look((0, -2.62, 3.80), (0, 0, 3.74), 66)
s.render.engine = 'CYCLES'; c = s.cycles; c.samples = 16; c.use_denoising = True; c.max_bounces = 5; c.device = 'CPU'; r = s.render; r.film_transparent = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('TH', 4)); r.use_persistent_data = True; s.view_settings.view_transform = 'Standard'; r.image_settings.color_mode = 'RGBA'; r.image_settings.compression = 20
F = only or list(range(0, N, step))[part::parts]
for f in F:
    p = f'{out}/{shot}/{f:03d}.png'
    if os.path.exists(p): continue
    body(f); r.filepath = p; bpy.ops.render.render(write_still=True)
print(shot, 'done', len(F))
