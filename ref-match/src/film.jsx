#include "lib.jsx"
app.beginUndoGroup("film"); app.project.bitsPerChannel = 16;
var C = {};
function tint(c, a, b, amt, o) { var l = c.layers.addSolid([0, 0, 0], "adj", W, H, 1); l.adjustmentLayer = true; set(l, o || {}); fx(l, "ADBE Tint", { 1: a, 2: b, 3: amt }); return l; }
function dust(c, zs, op) { for (var i = 0; i < zs.length; i++) img(c, i % 2 ? "dust2.png" : "dust1.png", { d3: true, p: "[720+18*Math.sin(time*.5+" + i + ")+time*14, 560-time*" + (16 + i * 9) + "," + zs[i] + "]", s: [150, 150, 100], o: op || 80, blend: "SCREEN" }); }
// ribbon of light: a drawn path with its trim animated
function ribbon(c, pts, tin, tout, col, wd, o) {
  var l = c.layers.addShape(); set(l, o || {}); var g = l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group"), v = g.property("ADBE Vectors Group");
  var s = new Shape(); s.vertices = pts.v; s.inTangents = pts.i; s.outTangents = pts.o; s.closed = false;
  v.addProperty("ADBE Vector Shape - Group").property("ADBE Vector Shape").setValue(s);
  var st = v.addProperty("ADBE Vector Graphic - Stroke"); st.property("ADBE Vector Stroke Color").setValue(col.concat([1])); st.property("ADBE Vector Stroke Width").setValue(wd); st.property("ADBE Vector Stroke Line Cap").setValue(2);
  var tr = l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Filter - Trim"); K(tr.property("ADBE Vector Trim End"), [[tin, 0], [tout - .5, 100]], 40); K(tr.property("ADBE Vector Trim Start"), [[tin + .7, 0], [tout, 100]], 40);
  l.blendingMode = BlendingMode.ADD; fx(l, "ADBE Glo2", { 2: 10, 3: 26, 4: 1.1 }); return l;
}
function stroke(l, kind, sz, w, pos, rot) {
  var g = l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group"), v = g.property("ADBE Vectors Group");
  if (kind === "e") { v.addProperty("ADBE Vector Shape - Ellipse").property("ADBE Vector Ellipse Size").setValue([sz, sz]); }
  else { var s = new Shape(); s.vertices = sz; s.closed = !!rot; v.addProperty("ADBE Vector Shape - Group").property("ADBE Vector Shape").setValue(s); }
  var st = v.addProperty("ADBE Vector Graphic - Stroke"); st.property("ADBE Vector Stroke Color").setValue([1, .97, .9, 1]); st.property("ADBE Vector Stroke Width").setValue(w); return g;
}

// 1 ---- cards
(function () { var c = C.cards = comp("01 cards", 3.4);
  img(c, "parch.png", { d3: true, p: [720, 540, 1500], s: [215, 215, 100], rz: "time*1.5" }); 
  function card(p, rx, ry, rz, s) { var f = img(c, "card_face.png", { d3: true, p: p, rx: rx, ry: ry, rz: rz, s: [s, s, s], e: 45 }); var b = img(c, "card_back.png", { d3: true }); child(b, f, { p: [350, 490, 4], ry: 180 }); return f; }
  card([[0, [980, 1500, -500]], [1.0, [745, 560, -250]], [2.1, [640, 520, 100]], [3.1, [700, 470, 5200]]], [[0, 50], [1.4, -8], [3.1, -60]], [[0, -250], [1.2, -14], [2.1, 24], [3.1, 340]], [[0, -40], [1.2, 7], [3.1, 40]], 82);
  card([[.5, [-500, 250, -300]], [1.9, [230, 420, 900]], [3.1, [420, 380, 6000]]], [[.5, 30], [3.1, -40]], [[.5, 200], [1.9, 160], [3.1, -120]], [[.5, -30], [3.1, 50]], 80);
  card([[.7, [2000, 900, -700]], [2.0, [1250, 520, 700]], [3.1, [860, 560, 6400]]], [[.7, -20], [3.1, 35]], [[.7, -160], [2.0, 30], [3.1, 260]], [[.7, 40], [2.0, -18], [3.1, -60]], 80);
  dust(c, [-500, 500]); cam(c, { p: [[0, [760, 560, -2000]], [3.2, [700, 530, -1840]]], ap: 95, focus: [[0, 1700], [1.0, 1750], [2.1, 2020], [3.1, 2600]] });
})();

