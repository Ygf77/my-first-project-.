"""Shared Blender set-up: chain links, one material that packs shape data into colour, camera and render settings."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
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
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.pixel_filter_type = 'BOX'; sc.cycles.filter_width = .01
sc.render.resolution_x, sc.render.resolution_y = 2880, 1620; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.render.use_persistent_data = True
def finish():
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
