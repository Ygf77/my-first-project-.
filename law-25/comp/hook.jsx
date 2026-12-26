#include "lib.jsx"
// The first 2.75 s: she carves; "role" throws the painted smile at us; she carves on, and it goes dark before the face is done.
var CL = "/tmp/claude-0/s/007198221918/scratchpad/law/hook/c/", FR = 1 / 24, LEN = 66 * FR, M = comp("HOOK", LEN);
function shot(n, a, b, px, py, s0, s1, whipIn, whipOut) {
  var l = M.layers.add(app.project.importFile(new ImportOptions(new File(CL + n + ".mp4")))), t0 = a * FR, t1 = b * FR; l.name = n; l.motionBlur = true; l.startTime = t0 - 8 * FR;
  T(l, PN.a).setValue([px, py]);
  var P = [[Math.max(0, t0), [540, 900]], [t1, [540, 900]]], h = 3 * FR;
  if (whipIn) P = [[t0 - h, [540 + whipIn * W, 900]], [t0 + h, [540, 900]]];
  if (whipOut) { if (!whipIn) P = []; P.push([t1 - h, [540, 900]], [t1 + h, [540 - whipOut * W, 900]]); }
  K(T(l, PN.p), P, 74); K(T(l, PN.s), [[t0, [s0, s0]], [t1, [s1, s1]]], 10);
  l.inPoint = Math.max(0, t0 - (whipIn ? h : 0)); l.outPoint = Math.min(LEN, t1 + (whipOut ? h : 0)); return l;
}
shot("A", 0, 30, 540, 900, 112, 121, 0, 1);
shot("B", 30, 42, 540, 860, 150, 164, 1, -1);
var c = shot("C", 42, 66, 540, 900, 118, 134, -1, 0);
var rb = fx(c, "CC Radial Fast Blur", {}); rb.property(1).setValue([540, 900]); K(rb.property(2), [[58 * FR, 0], [65 * FR, 60]], 60);
function pulse(t, col, op, d) { solid(M, col, { o: [[t, op], [t + d, 0]], blend: "SCREEN", "in": t, out: t + d + FR, e: 30, mb: false, name: "pulse" }); }
pulse(30 * FR, [1, .9, .7], 34, .25); pulse(52 * FR, [1, .85, .55], 14, .3);
solid(M, [0, 0, 0], { o: [[59 * FR, 0], [65 * FR, 100]], mb: false, name: "dark", "in": 59 * FR, out: LEN });