// 2 ---- the couple by candlelight
(function () { var c = C.couple = comp("02 couple", 3.6), A = [960, 780, 0];
  img(c, "stairs_bg.jpg", { d3: true, a: A, p: [720, 560, 700], s: [112, 112, 100] });
  var b = img(c, "stairs.png", { d3: true, a: A, p: [720, 560, 0], s: [80, 80, 100], rz: "Math.sin(time*1.1)*.35" });
  var sd = img(c, "glow.png", { d3: true, p: [720, 675, -140], s: [230, 70, 100], o: [[.6, 0], [1.4, 92], [2.75, 92], [3.2, 0]] }); fx(sd, "ADBE Tint", { 1: [.08, .03, .04], 2: [.08, .03, .04], 3: 100 });
  words(c, "YOU PROMISED ME", { x: 700, y: 665, z: -170, t: .6, out: 2.75, w: 900, dur: 1.2 });
  img(c, "glow.png", { d3: true, p: [960, 860, -200], s: "var f=130+12*Math.sin(time*9)+9*Math.sin(time*23);[f,f,100]", o: "30+5*Math.sin(time*13)", blend: "ADD" }).property("ADBE Effect Parade").addProperty("ADBE Tint").property(2).setValue([1, .52, .16]);
  ribbon(c, { v: [[-900, 60], [-250, -40], [330, 110], [900, -80]], i: [[0, 0], [-200, 130], [-200, -120], [-250, 60]], o: [[250, -160], [200, -130], [200, 120], [0, 0]] }, .25, 2.7, [1, .72, .3], 5, { d3: true, p: [720, 640, -120] });
  dust(c, [-500, 200, -200]);
  var s = tint(c, [.09, .02, .03], [1, .74, .5], 46); 
  cam(c, { p: [[0, [640, 520, -1500]], [2.5, [750, 470, -1950]], [3.5, [760, -800, -1900]]], ap: 55, focus: [[0, 1450], [2.5, 1880]] });
})();

