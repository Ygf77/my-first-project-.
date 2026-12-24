// Shared helpers. Plain After Effects scripting object model.
var ROOT = "/home/user/my-first-project-./ref-match/", FT = ROOT + "footage/";
var W = 1440, H = 1080, FPS = 30, ZOOM = 2000;
var items = {};
function imp(n) { if (!items[n]) items[n] = app.project.importFile(new ImportOptions(new File(FT + n))); return items[n]; }
function comp(n, d) { var c = app.project.items.addComp(n, W, H, 1, d, FPS); c.motionBlur = true; c.shutterAngle = 200; c.shutterPhase = -100; return c; }
function T(l, n) { return l.property("ADBE Transform Group").property(n); }
var PN = { p: "ADBE Position", a: "ADBE Anchor Point", s: "ADBE Scale", o: "ADBE Opacity", rx: "ADBE Rotate X", ry: "ADBE Rotate Y", rz: "ADBE Rotate Z" };
// keys: [[time, value], ...]; every key gets a long ease unless e is given (influence %)
function K(prop, ks, e) {
  var i, inf = e === undefined ? 60 : e;
  for (i = 0; i < ks.length; i++) prop.setValueAtTime(ks[i][0], ks[i][1]);
  if (inf > 0) for (i = 1; i <= prop.numKeys; i++) {
    var n = 1, vt = prop.propertyValueType;
    if (vt === PropertyValueType.TwoD) n = 2; if (vt === PropertyValueType.ThreeD) n = 3;
    var a = []; for (var j = 0; j < n; j++) a.push(new KeyframeEase(0, inf));
    prop.setTemporalEaseAtKey(i, a, a);
  }
  return prop;
}
function set(l, o) {
  if (o.d3) l.threeDLayer = true; if (o.mb !== false) l.motionBlur = true;
  for (var k in PN) if (o[k] !== undefined) { var pr = T(l, PN[k]), v = o[k];
    if (v instanceof Array && v[0] instanceof Array) K(pr, v, o.e); else if (typeof v === "string") pr.expression = v; else pr.setValue(v); }
  if (o.t0 !== undefined) l.startTime = o.t0; if (o["in"] !== undefined) l.inPoint = o["in"]; if (o.out !== undefined) l.outPoint = o.out;
  if (o.blend) l.blendingMode = BlendingMode[o.blend]; if (o.name) l.name = o.name; return l;
}
function img(c, n, o) { var l = c.layers.add(typeof n === "string" ? imp(n) : n); if (l.property("ADBE Material Options Group")) {} return set(l, o || {}); }
function fx(l, n, ps) { var e = l.property("ADBE Effect Parade").addProperty(n); for (var k in ps || {}) { var p = e.property(isNaN(+k) ? k : +k), v = ps[k]; if (v instanceof Array && v[0] instanceof Array) K(p, v); else if (typeof v === "string") p.expression = v; else p.setValue(v); } return e; }
// parenting keeps a layer where it was by rewriting its transform, so reset it first
function child(l, par, o) { l.parent = par; T(l, "ADBE Orientation").setValue([0, 0, 0]); return set(l, { p: o.p, rx: o.rx || 0, ry: o.ry || 0, rz: o.rz || 0, s: o.s || [100, 100, 100] }); }
function blur(l, v, open) { return fx(l, "ADBE Gaussian Blur 2", { 1: v, 3: !open }); }
function solid(c, col, o) { return set(c.layers.addSolid(col, "solid", W, H, 1), o || {}); }
// one-node camera: p = position keys, focus = distance keys, ap = aperture
function cam(c, o) {
  var l = c.layers.addCamera("Camera", [W / 2, H / 2]); l.autoOrient = AutoOrientType.NO_AUTO_ORIENT;
  var g = l.property("ADBE Camera Options Group"); g.property("ADBE Camera Zoom").setValue(ZOOM);
  if (o.ap) { g.property("ADBE Camera Depth of Field").setValue(1); g.property("ADBE Camera Aperture").setValue(o.ap);
    var f = g.property("ADBE Camera Focus Distance"); if (o.focus instanceof Array) K(f, o.focus); else f.setValue(o.focus || ZOOM); }
  K(T(l, PN.p), o.p, o.e); if (o.rz) K(T(l, PN.rz), o.rz, o.e); if (o.rx) K(T(l, PN.rx), o.rx, o.e); if (o.ry) K(T(l, PN.ry), o.ry, o.e); return l;
}
// lettering: one line, fitted to width o.w. Letters come up one by one out of a blur, over a thin streak of light
function words(c, line, o) {
  var d3 = o.d3 !== false, z = o.z || 0, l = c.layers.addText(line), tx = l.property("ADBE Text Properties"), d = tx.property("ADBE Text Document"), t = d.value;
  t.font = "KaushanScript-Regular"; t.fontSize = 100; t.tracking = o.tr || 110; t.fillColor = o.col || [1, .965, .9]; t.justification = ParagraphJustification.CENTER_JUSTIFY; d.setValue(t);
  var r = l.sourceRectAtTime(o.t, false), sz = 100 * o.w / r.width; t.fontSize = sz; d.setValue(t); r = l.sourceRectAtTime(o.t, false);
  var ax = r.left + r.width / 2, ay = r.top + r.height / 2, dur = o.dur || 1.1, t0 = o.t, V = function (x, y, zz) { return d3 ? [x, y, zz] : [x, y]; };
  var an = tx.property("ADBE Text Animators").addProperty("ADBE Text Animator"), pr = an.property("ADBE Text Animator Properties");
  pr.addProperty("ADBE Text Opacity").setValue(0); pr.addProperty("ADBE Text Position 3D").setValue([sz * .12, sz * .28, 0]);
  var se = an.property("ADBE Text Selectors").addProperty("ADBE Text Selector"); K(se.property("ADBE Text Percent Start"), [[t0, 0], [t0 + dur, 100]], 20);
  set(l, { d3: d3, a: V(ax, ay, 0), "in": t0, name: line, p: [[t0, V(o.x, o.y, z)], [o.out + .5, V(o.x, o.y - 10, z - 45)]], o: [[o.out, 100], [o.out + .5, 0]] });
  blur(l, [[t0, sz * .22], [t0 + dur + .25, 0], [o.out, 0], [o.out + .5, 26]]);
  fx(l, "ADBE Drop Shadow", { 1: [.05, .02, .04], 2: o.sh === undefined ? 170 : o.sh, 4: 3, 5: sz * .38 }); fx(l, "ADBE Glo2", { 2: 35, 3: sz * .4, 4: o.glow || .42 }); l.outPoint = o.out + .55;
  var g = img(c, "glow.png", { d3: d3, p: V(o.x, o.y, z + 3), s: V(o.w / 800 * 205, sz / 800 * 150, 100), o: [[t0, 0], [t0 + .8, o.streak || 26], [o.out, o.streak || 26], [o.out + .5, 0]], blend: "SCREEN", "in": t0, out: o.out + .55, name: "streak" }); g.moveAfter(l);
  return l;
}
