// AI-generated port of cube_core.h (Claude)
// Plain JavaScript (ES2019, no modules, no dependencies) port of the LED cube geometry and effects in
// /home/claude/cubefx/cube_core.h (namespace cube). Exposes one global `CubeFX`; also module.exports for Node.
// Integer semantics (uint8/16/32 wraparound, integer division, int casts) follow the C++. Floats are doubles
// rounded with Math.fround at the places where the C++ uses single precision, so frames match closely but not bit for bit.
//
// Usage:
//   const geo = CubeFX.buildGeo({}, 1032);                 // cfg fields default to the firmware Config
//   const run = CubeFX.createRunner(geo, cfg);
//   run.render(effectId, {speed,intensity,c1,c2,c3,o1,o2,o3,usePal,pal,bpm}, performance.now()|0, outRGB /*Uint8Array(len*3)*/);
//
// Default random: xorshift32 (x^=x<<13; x^=x>>>17; x^=x<<5), rand8 = (x>>>8)&255; seed with CubeFX.seedRand(n).
// Default sin16 / noise8 are the same stand-ins as the desktop harness sim.cpp (not WLED's sin16/perlin8).
(function (root) {
  'use strict';
  var F = Math.fround, NUM_WIRES = 6, NUM_EDGES = 12, MAX_LEDS = 2048, MAX_TOUCH = 12;
  var K127 = F(1 / 127), K255 = F(1 / 255);
  var WIRE_PATH = [[0, 2, 6, 4, 5], [0, 1, 3, 2, 6], [0, 2, 3, 7, 6], [0, 4, 5, 1, 3], [0, 1, 5, 7, 3], [0, 4, 6, 7, 5]];
  var WIRE_COLOR = [0xFF3B6B, 0x16C7C7, 0xFFB000, 0x9A6BFF, 0x3D8BFF, 0x4FD16A];
  var GRP = { VERT: 1, TOP: 2, BOTTOM: 4, FRONT: 8, BACK: 16, LEFT: 32, RIGHT: 64 };

  // ---------- pluggable math (same stand-ins as sim.cpp) ----------
  var rs = 1;
  function seedRand(n) { rs = (n >>> 0) || 1; }
  function rand8() { rs ^= rs << 13; rs >>>= 0; rs ^= rs >>> 17; rs ^= rs << 5; rs >>>= 0; return (rs >>> 8) & 255; }
  function sin16(x) { return Math.trunc(32767.0 * Math.sin((x & 0xFFFF) * (2.0 * Math.PI / 65536.0))); }
  function hashf(x, y, z) {
    var h = (Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(z, 2147483647)) >>> 0;
    h = Math.imul((h ^ (h >>> 13)) >>> 0, 1274126177) >>> 0;
    return F(((h ^ (h >>> 16)) & 0xFFFF) / 65535);
  }
  function noise8(x, y, z) {
    var fx = F((x & 0xFFFF) / 256), fy = F((y & 0xFFFF) / 256), fz = F((z & 0xFFFF) / 256);
    var ix = Math.trunc(fx), iy = Math.trunc(fy), iz = Math.trunc(fz);
    var tx = F(fx - ix), ty = F(fy - iy), tz = F(fz - iz);
    function s(t) { return F(F(t * t) * F(3 - F(2 * t))); }
    tx = s(tx); ty = s(ty); tz = s(tz);
    var v = 0;
    for (var dz = 0; dz < 2; dz++) for (var dy = 0; dy < 2; dy++) for (var dx = 0; dx < 2; dx++) {
      var wgt = F(F((dx ? tx : F(1 - tx)) * (dy ? ty : F(1 - ty))) * (dz ? tz : F(1 - tz)));
      v = F(v + F(hashf(ix + dx, iy + dy, iz + dz) * wgt));
    }
    var r = F(40 + F(v * 175));
    return Math.trunc(r < 0 ? 0 : (r > 255 ? 255 : r));
  }
  var math = { sin16: sin16, noise8: noise8, rand8: rand8, sqrtf: function (x) { return F(Math.sqrt(x)); } };

  // ---------- colour helpers ----------
  function rgb(r, g, b) { return ((r & 255) << 16 | (g & 255) << 8 | (b & 255)) >>> 0; }
  function scale(c, s) { return rgb((((c >>> 16) & 255) * s) >> 8, (((c >>> 8) & 255) * s) >> 8, ((c & 255) * s) >> 8); }
  function addSat(a, b) {
    var r = ((a >>> 16) & 255) + ((b >>> 16) & 255), g = ((a >>> 8) & 255) + ((b >>> 8) & 255), bl = (a & 255) + (b & 255);
    return rgb(r > 255 ? 255 : r, g > 255 ? 255 : g, bl > 255 ? 255 : bl);
  }
  function lerpC(a, b, f) { return addSat(scale(a, 255 - f), scale(b, f)); }
  var STOPS = [0, 70, 150, 215, 255], COLS = [0x000000, 0x006A66, 0x00E6C8, 0xFFF4E0, 0xFF7A10];
  function roots(i) {
    for (var s = 0; s < 4; s++) if (i <= STOPS[s + 1]) {
      var span = STOPS[s + 1] - STOPS[s];
      return lerpC(COLS[s], COLS[s + 1], Math.floor(((i - STOPS[s]) * 255) / (span || 1)) & 255);
    }
    return COLS[4];
  }
  function clamp01(v) { return v < 0 ? 0 : (v > 1 ? 1 : v); }
  function u8(v) { return Math.trunc(F(clamp01(v) * 255)) & 255; }
  function popcount3(v) { return (v & 1) + ((v >> 1) & 1) + ((v >> 2) & 1); }
  function sinT(turns) { return F(CubeFX.math.sin16(Math.trunc(F(turns * 65536)) & 0xFFFF) * F(1 / 32767)); }
  function wx(g, L) { return F(g.x[L] * K127); }
  function wy(g, L) { return F(g.y[L] * K127); }
  function wz(g, L) { return F(g.z[L] * K127); }

  // ---------- geometry ----------
  function defaultCfg(cfg) {
    cfg = cfg || {};
    return {
      ledsPerWire: cfg.ledsPerWire != null ? cfg.ledsPerWire : 172, ledsPerEdge: cfg.ledsPerEdge != null ? cfg.ledsPerEdge : 43,
      cornerGap: cfg.cornerGap != null ? cfg.cornerGap : 0, order: cfg.order ? cfg.order.slice() : [0, 1, 2, 3, 4, 5],
      reversed: cfg.reversed ? cfg.reversed.slice() : [false, false, false, false, false, false],
      up: cfg.up != null ? cfg.up : 4, front: cfg.front != null ? cfg.front : 2
    };
  }
  function axisVec(code) { var v = [0, 0, 0]; v[code >> 1] = (code & 1) ? -1 : 1; return v; }

  function buildGeo(cfgIn, stripLen) {
    var cfg = defaultCfg(cfgIn), i, k, e, n = 0;
    var g = { edgeA: new Uint8Array(NUM_EDGES), edgeB: new Uint8Array(NUM_EDGES), cornerW: [], edgeGroup: new Uint8Array(NUM_EDGES), orientationOk: true };
    for (var a = 0; a < 8; a++) for (var bit = 4; bit >= 1; bit >>= 1) if (!(a & bit)) { g.edgeA[n] = a; g.edgeB[n] = a | bit; n++; }
    g.orientationOk = (cfg.up >> 1) !== (cfg.front >> 1) && cfg.up < 6 && cfg.front < 6;
    if (!g.orientationOk) { cfg.up = 4; cfg.front = 2; }
    var u = axisVec(cfg.up), f = axisVec(cfg.front), d = [-f[0], -f[1], -f[2]];
    var r = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]];
    function toWorld(p) {
      var c = [F(2 * p[0] - 1), F(2 * p[1] - 1), F(2 * p[2] - 1)];
      return [F(F(F(c[0] * r[0]) + F(c[1] * r[1])) + F(c[2] * r[2])), F(F(F(c[0] * d[0]) + F(c[1] * d[1])) + F(c[2] * d[2])),
        F(F(F(c[0] * u[0]) + F(c[1] * u[1])) + F(c[2] * u[2]))];
    }
    for (k = 0; k < 8; k++) g.cornerW.push(toWorld([(k >> 2) & 1, (k >> 1) & 1, k & 1]));
    for (e = 0; e < NUM_EDGES; e++) {
      var A = g.cornerW[g.edgeA[e]], B = g.cornerW[g.edgeB[e]], m = 0;
      if (A[2] !== B[2]) m |= GRP.VERT;
      if (A[2] > 0 && B[2] > 0) m |= GRP.TOP;
      if (A[2] < 0 && B[2] < 0) m |= GRP.BOTTOM;
      if (A[1] < 0 && B[1] < 0) m |= GRP.FRONT;
      if (A[1] > 0 && B[1] > 0) m |= GRP.BACK;
      if (A[0] < 0 && B[0] < 0) m |= GRP.LEFT;
      if (A[0] > 0 && B[0] > 0) m |= GRP.RIGHT;
      g.edgeGroup[e] = m;
    }
    var cnt = Math.min(stripLen, MAX_LEDS);
    g.count = cnt; g.x = new Int8Array(cnt); g.y = new Int8Array(cnt); g.z = new Int8Array(cnt);
    g.edge = new Uint8Array(cnt).fill(255); g.t = new Uint8Array(cnt); g.wire = new Uint8Array(cnt); g.dataIdx = new Uint16Array(cnt);
    var E = cfg.ledsPerEdge || 1, pitch = E + cfg.cornerGap;
    function edgeIndex(a2, b2) {
      if (a2 > b2) { var s = a2; a2 = b2; b2 = s; }
      for (var q = 0; q < NUM_EDGES; q++) if (g.edgeA[q] === a2 && g.edgeB[q] === b2) return q;
      return -1;
    }
    for (k = 0; k < NUM_WIRES; k++) {
      var path = WIRE_PATH[cfg.order[k] % NUM_WIRES];
      for (var j = 0; j < cfg.ledsPerWire; j++) {
        var gi = k * cfg.ledsPerWire + j;
        if (gi >= cnt) break;
        var jj = cfg.reversed[k] ? (cfg.ledsPerWire - 1 - j) : j;
        var s2 = Math.floor(jj / pitch), rr = jj % pitch;
        g.wire[gi] = k; g.dataIdx[gi] = j;
        if (s2 >= 4 || rr >= E) continue;
        var pa = path[s2], pb = path[s2 + 1], t = F((rr + 0.5) / E), p = [0, 0, 0];
        for (var ax = 0; ax < 3; ax++) {
          var va = (pa >> (2 - ax)) & 1, vb = (pb >> (2 - ax)) & 1;
          p[ax] = F(va + F(F(vb - va) * t));
        }
        var w = toWorld(p);
        g.x[gi] = Math.trunc(F(w[0] * 127)); g.y[gi] = Math.trunc(F(w[1] * 127)); g.z[gi] = Math.trunc(F(w[2] * 127));
        g.edge[gi] = edgeIndex(pa, pb) & 255;
        g.t[gi] = Math.trunc(F((pa < pb ? t : F(1 - t)) * 255)) & 255;
      }
    }
    return g;
  }

  // Graph distance (in edges) from corner src to LED index L, walking along the cube's edges.
  function graphDist(g, L, src) {
    var a = g.edgeA[g.edge[L]], b = g.edgeB[g.edge[L]], t = F(g.t[L] * K255);
    var da = F(popcount3(a ^ src) + t), db = F(popcount3(b ^ src) + F(1 - t));
    return da < db ? da : db;
  }
  // LED index for effect pixel i, or -1 if dark/out of range.
  function ledFor(c, g, i) { var gi = c.start + i; return (gi >= g.count || g.edge[gi] >= NUM_EDGES) ? -1 : gi; }
  function colorAt(c, idx, bri) { return scale(c.usePal ? c.pal(idx) : roots(idx), bri); }
  function beatsPerMs(c) { var bpm = c.bpm ? c.bpm : F(60 + F(c.speed * F(120 / 255))); return F(bpm / 60000); }

  // ---------- test effects ----------
  function fxWireIdSolid(c, g, cfg) {
    var bri = 60 + Math.floor((c.intensity * 195) / 255);
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      c.set(i, L >= 0 ? scale(WIRE_COLOR[cfg.order[g.wire[L]] % NUM_WIRES], bri) : 0);
    }
  }
  function fxWireId(c, g, cfg) {
    var W = cfg.ledsPerWire, headSpan = W + 30;
    var head = Math.floor(Math.floor((Math.imul(c.now, 20 + c.speed) >>> 0) / 2000) % Math.trunc(headSpan));
    var pitch = (cfg.ledsPerEdge + cfg.cornerGap) || 1;
    for (var i = 0; i < c.len; i++) {
      var gi = c.start + i;
      if (gi >= g.count || g.edge[gi] >= NUM_EDGES) { c.set(i, 0); continue; }
      var base = WIRE_COLOR[cfg.order[g.wire[gi]] % NUM_WIRES];
      var pathPos = cfg.reversed[g.wire[gi]] ? (W - 1 - g.dataIdx[gi]) : g.dataIdx[gi];
      var d = head - g.dataIdx[gi];
      var col = scale(base, 40);
      if (d >= 0 && d < 24) col = lerpC(scale(base, 40), addSat(base, 0x202020), u8(F(1 - F(d / 24))));
      if (pathPos % pitch === 0) col = 0xFFFFFF;
      c.set(i, col);
    }
  }
  function fxEdgeWalker(c, g, cfg) {
    var sel = (c.intensity * 13) >> 8;
    if (sel >= NUM_EDGES) sel = Math.floor(c.now / (400 + (255 - c.speed) * 12)) % NUM_EDGES;
    c.aux0 = sel;
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0 || g.edge[L] !== sel) { c.set(i, 0); continue; }
      c.set(i, scale(WIRE_COLOR[cfg.order[g.wire[L]] % NUM_WIRES], 30 + Math.floor((g.t[L] * 225) / 255)));
    }
  }
  var AXIS_COL = [0xFF0000, 0x00FF00, 0x0000FF];
  function fxAxisTest(c, g) {
    var period = 1500 + (255 - c.speed) * 16, phase = Math.floor(c.now / period) % 3;
    var pos = F(-1.2 + F(F(2.4 * F(c.now % period)) / period));
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var v = phase === 0 ? wz(g, L) : (phase === 1 ? wx(g, L) : wy(g, L));
      var b = F(1 - F(F(v > pos ? v - pos : pos - v) / F(0.22)));
      c.set(i, scale(AXIS_COL[phase], u8(b > 0 ? b : F(0.04))));
    }
  }

  // ---------- show effects ----------
  function fxPlaneSweep(c, g) {
    var mode = Math.floor(c.c1 / 52);
    var tm = F(F(c.now) * F(F(0.00008) + F(c.speed * F(0.0000035))));
    var ph = F(tm - (Math.trunc(tm) | 0));
    var pos = c.o1 ? F(sinT(F(tm * 0.5)) * F(1.35)) : F(F(-1.35) + F(F(2.7) * ph));
    var dir = c.o1 ? (sinT(F(F(tm * 0.5) + 0.25)) >= 0 ? 1 : -1) : 1;
    var th = F(F(0.06) + F(c.intensity * F(0.5 / 255)));
    var nx = 0, ny = 0, nz = 1;
    if (mode === 1) { nx = 1; nz = 0; } else if (mode === 2) { ny = 1; nz = 0; }
    else if (mode === 3) { nx = ny = nz = F(0.57735); }
    else if (mode === 4) {
      var a = F(tm * F(0.31)), b = F(tm * F(0.17));
      nx = F(sinT(a) * sinT(F(b + 0.25))); ny = F(sinT(F(a + 0.25)) * sinT(F(b + 0.25))); nz = sinT(b);
    }
    var trail = F(F(0.05) + F(c.c2 * F(1.6 / 255)));
    function planeLevel(d, p, dr) {
      var off = F(F(d - p) * dr);
      var e = clamp01(F(1 - F((off > 0 ? off : -off) / th)));
      e = F(e * e);
      if (off < 0) { var tl = F(clamp01(F(1 + F(off / trail))) * F(0.55)); tl = F(tl * tl); if (tl > e) e = tl; }
      return e;
    }
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var d = F(F(F(wx(g, L) * nx) + F(wy(g, L) * ny)) + F(wz(g, L) * nz));
      var e = planeLevel(d, pos, dir);
      if (c.o2) { var e2 = planeLevel(d, -pos, -dir); if (e2 > e) e = e2; }
      c.set(i, colorAt(c, Math.trunc(F(40 + F(e * 215))) & 255, u8(e)));
    }
  }

  function fxRootLightning(c, g) {
    var m = CubeFX.math, d = c.data(NUM_EDGES + 1);
    var grow = 220 + (255 - c.speed) * 6, gap = 150 + (255 - c.intensity) * 9;
    if (c.call === 0 || ((c.now - c.step) >>> 0) > grow * 2 + gap) {
      c.step = c.now;
      for (var e = 0; e < NUM_EDGES; e++) d[e] = m.rand8();
      d[NUM_EDGES] = c.o1 ? (m.rand8() & 7) : (c.c1 >> 5);
    }
    var el = F((c.now - c.step) >>> 0);
    var front = F(F(el / grow) * F(3.4));
    var fade = el > grow ? clamp01(F(1 - F(F(el - grow) / grow))) : 1;
    var flash = (el > grow && el < grow + 90) ? F(1 - F(F(el - grow) / 90)) : 0;
    var src = d[NUM_EDGES], glow = F(c.c2 * F(F(0.22) / 255)), tq = (c.now >>> 3) & 0xFFFF;
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var nz = m.noise8(((g.x[L] + 128) * 6) & 0xFFFF, ((g.z[L] + 128) * 6 + tq) & 0xFFFF, ((g.y[L] + 128) * 6) & 0xFFFF);
      var base = F(glow * F(F(0.35) + F(nz / 255)));
      var baseCol = colorAt(c, u8(F(0.32)), u8(base));
      var r = d[g.edge[L]];
      if (r > 215) { c.set(i, baseCol); continue; }
      var dist = F(graphDist(g, L, src) + F(r * F(0.6 / 255)));
      if (dist > front) { c.set(i, baseCol); continue; }
      var behind = F(front - dist);
      var e2 = behind < 0.25 ? 1 : F(F(0.35) + F(F(0.65) / F(1 + F(behind * 3))));
      e2 = F(F(e2 * fade) + F(flash * F(0.8)));
      e2 = F(e2 * F(F(0.75) + F((m.rand8() & 63) * F(0.25 / 63))));
      c.set(i, addSat(baseCol, colorAt(c, u8(F(F(0.25) + F(e2 * F(0.75)))), u8(e2))));
    }
  }

  function fxCornerPulse(c, g) {
    var m = CubeFX.math, NS = 4, buf = c.data(8 * NS), dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
    var beatMs = Math.trunc(F(1 / beatsPerMs(c)));          // uint32_t(1.f / bpms)
    var k;
    if (c.call === 0) { for (k = 0; k < NS; k++) dv.setUint32(k * 8, 0, true); c.step = (c.now - beatMs) >>> 0; }
    if (((c.now - c.step) >>> 0) >= beatMs) {
      c.step = (c.step + beatMs) >>> 0; if (((c.now - c.step) >>> 0) > beatMs) c.step = c.now;
      var n = c.aux0 = (c.aux0 + 1) & 0xFFFF, o = (n % NS) * 8;
      dv.setUint32(o, c.now, true); dv.setUint8(o + 4, c.o1 ? (m.rand8() & 7) : (n & 7)); dv.setUint8(o + 5, (n * 37) & 255);
    }
    var th = F(F(0.12) + F(c.intensity * F(0.5 / 255)));
    var vel = F(F(3.6) / F(beatMs * F(1.6)));
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var col = 0;
      for (k = 0; k < NS; k++) {
        var t0 = dv.getUint32(k * 8, true);
        if (!t0) continue;
        var r = F(F((c.now - t0) >>> 0) * vel);
        if (r > 4) continue;
        var P = g.cornerW[dv.getUint8(k * 8 + 4)];
        var dx = F(wx(g, L) - P[0]), dy = F(wy(g, L) - P[1]), dz = F(wz(g, L) - P[2]);
        var dist = m.sqrtf(F(F(F(dx * dx) + F(dy * dy)) + F(dz * dz)));
        var e = F(clamp01(F(1 - F(F(dist > r ? dist - r : r - dist) / th))) * clamp01(F(F(1.2) - F(r / F(3.6)))));
        if (e > 0) col = addSat(col, colorAt(c, c.usePal ? (Math.trunc(F(dv.getUint8(k * 8 + 5) + F(dist * 40))) & 255) : u8(F(F(0.3) + F(e * F(0.7)))), u8(e)));
      }
      c.set(i, col);
    }
  }

  function fxInterference(c, g) {
    var m = CubeFX.math, t = F(F(c.now) * F(0.001));
    var w = F(F(0.15) + F(c.speed * F(1.2 / 255))), k = F(F(0.8) + F(c.c1 * F(3.5 / 255)));
    var ns = c.o1 ? 3 : 2, S = [], s;
    for (s = 0; s < ns; s++) {
      var a = F(F(t * F(F(0.05) + F(s * F(0.031)))) + F(s * F(0.33)));
      S.push([F(F(0.8) * sinT(a)), F(F(0.8) * sinT(F(F(a * F(1.3)) + 0.25))), F(F(0.8) * sinT(F(F(a * F(0.7)) + 0.5)))]);
    }
    var gamma = F(1 + F(c.intensity * F(5 / 255)));
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var v = 0;
      for (s = 0; s < ns; s++) {
        var dx = F(wx(g, L) - S[s][0]), dy = F(wy(g, L) - S[s][1]), dz = F(wz(g, L) - S[s][2]);
        v = F(v + sinT(F(F(m.sqrtf(F(F(F(dx * dx) + F(dy * dy)) + F(dz * dz))) * k) - F(t * w))));
      }
      var e = clamp01(F(F(F(v / ns) + 1) * F(0.5)));
      var b = e; for (var p = 1; p < gamma; p += 1) b = F(b * e);
      c.set(i, colorAt(c, u8(e), u8(b)));
    }
  }

  function fxNoiseField(c, g) {
    var m = CubeFX.math, t = Math.imul(c.now, 1 + (c.speed >> 4)) >>> 0;
    var sc = F(40 + F(c.c1 * F(220 / 255))), t12 = Math.floor(t / 12), t20 = Math.floor(t / 20);
    var gain = F(1 + F(c.intensity / 64));                   // 1.f + c.intensity / 64.f
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var nx = Math.trunc(F(F(wx(g, L) + 1) * sc)) & 0xFFFF, ny = Math.trunc(F(F(wy(g, L) + 1) * sc)) & 0xFFFF;
      var nz = (Math.trunc(F(F(wz(g, L) + 1) * sc)) - (c.o1 ? t12 : 0)) & 0xFFFF;   // integer subtraction, wraps like the C++
      var n = m.noise8((nx * 16) & 0xFFFF, (ny * 16 + (c.o1 ? 0 : t12)) & 0xFFFF, (nz * 16 + t20) & 0xFFFF);
      var e = clamp01(F(F(F(F(n - 128) * gain) / 255) + 0.5));
      c.set(i, colorAt(c, u8(e), u8(F(e * e))));
    }
  }

  var STROBE_SEQ = [GRP.VERT, GRP.TOP, GRP.BOTTOM, GRP.FRONT, GRP.BACK, GRP.LEFT, GRP.RIGHT, 0xFF];
  function fxBpmStrobe(c, g) {
    var m = CubeFX.math, bpms = F(beatsPerMs(c) * (c.o1 ? 2 : 1));
    var beatMs = Math.trunc(F(1 / bpms));
    if (c.call === 0) c.step = c.now;
    if (((c.now - c.step) >>> 0) >= beatMs) {
      c.step = (c.step + beatMs) >>> 0; if (((c.now - c.step) >>> 0) > beatMs) c.step = c.now;
      c.aux0 = c.o2 ? (m.rand8() & 7) : ((c.aux0 + 1) & 7);
    }
    var grp = STROBE_SEQ[c.aux0 & 7];
    var age = F(F((c.now - c.step) >>> 0) / beatMs);
    var decay = F(F(0.08) + F(c.intensity * F(0.85 / 255)));
    var e = clamp01(F(1 - F(age / decay)));
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0 || !(g.edgeGroup[g.edge[L]] & grp)) { c.set(i, 0); continue; }
      c.set(i, colorAt(c, c.usePal ? ((c.aux0 * 32) & 255) : u8(F(F(0.55) + F(e * F(0.45)))), u8(e)));
    }
  }

  // WLED metadata strings, copied from cube_fx.cpp (_data_CUBE_*).
  var FX = [
    ['Cube Test: Wire ID@,Brightness;;;1;ix=200', fxWireIdSolid],
    ['Cube Test: Wire ID Pulse@Pulse speed;;;1;sx=128', fxWireId],
    ['Cube Test: Edge Walker@Auto speed,Edge (max = auto);;;1;sx=128,ix=0', fxEdgeWalker],
    ['Cube Test: Axis Sweep@Speed;;;1;sx=128', fxAxisTest],
    ['Cube: Plane Sweep@Speed,Thickness,Direction,Trail,,Bounce,Two planes;;!;1;sx=96,ix=110,c1=0,c2=120,pal=0', fxPlaneSweep],
    ['Cube: Root Lightning@Growth,Strike rate,Corner,Root glow,,Random corner;;!;1;sx=160,ix=150,c1=0,c2=128,o1=1,pal=0', fxRootLightning],
    ['Cube: Corner Pulse@BPM,Thickness,,,,Random corner;;!;1;sx=145,ix=90,pal=0', fxCornerPulse],
    ['Cube: Interference@Wave speed,Contrast,Wavelength,,,Three sources;;!;1;sx=90,ix=96,c1=100,pal=0', fxInterference],
    ['Cube: Noise Field@Flow,Contrast,Scale,,,Rise;;!;1;sx=64,ix=96,c1=96,o1=1,pal=0', fxNoiseField],
    ['Cube: BPM Strobe@BPM,Decay,,,,Double time,Random order;;!;1;sx=145,ix=96,pal=0', fxBpmStrobe]
  ];
  var effects = FX.map(function (f, i) { return { id: i, name: f[0].split('@')[0], meta: f[0], fn: f[1] }; });

  // Parses a WLED effect metadata string: "Name@s1,s2,s3,s4,s5,o1,o2,o3;colors;palette;flags;defaults".
  function presetsFromMeta(meta) {
    var at = meta.indexOf('@'), rest = at >= 0 ? meta.slice(at + 1) : '', parts = rest.split(';');
    var labels = (parts[0] || '').split(',').map(function (s) { return s.trim(); });
    if (labels[0] === '!') labels[0] = 'Speed';
    if (labels[1] === '!') labels[1] = 'Intensity';
    while (labels.length < 8) labels.push('');
    var defaults = { sx: 128, ix: 128, c1: 0, c2: 0, c3: 0, o1: false, o2: false, o3: false, pal: 0 };
    (parts[4] || '').split(',').forEach(function (kv) {
      var q = kv.split('='), key = q[0].trim(), val = parseInt(q[1], 10);
      if (!(key in defaults) || isNaN(val)) return;
      defaults[key] = key[0] === 'o' ? val !== 0 : val;
    });
    return { sliders: labels.slice(0, 5), options: labels.slice(5, 8), defaults: defaults, usesPalette: (parts[2] || '') !== '' };
  }

  // ---------- runner (SEGENV equivalent) ----------
  function Ctx(geo, cfg) { this.geo = geo; this.cfg = cfg; this.reset(); }
  Ctx.prototype.reset = function () { this.step = 0; this.aux0 = 0; this.aux1 = 0; this.buf = null; this.call = 0; };
  Ctx.prototype.data = function (n) { if (!this.buf || this.buf.length !== n) this.buf = new Uint8Array(n); return this.buf; };
  Ctx.prototype.set = function (i, col) { var o = this.out, j = i * 3; o[j] = (col >>> 16) & 255; o[j + 1] = (col >>> 8) & 255; o[j + 2] = col & 255; };

  function createRunner(geo, cfgIn) {
    var cfg = defaultCfg(cfgIn), ctx = new Ctx(geo, cfg), cur = -1;
    return {
      state: ctx,
      reset: function () { ctx.reset(); cur = -1; },
      render: function (effectId, p, nowMs, outRGB) {
        var fx = effects[effectId];
        if (!fx) throw new Error('unknown effect ' + effectId);
        if (effectId !== cur) { ctx.reset(); cur = effectId; }
        p = p || {};
        ctx.now = nowMs >>> 0; ctx.speed = p.speed != null ? p.speed & 255 : 128; ctx.intensity = p.intensity != null ? p.intensity & 255 : 128;
        ctx.c1 = (p.c1 || 0) & 255; ctx.c2 = (p.c2 || 0) & 255; ctx.c3 = (p.c3 || 0) & 255;
        ctx.o1 = !!p.o1; ctx.o2 = !!p.o2; ctx.o3 = !!p.o3; ctx.usePal = !!p.usePal; ctx.bpm = p.bpm || 0;
        ctx.pal = p.pal || roots; ctx.out = outRGB; ctx.start = 0; ctx.len = Math.min(geo.count, Math.floor(outRGB.length / 3));
        fx.fn(ctx, geo, cfg);
        ctx.call = (ctx.call + 1) >>> 0;
        return outRGB;
      }
    };
  }

  // ---------- touch overlay (cube::TouchState) ----------
  var Touch = {
    create: function () {
      var t = []; for (var i = 0; i < MAX_TOUCH; i++) t.push({ t0: 0, dur: 0, kind: 0, id: 0, col: 0 });
      return { t: t, next: 0 };
    },
    // kind 1 = edge, 2 = corner, 0 = free; dur 0 = hold until cleared
    add: function (s, kind, id, col, dur, now) {
      var t = s.t[s.next]; s.next = (s.next + 1) % MAX_TOUCH;
      t.t0 = (now >>> 0) || 1; t.kind = kind; t.id = id & 255; t.col = col >>> 0; t.dur = dur & 0xFFFF;
    },
    clear: function (s) { s.t.forEach(function (t) { t.kind = 0; }); },
    // Colour to add on top of the running effect for LED index i (0 = nothing).
    color: function (s, g, i, now) {
      var out = 0;
      for (var k = 0; k < MAX_TOUCH; k++) {
        var t = s.t[k];
        if (!t.kind) continue;
        var age = F((now - t.t0) >>> 0), life = t.dur ? clamp01(F(1 - F(age / t.dur))) : 1;
        if (life <= 0) continue;
        var e = 0;
        if (t.kind === 1 && g.edge[i] === t.id) e = life;
        else if (t.kind === 2 && g.edge[i] < NUM_EDGES) {
          var r = F(age / 260), d = graphDist(g, i, t.id), diff = d > r ? F(d - r) : F(r - d);
          e = F(clamp01(F(1 - F(diff / F(0.35)))) * life);
          if (d < F(0.15)) e = e > life ? e : life;
        }
        if (e > 0) out = addSat(out, scale(t.col, u8(e)));
      }
      return out;
    },
    // Adds all active touches onto outRGB in place (LEDs not on an edge are skipped).
    apply: function (s, g, outRGB, now) {
      for (var i = 0; i < g.count && i * 3 + 2 < outRGB.length; i++) {
        if (g.edge[i] >= NUM_EDGES) continue;
        var c = Touch.color(s, g, i, now >>> 0);
        if (c) { var o = addSat(rgb(outRGB[i * 3], outRGB[i * 3 + 1], outRGB[i * 3 + 2]), c); outRGB[i * 3] = o >>> 16 & 255; outRGB[i * 3 + 1] = o >>> 8 & 255; outRGB[i * 3 + 2] = o & 255; }
      }
    }
  };

  var CubeFX = {
    buildGeo: buildGeo, effects: effects, createRunner: createRunner, presetsFromMeta: presetsFromMeta, Touch: Touch,
    touchColor: Touch.color, addTouch: Touch.add, math: math, seedRand: seedRand,
    WIRE_COLOR: WIRE_COLOR, WIRE_PATH: WIRE_PATH, GRP: GRP, roots: roots, graphDist: graphDist, defaultCfg: defaultCfg
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = CubeFX;
  root.CubeFX = CubeFX;
})(typeof globalThis !== 'undefined' ? globalThis : (typeof self !== 'undefined' ? self : this));
// AI: end
