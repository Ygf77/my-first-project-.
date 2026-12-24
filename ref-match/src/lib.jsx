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
// lettering: whole Arabic words, each rising out of a blur; words read right to left
function words(c, list, o) {
  var sz = o.size || 96, gap = o.gap || sz * .42, L = [], tw = 0, i, x;
  for (i = 0; i < list.length; i++) {
    var l = c.layers.addText(list[i]), d = l.property("ADBE Text Properties").property("ADBE Text Document"), t = d.value;
    t.font = "ArefRuqaa-Regular"; t.fontSize = sz; t.fillColor = o.col || [1, .965, .9]; t.justification = ParagraphJustification.CENTER_JUSTIFY; d.setValue(t);
    var r = l.sourceRectAtTime(0, false); L.push([l, r]); tw += r.width;
  }
  tw += gap * (list.length - 1); x = o.x + tw / 2;
  for (i = 0; i < L.length; i++) {
    var lay = L[i][0], q = L[i][1], cx = x - q.width / 2, t0 = o.t + i * (o.st || .42), z = o.z || 0, ax = q.left + q.width / 2; x -= q.width + gap;
    set(lay, { d3: o.d3 !== false, a: o.d3 === false ? [ax, -sz * .3] : [ax, -sz * .3, 0], "in": t0 });
    var A = o.d3 === false ? [cx + 10, o.y + 26] : [cx + 10, o.y + 26, z], B = o.d3 === false ? [cx, o.y] : [cx, o.y, z], C = o.d3 === false ? [cx, o.y - 8] : [cx, o.y - 8, z - 30];
    K(T(lay, PN.p), [[t0, A], [t0 + .9, B], [o.out + .5, C]], 45); T(lay, PN.p).setTemporalEaseAtKey(1, T(lay, PN.p).keyInTemporalEase(2), T(lay, PN.p).keyInTemporalEase(2));
    K(T(lay, PN.o), [[t0, 0], [t0 + .55, 100], [o.out, 100], [o.out + .5, 0]], 33); blur(lay, [[t0, 38], [t0 + .7, 0], [o.out, 0], [o.out + .5, 26]]);
    fx(lay, "ADBE Drop Shadow", { 1: [.05, .02, .04], 2: o.sh === undefined ? 150 : o.sh, 4: 3, 5: sz * .42 }); fx(lay, "ADBE Glo2", { 2: 35, 3: sz * .45, 4: o.glow || .55 }); lay.outPoint = o.out + .55; lay.name = "word " + list[i];
  }
}