// 3+4 ---- the clock, then the desk
(function () { var c = C.desk = comp("03 desk", 9.6), t1 = 1.25, dk = [[t1, 0], [t1 + .9, 100]];
  img(c, "smoke.png", { d3: true, p: [500, 300, 1500], s: [300, 260, 100], o: dk });
  img(c, "wood.png", { d3: true, p: [600, 880, 500], rx: -90, s: [170, 170, 100], o: dk });
  // clock case: an arch cut from the wood
  var k = img(c, "wood.png", { d3: true, p: [720, 540, 14], a: [1200, 800, 0], s: [62, 62, 100], o: dk }), m = k.property("ADBE Mask Parade").addProperty("ADBE Mask Atom"), s = new Shape();
  s.vertices = [[640, 1346], [640, 700], [1200, 190], [1760, 700], [1760, 1346]]; s.inTangents = [[0, 0], [0, 0], [-330, 0], [0, -240], [0, 0]]; s.outTangents = [[0, 0], [0, -240], [330, 0], [0, 0], [0, 0]]; s.closed = true; m.property("ADBE Mask Shape").setValue(s);
  fx(k, "ADBE Tint", { 1: [.03, .0, .0], 2: [.62, .16, .12], 3: 80 }); var sh = k.duplicate(); set(sh, { p: [742, 546, 130] }); fx(sh, "ADBE Brightness & Contrast 2", { 1: -70 });
  img(c, "dial.png", { d3: true, p: [720, 540, 0], s: [36, 36, 100], o: dk });
  var ex = "var t=Math.min(time,3.4), q=1-Math.pow(1-t/3.4,3);"; // the hands run, slow down and stop
  img(c, "hand_h.png", { d3: true, a: [100, 700, 0], p: [720, 540, -3], s: [36, 36, 100], rz: ex + "-70+q*95", o: dk }); img(c, "hand_m.png", { d3: true, a: [100, 700, 0], p: [720, 540, -5], s: [36, 36, 100], rz: ex + "-200+q*1140", o: dk });
  // the same clock as a line drawing, in the same place
  var fade = [[.0, 0], [.45, 100], [t1 + .15, 100], [t1 + 1.0, 0]], L = c.layers.addShape(); set(L, { d3: true, p: [720, 540, -8], o: fade, name: "line clock" }); stroke(L, "e", 500, 4); stroke(L, "e", 470, 1.5);
  for (var i = 0; i < 12; i++) { var a = i * Math.PI / 6, r1 = i % 3 ? 212 : 196; stroke(L, "p", [[Math.sin(a) * r1, -Math.cos(a) * r1], [Math.sin(a) * 232, -Math.cos(a) * 232]], i % 3 ? 3 : 6); }
  for (i = 0; i < 12; i++) { a = i * Math.PI / 6; var b1 = a + .26, P = []; for (var j = 0; j <= 12; j++) { var u = j / 12, rr = 150 * Math.sin(u * Math.PI / 2) + 0, w = .3 * Math.sin(u * Math.PI); P.push([Math.sin(a + w) * rr, -Math.cos(a + w) * rr]); } for (j = 12; j >= 0; j--) { u = j / 12; rr = 150 * Math.sin(u * Math.PI / 2); w = -.3 * Math.sin(u * Math.PI); P.push([Math.sin(a + w) * rr, -Math.cos(a + w) * rr]); } stroke(L, "p", P, 1.6, 0, 1); }
  fx(L, "ADBE Glo2", { 2: 20, 3: 22, 4: .8 });
  function lh(len, wd, e) { var h = c.layers.addShape(); set(h, { d3: true, p: [720, 540, -9], rz: e, o: fade }); stroke(h, "p", [[-wd, 20], [0, -len], [wd, 20]], 3.5, 0, 1); } lh(130, 9, ex + "-70+q*95"); lh(200, 6, ex + "-200+q*1140");
  words(c, "TIME WOULD STOP", { x: 720, y: 868, z: -20, t: .05, out: 1.55, w: 620, dur: .7 });
  // the photograph
  var F0 = [70, 548, 420], ry = 12; 
  img(c, "stairs.jpg", { d3: true, a: [960, 1420, 0], p: [70, 548, 426], ry: ry, s: [22.6, 22.6, 100], o: dk }); img(c, "frame.png", { d3: true, p: F0, ry: ry, s: [54, 54, 100], o: dk });
  var bk = c.layers.addSolid([.03, .02, .02], "frame shadow", 500, 660, 1); set(bk, { d3: true, p: [100, 560, 470], ry: ry, o: dk }); blur(bk, 60, true);
  img(c, "glow.png", { d3: true, p: [-240, 60, 700], s: [420, 420, 100], o: [[t1, 0], [t1 + .9, 34]], blend: "ADD" }).property("ADBE Effect Parade").addProperty("ADBE Tint").property(2).setValue([1, .66, .36]);
  dust(c, [-350, 150, 700], 60);
  cam(c, { p: [[0, [720, 660, -1300]], [.9, [720, 610, -1300]], [2.2, [735, 560, -1420]], [4.1, [440, 480, -2150]], [6.7, [80, 540, -1150]], [9.6, [70, 540, -960]]], ap: 80, focus: [[0, 1300], [2.2, 1420], [3.7, 2050], [4.8, 2280], [6.7, 1570], [9.6, 1380]], rz: [[0, -4], [2.2, -2.5], [4.1, 1.2], [9.6, 0]] });
})();

// 5 ---- the coin
(function () { var c = C.coin = comp("05 coin", 3), n = c.layers.addNull(); n.threeDLayer = true; set(n, { a: [50, 50, 0], p: [[0, [700, 1500, -100]], [.75, [730, 470, 0]], [1.3, [720, 560, 0]], [2.5, [720, 540, 0]]], ry: [[0, -300], [2.45, 540]], rx: [[0, 35], [2.3, 0]], rz: [[0, -30], [2.4, 0]], e: 40 });
  for (var i = 0; i < 9; i++) { var l = img(c, "coin.png", { d3: true }); child(l, n, { p: [50, 50, (i - 4) * 4], s: [38, 38, 100] }); if (i > 0 && i < 8) fx(l, "ADBE Brightness & Contrast 2", { 1: -60 }); }
  cam(c, { p: [[0, [720, 540, -2000]], [3, [720, 540, -2000]]] });
})();

