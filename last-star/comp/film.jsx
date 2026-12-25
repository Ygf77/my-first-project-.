#include "lib.jsx"
#include "cuts.jsx"
var LEN = 1720 / 30, SKY = 43.5;   // sky: the last shot; the end card follows it
// ---- WORLD: the shots, joined on the star. The outgoing one is pulled into it, the next one comes out of it.
var Wc = comp("WORLD", LEN), i;
function clip(n) { return app.project.importFile(new ImportOptions(new File(ROOT + "clips/" + n + ".mp4"))); }
for (i = 0; i < CUTS.length; i++) {
  var q = CUTS[i], l = Wc.layers.add(clip(q.n)); l.name = q.n; l.motionBlur = true; l.startTime = q.a;   // later shots stack on top
  var A = [960, 540], P = [], S = [], O = [], B = [], C = [], big = q.n == "face" || q.n == "eye", pv = q.pi || q.po;
  if (q.ci) { var m = mid(CUTS[i - 1].po, q.pi), k = q.n == "eye" ? 1.22 : 1.42; P.push([q.ci - .26, at(q.pi, m, k)], [q.ci + .62, [960, 540]]); S.push([q.ci - .26, [k * 100, k * 100]], [q.ci + .62, [100, 100]]); O.push([q.ci - .20, 0], [q.ci + .14, 100]); B.push([q.ci - .26, 34], [q.ci + .42, 0]); C.push([q.ci - .26, q.pi], [q.ci + .42, q.pi]); }
  if (q.co) { var m2 = mid(q.po, CUTS[i + 1].pi), k2 = 1.5; P.push([q.co - .62, [960, 540]], [q.co + .26, at(q.po, m2, k2)]); S.push([q.co - .62, [100, 100]], [q.co + .26, [k2 * 100, k2 * 100]]); B.push([q.co - .42, 0], [q.co + .26, 42]); C.push([q.co - .42, q.po], [q.co + .26, q.po]); }
  K(T(l, PN.p), P, 72); K(T(l, PN.s), S, 72); if (O.length) K(T(l, PN.o), O, 40);
  var rb = fx(l, "CC Radial Fast Blur", {}); hold(rb.property(1), C); K(rb.property(2), B, 60);
  l.inPoint = q.a; l.outPoint = q.b;
}
function mid(a, b) { return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; }
function lim(v, r) { return Math.max(-r, Math.min(r, v)); }
function at(p, m, k) { return [960 + lim(m[0] - (p[0] - 960) * k - 960, (k - 1) * 950), 540 + lim(m[1] - (p[1] - 540) * k - 540, (k - 1) * 534)]; }   // layer position that puts its point p on m at scale k
function hold(pr, ks) { for (var j = 0; j < ks.length; j++) pr.setValueAtTime(ks[j][0], ks[j][1]); for (j = 1; j <= pr.numKeys; j++) pr.setInterpolationTypeAtKey(j, KeyframeInterpolationType.HOLD, KeyframeInterpolationType.HOLD); }

// ---- FILM
var M = comp("FILM", LEN), w = M.layers.add(Wc); w.motionBlur = true; T(w, PN.s).setValue([101.6, 101.6]);
T(w, PN.p).expression = "var h=[[4.62,9],[16.62,10],[18.2,5],[12,3],[18,9],[21,7],[24,7],[33,7],[36,9],[39,30],[43.5,16],[46.5,8],[49.5,8]],x=0,y=0;for(var i=0;i<h.length;i++){var d=time-h[i][0];if(d>0&&d<1.6){var a=h[i][1]*Math.exp(-d*4.2);x+=a*Math.sin(d*58+i);y+=a*Math.cos(d*49+i*2);}}[960+x,540+y]";
// light through every cut
for (i = 1; i < CUTS.length; i++) { var c0 = CUTS[i], mm = mid(CUTS[i - 1].po, c0.pi), amp = c0.n == "sky" ? 100 : c0.n == "eye" ? 45 : 72;
  img(M, "glow.png", { p: mm, s: [[c0.ci - .5, [40, 30]], [c0.ci, [430, 300]], [c0.ci + .8, [620, 420]]], o: [[c0.ci - .5, 0], [c0.ci, amp], [c0.ci + .8, 0]], blend: "SCREEN", "in": c0.ci - .5, out: c0.ci + .82, name: "flare " + c0.n, mb: false }); }
// the lock: one white breath
var wh = solid(M, [1, .95, .86], { o: [[38.94, 0], [39, 92], [40, 0]], blend: "SCREEN", "in": 38.93, out: 40.02, e: 30, mb: false, name: "ignite" });
var bk = solid(M, [0, 0, 0], { "in": 38.86, out: 38.97, mb: false, name: "held breath" }); T(bk, PN.o).setValue(88);

