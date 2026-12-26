"""The puppet: turned birch, ball joints, a painted porcelain mask, strings. Measured from art/young.jpg. Other scripts import it.
P = Puppet(); P.pose(root=(x,y,z), yaw=.., head=(rx,ry,rz), l_arm=(..)...); z is up, the puppet faces -y. One unit is a quarter of its height."""
import bpy, math, os, cv2, numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); ART = HERE + '/../art/'
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; return m, t, t.nodes['Principled BSDF']
def wood(a=(.80, .60, .37), b=(.60, .39, .19), rough=.42, grain=1., name='birch'):
    m, t, p = nodes(name); N = t.nodes.new; L = t.links.new; g = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 9, .9); L(g.outputs['Object'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.4; n.inputs['Detail'].default_value = 9; n.inputs['Distortion'].default_value = .7; L(mp.outputs[0], n.inputs['Vector'])
    r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[1].position = .64; r.color_ramp.elements[0].color = (*b, 1); r.color_ramp.elements[1].color = (*a, 1); L(n.outputs[0], r.inputs[0]); L(r.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough; p.inputs['Coat Weight'].default_value = .18; p.inputs['Coat Roughness'].default_value = .3; u = N('ShaderNodeBump'); u.inputs['Strength'].default_value = .22 * grain; u.inputs['Distance'].default_value = .01; L(n.outputs[0], u.inputs['Height']); L(u.outputs[0], p.inputs['Normal']); return m
def vest_(col):
    """wood with a painted waistcoat: a clean V at the neck, arms cut out at the shoulder"""
    m = wood(name='chest'); t = m.node_tree; p = t.nodes['Principled BSDF']; N = t.nodes.new; L = t.links.new; g = N('ShaderNodeTexCoord'); x = N('ShaderNodeSeparateXYZ'); L(g.outputs['Object'], x.inputs[0])
    def M(op, a, b, c=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = c
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            elif v is not None: L(v, n.inputs[i])
        return n.outputs[0]
    ax = M('ABSOLUTE', x.outputs[0], None); v = M('MULTIPLY', M('SUBTRACT', ax, M('MULTIPLY', M('SUBTRACT', x.outputs[2], .20), .62)), 160, True); back = M('GREATER_THAN', x.outputs[1], .02); v = M('MAXIMUM', v, back); top = M('MULTIPLY', M('SUBTRACT', .470, x.outputs[2]), 160, True); bot = M('MULTIPLY', M('SUBTRACT', x.outputs[2], .045), 160, True); f = M('MULTIPLY', M('MULTIPLY', v, top), bot); old = p.inputs['Base Color'].links[0].from_socket; q = N('ShaderNodeMix'); q.data_type = 'RGBA'; L(f, q.inputs[0]); L(old, q.inputs[6]); q.inputs[7].default_value = (*col, 1); L(q.outputs[2], p.inputs['Base Color']); return m
def paint(col, rough=.35, name='paint'): m, t, p = nodes(name); p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Coat Weight'].default_value = .5; p.inputs['Coat Roughness'].default_value = .15; return m
def mesh(name, V, F, mats, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); [me.materials.append(m) for m in mats]
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def lathe(name, prof, mats, n=40, sx=1., sy=1.):
    """prof: (radius, z) from top to bottom"""
    P = []; prof = np.array(prof, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]; q = np.linspace(0, d[-1], max(24, len(prof) * 6)); R = np.interp(q, d, prof[:, 0]); Z = np.interp(q, d, prof[:, 1]); k = np.array([.25, .5, .25]); R[1:-1] = np.convolve(R, k, 'same')[1:-1]
    for r, z in zip(R, Z): P += [(r * sx * math.cos(2 * math.pi * i / n), r * sy * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(R) - 1) for i in range(n)]; return mesh(name, P, F, mats)
def head(name, tex, mats=None, w=.185, h=.31, relief=.10):
    """an egg whose front takes its shape and its paint from a picture of the face"""
    im = cv2.imread(tex); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype('f4') / 255; H, W = g.shape; n, m = 120, 150; V = []; UV = []
    for j in range(m + 1):
        a = math.pi * j / m
        for i in range(n):
            b = 2 * math.pi * i / n; z = math.cos(a); chin = 1 - .30 * max(0, -z) ** 1.4; x = math.sin(a) * math.cos(b) * chin; y = math.sin(a) * math.sin(b); f = max(0, -y); X, Z = x * w, z * h; d = 0
            nose = math.exp(-(x / .13) ** 2) * (math.exp(-((z + .10) / .13) ** 2) * 1. + .55 * math.exp(-((z - .12) / .20) ** 2)); brow = math.exp(-((abs(x) - .38) / .26) ** 2) * math.exp(-((z - .30) / .09) ** 2) * .28; eye = -math.exp(-((abs(x) - .40) / .20) ** 2) * math.exp(-((z - .12) / .11) ** 2) * .34; ck = math.exp(-((abs(x) - .52) / .22) ** 2) * math.exp(-((z + .20) / .2) ** 2) * .22; lip = math.exp(-(x / .34) ** 2) * math.exp(-((z + .46) / .07) ** 2) * .22
            if f > 0: d = (nose + brow + eye + ck + lip) * relief * min(1, f * 1.6)
            V.append((X, y * w * 1.08 - d, Z)); UV.append((.5 + x * .5 * .93, .5 + z * .5 * .985))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; mt, t, p = nodes(name + '_paint'); N = t.nodes.new; L = t.links.new; q = N('ShaderNodeTexImage'); q.image = bpy.data.images.load(tex); L(q.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .28; p.inputs['Coat Weight'].default_value = .6; p.inputs['Coat Roughness'].default_value = .12; bk = paint((.86, .84, .80), .28, name + '_white')
    o = mesh(name, V, F, [bk, mt]); u = o.data.uv_layers.new(name='u'); vi = np.zeros(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); u.data.foreach_set('uv', np.array(UV, 'f4')[vi].ravel())
    for f in o.data.polygons: c = np.mean([V[k] for k in f.vertices], axis=0); f.material_index = 1 if c[1] < -.012 else 0
    return o
def newface(name='face', w=.185, h=.31, relief=.125):
    """the face she carves herself: a blank egg of wood that turns, stroke by stroke, into art/face_tex.png. Returns object, set(p) with p from 0 to 1"""
    n, m = 140, 180; V0 = []; V1 = []; UV = []; G = lambda a, b: math.exp(-(a / b) ** 2)
    for j in range(m + 1):
        a = math.pi * j / m
        for i in range(n):
            b = 2 * math.pi * i / n; z = math.cos(a); chin = 1 - .20 * max(0, -z) ** 1.6; x = math.sin(a) * math.cos(b) * chin; y = math.sin(a) * math.sin(b); f = max(0, -y); ax = abs(x)
            nose = G(x, .10 + .06 * max(0, min(1, (.2 - z) / .5))) * max(0, min(1, (.36 - z) / .62)) * (1 if z > -.36 else G(z + .36, .055)); brow = G(ax - .50, .34) * G(z - .33, .10) * .34 + G(x, .3) * G(z - .36, .12) * .16; eye = -G(ax - .55, .22) * G(z - .11, .12) * .36 + G(ax - .56, .13) * G(z - .10, .055) * .20; ck = G(ax - .60, .22) * G(z + .16, .20) * .20; lip = G(x, .32) * (G(z + .485, .035) + .9 * G(z + .575, .04)) * .20 - G(x, .34) * G(z + .53, .016) * .12; ch = G(x, .3) * G(z + .84, .12) * .16
            d = (nose + brow + eye + ck + lip + ch) * relief * min(1, f * 1.7); V0.append((x * w * .97, y * w * 1.02, z * h * .98)); V1.append((x * w, y * w * 1.06 - d, z * h)); UV.append((.5 + x * .478, 1 - max(4, min(2040, 957 - z * 1010)) / 2048))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; mt = wood((.86, .70, .47), (.70, .50, .28), .5, 1.4, 'blank'); t = mt.node_tree; p = t.nodes['Principled BSDF']; N = t.nodes.new; L = t.links.new; q = N('ShaderNodeTexImage'); q.image = bpy.data.images.load(ART + 'face_tex.png'); at = N('ShaderNodeAttribute'); at.attribute_name = 'cut'; old = p.inputs['Base Color'].links[0].from_socket; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(at.outputs['Fac'], mx.inputs[0]); L(old, mx.inputs[6]); L(q.outputs[0], mx.inputs[7]); L(mx.outputs[2], p.inputs['Base Color'])
    o = mesh(name, V0, F, [mt]); u = o.data.uv_layers.new(name='u'); vi = np.zeros(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); u.data.foreach_set('uv', np.array(UV, 'f4')[vi].ravel()); A0, A1 = np.array(V0, 'f4'), np.array(V1, 'f4'); at_ = o.data.attributes.new('cut', 'FLOAT', 'POINT'); rr = np.random.default_rng(4); C = rr.uniform(-1, 1, (90, 2)) * [.9, .95]; C = C[np.argsort(-C[:, 1] + rr.normal(0, .35, 90))]; nx, nz = A1[:, 0] / w, A1[:, 2] / h; own = np.argmin((nx[:, None] - C[:, 0]) ** 2 + (nz[:, None] * 1.3 - C[:, 1] * 1.3) ** 2, axis=1) / 90.; fr = np.clip(-A1[:, 1] / w * 3, 0, 1)
    def set_(p):
        k = np.clip((p * 1.12 - own) / .12, 0, 1); o.data.vertices.foreach_set('co', (A0 + (A1 - A0) * k[:, None]).ravel()); at_.data.foreach_set('value', (k * fr).astype('f4')); o.data.update()
    set_(0.); return o, set_
LIMB = lambda L, a, b, c: [(.0, .02), (a * .7, .0), (a, -.05), (b, -L * .45), (c, -L + .04), (c * .7, -L), (0, -L - .01)]
class Puppet:
    J = dict(neck=(0, 0, 3.40), sho=(.262, 0, 3.27), waist=(0, 0, 2.90), hip=(.165, 0, 2.42)); U, FA, TH, SH = .60, .56, 1.02, 1.32
    def __init__(s, face=ART + 'mask.png', w=None, vest=(.34, .012, .018)):
        w = w or wood(); red = vest_(vest); s.w = w; O = s.o = {}
        O['chest'] = lathe('chest', [(0, .52), (.10, .50), (.235, .42), (.255, .30), (.19, .10), (.10, .0), (0, -.01)], [red], sy=.62); O['waist'] = lathe('waist', [(0, .10), (.085, .07), (.105, 0), (.085, -.07), (0, -.10)], [w]); O['pelvis'] = lathe('pelvis', [(0, .02), (.11, .0), (.155, -.10), (.165, -.28), (.13, -.40), (0, -.42)], [w], sy=.72)
        O['neck'] = lathe('neck', [(0, .17), (.05, .16), (.066, .08), (.05, 0), (0, -.01)], [w]); O['head'] = head('head', face)
        for a in 'lr':
            O[a + '_ua'] = lathe(a + '_ua', LIMB(s.U, .058, .052, .062), [w]); O[a + '_fa'] = lathe(a + '_fa', LIMB(s.FA, .058, .056, .036), [w]); O[a + '_hand'] = lathe(a + '_hand', [(0, .02), (.032, .0), (.056, -.08), (.05, -.18), (.022, -.29), (0, -.33)], [w], sy=.45); O[a + '_th'] = lathe(a + '_th', LIMB(s.TH, .062, .072, .058), [w]); O[a + '_sh'] = lathe(a + '_sh', LIMB(s.SH, .060, .064, .036), [w]); f = O[a + '_foot'] = lathe(a + '_foot', [(0, .02), (.07, .0), (.085, -.16), (.07, -.32), (0, -.40)], [w], sy=.62)
            for b, r in (('sho', .072), ('elb', .050), ('wri', .036), ('hip', .078), ('kne', .064), ('ank', .042)): O[a + '_' + b] = lathe(a + '_' + b, [(r * math.sin(math.pi * i / 14), r * math.cos(math.pi * i / 14)) for i in range(15)], [w], 28)
        m, t, p = nodes('string'); p.inputs['Base Color'].default_value = (.62, .56, .46, 1); p.inputs['Roughness'].default_value = .8; s.strings = {}
        for k in ('head', 'l_hand', 'r_hand', 'l_knee', 'r_knee'): s.strings[k] = lathe('str_' + k, [(.0065, 1.), (.0065, 0.)], [m], 8)
    def pose(s, root=(0, 0, 0), yaw=0., lean=(0, 0, 0), twist=0., head=(0, 0, 0), l_arm=(0, .12, 0), r_arm=(0, .12, 0), l_elb=.15, r_elb=.15, l_leg=(0, .03, 0), r_leg=(0, .03, 0), l_knee=.05, r_knee=.05, l_hand=0., r_hand=0., l_foot=0., r_foot=0., top=26., bar=None, strings=1.):
        """angles in radians. arm/leg = (forward, out, turn); elbow bends forward, knee backward"""
        O = s.o; E = lambda *a: Euler(a).to_matrix().to_4x4(); T = Matrix.Translation; B = T(root) @ E(0, 0, yaw); W = {}; hz = s.J['waist'][2]; pel = B @ T((0, 0, hz)) @ E(*[-.35 * x for x in lean]) @ T((0, 0, -hz)); up = B @ T((0, 0, hz)) @ E(*lean) @ E(0, 0, twist) @ T((0, 0, -hz))
        W['pelvis'] = pel @ T((0, 0, 2.84)); W['waist'] = B @ T((0, 0, 2.90)); W['chest'] = up @ T((0, 0, 2.95)); W['neck'] = up @ T((0, 0, 3.40)); W['head'] = up @ T((0, 0, 3.52)) @ E(*head) @ T((0, -.01, .30)); P = {'head': W['head'] @ Vector((0, 0, .30))}
        for a, q, (f, o, tw), el, hd, (lf, lo, lt), kn, ft in (('l', 1, l_arm, l_elb, l_hand, l_leg, l_knee, l_foot), ('r', -1, r_arm, r_elb, r_hand, r_leg, r_knee, r_foot)):
            x, _, z = s.J['sho']; M = up @ T((q * x, 0, z)); W[a + '_sho'] = M; M = M @ E(-f, 0, 0) @ E(0, -q * o, 0) @ E(0, 0, q * tw); W[a + '_ua'] = M; M = M @ T((0, 0, -s.U)); W[a + '_elb'] = M; M = M @ E(-el, 0, 0); W[a + '_fa'] = M; M = M @ T((0, 0, -s.FA)); W[a + '_wri'] = M; W[a + '_hand'] = M @ E(-hd, 0, 0); P[a + '_hand'] = W[a + '_hand'] @ Vector((0, -.02, -.10))
            x, _, z = s.J['hip']; M = pel @ T((q * x, 0, z)); W[a + '_hip'] = M; M = M @ E(-lf, 0, 0) @ E(0, -q * lo, 0) @ E(0, 0, q * lt); W[a + '_th'] = M; M = M @ T((0, 0, -s.TH)); W[a + '_kne'] = M; P[a + '_knee'] = M @ Vector((0, -.085, .03)); M = M @ E(kn, 0, 0); W[a + '_sh'] = M; M = M @ T((0, 0, -s.SH)); W[a + '_ank'] = M; W[a + '_foot'] = M @ E(math.pi / 2 * -1 + ft + .06, 0, 0) @ T((0, .02, .08))
        for k, m in W.items(): O[k].matrix_world = m
        for k, o in s.strings.items():
            o.hide_render = strings <= 0; p = P[k]; b = Vector(bar[k]) if bar and k in bar else Vector((p.x * .55 + root[0] * .45, p.y * .5 + root[1] * .5 - (.42 if 'knee' in k else .02), top)); d = b - p; o.matrix_world = T(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length * strings, 1))
        s.P = P; return P