// 6 ---- under the moon
(function () { var c = C.night = comp("06 night", 4.6), mx = 720 + 1500, my = -760;
  img(c, "sky.png", { d3: true, p: [mx - 600, my + 700, 16000], s: [760, 760, 100] });
  img(c, "stars.png", { d3: true, p: [mx - 600, my + 700, 15500], s: [700, 700, 100], blend: "SCREEN" });
  var g = img(c, "glow.png", { d3: true, p: [mx, my, 14100], s: [1150, 1150, 100], o: 62, blend: "ADD" }); fx(g, "ADBE Tint", { 2: [.55, .68, 1], 3: 100 });
  var m = img(c, "moon.png", { d3: true, p: [mx, my, 14000], s: [3040 / 11.6, 3040 / 11.6, 100] }); fx(m, "ADBE Tint", { 1: [.34, .33, .36], 2: [1, .98, .92], 3: 88 }); fx(m, "ADBE Brightness & Contrast 2", { 1: 38 });
  var h = img(c, "glow.png", { d3: true, p: [mx, my, 13900], s: [560, 560, 100], o: 34, blend: "SCREEN" }); fx(h, "ADBE Tint", { 2: [1, .97, .88], 3: 100 });
  img(c, "cloud1.png", { d3: true, p: "[" + (mx - 800) + "+time*110," + (my + 900) + ",9000]", s: [520, 460, 100], o: 85 }); img(c, "cloud2.png", { d3: true, p: "[1100-time*70,200,5200]", s: [330, 300, 100], o: 90 });
  img(c, "two_fg_wide.png", { d3: true, a: [960, 1356, 0], p: [830, 545, 0], s: [90, 90, 100], o: [[1.1, 0], [1.75, 100]] });
  var f = img(c, "glow.png", { d3: true, p: [900, 660, 500], s: [330, 150, 100], o: 15, blend: "ADD" }); fx(f, "ADBE Tint", { 2: [.5, .55, 1], 3: 100 });
  ribbon(c, { v: [[900, -120], [260, 60], [-280, -60], [-900, 150]], i: [[0, 0], [220, -110], [200, 110], [260, -80]], o: [[-260, 150], [-220, 110], [-200, -110], [0, 0]] }, 2.0, 4.2, [1, .62, .86], 4.5, { d3: true, p: [640, 700, -150] });
  for (var i = 0; i < 26; i++) { var s0 = 2.7 + (i % 9) * .09, z = -300 - (i * 137) % 1250, y = 80 + (i * 211) % 950; img(c, "petal" + (i % 3) + ".png", { d3: true, "in": s0, p: "var t=time-" + s0 + ";[2100-t*" + (1250 + (i * 97) % 700) + "," + y + "+60*Math.sin(t*4+" + i + ")+t*60," + z + "]", rx: "time*" + (110 + i * 13), ry: "time*" + (80 + i * 17), rz: "time*60+" + i * 40, s: [34 + i % 4 * 7, 34 + i % 4 * 7, 100] }); }
  dust(c, [-400, 500], 55);
  cam(c, { p: [[0, [mx, my, -2000]], [.7, [mx - 40, my + 30, -2000]], [2.7, [760, 560, -1900]], [4.6, [720, 540, -1800]]], ap: 26, focus: 1900 });
})();

