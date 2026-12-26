#include "lib.jsx"
#include "cuts.jsx"
// DEAD WEIGHT: the edit. Every cut is a move that belongs to the story: fall with the heart, go through the screen, into the eye, out of the gate.
var FR = 1 / 24, LEN = 1522 / 24, N = CUT.length - 1, i;
// cut into shot i: [kind, half length in frames, x, y]. zoom: into x,y. whip: the way the camera swings. punch: a hard cut that lands. spin: round him.
var BX = 821, BY = 258;   // the bullet in his hand
var J = { 1: ["zoom", 7, 960, 540], 2: ["hard", 0], 3: ["push", 0], 4: ["hard", 0], 5: ["whip", 5, 1, 0], 6: ["zoom", 7, 1130, 430], 7: ["whip", 5, 0, 1], 8: ["whip", 4, 0, 1], 9: ["whip", 4, -1, 0], 10: ["zoom", 7, 1500, 420],
  11: ["whip", 5, 0, 1], 12: ["zoom", 6, 700, 700], 13: ["whip", 5, 0, -1], 14: ["push", 0], 15: ["hard", 0], 16: ["push", 0], 17: ["push", 0], 18: ["whip", 6, -1, 0], 19: ["spin", 6, 960, 540], 20: ["zoom", 5, 1130, 360],
  21: ["zoom", 7, 940, 500], 22: ["zoom", 7, 1090, 400], 23: ["whip", 4, 0, 1], 24: ["zoom", 5, 960, 380], 25: ["zoom", 7, 700, 380], 26: ["whip", 5, 0, 1], 27: ["hard", 0], 28: ["push", 0], 29: ["punch", 0], 30: ["punch", 0], 31: ["punch", 0], 32: ["whip", 4, 1, 0],
  33: ["zoom", 4, 960, 500], 34: ["whip", 3, -1, 0], 35: ["zoom", 4, 1100, 560], 36: ["whip", 3, 0, 1], 37: ["zoom", 4, 900, 520], 38: ["punch", 0], 39: ["whip", 4, 0, -1], 40: ["zoom", 9, 1010, 250], 41: ["zoom", 5, 960, 560], 42: ["zoom", 5, 1180, 520], 43: ["zoom", 7, 960, 500], 44: ["into", 5, BX, BY] };
