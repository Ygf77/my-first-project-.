"""Chain links fly up out of the fire and lock into a spiral staircase. stairs3d.py OUT f0 f1"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from kit3d import *
out, f0, f1 = sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1]); NF = 54; N = 46; RAD = 3.1; RISE = .36; TURN = 2 * math.pi / 15
me = link(); L = [obj(me, 1 + i % 2) for i in range(N)]; hot = [obj(me, 6) for _ in range(N)]
fall = [obj(me, 1 + i % 2) for i in range(16)]; finish()
big = [(Vector((math.cos(a) * r, math.sin(a) * r, 0)), k) for k, (a, r) in enumerate((R.uniform(0, 6.28), R.uniform(17, 26)) for _ in range(16))]
seed = [(Vector((R.uniform(-4, 4), R.uniform(-4, 4), R.uniform(-9, -5))), Vector(R.normal(0, 1, 3)).normalized(), R.uniform(6, 11)) for _ in range(N)]
for f in range(max(0, f0), min(NF, f1)):
    t = f / 24
    for i in range(N):
        a = i * TURN; pos = Vector((RAD * math.cos(a), RAD * math.sin(a), i * RISE)); lock = .10 + i * .038; u = min(1, max(0, (t - lock + .42) / .42)); e = u ** 2.2
        p0, ax, spin = seed[i]; start = pos + p0; mid = pos * .4 + Vector((0, 0, pos.z * .6 - 2)); p = start * (1 - e) ** 2 + mid * 2 * e * (1 - e) + pos * e ** 2
        # flat step: the long side points out from the middle
        rot = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(math.pi / 2, 3, 'X'); q = (rot @ Matrix.Rotation(spin * (1 - e), 3, ax)).to_quaternion()
        glow = u < 1 or t - lock < .16
        for o, on in ((L[i], not glow), (hot[i], glow)): o.hide_render = not on or u <= 0; o.location = p; o.rotation_quaternion = q; o.scale = (2.0, 1.15, 1.75)
        if 0 < t - lock < .16: hot[i].scale = tuple(v * (1 + .22 * (1 - (t - lock) / .16)) for v in (2.0, 1.15, 1.75))
    for (p, k), o in zip(big, fall): o.location = p + Vector((0, 0, (k * 1.37) % 1 * 26 - 5)); o.rotation_quaternion = (Matrix.Rotation(k, 3, 'Z') @ Matrix.Rotation(math.pi / 2, 3, 'Y')).to_quaternion(); o.scale = (4.2,) * 3
    u = f / (NF - 1); e = u * u * (3 - 2 * u); a = -2.3 + 2.5 * e; top = min(N, max(0, (t - .10) / .038)) * RISE    # stand outside, rise with the newest step
    look = .8 + max(0, top * .72 - .6) * (.35 + .65 * e); r = 12.5 + 2.2 * math.sin(e * math.pi)
    cam.location = (r * math.cos(a), r * math.sin(a), look + 5.2 - 7.5 * e); tg = Vector((0, 0, look + 1.2 * e))
    cam.rotation_euler = ((tg - cam.location).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(math.radians(-9 + 16 * e), 3, 'Z')).to_euler(); cam.data.lens = 27
    sc.render.filepath = f'{out}/{f:03d}.exr'; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