// 7 ---- daylight
(function () { var c = C.day = comp("07 day", 3.6), A = [450, 360, 0];
  var b = img(c, "monet_bg.jpg", { d3: true, a: A, p: [720, 620, 900], s: [256, 256, 100], o: 92 });
  img(c, "monet.png", { d3: true, a: [450, 850, 0], p: [660, 1120, 0], s: [112, 112, 100], rz: "Math.sin(time*1.7)*1.1", });
  var g = img(c, "monet_bg.jpg", { d3: true, a: [480, 1050, 0], p: [720, 985, -420], s: [176, 176, 100] }), m = g.property("ADBE Mask Parade").addProperty("ADBE Mask Atom"), s = new Shape(); s.vertices = [[0, 920], [240, 890], [480, 940], [720, 895], [960, 925], [960, 1193], [0, 1193]]; s.closed = true; m.property("ADBE Mask Shape").setValue(s); m.property("ADBE Mask Feather").setValue([45, 45]);
  function gl(p, sc, col, o) { var l = img(c, "glow.png", { d3: true, p: p, s: [sc, sc, 100], o: o, blend: "SCREEN" }); fx(l, "ADBE Tint", { 2: col, 3: 100 }); }
  gl([1230, 90, -200], 330, [1, .86, .6], 78); gl([330, 760, -500], 60, [.3, 1, .6], 26); gl([260, 820, -520], 42, [1, .35, .3], 30); gl([400, 700, -480], 42, [.35, .5, 1], 30); gl([1010, 330, -300], 80, [1, .5, .25], 22);
  tint(c, [.05, .07, .02], [1, .97, .84], 16); var bc = c.layers.addSolid([0, 0, 0], "contrast", W, H, 1); bc.adjustmentLayer = true; fx(bc, "ADBE Brightness & Contrast 2", { 1: 8, 2: 42 }); dust(c, [-600, 200, -300], 85);
  cam(c, { p: [[0, [560, 600, -1650]], [3.4, [820, 520, -1900]]], ap: 60, focus: [[0, 1650], [1.8, 1800], [2.7, 640]], rz: [[0, -2], [3.4, 1]] });
})();

// 9 ---- before the sun comes up
(function () { var c = C.dawn = comp("09 dawn", 3.8);
  img(c, "twomen.jpg", { d3: true, p: [760, 540, 900], s: [152, 152, 100] }); var f = img(c, "two_fg.png", { d3: true, p: [900, 560, 0], s: [122, 122, 100] });
  var g = img(c, "glow.png", { d3: true, p: [1010, 640, 600], s: [310, 310, 100], o: [[0, 5], [3.4, 38]], blend: "SCREEN" }); fx(g, "ADBE Tint", { 2: [1, .7, .42], 3: 100 });
  words(c, "BEFORE THE DAWN", { x: 450, y: 700, z: -120, t: .4, out: 2.6, w: 720, dur: 1.2 });
  dust(c, [-400, 300], 70); cam(c, { p: [[0, [300, 520, -1500]], [2.6, [470, 545, -1420]], [3.7, [1300, 545, -1420]]], ap: 60, focus: 1420, rz: [[0, 1.5], [3, -.5]] });
})();

// 10 ---- the girl from another world
(function () { var c = C.girl = comp("10 girl", 8.4), F = [940, 960, 0];
  img(c, "parch.png", { d3: true, p: [720, 540, 1700], s: [430, 430, 100] }); img(c, "mframe.png", { d3: true, a: [952, 986, 0], p: [745, 560, 700], s: [118, 118, 100] });
  img(c, "ring.png", { d3: true, p: [745, 560, 1000], s: [141, 141, 100], rz: "time*-6" });
  img(c, "mucha.png", { d3: true, a: F, p: [745, 560, 0], s: [88, 88, 100], rz: "Math.sin(time*.9)*.5" });
  for (var i = 0; i < 9; i++) img(c, "petal" + (i % 3) + ".png", { d3: true, p: "[" + (1700 - i * 60) + "-(time*" + (150 + i * 31) + ")%2300," + (120 + i * 230 % 1000) + "+40*Math.sin(time*1.4+" + i + ")," + (-500 - i * 70) + "]", rx: "time*" + (40 + i * 9), rz: "time*30+" + i * 50, s: [40, 40, 100], o: 85 });
  function shade(p, sc, o) { var l = img(c, "glow.png", { d3: true, p: p, s: sc, o: o }); fx(l, "ADBE Tint", { 1: [.09, .04, .04], 2: [.09, .04, .04], 3: 100 }); }
  shade([1010, 740, -120], [170, 90, 100], [[.7, 0], [1.4, 80], [2.0, 80], [2.4, 0]]); shade([730, 710, -60], [270, 90, 100], [[2.6, 0], [3.4, 88], [6.3, 88], [6.9, 0]]);
  words(c, "A GIRL", { x: 1010, y: 735, z: -150, t: .75, out: 2.0, w: 330, dur: .5 });
  words(c, "FROM ANOTHER WORLD", { x: 725, y: 700, z: -90, t: 2.75, out: 6.3, w: 750, dur: 1.5 });
  var g = img(c, "glow.png", { d3: true, p: [300, 60, -200], s: [330, 330, 100], o: 26, blend: "SCREEN" }); fx(g, "ADBE Tint", { 2: [1, .86, .62], 3: 100 }); var q = tint(c, [.07, .03, .03], [.93, .84, .72], 52); fx(q, "ADBE Brightness & Contrast 2", { 1: -34 }); dust(c, [-450, 250], 80);
  var cm = cam(c, { p: [[0, [1650, 560, -1700]], [.9, [860, 560, -1900]], [2.0, [800, 560, -1840]], [2.6, [690, 470, -1250]], [5.4, [735, 520, -1330]], [8.3, [740, 540, -1900]]], ap: 85, focus: [[0, 1700], [.9, 1900], [2.0, 1840], [2.6, 1240], [5.6, 1330], [7.4, 620]], rz: [[0, 2], [.9, 0], [8, 1]] });
})();