// ---- the picture answers the song: a wave of light on the lock and on the last chorus, a pulse under every big drum
function wave(t, p, tilt, d, op, big) { var c = comp("wave" + t, d + .1), l = img(c, "ring.png", { d3: true, p: [p[0], p[1], 0], rx: tilt, s: [[0, [6, 6, 100]], [d, [big, big, 100]]], o: [[0, op], [d * .45, op * .6], [d, 0]], blend: "ADD" });
  var g = M.layers.add(c); g.startTime = t; g.blendingMode = BlendingMode.SCREEN; g.motionBlur = false; g.name = "wave"; K(T(l, PN.s), [[0, [6, 6, 100]], [d, [big, big, 100]]], 0); return g; }
wave(39.0, [960, 540], 0, 1.5, 85, 420); wave(39.12, [960, 540], 72, 1.9, 70, 620);
wave(43.55, [985, 262], 76, 2.2, 85, 760);
var PU = [[18, 12], [21, 10], [24, 10], [33, 9], [36, 12], [46.5, 10], [49.5, 10]];
for (i = 0; i < PU.length; i++) solid(M, [1, .72, .42], { o: [[PU[i][0], PU[i][1]], [PU[i][0] + .7, 0]], blend: "SCREEN", "in": PU[i][0], out: PU[i][0] + .72, e: 30, mb: false, name: "pulse" });

// ---- words
function say(line, x, y, wd, t, out, o) { o = o || {}; var l = words(M, line, { x: x, y: y, w: wd, t: t, out: out, dur: o.dur || 1.0, d3: false, glow: o.glow || .16, streak: o.streak === undefined ? 20 : o.streak, tr: o.tr, sh: o.sh });
  K(T(l, PN.s), [[t, [104, 104]], [out + .5, [100, 100]]], 0); return l; }
say("ONE NIGHT", 960, 790, 470, .5, 1.9, { dur: .8 });
say("THE STARS WENT OUT", 960, 790, 880, 2.2, 3.7, { dur: .7 });
say("ALL BUT ONE", 960, 250, 560, 5.4, 7.35, { dur: .8 });
say("SO SHE CARRIED IT", 960, 215, 760, 14.0, 15.7, { dur: .8 });
say("PAST SLEEPING GIANTS", 960, 250, 800, 17.05, 18.95, { dur: .9 });
say("PAST THE EDGE OF THE WORLD", 720, 560, 900, 21.5, 24.7, { dur: 1.3 });
say("ALL THE WAY UP", 420, 330, 520, 27.1, 29.4);
say("AND LET IT GO", 1440, 520, 520, 31.4, 33.2);
say("LOOK UP", 960, 400, 420, 45.4, 47.5, { sh: 120 });
say("THE LAST STAR", 960, 400, 980, 48.2, 51.0, { dur: 1.2, glow: .3, streak: 40, sh: 120 });

// ---- grade
var G = M.layers.addSolid([0, 0, 0], "GRADE", W, H, 1); G.adjustmentLayer = true; G.motionBlur = false;
fx(G, "ADBE Brightness & Contrast 2", { 1: 3, 2: 10 }); fx(G, "ADBE Tint", { 1: [.012, .016, .030], 2: [1, .972, .93], 3: 22 }); fx(G, "ADBE Noise", { 1: 2.6, 2: false });
img(M, "vig.png", { mb: false, name: "vignette" });
// ---- frame: 2.39 bars that let go when the sky comes back
var bh = 138;
for (i = 0; i < 2; i++) { var b = M.layers.addSolid([0, 0, 0], "bar", W, 160, 1), y0 = i ? H + 80 : -80, y1 = i ? H - bh + 80 : bh - 80; b.motionBlur = false; K(T(b, PN.p), [[.1, [960, y0]], [1.6, [960, y1]], [43.65, [960, y1]], [45.1, [960, y0]]], 70); }
solid(M, [0, 0, 0], { o: [[0, 100], [.7, 0], [51.2, 0], [52.35, 100]], mb: false, name: "fade" });
// ---- end card: the sky goes, the star stays, comes down and dots the i
var ec = M.layers.add(clip("card")); ec.startTime = 51; ec.blendingMode = BlendingMode.SCREEN; ec.motionBlur = false; ec.name = "end card star";
words(M, "Ta\u0131", { x: 960, y: 560, w: 430, t: 53.85, out: 56.3, dur: 1.0, d3: false, glow: .3, streak: 30, tr: 40, sh: 0, col: [1, .93, .80] });