function mvFile(n) { return app.project.importFile(new ImportOptions(new File(CLIPS + n + ".mp4"))); }
function lin(pr, ks, e) { K(pr, ks, e === undefined ? 74 : e); }
var Wc = comp("WORLD", LEN);
for (i = 0; i < N; i++) {
  var l = Wc.layers.add(mvFile((i < 10 ? "0" : "") + i)), c0 = CUT[i] * FR, c1 = CUT[i + 1] * FR, a = J[i], b = J[i + 1], P = [], S = [], R = [], O = [], B = [], pv = [960, 540];
  l.name = "shot " + i; l.motionBlur = true; l.startTime = c0 - 8 * FR; var t0 = c0, t1 = c1;
  if (a && a[1]) { var h = a[1] * FR; t0 = c0 - h;
    if (a[0] == "whip") { P.push([c0 - h, [960 + a[2] * 1920, 540 + a[3] * 1080]], [c0 + h, [960, 540]]); }
    if (a[0] == "zoom" || a[0] == "into") { S.push([c0 - h, [58, 58]], [c0 + h, [100, 100]]); O.push([c0 - h * .45, 0], [c0 + h * .15, 100]); B.push([c0 - h, 40], [c0 + h, 0]); S[0][1] = [150, 150]; }
    if (a[0] == "spin") { R.push([c0 - h, 70], [c0 + h, 0]); S.push([c0 - h, [210, 210]], [c0 + h, [100, 100]]); O.push([c0 - FR, 0], [c0 + FR, 100]); }
  } else if (a && a[0] == "punch") { S.push([c0, [122, 122]], [c0 + 9 * FR, [100, 100]]); } else if (a && a[0] == "push") { S.push([c0, [108, 108]], [c0 + 9 * FR, [100, 100]]); }
  if (b && b[1]) { var g = b[1] * FR; t1 = c1 + g;
    if (b[0] == "whip") P.push([c1 - g, [960, 540]], [c1 + g, [960 - b[2] * 1920, 540 - b[3] * 1080]]);
    if (b[0] == "zoom") { S.push([c1 - g, [100, 100]], [c1 + g, [230, 230]]); B.push([c1 - g, 0], [c1 + g, 46]); pv = [b[2], b[3]]; P.push([c1 - g, [960, 540]], [c1 + g, [960 - (b[2] - 960) * 2.3 * .55, 540 - (b[3] - 540) * 2.3 * .55]]); }
    if (b[0] == "into") { var sl = 30 * FR, kz = 4.6, mk = 2.1, at2 = function (k) { return [960 - (b[2] - 960) * k, 540 - (b[3] - 540) * k]; }; S.push([c1 - sl, [100, 100]], [c1 - 9 * FR, [mk * 100, mk * 100]], [c1 + g, [kz * 100, kz * 100]]); P.push([c1 - sl, [960, 540]], [c1 - 9 * FR, at2(mk)], [c1 + g, at2(kz)]); B.push([c1 - 8 * FR, 0], [c1 + g, 40]); pv = [b[2], b[3]]; }
    if (b[0] == "spin") { R.push([c1 - g, 0], [c1 + g, -70]); S.push([c1 - g, [100, 100]], [c1 + g, [210, 210]]); }
  }
  if (P.length) lin(T(l, PN.p), P); if (S.length) lin(T(l, PN.s), S, (a && !a[1]) && !(b && b[1]) ? 40 : 74); if (R.length) lin(T(l, PN.rz), R); if (O.length) K(T(l, PN.o), O, 20);
  if (B.length) { var rb = fx(l, "CC Radial Fast Blur", {}); rb.property(1).setValue(pv); K(rb.property(2), B, 60); }
  l.inPoint = Math.max(0, t0); l.outPoint = t1;
}
// ---- FILM: the world hangs in front of a camera that breathes, leans into every shot and takes every blow
var M = comp("FILM", LEN), w = M.layers.add(Wc); w.motionBlur = false; w.threeDLayer = true;
var HX = "var H=" + HITS + ",C=" + CUTL + ",x=0,y=0,z=0,i,d,a,k=0;for(i=0;i<H.length;i++){d=time-H[i][0];if(d>=0&&d<1.3){a=H[i][1]*Math.exp(-d*5);x+=a*Math.sin(d*61+i);y+=a*Math.cos(d*53+i*2);z+=a*Math.sin(d*37+i)*.03;}}for(i=0;i<C.length-1;i++)if(time>=C[i]/24)k=i;var u=(time-C[k]/24)/((C[k+1]-C[k])/24),q=(k>1?k-1:k)%2?1:-1;";
T(w, PN.p).expression = HX + "[960+x+Math.sin(time*.9)*5,540+y+Math.cos(time*.73)*4,-70-46*(q>0?u:1-u)]";
T(w, PN.ry).expression = HX + "q*(1.1-2.2*u)+x*.02"; T(w, PN.rx).expression = HX + "Math.sin(time*.61)*.5+y*.015"; T(w, PN.rz).expression = HX + "z+Math.sin(time*.47)*.18"; T(w, PN.s).setValue([103.4, 103.4, 100]);
// ---- light: through the doors we go through
var FL = [[1, 40, [.5, 1, .6]], [6, 95, [1, .9, .3]], [10, 85, [.4, 1, 1]], [12, 60, [1, .3, .5]], [21, 100, [1, .95, .5]], [22, 90, [1, .9, .4]], [24, 80, [1, .85, .3]], [25, 85, [1, .85, .3]], [40, 100, [1, .92, .6]], [42, 90, [.5, 1, .5]], [43, 100, [.6, 1, .5]]];
for (i = 0; i < FL.length; i++) { var j = J[FL[i][0]], tc = CUT[FL[i][0]] * FR, gl = img(M, "glow.png", { p: [j[2], j[3]], s: [[tc - .30, [50, 40]], [tc + .02, [420, 330]], [tc + .55, [620, 460]]], o: [[tc - .30, 0], [tc + .02, FL[i][1]], [tc + .55, 0]], blend: "SCREEN", "in": tc - .30, out: tc + .57, name: "flare " + FL[i][0], mb: false }); fx(gl, "ADBE Tint", { 1: [0, 0, 0], 2: FL[i][2], 3: 70 }); }
function pulse(t, col, op, d) { solid(M, col, { o: [[t, op], [t + d, 0]], blend: "SCREEN", "in": t, out: t + d + FR, e: 30, mb: false, name: "pulse" }); }
pulse(CUT[13] * FR, [1, 1, 1], 70, .4); pulse(23.17, [1, 1, 1], 85, .5); pulse(26.46, [1, .7, .3], 55, .5); pulse(40.42, [1, .8, .5], 42, .35); pulse(40.92, [.7, .85, 1], 34, .3); pulse(41.42, [1, .55, .2], 45, .5); pulse(46.0, [1, 1, 1], 60, .4); pulse(48.95, [1, .93, .7], 60, .8);
// the bullet takes over the picture, and the open door hands us to the title
var bg = img(M, "glow.png", { p: [[56.0 - .12, [BX, BY]], [56.62, [960, 540]]], s: [[55.55, [5, 5]], [55.95, [26, 22]], [56.6, [120, 95]], [57.02, [640, 480]], [57.5, [900, 700]]], o: [[55.55, 0], [55.8, 70], [56.6, 85], [57.0, 100], [57.55, 0]], blend: "SCREEN", "in": 55.55, out: 57.6, name: "green light", mb: false }); fx(bg, "ADBE Tint", { 1: [0, 0, 0], 2: [.35, 1, .42], 3: 88 });
pulse(57.0, [.45, 1, .5], 90, .45); pulse(47.33, [1, .75, .35], 40, .4); pulse(24.96, [1, 1, 1], 30, .25);
// ---- shock waves, lying in the scene
function wave(t, p, tilt, d, op, big) { var c = comp("wave" + t, d + .1), l = img(c, "ring.png", { d3: true, p: [p[0], p[1], 0], rx: tilt, s: [[0, [6, 6, 100]], [d, [big, big, 100]]], o: [[0, op], [d * .45, op * .6], [d, 0]], blend: "ADD" }), g = M.layers.add(c); g.startTime = t; g.blendingMode = BlendingMode.SCREEN; g.motionBlur = false; g.name = "wave"; K(T(l, PN.s), [[0, [6, 6, 100]], [d, [big, big, 100]]], 0); }
wave(11.29, [960, 860], 78, .9, 80, 560); wave(33.70, [840, 830], 78, 1.0, 70, 560); wave(40.42, [960, 640], 74, 1.0, 90, 640); wave(41.42, [960, 600], 0, 1.1, 100, 700); wave(41.46, [960, 640], 74, 1.2, 90, 760); wave(58.02, [960, 540], 0, 1.0, 90, 760); wave(48.98, [960, 860], 80, 1.6, 80, 760);
// ---- grade
var G = M.layers.addSolid([0, 0, 0], "GRADE", W, H, 1); G.adjustmentLayer = true; G.motionBlur = false;
fx(G, "ADBE Brightness & Contrast 2", { 1: 1, 2: 9 }); fx(G, "ADBE Tint", { 1: [.030, .012, .052], 2: [1, .975, .94], 3: 9 }); fx(G, "ADBE Noise", { 1: 2.2, 2: false });
var vg = img(M, "vig.png", { mb: false, name: "vignette" }); T(vg, PN.o).setValue(42);
// ---- the frame is narrow until he rises
var bh = 104; for (i = 0; i < 2; i++) { var br = M.layers.addSolid([0, 0, 0], "bar", W, 160, 1), y1 = i ? H - bh + 80 : bh - 80, y0 = i ? H + 90 : -90; br.motionBlur = true; K(T(br, PN.p), [[0, [960, y1]], [40.29, [960, y1]], [40.62, [960, y0]]], 60); }
solid(M, [0, 0, 0], { o: [[0, 100], [.35, 0]], mb: false, name: "fade", out: .4 });
solid(M, [0, 0, 0], { mb: false, name: "out", "in": 60.0 }); solid(M, [1, .90, .66], { o: [[60.0, 100], [60.5, 0]], mb: false, name: "through the door", "in": 60.0, out: 60.55, e: 30 });