// 11 ---- only words
(function () { var c = C.words = comp("11 words", 7);
  img(c, "smoke.png", { d3: true, p: [720, 540, 3200], s: [560, 560, 100], rz: "time*.7" }); 
  var g = img(c, "glow.png", { d3: true, p: [720, 540, 300], s: [360, 130, 100], o: [[.4, 0], [1.6, 22], [5.6, 22], [6.4, 0]], blend: "ADD" }); fx(g, "ADBE Tint", { 2: [1, .8, .62], 3: 100 });
  words(c, "SHE WAS A DREAM", { x: 720, y: 495, t: .6, out: 5.7, w: 820, dur: 1.5 }); words(c, "AND I WOKE UP", { x: 720, y: 635, t: 2.8, out: 5.8, w: 600, dur: 1.3 });
  dust(c, [-500, 200], 50); cam(c, { p: [[0, [720, 555, -1750]], [4.6, [720, 555, -1950]], [6.6, [720, 555, -4200]]], ap: 40, focus: [[0, 1750], [4.6, 1950], [6.6, 4200]] });
})();

// 12 ---- the window
(function () { var c = C.win = comp("12 window", 7.6);
  img(c, "smoke.png", { d3: true, p: [600, 400, 900], s: [230, 230, 100] });
  var g = img(c, "glow.png", { d3: true, p: [150, 120, 700], s: [420, 420, 100], o: 26, blend: "ADD" }); fx(g, "ADBE Tint", { 2: [1, .7, .5], 3: 100 });
  img(c, "window.png", { d3: true, p: [760, 480, 0], s: [64, 64, 100], ry: -8 }); img(c, "crescent.png", { d3: true, p: [690, 290, -70], s: [22, 22, 100], rz: "-14+Math.sin(time*.8)*2" });
  img(c, "leaf.png", { d3: true, a: [0, 590, 0], p: [1036, 478, -30], s: [64, 64, 100], ry: [[0, 20], [2.4, 58], [7.4, 50]] });
  var l = img(c, "glow.png", { d3: true, p: [740, 560, -20], s: [120, 170, 100], o: 30, blend: "ADD" }); fx(l, "ADBE Tint", { 2: [.35, .85, .9], 3: 100 });
  img(c, "hero.png", { d3: true, a: [372, 1340, 0], p: [730, 900, -70], s: [36, 36, 100], rz: "Math.sin(time*.9)*.4" });
  var e = c.layers.addSolid([0, 0, 0], "shadow", 420, 60, 1); set(e, { d3: true, p: [750, 905, -60], o: 60 }); blur(e, 60, true);
  words(c, "STILL WAITING FOR HER", { x: 700, y: 885, z: -250, t: 1.5, out: 6.6, w: 930, dur: 1.9 });
  dust(c, [-500, 200, -200], 60); cam(c, { p: [[0, [760, 480, -1150]], [2.2, [700, 590, -1850]], [7.5, [690, 600, -2050]]], ap: 48, focus: [[0, 1150], [2.2, 1800], [7.5, 2000]], rz: [[0, 3], [2.2, 0]] });
})();

