#include "lib.jsx"
// Teaser, 11.42 s: whose hands? we climb the strings, and it is cut before we see
var CL = "/tmp/claude-0/s/007198221918/scratchpad/law/tease/c/", FR = 1 / 24, N = 274, LEN = N * FR, M = comp("TEASE", LEN);
function shot(n, a, b, s0, s1, py) { var l = M.layers.add(app.project.importFile(new ImportOptions(new File(CL + n + ".mp4")))); l.name = n; l.motionBlur = true; l.startTime = (a - 8) * FR; T(l, PN.a).setValue([540, py]); T(l, PN.p).setValue([540, py]); K(T(l, PN.s), [[a * FR, [s0, s0]], [b * FR, [s1, s1]]], 15); l.inPoint = a * FR; l.outPoint = b * FR; return l; }
var a = shot("A", 0, 45, 108, 122, 1000), b = shot("B", 39, 165, 102, 104, 900), c = shot("C", 165, 190, 112, 122, 800), d = shot("D", 190, N, 100, 100, 960);
K(T(a, PN.p), [[39 * FR, [540, 1000]], [45 * FR, [540, 1000 - H]]], 74); K(T(b, PN.p), [[39 * FR, [540, 900 + H]], [45 * FR, [540, 900]]], 74);
var r = fx(b, "CC Radial Fast Blur", {}); r.property(1).setValue([540, 260]); K(r.property(2), [[154 * FR, 0], [165 * FR, 55]], 60);
solid(M, [0, 0, 0], { mb: false, name: "cut", "in": 187 * FR, out: 191 * FR });
