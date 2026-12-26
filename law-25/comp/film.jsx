#include "lib.jsx"
#include "cuts.jsx"
// LAW 25: the edit. The camera is on strings too, until she cuts them.
var FR = 1 / 24, LEN = CUT[CUT.length - 1] * FR, N = CUT.length - 1, i, CX = 540, CY = 960;
var J = { 1: ["zoom", 7, 540, 1160], 2: ["whip", 5, 1, 0], 3: ["whip", 5, -1, 0], 4: ["push", 0], 5: ["zoom", 5, 540, 1090], 6: ["whip", 6, 1, 0], 7: ["hard", 0], 8: ["hard", 0], 9: ["hard", 0], 10: ["fade", 8], 11: ["fade", 7], 12: ["hard", 0], 13: ["whip", 5, 0, -1], 14: ["whip", 5, 0, -1],
  15: ["whip", 6, 0, 1], 16: ["push", 0], 17: ["whip", 3, 0, 1], 18: ["fade", 8], 19: ["zoom", 5, 540, 900], 20: ["zoom", 5, 540, 620], 21: ["push", 0], 22: ["zoom", 5, 540, 820], 23: ["zoom", 5, 540, 900], 24: ["whip", 3, 1, 0], 25: ["whip", 3, 0, 1], 26: ["whip", 3, -1, 0], 27: ["push", 0], 28: ["zoom", 8, 560, 1160], 29: ["fade", 12] };
function lin(pr, ks, e) { K(pr, ks, e === undefined ? 74 : e); }
var Wc = comp("WORLD", LEN);
for (i = 0; i < N; i++) {
  var l = Wc.layers.add(app.project.importFile(new ImportOptions(new File(CLIPS + (i < 10 ? "0" : "") + i + ".mp4")))), c0 = CUT[i] * FR, c1 = CUT[i + 1] * FR, a = J[i], b = J[i + 1], P = [], S = [], O = [], B = [], pv = [CX, CY]; l.name = "shot " + i; l.motionBlur = true; l.startTime = c0 - 8 * FR; var t0 = c0, t1 = c1;
  if (a && a[1]) { var h = a[1] * FR; t0 = c0 - h;
    if (a[0] == "whip") P.push([c0 - h, [CX + a[2] * W, CY + a[3] * H]], [c0 + h, [CX, CY]]);
    if (a[0] == "zoom") { S.push([c0 - h, [150, 150]], [c0 + h, [100, 100]]); O.push([c0 - h * .45, 0], [c0 + h * .15, 100]); B.push([c0 - h, 40], [c0 + h, 0]); }
    if (a[0] == "fade") O.push([c0 - h, 0], [c0 + h * .6, 100]);
  } else if (a && a[0] == "push") S.push([c0, [109, 109]], [c0 + 9 * FR, [100, 100]]);
  if (b && b[1]) { var g = Math.min(8, b[1]) * FR; t1 = c1 + g;
    if (b[0] == "whip") P.push([c1 - g, [CX, CY]], [c1 + g, [CX - b[2] * W, CY - b[3] * H]]);
    if (b[0] == "zoom") { S.push([c1 - g, [100, 100]], [c1 + g, [230, 230]]); B.push([c1 - g, 0], [c1 + g, 46]); pv = [b[2], b[3]]; P.push([c1 - g, [CX, CY]], [c1 + g, [CX - (b[2] - CX) * 1.26, CY - (b[3] - CY) * 1.26]]); } }
  if (P.length) lin(T(l, PN.p), P); if (S.length) lin(T(l, PN.s), S, (a && !a[1]) && !(b && b[1]) ? 40 : 74); if (O.length) K(T(l, PN.o), O, 20);
  if (B.length) { var rb = fx(l, "CC Radial Fast Blur", {}); rb.property(1).setValue(pv); K(rb.property(2), B, 60); }
  l.inPoint = Math.max(0, t0); l.outPoint = Math.min(LEN, t1);
}
// ---- the camera hangs from strings (it sways) up to the cut; after that it stands on its own feet
var M = comp("FILM", LEN), w = M.layers.add(Wc); w.motionBlur = false; w.threeDLayer = true;
var HX = "var H=" + HITS + ",x=0,y=0,z=0,i,d,a;for(i=0;i<H.length;i++){d=time-H[i][0];if(d>=0&&d<1.3){a=H[i][1]*Math.exp(-d*5.5);x+=a*Math.sin(d*61+i);y+=a*Math.cos(d*53+i*2);z+=a*Math.sin(d*37+i)*.025;}}var s=time<30?1:Math.max(.25,1-(time-30)*1.5);";
T(w, PN.p).expression = HX + "[540+x+s*Math.sin(time*1.05)*9,960+y+s*Math.cos(time*.83)*7,-62]"; T(w, PN.ry).expression = HX + "s*Math.sin(time*.7)*1.0"; T(w, PN.rx).expression = HX + "s*Math.sin(time*.53)*.5"; T(w, PN.rz).expression = HX + "z+s*Math.sin(time*.88)*.42"; T(w, PN.s).setValue([102.6, 102.6, 100]);
var FL = [[1, 540, 1000, 85, [1, .8, .5]], [5, 540, 1090, 60, [1, .8, .5]], [19, 540, 700, 95, [1, .85, .5]], [20, 560, 560, 70, [1, .85, .5]], [22, 540, 820, 80, [1, .85, .5]], [28, 540, 1040, 100, [1, .88, .6]], [29, 540, 1000, 70, [1, .88, .6]]];
for (i = 0; i < FL.length; i++) { var q = FL[i], tc = CUT[q[0]] * FR, gl = img(M, "glow.png", { p: [q[1], q[2]], s: [[tc - .30, [50, 50]], [tc + .02, [330, 430]], [tc + .60, [480, 640]]], o: [[tc - .30, 0], [tc + .02, q[3]], [tc + .60, 0]], blend: "SCREEN", "in": tc - .30, out: tc + .62, name: "flare " + q[0], mb: false }); fx(gl, "ADBE Tint", { 1: [0, 0, 0], 2: q[4], 3: 40 }); }
function pulse(t, col, op, d) { solid(M, col, { o: [[t, op], [t + d, 0]], blend: "SCREEN", "in": t, out: t + d + FR, e: 30, mb: false, name: "pulse" }); }
pulse(30.70, [1, .95, .85], 38, .3); pulse(27.25, [1, .85, .6], 26, .4); pulse(35.76, [1, .85, .55], 30, .4); pulse(37.5, [1, .85, .55], 22, .5);
function wave(t, p, tilt, d, op, big) { var c = comp("wave" + t, d + .1), l = img(c, "ring.png", { d3: true, p: [p[0], p[1], 0], rx: tilt, s: [[0, [6, 6, 100]], [d, [big, big, 100]]], o: [[0, op], [d * .45, op * .6], [d, 0]], blend: "ADD" }), g = M.layers.add(c); g.startTime = t; g.blendingMode = BlendingMode.SCREEN; g.motionBlur = false; K(T(l, PN.s), [[0, [6, 6, 100]], [d, [big, big, 100]]], 0); }
wave(32.0, [540, 1560], 76, 1.0, 55, 420);
var G = M.layers.addSolid([0, 0, 0], "GRADE", W, H, 1); G.adjustmentLayer = true; G.motionBlur = false; fx(G, "ADBE Brightness & Contrast 2", { 1: 4, 2: 8 }); fx(G, "ADBE Tint", { 1: [.018, .016, .036], 2: [1, .98, .94], 3: 8 });
solid(M, [0, 0, 0], { o: [[0, 100], [.4, 0]], mb: false, name: "fade", out: .45 });