// ---- the edit
var M = comp("FILM", 48); app.project.item(1);
function cut(src, a, b, o) { o = o || {}; var l = M.layers.add(src); l.startTime = a - (o.off || 0); l.inPoint = a; l.outPoint = b; l.motionBlur = false; if (o.stretch) {} var k = []; if (o.fi) k.push([a, 0], [a + o.fi, 100]); if (o.fo) k.push([b - o.fo, 100], [b, 0]); if (k.length) K(T(l, PN.o), k, 33); return l; }
function bw(l, o) { fx(l, "ADBE Tint", { 1: [0, 0, 0], 2: [.93, .92, .9], 3: 100 }); fx(l, "ADBE Brightness & Contrast 2", { 1: o === undefined ? -28 : o, 2: 22 }); return l; }
cut(C.cards, 0, 3.0, { fi: .5 }); cut(C.couple, 2.45, 5.4, { fi: .55, fo: .5 }); 
cut(C.desk, 4.85, 11.72, { fi: .5 }); bw(cut(C.desk, 11.72, 14.45, { off: 6.87, fo: .5 }));
cut(C.night, 13.95, 18.25, { fi: .4, fo: .3 }); bw(cut(C.coin, 11.72, 14.35, { fo: .35 }), -8);
cut(C.day, 17.95, 20.95, { fi: .3, fo: .6 });
bw(cut(C.night, 20.6, 21.35, { off: 2.6, fi: .5 })); bw(cut(C.night, 21.35, 21.8, { off: .1 })); bw(cut(C.coin, 21.8, 22.15, { off: .9 })); bw(cut(C.desk, 22.15, 22.55, { off: 6 })); bw(cut(C.desk, 22.55, 22.9, { off: 1.9 })); bw(cut(C.couple, 22.9, 23.3, { off: .15 })); bw(cut(C.cards, 23.3, 24.4, { off: 1.0, fo: .8 }));
cut(C.dawn, 24.3, 27.75, { fi: .8, fo: .2 }); cut(C.girl, 27.55, 35.6, { fi: .2, fo: 1.0 }); cut(C.words, 35.3, 42.0, { fi: .7, fo: .5 }); cut(C.win, 41.5, 48, { fi: .7 });
words(M, "ALL THAT WE WERE", { d3: false, x: 720, y: 540, t: 20.75, out: 23.8, w: 980, dur: 1.0 });
// grade: soft bloom, muted warm colour, grain, vignette
var Bl = M.layers.addSolid([0, 0, 0], "BLOOM", W, H, 1); Bl.adjustmentLayer = true; Bl.motionBlur = false; Bl.blendingMode = BlendingMode.SCREEN; T(Bl, PN.o).setValue(15); fx(Bl, "ADBE Brightness & Contrast 2", { 1: -40, 2: 40 }); blur(Bl, 70);
var G = M.layers.addSolid([0, 0, 0], "GRADE", W, H, 1); G.adjustmentLayer = true; G.motionBlur = false;
fx(G, "ADBE Brightness & Contrast 2", { 1: 4, 2: 16 }); fx(G, "ADBE HUE SATURATION", { 4: -14 }); fx(G, "ADBE Tint", { 1: [.035, .02, .035], 2: [1, .955, .88], 3: 20 }); fx(G, "ADBE Noise", { 1: 3.2, 2: false });
// letterbox: heights measured from the reference
var B = [[0, 870], [3, 910], [4, 1035], [8.5, 1032], [10, 950], [11.5, 785], [12.0, 515], [12.8, 450], [14.0, 442], [15, 1036], [16, 1060], [18.4, 1055], [19, 920], [20.5, 730], [21.5, 432], [22.2, 570], [23.5, 505], [24.5, 540], [26.2, 890], [28, 925], [31.5, 922], [34, 780], [40.5, 762], [42.5, 975], [44, 1045], [47, 1062]];
for (var s = 0; s < 2; s++) { var b = M.layers.addSolid([0, 0, 0], s ? "BAR BOTTOM" : "BAR TOP", W + 80, 600, 1), ks = []; for (var i = 0; i < B.length; i++) { var h = (H - B[i][1]) / 2; ks.push([B[i][0], [W / 2, s ? H - h + 300 : h - 300]]); } K(T(b, PN.p), ks, 33); fx(b, "ADBE Gaussian Blur 2", { 1: 3 }); b.motionBlur = false; }
var fo = M.layers.addSolid([0, 0, 0], "FADE", W, H, 1); K(T(fo, PN.o), [[0, 100], [.35, 0], [45.6, 0], [47.8, 100]], 33);
var snd = M.layers.add(imp("score.wav")); snd.name = "SCORE"; snd.moveToEnd();
app.endUndoGroup();
