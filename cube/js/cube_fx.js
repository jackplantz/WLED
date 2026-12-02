// AI-generated port of cube_core.h (Claude)
// Plain JavaScript (ES2019, no modules, no dependencies) port of the LED cube geometry and effects in
// /home/claude/cubefx/cube_core.h (namespace cube). Exposes one global `CubeFX`; also module.exports for Node.
// Integer semantics (uint8/16/32 wraparound, integer division, int casts) follow the C++. Floats are doubles
// rounded with Math.fround at the places where the C++ uses single precision, so frames match closely but not bit for bit.
//
// Usage:
//   const geo = CubeFX.buildGeo({}, 1032);                 // cfg fields default to the firmware Config
//   const run = CubeFX.createRunner(geo, cfg);
//   run.render(effectId, {speed,intensity,c1,c2,c3,o1,o2,o3,usePal,pal,accent,bpm,beats,accOn,accLvl}, performance.now()|0, outRGB /*Uint8Array(len*3)*/);
//   bpm = show pulse (clock BPM x rate, default 120), beats = beat clock position in pulses at `now` (default now * bpm / 60000), accOn = accent colour on (default true), accLvl = accent level 0..255 (default 255 = full; scales every accent brightness).
//
// Default random: xorshift32 (x^=x<<13; x^=x>>>17; x^=x<<5), rand8 = (x>>>8)&255; seed with CubeFX.seedRand(n).
// Default sin16 / noise8 are the same stand-ins as the desktop harness sim.cpp (not WLED's sin16/perlin8).
(function (root) {
  'use strict';
  var F = Math.fround, NUM_WIRES = 6, NUM_EDGES = 12, MAX_LEDS = 2048, MAX_TOUCH = 12;
  var K127 = F(1 / 127), K255 = F(1 / 255);
  // Wire paths as measured on the cube (Emma, Nov 29): routes 1-2-3-4-8, 1-5-8-7-6, 1-2-6-7-3, 1-4-3-7-8, 1-4-8-5-6, 1-5-6-2-3
  var WIRE_PATH = [[0, 2, 6, 4, 5], [0, 1, 5, 7, 3], [0, 2, 3, 7, 6], [0, 4, 6, 7, 5], [0, 4, 5, 1, 3], [0, 1, 3, 2, 6]];
  // Test colours match the physical wire labels (Emma, Nov 29): white, brown, yellow, purple, green, orange
  var WIRE_COLOR = [0xFFFFFF, 0x7A2A08, 0xFFD000, 0x9A6BFF, 0x00D040, 0xFF5A00];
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
  // The show pulse: BPM x rate (c.bpm already is BPM x rate; 0 counts as 120). c.beats = beat clock position in pulses (double).
  function beatsPerMs(c) { var bpm = c.bpm > 0 ? F(c.bpm) : 120; return F(bpm / 60000); }
  function ifloor(x) { return Math.floor(x); }
  function frac(x) { var f = F(x - Math.floor(x)); return f >= 1 ? 0 : f; }
  // true once per pulse, locked to the beat clock, and on the first frame (uses c.step like the C++ pulse())
  function pulse(c) {
    var n = Math.floor(c.beats) >>> 0;
    if (c.call === 0 || n !== c.step) { c.step = n; return true; }
    return false;
  }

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
    var ph = frac(c.beats * 0.25), hb = frac(c.beats * 0.125), tilt = F(c.speed * K255);
    var th = F(F(0.06) + F(c.intensity * F(0.5 / 255)));
    var nx = 0, ny = 0, nz = 1, tx = F(0.57735), ty = F(0.57735), tz = F(0.57735);
    if (mode === 1) { nx = 1; nz = 0; } else if (mode === 2) { ny = 1; nz = 0; }
    else if (mode === 3) { nx = ny = nz = F(0.57735); ty = F(-0.57735); }
    else if (mode === 4) {
      var a = frac(c.beats * (0.25 * 0.31)), b = frac(c.beats * (0.25 * 0.17));
      tx = F(sinT(a) * sinT(F(b + 0.25))); ty = F(sinT(F(a + 0.25)) * sinT(F(b + 0.25))); tz = sinT(b);
    }
    nx = F(nx + F(F(tx - nx) * tilt)); ny = F(ny + F(F(ty - ny) * tilt)); nz = F(nz + F(F(tz - nz) * tilt));
    var nl = CubeFX.math.sqrtf(F(F(F(nx * nx) + F(ny * ny)) + F(nz * nz)));
    if (nl > 0.001) { nx = F(nx / nl); ny = F(ny / nl); nz = F(nz / nl); }
    var ext = F(F(F(F(0.35) + F(nx < 0 ? -nx : nx)) + F(ny < 0 ? -ny : ny)) + F(nz < 0 ? -nz : nz));
    var pos = c.o1 ? F(sinT(hb) * ext) : F(F(-ext) + F(F(2 * ext) * ph));
    var dir = c.o1 ? (sinT(F(hb + 0.25)) >= 0 ? 1 : -1) : 1;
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
      var col = colorAt(c, Math.trunc(F(40 + F(e * 215))) & 255, u8(e));
      if (e > 0.75) col = addSat(col, accentCol(c, u8(F(F(e - 0.75) * 4))));
      c.set(i, col);
    }
  }

  var ROOT_ORD = [[4, 2, 1], [4, 1, 2], [2, 4, 1], [2, 1, 4], [1, 4, 2], [1, 2, 4]];
  function fxRootLightning(c, g) {
    var m = CubeFX.math, d = c.data(NUM_EDGES + 2);
    if (pulse(c)) {
      for (var e = 0; e < NUM_EDGES; e++) d[e] = m.rand8();
      d[NUM_EDGES] = c.o1 ? (m.rand8() & 7) : (c.c1 >> 5);
      d[NUM_EDGES + 1] = m.rand8() % 6;
    }
    var src = d[NUM_EDGES], trunk = [], k;
    for (k = 0; k < NUM_EDGES; k++) trunk[k] = false;
    var q = src, o = d[NUM_EDGES + 1] % 6;
    for (k = 0; k < 3; k++) {
      var q2 = q ^ ROOT_ORD[o][k];
      for (var e2 = 0; e2 < NUM_EDGES; e2++) if ((g.edgeA[e2] === q && g.edgeB[e2] === q2) || (g.edgeA[e2] === q2 && g.edgeB[e2] === q)) trunk[e2] = true;
      q = q2;
    }
    var pf = frac(c.beats), grow = F(F(0.15) + F((255 - c.speed) * F(0.6 / 255)));
    var front = F(F(pf / grow) * F(3.4));
    var fade = pf > grow ? clamp01(F(1 - F(F(pf - grow) / F(1 - grow)))) : 1;
    var flash = (pf > grow && pf < F(grow + F(0.12))) ? F(1 - F(F(pf - grow) / F(0.12))) : 0;
    var glow = F(c.c2 * F(F(0.22) / 255)), thr = F(c.intensity * F(215 / 255)), tq = (c.now >>> 3) & 0xFFFF;
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var nz = m.noise8(((g.x[L] + 128) * 6) & 0xFFFF, ((g.z[L] + 128) * 6 + tq) & 0xFFFF, ((g.y[L] + 128) * 6) & 0xFFFF);
      var base = F(glow * F(F(0.35) + F(nz / 255)));
      var baseCol = colorAt(c, u8(F(0.32)), u8(base));
      var r = d[g.edge[L]];
      if (!trunk[g.edge[L]] && r > thr) { c.set(i, baseCol); continue; }
      var dist = F(graphDist(g, L, src) + F(r * F(0.6 / 255)));
      if (dist > front) { c.set(i, baseCol); continue; }
      var behind = F(front - dist);
      var e3 = behind < 0.25 ? 1 : F(F(0.35) + F(F(0.65) / F(1 + F(behind * 3))));
      e3 = F(F(e3 * fade) + F(flash * F(0.8)));
      e3 = F(e3 * F(F(0.75) + F((m.rand8() & 63) * F(0.25 / 63))));
      var col = addSat(baseCol, colorAt(c, u8(F(F(0.25) + F(e3 * F(0.75)))), u8(e3)));
      var ha = behind < F(0.2) ? F(F(F(1 - F(behind * 5)) * F(0.5)) * fade) : 0, aa = F(flash * F(0.6));
      if (ha > aa) aa = ha;
      if (aa > 0) col = addSat(col, accentCol(c, u8(aa)));
      c.set(i, col);
    }
  }

  function fxCornerPulse(c, g) {
    var m = CubeFX.math, NS = 4, buf = c.data(8 * NS), dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
    var beatMs = F(1 / beatsPerMs(c)), k;
    if (c.call === 0) for (k = 0; k < NS; k++) dv.setUint32(k * 8, 0, true);
    if (pulse(c)) {
      var n = Math.floor(c.beats) & 0xFFFF, o = (n % NS) * 8;
      var t0 = (c.now - Math.trunc(F(frac(c.beats) * beatMs))) >>> 0; if (!t0) t0 = 1;
      dv.setUint32(o, t0, true); dv.setUint8(o + 4, c.o1 ? (m.rand8() & 7) : (n & 7)); dv.setUint8(o + 5, (n * 37) & 255);
    }
    var ne = c.speed >> 6, th = F(F(0.12) + F(c.intensity * F(0.5 / 255)));
    var vel = F(F(3.6) / F(beatMs * F(F(0.8) + F(c.c1 * F(2.2 / 255))))), tail = F(c.c2 * F(1.2 / 255));
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var col = 0;
      for (k = 0; k < NS; k++) {
        var t0k = dv.getUint32(k * 8, true);
        if (!t0k) continue;
        var r0 = F(F((c.now - t0k) >>> 0) * vel);
        if (r0 > 4) continue;
        var P = g.cornerW[dv.getUint8(k * 8 + 4)];
        var dx = F(wx(g, L) - P[0]), dy = F(wy(g, L) - P[1]), dz = F(wz(g, L) - P[2]);
        var dist = m.sqrtf(F(F(F(dx * dx) + F(dy * dy)) + F(dz * dz)));
        var wgt = 1;
        for (var q = 0; q <= ne; q++, wgt = F(wgt * F(0.55))) {
          var r = F(r0 - F(q * F(0.42)));
          if (r <= 0) break;
          var e0 = clamp01(F(1 - F(F(dist > r ? dist - r : r - dist) / th)));
          if (dist < r && tail > 0 && q === 0) { var et = F(clamp01(F(1 - F(F(r - dist) / F(th + tail)))) * F(0.6)); if (et > e0) e0 = et; }
          e0 = F(e0 * wgt);
          var e = F(e0 * clamp01(F(F(1.2) - F(r0 / F(3.6)))));
          if (e > 0) {
            col = addSat(col, colorAt(c, c.usePal ? (Math.trunc(F(dv.getUint8(k * 8 + 5) + F(dist * 40))) & 255) : u8(F(F(0.3) + F(e * F(0.7)))), u8(e)));
            if (e0 > 0.76) col = addSat(col, accentCol(c, u8(F(F(F(e0 - 0.76) * 4) * e))));
          }
        }
      }
      c.set(i, col);
    }
  }

  function fxInterference(c, g) {
    var m = CubeFX.math, wph = frac(c.beats * 0.25);
    var k = F(F(0.8) + F(c.c1 * F(3.5 / 255)));
    var ns = c.o1 ? 3 : 2, S = [], s, drift = F(F(0.25) + F(c.c2 * F(1.5 / 255)));
    var sp = F(F(0.1) + F(c.speed * F(0.8 / 255))), DIR = [[-0.7, -0.5, -0.4], [0.7, 0.5, 0.4], [0.1, 0.8, -0.6]], tb = c.beats * 0.5;
    for (s = 0; s < ns; s++) {
      var a = tb * F(F(F(0.05) + F(s * F(0.031))) * drift) + s * 0.33;
      S.push([F(F(F(0.35) * sinT(frac(a))) + F(sp * F(DIR[s][0]))), F(F(F(0.35) * sinT(frac(a * 1.3 + 0.25))) + F(sp * F(DIR[s][1]))),
              F(F(F(0.35) * sinT(frac(a * 0.7 + 0.5))) + F(sp * F(DIR[s][2])))]);
    }
    var gamma = F(1 + F(c.intensity * F(5 / 255)));
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var v = 0;
      for (s = 0; s < ns; s++) {
        var dx = F(wx(g, L) - S[s][0]), dy = F(wy(g, L) - S[s][1]), dz = F(wz(g, L) - S[s][2]);
        v = F(v + sinT(F(F(m.sqrtf(F(F(F(dx * dx) + F(dy * dy)) + F(dz * dz))) * k) - wph)));
      }
      var e = clamp01(F(F(F(v / ns) + 1) * F(0.5)));
      var b = e; for (var p = 1; p < gamma; p += 1) b = F(b * e);
      var col = colorAt(c, u8(e), u8(b));
      if (e > 0.82) col = addSat(col, accentCol(c, u8(F(F(F(e - 0.82) * F(5.5)) * F(F(0.4) + F(F(0.6) * b))))));
      c.set(i, col);
    }
  }

  function fxNoiseField(c, g) {
    var m = CubeFX.math, t = ((Math.trunc(c.beats * 1500) >>> 0) + (Math.imul(c.now, c.speed) >>> 5)) >>> 0;
    var thr = F(c.c2 * F(0.5 / 255)), sc = F(40 + F(c.c1 * F(220 / 255))), t12 = Math.floor(t / 12), t20 = Math.floor(t / 20);
    var gain = F(1 + F(c.intensity / 64));                   // 1.f + c.intensity / 64.f
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var nx = Math.trunc(F(F(wx(g, L) + 1) * sc)) & 0xFFFF, ny = Math.trunc(F(F(wy(g, L) + 1) * sc)) & 0xFFFF;
      var nz = (Math.trunc(F(F(wz(g, L) + 1) * sc)) - (c.o1 ? t12 : 0)) & 0xFFFF;   // integer subtraction, wraps like the C++
      var n = m.noise8((nx * 16) & 0xFFFF, (ny * 16 + (c.o1 ? 0 : t12)) & 0xFFFF, (nz * 16 + t20) & 0xFFFF);
      var e = clamp01(F(F(F(F(n - 128) * gain) / 255) + 0.5));
      e = clamp01(F(F(e - thr) / F(1 - thr)));
      var col = colorAt(c, u8(e), u8(F(e * e)));
      if (e > 0.8) col = addSat(col, accentCol(c, u8(F(F(F(e - 0.8) * 5) * e))));
      c.set(i, col);
    }
  }

  var STROBE_SEQ = [GRP.VERT, GRP.TOP, GRP.BOTTOM, GRP.FRONT, GRP.BACK, GRP.LEFT, GRP.RIGHT, 0xFF];
  function fxBpmStrobe(c, g) {
    var m = CubeFX.math;
    if (pulse(c)) c.aux0 = c.o2 ? (m.rand8() & 7) : (Math.floor(c.beats) & 7);
    var grp = STROBE_SEQ[c.aux0 & 7], burst = 1 + (c.speed >> 6);
    var age = frac(F(frac(c.beats) * burst)), decay = F(F(0.08) + F(c.intensity * F(0.85 / 255)));
    var ch = F(c.c1 * F(0.4 / 255)), fl = F(c.c2 * F(0.85 / 255)), off = Math.floor(c.now / 20) & 1, accOnly = c.o1 && c.accOn;
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0 || !(g.edgeGroup[g.edge[L]] & grp)) { c.set(i, 0); continue; }
      var delay = F(ch * F(g.t[L] * K255)), ee = age < delay ? 0 : clamp01(F(1 - F(F(age - delay) / decay)));
      if (off) ee = F(ee * F(1 - fl));
      var col;
      if (accOnly) col = scale(c.accent(), accentBri(c, u8(ee)));
      else {
        col = colorAt(c, c.usePal ? ((c.aux0 * 32) & 255) : u8(F(F(0.55) + F(ee * F(0.45)))), u8(ee));
        if (ee > 0.7) col = addSat(col, accentCol(c, u8(F(F(ee - 0.7) * F(3.3)))));
      }
      c.set(i, col);
    }
  }

  // ---------- shared helpers for the new effects (mirror cube_core.h) ----------
  // AI: below section was generated by an AI
  function accentBri(c, bri) { return Math.floor((bri * c.accLvl + 127) / 255); }   // bri * accLvl / 255, rounded; exact at 255
  function accentCol(c, bri) { return c.accOn ? scale(c.accent(), accentBri(c, bri)) : 0; }
  // AI: end
  function ticker(c, ms) {
    if (c.call === 0) { c.step = c.now >>> 0; return true; }
    if (((c.now - c.step) >>> 0) >= ms) { c.step = (c.step + ms) >>> 0; if (((c.now - c.step) >>> 0) > ms) c.step = c.now >>> 0; return true; }
    return false;
  }
  function beatMsOf(c) { return Math.trunc(F(1 / beatsPerMs(c))); }
  function signedCol(c, v) {
    var e = clamp01(v < 0 ? -v : v);
    return v >= 0 ? colorAt(c, u8(F(F(0.27) + F(e * F(0.32)))), u8(e)) : colorAt(c, u8(F(F(0.84) + F(e * F(0.16)))), u8(e));
  }
  function wrap01(p) { p -= Math.trunc(p); return p < 0 ? p + 1 : p; }
  function edgeOnFace(g, e, face) {
    var bit = 4 >> (face >> 1);
    return (g.edgeA[e] & bit) === (g.edgeB[e] & bit) && (((g.edgeA[e] & bit) !== 0) === ((face & 1) !== 0));
  }
  function edgeAxis(g, e) { var x = g.edgeA[e] ^ g.edgeB[e]; return x === 4 ? 0 : (x === 2 ? 1 : 2); }
  function dtOf(c, st) { var dt = c.call === 0 ? 0 : ((c.now - st.last) >>> 0); st.last = c.now >>> 0; return dt > 100 ? 100 : dt; }

  // ---------- new effects, batch 1 ----------
  function fxWaveguide(c, g) {
    var m = CubeFX.math, N = 24, i, e, k;
    var w = c.state(function () { return { last: 0, acc: 0, r: new Int16Array(NUM_EDGES * N), l: new Int16Array(NUM_EDGES * N) }; });
    function clamp16(v) { return v > 32000 ? 32000 : (v < -32000 ? -32000 : v); }
    var dt = dtOf(c, w);
    if (pulse(c)) {
      var every = 1 + (c.c2 >> 5), n = Math.floor(c.beats) >>> 0;
      if (n % every === 0) {
        e = c.o1 ? (m.rand8() % NUM_EDGES) : (Math.floor(n / every) % 3);
        var hw = 2 + Math.floor((c.c1 * 6) / 255), mm = c.o1 ? N / 2 : 3;
        for (k = 0; k < N; k++) { var dd = k > mm ? k - mm : mm - k; if (dd < hw) w.r[e * N + k] = clamp16(w.r[e * N + k] + Math.trunc((9000 * (hw - dd)) / hw)); }
      }
    }
    w.acc = (w.acc + Math.trunc(F(dt * F(F(12 + Math.floor((c.speed * 50) / 255)) * F(beatsPerMs(c) * 500))))) >>> 0;
    var steps = Math.floor(w.acc / 1000); w.acc %= 1000; if (steps > 12) steps = 12;
    var dm = 255 - Math.floor((c.intensity * 5) / 255), inc = new Int16Array(NUM_EDGES * 2);
    for (var s = 0; s < steps; s++) {
      for (e = 0; e < NUM_EDGES; e++) { inc[e * 2] = w.l[e * N]; inc[e * 2 + 1] = w.r[e * N + N - 1]; }
      for (e = 0; e < NUM_EDGES; e++) {
        for (k = N - 1; k > 0; k--) w.r[e * N + k] = w.r[e * N + k - 1];
        for (k = 0; k < N - 1; k++) w.l[e * N + k] = w.l[e * N + k + 1];
      }
      for (var q = 0; q < 8; q++) {
        var S = 0;
        for (e = 0; e < NUM_EDGES; e++) { if (g.edgeA[e] === q) S += inc[e * 2]; else if (g.edgeB[e] === q) S += inc[e * 2 + 1]; }
        var tr = Math.trunc((2 * S) / 3);
        for (e = 0; e < NUM_EDGES; e++) {
          if (g.edgeA[e] === q) w.r[e * N] = clamp16(tr - inc[e * 2]);
          else if (g.edgeB[e] === q) w.l[e * N + N - 1] = clamp16(tr - inc[e * 2 + 1]);
        }
      }
      for (i = 0; i < NUM_EDGES * N; i++) { w.r[i] = Math.trunc((w.r[i] * dm) / 256); w.l[i] = Math.trunc((w.l[i] * dm) / 256); }
    }
    for (i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var ed = g.edge[L], pos = g.t[L] * (N - 1), i0 = Math.floor(pos / 255), f = pos % 255, i1 = i0 + 1 < N ? i0 + 1 : N - 1;
      var s0 = w.r[ed * N + i0] + w.l[ed * N + i0], s1 = w.r[ed * N + i1] + w.l[ed * N + i1];
      var v = Math.trunc((s0 * (255 - f) + s1 * f) / 255) * (1 / 7000), ee = clamp01(v < 0 ? -v : v);
      var col = c.o2 ? signedCol(c, v) : colorAt(c, u8(0.15 + ee * 0.85), u8(ee));
      if (g.t[L] < 18 || g.t[L] > 237) col = addSat(col, accentCol(c, u8(F(ee * F(0.85)))));
      c.set(i, col);
    }
  }

  function fxSynchrony(c, g) {
    var m = CubeFX.math, k;
    var s = c.state(function () { return { last: 0, ph: new Float32Array(8) }; });
    var dt = dtOf(c, s);
    if (c.call === 0) for (k = 0; k < 8; k++) s.ph[k] = m.rand8() * (1 / 256);
    if (pulse(c)) {
      var n = Math.floor(c.beats);
      if (c.o1 && (n & 7) === 0) for (k = 0; k < 8; k++) s.ph[k] = m.rand8() * (1 / 256);
    }
    var dtb = dt * beatsPerMs(c), K = c.intensity * (0.2 / 255), spread = c.c1 * (0.3 / 255), nx = new Float32Array(8);
    var pull = c.speed * (1 / 255), bph = frac(c.beats);
    for (k = 0; k < 8; k++) {
      var om = 1 + spread * ((((k * 37 + 11) & 31) - 15.5) * (1 / 15.5)), sum = 0;
      for (var bit = 1; bit <= 4; bit <<= 1) sum += sinT(s.ph[k ^ bit] - s.ph[k] - (c.o2 ? 0.5 : 0));
      var tgt = bph + ((c.o2 && (popcount3(k) & 1)) ? 0.5 : 0);
      sum = K * sum + pull * sinT(tgt - s.ph[k]);
      nx[k] = wrap01(s.ph[k] + (om + sum) * dtb);
    }
    s.ph.set(nx);
    var re = 0, im = 0;
    for (k = 0; k < 8; k++) { re += sinT(s.ph[k] + 0.25); im += sinT(s.ph[k]); }
    var R = c.o2 ? 0 : Math.sqrt(re * re + im * im) * 0.125, width = 0.25 + c.c2 * (0.7 / 255);
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var pa = s.ph[g.edgeA[g.edge[L]]], d = s.ph[g.edgeB[g.edge[L]]] - pa;
      d -= Math.trunc(d + (d >= 0 ? 0.5 : -0.5));
      var phl = wrap01(pa + d * (g.t[L] * (1 / 255))), e = clamp01(1 - phl / width);
      var col = c.o3 ? colorAt(c, u8(phl), u8(e)) : colorAt(c, u8(0.25 + e * 0.75), u8(e));
      var ra = clamp01((R - 0.55) * 3);
      if (ra > 0 && e > 0.5) col = addSat(col, accentCol(c, u8((e - 0.5) * 2 * ra)));
      c.set(i, col);
    }
  }

  function fxEdgeModes(c, g) {
    var e, ab = frac(c.beats), pn = Math.floor(c.beats), pax = ((pn % 3) + 3) % 3, ps = F(c.speed * K255);
    var n0 = 1 + Math.floor((c.c1 * 11) / 255), sp = c.intensity >> 6, mix = F(c.c2 * F(0.6 / 255));
    var cs1 = [], cs2 = [], amp = [], fla = [], md = [], tb = c.beats * 0.25;
    var d = clamp01(F(1 - F(ab / (c.o1 ? 2 : 1)))); d = F(d * d);
    var fl = clamp01(F(1 - F(ab / F(0.3))));
    for (e = 0; e < NUM_EDGES; e++) {
      var axis = edgeAxis(g, e), depth = popcount3(g.edgeA[e]), n = n0 + (c.o3 ? depth : axis) * sp, sgn = (depth & 1) ? -1 : 1;
      md[e] = n;
      cs1[e] = F(sgn * sinT(F(frac(tb * (1 + (n - 1) * 0.35)) + F(0.25))));
      cs2[e] = F(sgn * sinT(F(frac(tb * (1 + n * 0.35)) + F(0.25))));
      if (c.o1) { var fl0 = F(F(0.45) - F(F(0.3) * ps)); amp[e] = (axis === pax) ? F(fl0 + F(F(1 - fl0) * d)) : fl0; }
      else amp[e] = F(1 - F(F(F(0.4) * ps) * F(1 - d)));
      fla[e] = (axis === pax) ? F(fl * F(F(0.3) + F(F(0.7) * ps))) : 0;
    }
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      e = g.edge[L]; var tf = F(g.t[L] * K255), nn = md[e];
      var v = F(F(F(F(F(1 - mix) * sinT(F(F(F(0.5) * nn) * tf))) * cs1[e]) + F(F(mix * sinT(F(F(F(0.5) * (nn + 1)) * tf))) * cs2[e])) * amp[e]);
      var a = clamp01(v < 0 ? -v : v);
      var col = c.o2 ? signedCol(c, v) : colorAt(c, u8(F(F(0.2) + F(a * F(0.8)))), u8(a));
      if (a > 0.8) col = addSat(col, accentCol(c, u8(F(F(a - 0.8) * 4))));
      if (fla[e] > 0) {
        var fk = F(F(0.25) + F(F(0.75) * (a > 0.35 ? 1 : F(a * F(1 / 0.35)))));
        col = addSat(col, accentCol(c, u8(F(F(fla[e] * F(0.7)) * fk))));
      }
      c.set(i, col);
    }
  }

  function fxFaceWalk(c, g) {
    var m = CubeFX.math, e, k;
    var s = c.state(function () { return { h: [0, 255, 255, 255] }; });
    var tick = pulse(c);
    if (c.call === 0) { s.h = [m.rand8() % 6, 255, 255, 255]; }
    else if (tick) {
      var cur = s.h[0], a = cur >> 1, r = m.rand8() & 3, nf = 0, jump = m.rand8() < c.c1;
      for (var tries = 0; tries < 2; tries++) {
        nf = jump ? (cur ^ 1) : (((r >> 1) ? (a + 2) : (a + 1)) % 3) * 2 + (r & 1);
        if (!(c.o2 && nf === s.h[1])) break;
        r ^= 2; jump = false;
      }
      s.h = [nf, cur, s.h[1], s.h[2]];
    }
    var nl = 1 + Math.floor((c.speed * 3) / 256), age = frac(c.beats), fadeP = F(F(0.1) + F(c.intensity * F(1.9 / 255)));
    var pl = clamp01(F(1 - F(age / fadeP))), flash = c.o1 ? 0 : clamp01(F(1 - F(age / F(0.22))));
    var lvl = [], fl = [], idx = [];
    for (e = 0; e < NUM_EDGES; e++) {
      lvl[e] = 0; fl[e] = 0; idx[e] = 0;
      for (k = 0; k < nl; k++) {
        var f = s.h[k];
        if (f >= 6 || !edgeOnFace(g, e, f)) continue;
        var v = F(1 - F(F(0.22) * k));
        if (v > lvl[e]) { lvl[e] = v; idx[e] = ((f & 7) * 42 + 21) & 255; }
        if (k === 0) fl[e] = flash;
      }
      var f2 = s.h[nl];
      if (f2 < 6 && edgeOnFace(g, e, f2) && pl > lvl[e]) { lvl[e] = pl; idx[e] = ((f2 & 7) * 42 + 21) & 255; }
    }
    var hs = F(c.c2 * F(0.8 / 255));
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0 || lvl[g.edge[L]] <= 0) { c.set(i, 0); continue; }
      var tf = F(g.t[L] * K255), d = tf > 0.5 ? F(F(2 * tf) - 1) : F(1 - F(2 * tf)), ed = g.edge[L];
      var ee = F(lvl[ed] * F(1 - F(hs * d)));
      var col = colorAt(c, c.usePal ? idx[ed] : u8(F(F(0.55) + F(ee * F(0.45)))), u8(ee));
      if (fl[ed] > 0) col = addSat(col, accentCol(c, u8(F(fl[ed] * F(0.8)))));
      c.set(i, col);
    }
  }

  function simBands(c, b) {
    var nb = Math.floor(c.beats), f = frac(c.beats), k1 = F(1 - f), kick = F(F(k1 * k1) * k1), sn = (nb & 1) ? F(k1 * k1) : 0;
    var h2 = frac(c.beats * 2), hat = F(F(1 - h2) * F(1 - h2)), sw = frac(c.beats * 0.25);
    for (var i = 0; i < 16; i++) {
      var v = i < 5 ? F(kick * F(1 - F(i * F(0.13)))) : (i < 10 ? F(sn * F(0.85)) : F(hat * F(F(0.5) + F((i - 10) * F(0.1)))));
      v = F(v + F(F(F(0.12) * F(sinT(F(sw + F(i * F(0.13)))) + 1)) * F(0.5)));
      b[i] = u8(v);
    }
  }
  var POSTBAND = [1, 4, 8, 13];
  function fxRootEq(c, g) {
    var i, k;
    var s = c.state(function () { return { last: 0, topAge: new Uint16Array(4), silent: 0, env: new Uint8Array(16), peak: new Uint8Array(16), latch: new Uint8Array(4) }; });
    var dt = dtOf(c, s), b = new Uint8Array(16), live = c.audio(b);
    if (live) { var sum = 0; for (i = 0; i < 16; i++) sum += b[i]; s.silent = sum ? 0 : Math.min(60000, s.silent + dt); }
    if (!live || s.silent > 3000) simBands(c, b);
    var gain = 64 + c.intensity, dec = Math.floor((dt * 255) / (120 + c.c2 * 5)), pd = Math.floor((dt * 255) / 1800);
    var tl = F((c.speed - 128) * F(0.9 / 128));
    for (i = 0; i < 16; i++) {
      var tm = F(1 + F(tl * F((i - 7.5) * F(1 / 7.5)))); if (tm < 0.05) tm = F(0.05);
      var tg = Math.trunc(F(((b[i] * gain) >> 7) * tm)); if (tg > 255) tg = 255;
      s.env[i] = tg > s.env[i] ? tg : (s.env[i] > dec ? s.env[i] - dec : 0);
      s.peak[i] = s.env[i] >= s.peak[i] ? s.env[i] : (s.peak[i] > pd ? s.peak[i] - pd : 0);
    }
    var mode = Math.floor(c.c1 / 86), post = [], np = 0, pulse = [0, 0, 0, 0];
    for (i = 0; i < NUM_EDGES; i++) post[i] = (g.edgeGroup[i] & GRP.VERT) && np < 4 ? np++ : 255;
    for (k = 0; k < 4; k++) {
      var ev = s.env[POSTBAND[k]];
      if (ev >= 250 && !s.latch[k]) { s.latch[k] = 1; s.topAge[k] = 0; }
      if (ev < 180) s.latch[k] = 0;
      s.topAge[k] = Math.min(60000, s.topAge[k] + dt);
      pulse[k] = clamp01(1 - s.topAge[k] / 350);
    }
    var hi = (s.env[12] + s.env[13] + s.env[14] + s.env[15]) >> 2, m = CubeFX.math;
    for (i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var col = 0, tf = F(g.t[L] * K255), ed = g.edge[L];
      if (mode === 0) {
        var bpos = F(graphDist(g, L, 0) * 5), bi = Math.trunc(bpos); if (bi > 14) bi = 14;
        var fr = F(bpos - bi), lv = F(F(F(s.env[bi] * F(1 - fr)) + F(s.env[bi + 1] * fr)) * K255);
        if (c.o3 && lv < F(0.1)) lv = F(0.1);
        col = colorAt(c, u8(F(F(F(0.1) + F(lv * F(0.6))) + F(bpos * F(F(0.3) / 15)))), u8(lv));
        if (lv > 0.8) col = addSat(col, accentCol(c, u8(F(F(lv - F(0.8)) * 4))));
        if (c.o2 && bpos > 11 && m.rand8() < (hi >> 2)) col = addSat(col, accentCol(c, 200));
      } else if (mode === 1) {
        var bi2 = Math.floor((ed * 16) / 12), h = F(s.env[bi2] * K255), d = tf > 0.5 ? F(F(2 * tf) - 1) : F(1 - F(2 * tf));
        var lv2 = clamp01(F(F(F(h * F(1.1)) - d) * F(3.5)));
        if (c.o3 && lv2 < F(0.08)) lv2 = F(0.08);
        col = colorAt(c, u8(F(F(F(0.15) + F(lv2 * F(0.55))) + F(bi2 * F(F(0.3) / 15)))), u8(lv2));
        if (h > 0.8 && lv2 > 0.6) col = addSat(col, accentCol(c, u8(F(F(F(h - F(0.8)) * F(3.5)) * lv2))));
        if (c.o1) { var pk = s.peak[bi2] * (1 / 255), dd = d > pk ? d - pk : pk - d; if (dd < 0.05 && pk > 0.05) col = addSat(col, accentCol(c, 255)); }
      } else {
        var pi = post[ed];
        if (pi < 4) {
          var hl = F(F(wz(g, L) + 1) * F(0.5)), bar = F(s.env[POSTBAND[pi]] * K255), lv3 = clamp01(F(F(bar - hl) * 10));
          if (c.o3 && lv3 < F(0.07)) lv3 = F(0.07);
          col = colorAt(c, u8(F(F(0.15) + F(hl * F(0.8)))), u8(lv3));
          if (bar > F(0.05) && bar >= hl) { var tip = clamp01(F(1 - F(F(bar - hl) * 8))); col = addSat(col, accentCol(c, u8(F(F(tip * bar) * F(0.6))))); }
          if (c.o1) { var pp = s.peak[POSTBAND[pi]] * (1 / 255), d2 = hl > pp ? hl - pp : pp - hl; if (d2 < 0.06 && pp > 0.05) col = addSat(col, accentCol(c, 255)); }
          if (hl > 0.8 && pulse[pi] > 0) col = addSat(col, accentCol(c, u8(pulse[pi] * clamp01((hl - 0.8) * 5))));
        }
      }
      c.set(i, col);
    }
  }

  // ---------- new effects, batch 2 ----------
  function fxNeurons(c, g) {
    var m = CubeFX.math, NSP = 24, q, k, e;
    var s = c.state(function () {
      return { last: 0, charge: new Float32Array(8), refr: new Uint16Array(8), fireAge: new Uint16Array(8),
        edge: new Uint8Array(NSP), dir: new Uint8Array(NSP), act: new Uint8Array(NSP), inh: new Uint8Array(NSP), pos: new Uint16Array(NSP) };
    });
    var dt = dtOf(c, s); if (dt > 60) dt = 60;
    if (c.call === 0) for (q = 0; q < 8; q++) s.fireAge[q] = 60000;
    var beat = pulse(c), refrMs = Math.trunc(F(100 + F(c.speed * F(3.1))));
    var leak = Math.fround(1 - dt * ((0.2 + c.c1 * (3 / 255)) * 0.001)), ex = 220 + c.intensity * 3;
    var travel = 900 - c.c2 * 3, dp = Math.floor((dt * 65535) / travel);
    for (q = 0; q < 8; q++) {
      s.charge[q] *= leak;
      s.refr[q] = s.refr[q] > dt ? s.refr[q] - dt : 0;
      s.fireAge[q] = Math.min(60000, s.fireAge[q] + dt);
      if (m.rand8() * 1000 < dt * 51) s.charge[q] += 1000;
    }
    if (beat && c.o1) s.charge[0] += 1000;
    for (k = 0; k < NSP; k++) {
      if (!s.act[k]) continue;
      var np = s.pos[k] + dp;
      if (np < 65535) { s.pos[k] = np; continue; }
      s.act[k] = 0;
      var far = s.dir[k] ? g.edgeA[s.edge[k]] : g.edgeB[s.edge[k]];
      if (s.inh[k]) { s.charge[far] -= 450; if (s.charge[far] < 0) s.charge[far] = 0; }
      else if (!s.refr[far]) s.charge[far] += ex;
    }
    for (q = 0; q < 8; q++) {
      if (s.charge[q] < 1000 || s.refr[q]) continue;
      s.charge[q] = 0; s.refr[q] = refrMs; s.fireAge[q] = 0;
      for (e = 0; e < NUM_EDGES; e++) {
        var dir;
        if (g.edgeA[e] === q) dir = 0; else if (g.edgeB[e] === q && !c.o2) dir = 1; else continue;
        for (k = 0; k < NSP; k++) if (!s.act[k]) {
          s.edge[k] = e; s.dir[k] = dir; s.act[k] = 1; s.pos[k] = 0;
          s.inh[k] = (c.o3 && ((e * 7 + 3) % 5) === 0) ? 1 : 0;
          break;
        }
      }
    }
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var tf = g.t[L] * (1 / 255), ed = g.edge[L], A = g.edgeA[ed], B = g.edgeB[ed], col = 0;
      var gl = clamp01(1 - tf / 0.14) * clamp01(s.charge[A] * 0.001) * 0.55;
      var gb = clamp01(1 - (1 - tf) / 0.14) * clamp01(s.charge[B] * 0.001) * 0.55;
      if (gb > gl) gl = gb;
      if (gl > 0) col = colorAt(c, u8(0.3), u8(gl));
      var fa = clamp01(1 - s.fireAge[A] / 280) * clamp01(1 - tf / 0.24);
      var fb = clamp01(1 - s.fireAge[B] / 280) * clamp01(1 - (1 - tf) / 0.24);
      if (fb > fa) fa = fb;
      if (fa > 0) col = addSat(col, accentCol(c, u8(fa)));
      for (k = 0; k < NSP; k++) {
        if (!s.act[k] || s.edge[k] !== ed) continue;
        var pos01 = s.pos[k] * (1 / 65535), hp = s.dir[k] ? 1 - pos01 : pos01;
        var behind = s.dir[k] ? tf - hp : hp - tf;
        var ee = behind >= 0 ? clamp01(1 - behind / 0.4) : clamp01(1 + behind / 0.05);
        if (ee > 0) col = addSat(col, s.inh[k] ? colorAt(c, 235, u8(ee)) : colorAt(c, u8(0.25 + ee * 0.75), u8(ee)));
        if (ee > 0.8 && !s.inh[k]) col = addSat(col, accentCol(c, u8((ee - 0.8) * 3.5)));
      }
      c.set(i, col);
    }
  }

  function fxFaceStrobe(c, g) {
    var m = CubeFX.math, k, e;
    var s = c.state(function () { return { face: new Uint8Array(4).fill(255), t0: 0 }; });
    var beatMs = F(1 / beatsPerMs(c));
    if (c.call === 0) { s.face.fill(255); s.t0 = 0; }
    if (pulse(c) && (m.rand8() >= c.c2 || c.call === 0)) {
      var n = c.o2 ? 2 : 1 + (c.c1 >> 6);
      s.face.fill(255);
      for (k = 0; k < n; k++) {
        var f = 255;
        if (c.o2 && k === 1) f = s.face[0] ^ 1;
        else for (var tries = 0; tries < 12; tries++) {
          var cand = m.rand8() % 6, used = false;
          for (var j = 0; j < k; j++) if (s.face[j] === cand) used = true;
          if (!used) { f = cand; break; }
        }
        s.face[k] = f;
      }
      s.t0 = (c.now - Math.trunc(F(frac(c.beats) * beatMs))) >>> 0;
    }
    var age = (c.now - s.t0) >>> 0, dec = F(beatMs * F(F(0.12) + F(c.intensity * F(0.88 / 255)))), lv = clamp01(F(1 - F(age / dec)));
    if (c.o1 && (Math.floor(age / 25) & 1)) lv = F(lv * F(0.2));
    var spl = F(c.speed * F(0.9 / 255)), lvl = [], sl = [], idx = [], sd = [];
    for (e = 0; e < NUM_EDGES; e++) {
      lvl[e] = 0; sl[e] = 0; idx[e] = 0; sd[e] = 0;
      for (k = 0; k < 4; k++) {
        var ff = s.face[k];
        if (ff >= 6) continue;
        if (edgeOnFace(g, e, ff)) { lvl[e] = lv; idx[e] = (ff * 42 + 21) & 255; }
        else if (edgeAxis(g, e) === (ff >> 1) && lv > sl[e]) { sl[e] = lv; sd[e] = (ff & 1) ? 2 : 1; if (lvl[e] <= 0) idx[e] = (ff * 42 + 21) & 255; }
      }
    }
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var ed = g.edge[L], ee = lvl[ed];
      if (ee <= 0 && sl[ed] > 0 && spl > 0) {
        var tf = F(g.t[L] * K255), u = sd[ed] === 1 ? tf : F(1 - tf);
        ee = F(F(sl[ed] * F(0.8)) * clamp01(F(1 - F(u / spl))));
      }
      if (ee <= 0) { c.set(i, 0); continue; }
      var col = colorAt(c, c.usePal ? idx[ed] : u8(F(F(0.6) + F(ee * F(0.4)))), u8(ee));
      if (ee > 0.65) col = addSat(col, accentCol(c, u8(F(F(ee - 0.65) * F(2.8)))));
      c.set(i, col);
    }
  }

  function fxSubtractive(c, g) {
    var td = c.o1 ? Math.floor(c.beats) * 0.25 : c.beats * 0.075 + c.now * F(c.speed * F(1.5e-6)), a;
    var per = F(1 + F((255 - c.intensity) * F(6 / 255))), mm = F(c.c2 * F(0.12 / 255));
    var kk = [per, F(per * F(1 + mm)), F(per * F(1 + F(2 * mm)))], vel = [1, c.o2 ? F(-0.73) : F(0.73), F(1.19)], toff = [];
    for (a = 0; a < 3; a++) toff[a] = frac(td * vel[a]);
    var duty = c.o3 ? F(0.30) : F(0.5), b = F(F(0.004) + F(c.c1 * F(0.5 / 255)));
    var lc = [colorAt(c, u8(0.27), 255), colorAt(c, u8(0.78), 255), colorAt(c, u8(1.0), 255)];
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var p = [wx(g, L), wy(g, L), wz(g, L)], col = 0, mn = 1;
      for (a = 0; a < 3; a++) {
        var s = wrap01(F(F(F(p[a] * F(0.5)) * kk[a]) + toff[a])), tri = s < 0.5 ? F(1 - F(2 * s)) : F(F(2 * s) - 1);
        var v = clamp01(F(F(F(duty - tri) / b) + F(0.5)));
        v = F(F(v * v) * F(3 - F(2 * v)));
        if (v < mn) mn = v;
        if (v > 0) col = addSat(col, scale(lc[a], u8(F(v * F(0.8)))));
      }
      if (mn > 0) col = addSat(col, accentCol(c, u8(F(mn * F(0.85)))));
      c.set(i, col);
    }
  }

  function fxSyncRoll(c, g) {
    var m = CubeFX.math, e;
    var s = c.state(function () { return { last: 0, nextEv: 0, evEnd: 0, roll: 0, tear: new Int8Array(NUM_EDGES), evType: 0 }; });
    var dt = dtOf(c, s);
    if (c.call === 0) { s.nextEv = (c.now + 800) >>> 0; s.evEnd = 0; s.roll = 0; }
    var start = false;
    if (c.o1) { if (pulse(c) && c.now >= s.evEnd && m.rand8() < c.c2) start = true; }
    else if (c.now >= s.nextEv && c.now >= s.evEnd) start = true;
    if (start) {
      s.evType = m.rand8() % 3; s.evEnd = (c.now + 90 + (m.rand8() & 127)) >>> 0;
      for (e = 0; e < NUM_EDGES; e++) s.tear[e] = m.rand8() < 100 ? (m.rand8() - 128) : 0;
      s.nextEv = (s.evEnd + 150 + Math.floor((m.rand8() * ((255 - c.c2) * 12 + 250)) / 255)) >>> 0;
    }
    var act = c.now < s.evEnd, rate = F(F(0.05) + F(c.speed * F(0.9 / 255)));
    if (act && s.evType === 0) rate = F(rate * 6);
    if (!(act && c.o2)) s.roll = wrap01(F(s.roll + F(F(dt * F(beatsPerMs(c) * F(0.5))) * rate)));
    var sf = F(c.c1 * K255); if (act && s.evType === 2) sf = clamp01(F(F(sf * 3) + F(0.2)));
    var mono = c.o3 && c.accOn;
    var sh = F(sf * F(0.22)), tearAmt = (act && s.evType === 1) ? F(F(0.08) + F(c.intensity * F(0.5 / 255))) : 0, gf = F(sf * F(0.8));
    function bar(ph) { var f = wrap01(ph), d = f < 0.5 ? F(1 - F(2 * f)) : F(F(2 * f) - 1); return clamp01(F(F(0.5 - d) / F(0.25))); }
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var z = F(wz(g, L) + F(F(s.tear[g.edge[L]] * F(1 / 128)) * tearAmt)), v0 = bar(F(F(F(z * F(0.5)) + s.roll) * 3));
      var col = mono ? scale(c.accent(), accentBri(c, u8(v0))) : colorAt(c, u8(F(F(0.3) + F(v0 * F(0.7)))), u8(v0));
      if (tearAmt > 0 && !mono) {
        var ta = Math.abs(s.tear[g.edge[L]]);
        if (ta) col = addSat(col, accentCol(c, u8(F(v0 * F(F(0.4) + F(ta * F(0.6 / 128)))))));
      }
      if (gf > 0) {
        var vl = bar(F(F(F(F(z - sh) * F(0.5)) + s.roll) * 3)), vr = bar(F(F(F(F(z + sh) * F(0.5)) + s.roll) * 3));
        col = addSat(col, colorAt(c, u8(F(0.12)), u8(F(vl * gf))));
        col = addSat(col, colorAt(c, u8(F(0.95)), u8(F(vr * gf))));
      }
      c.set(i, col);
    }
  }

  function fxPendulumWave(c, g) {
    var NT = 6, e, m;
    var R = F(4 + F(c.speed * F(60 / 255))), trailB = F(F(0.06) + F(c.intensity * F(1.8 / 255))), dtb = F(trailB / (NT - 1));
    var nt = c.o1 ? 1 : NT, sp = 1 + (c.c2 >> 7), pos = [];
    for (e = 0; e < NUM_EDGES; e++) pos.push([]);
    for (m = 0; m < nt; m++) {
      var phi = frac((c.beats - F(m * dtb)) / R);
      for (e = 0; e < NUM_EDGES; e++) { var u = F(F(0.5) - F(F(0.5) * sinT(F(F((8 + e * sp) * phi) + F(0.25))))); pos[e][m] = (c.o2 && (e & 1)) ? F(1 - u) : u; }
    }
    var since = F(frac(c.beats / R) * R), fa = clamp01(F(1 - F(since / F(0.6)))); fa = F(F(fa * fa) * F(0.6));
    var w = F(F(0.025) + F(c.c1 * F(0.2 / 255)));
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var tf = F(g.t[L] * K255), best = 0, head = 0, ed = g.edge[L];
      for (m = 0; m < nt; m++) {
        var d = tf > pos[ed][m] ? F(tf - pos[ed][m]) : F(pos[ed][m] - tf), ee = F(clamp01(F(1 - F(d / w))) * F(1 - F(m * F(1 / NT))));
        if (ee > best) best = ee;
        if (m === 0) head = ee;
      }
      var col = best > 0 ? colorAt(c, c.o3 ? (ed * 21) & 255 : u8(F(F(0.25) + F(best * F(0.75)))), u8(best)) : 0;
      if (head > 0) col = addSat(col, accentCol(c, u8(F(F(head * head) * F(0.7)))));
      if (fa > 0) col = addSat(col, accentCol(c, u8(fa)));
      c.set(i, col);
    }
  }

  var WALSH_SEQ = [4, 2, 1, 6, 3, 5, 7];
  function fxWalsh(c, g) {
    var q, i;
    var s = c.state(function () { return { last: 0, heat: new Float32Array(8), seen: 0 }; });
    var dt = dtOf(c, s);
    var sb = c.beats * (c.o1 ? 1 : 0.25), n = Math.floor(sb) >>> 0, fin = frac(sb), lin = clamp01(F(F(fin - F(0.55)) / F(0.45)));
    var mo = F(lin + F(F(F(F(lin * lin) * F(3 - F(2 * lin))) - lin) * F(c.speed * K255)));
    var flash = (!c.o2 && c.call > 0) ? clamp01(F(1 - F(fin / F(0.15)))) : 0;
    var vc = [];
    if (c.o2) {
      if (c.call === 0) { s.heat.fill(0); s.seen = n & 0xFFFF; s.heat[0] = 1; }
      if (s.seen !== (n & 0xFFFF)) { s.seen = n & 0xFFFF; s.heat[n & 7] = 1; }
      var k = F(dt * F(beatsPerMs(c) * F(0.96))); if (k > 0.2) k = F(0.2);
      var nh = new Float32Array(8);
      for (q = 0; q < 8; q++) {
        var lap = 0;
        for (var bit = 1; bit <= 4; bit <<= 1) lap += s.heat[q ^ bit] - s.heat[q];
        nh[q] = (s.heat[q] + k * lap) * (1 - dt * 0.0004);
      }
      for (q = 0; q < 8; q++) { s.heat[q] = nh[q]; vc[q] = clamp01(nh[q]); }
    } else {
      var mix = 1 + Math.floor(c.c2 / 86), pat = c.c1 >> 5, va = [], vb = [];
      for (var pass = 0; pass < 2; pass++) {
        var kk = n + pass, out = pass ? vb : va;
        for (q = 0; q < 8; q++) {
          var sum = 0;
          for (i = 0; i < mix; i++) {
            var j = pat ? ((pat - 1 + 3 * i) % 7) + 1 : WALSH_SEQ[(kk + 2 * i) % 7];
            var sg = (popcount3(j & q) & 1) ? -1 : 1;
            if (pat && (kk & 1)) sg = -sg;
            sum += sg;
          }
          out[q] = F(sum / mix);
        }
      }
      for (q = 0; q < 8; q++) { vc[q] = F(F(F(1 - mo) * va[q]) + F(mo * vb[q])); if (c.o3) vc[q] = -vc[q]; }
    }
    var gam = F(1 + F(c.intensity * F(3 / 255)));
    for (i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var a = vc[g.edgeA[g.edge[L]]], v = F(a + F(F(vc[g.edgeB[g.edge[L]]] - a) * F(g.t[L] * K255)));
      var e = v < 0 ? -v : v, sh = e;
      for (var p = 1; p < gam; p += 1) sh = F(sh * e);
      var col = c.o2 ? colorAt(c, u8(F(F(0.15) + F(sh * F(0.85)))), u8(sh)) : signedCol(c, v < 0 ? -sh : sh);
      if (!c.o2) {
        var seam = clamp01(F(1 - F(e / F(0.07))));
        if (seam > 0) col = addSat(col, accentCol(c, u8(F(seam * F(F(0.5) + F(F(0.5) * flash))))));
        if (flash > 0) col = addSat(col, accentCol(c, u8(F(F(flash * F(0.3)) * sh))));
      }
      c.set(i, col);
    }
  }

  // AI: below section was generated by an AI
  // ---------- Emma's effects (twins of cube_fx_emma.h): Midpoint Tide, Flame Posts, Corner Burst, Rubik ----------
  function wrapF(p) { p = F(p - Math.trunc(p)); return p < 0 ? F(p + 1) : p; }
  function emNoise3(x, y, z) {
    var m = CubeFX.math;
    return F(m.noise8(Math.trunc(F(x * 256)) & 0xFFFF, Math.trunc(F(y * 256)) & 0xFFFF, Math.trunc(F(z * 256)) & 0xFFFF) * K255);
  }
  function fxMidTide(c, g) {
    var travel = frac(c.beats * F(F(0.25) + F(c.speed * F(1.75 / 255))));
    if (c.o1) travel = -travel;
    var bands = 1 + Math.floor((c.c2 * 4) / 255);
    var invw = F(1 / F(F(0.08) + F(c.intensity * F(0.5 / 255)))), trail = F(1 - F(c.c1 * K255));
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var tf = F(g.t[L] * K255), d = F(F(tf > 0.5 ? F(tf - 0.5) : F(0.5 - tf)) * 2);
      var x = F(F(d * bands) - travel);
      x = F(wrapF(x) * invw);
      var v = clamp01(F(1 - x)), vv = F(v * v);
      v = F(v + F(F(vv - v) * trail));
      if (v <= 0) { c.set(i, 0); continue; }
      var col = colorAt(c, u8(F(F(d * F(0.6)) + F(0.2))), u8(v));
      if (v > F(0.9)) col = addSat(col, accentCol(c, u8(F(F(F(v - F(0.9)) * 5) * v))));
      c.set(i, col);
    }
  }
  function fxFlamePosts(c, g) {
    var fx = c.beats * F(F(0.3) + F(c.speed * F(1.5 / 255)));
    var ft = F(fx - 2560 * Math.floor(fx / 2560));
    var wv = F(0.5 - F(0.5 * sinT(F(frac(c.beats * 0.025) + 0.25))));
    var height = F(F(1 + F(wv * F(c.c1 * F(0.5 / 255)))) * F(F(0.15) + F(c.intensity * F(0.75 / 255))));
    var glow = F(F(0.1) + F(c.c2 * F(0.6 / 255)));
    var ftA = F(ft * F(0.3)), ftB = F(ft * F(0.4)), ftC = F(ft * F(0.8));
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var ed = g.edge[L], h = F(F(wz(g, L) + 1) * 0.5), grp = g.edgeGroup[ed], heat, post = (grp & GRP.VERT) !== 0;
      if (post) {
        var n = emNoise3(F(ed * F(1.7)), F(F(h * 4) - ft), ftA);
        heat = clamp01(F(F(F(height * F(F(0.45) + n)) - h) * 5));
      } else if (grp & GRP.BOTTOM) {
        heat = F(emNoise3(F(wx(g, L) * 3), F(wy(g, L) * 3), ftB) * glow);
      } else if (c.o2) {
        heat = F(clamp01(F(F(emNoise3(F(wx(g, L) * 5), F(wy(g, L) * 5), ftC) - F(0.6)) * 2)) * F(0.35));
      } else { c.set(i, 0); continue; }
      var col;
      if (c.o1) col = colorAt(c, u8(F(heat * 0.5)), u8(heat));
      else {
        var h2 = F(heat * heat);
        col = rgb(u8(F(heat * F(1.6))), u8(F(h2 * F(0.75))), u8(F(F(h2 * h2) * F(0.25))));
      }
      if (post) {
        var tip = F(F(4 * heat) * F(1 - heat));
        if (tip > 0) col = addSat(col, accentCol(c, u8(F(F(tip * tip) * F(0.4)))));
      }
      c.set(i, col);
    }
  }
  function fxCornerBurst(c, g) {
    var p = frac(c.beats * (c.c2 > 127 ? 2 : 1));
    var x = clamp01(F(p / F(F(c.speed * F(0.75 / 255)) + F(0.2))));
    var front = F(F(x * F(2 - x)) * 0.5), width = F(F(0.02) + F(c.intensity * F(0.12 / 255)));
    var fade = clamp01(F(1 - F(p * F(F(0.1) + F(c.c1 * F(0.9 / 255))))));
    var flash = (c.o1 && front > F(0.495)) ? F(1 - p) : 0, hit = clamp01(F(1 - F(p * 6))), k06 = F(1 / F(0.06));
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var tf = F(g.t[L] * K255), l0 = F(0.5 - (tf > 0.5 ? F(tf - 0.5) : F(0.5 - tf)));
      if (flash > F(0.05) && l0 > F(0.42)) { c.set(i, accentCol(c, u8(flash))); continue; }
      var dd = l0 > front ? F(l0 - front) : F(front - l0), v = clamp01(F(1 - F(dd / width)));
      var tail = l0 < front ? F(F(l0 / F(front + F(0.001))) * 0.5) : 0;
      if (tail > v) v = tail;
      var col = colorAt(c, u8(F(F(l0 * F(1.4)) + F(0.1))), u8(F(v * fade)));
      if (hit > 0 && l0 < F(0.06)) col = addSat(col, accentCol(c, u8(F(hit * F(1 - F(l0 * k06))))));
      c.set(i, col);
    }
  }
  var EM_RUBIK_OWN = [2, 0, 0, 2, 5, 4, 3, 3, 4, 1, 5, 1];
  var EM_RUBIK_COL = [0xFFFFFF, 0xFFE600, 0xFF0000, 0xFF6B00, 0x0047FF, 0x05FF00];
  function emFaceLoop(g, face) {
    var b = 4 >> (face >> 1), bits = [], out = [];
    for (var bit = 4; bit; bit >>= 1) if (bit !== b) bits.push(bit);
    var base = (face & 1) ? b : 0, p = bits[0], q = bits[1], cs = [base, base | p, base | p | q, base | q];
    for (var k = 0; k < 4; k++) {
      var c0 = cs[k], c1 = cs[(k + 1) & 3], a = Math.min(c0, c1), bb = Math.max(c0, c1), e = -1;
      for (var q2 = 0; q2 < NUM_EDGES; q2++) if (g.edgeA[q2] === a && g.edgeB[q2] === bb) e = q2;
      for (var t = 0; t < 3; t++) out[k * 3 + t] = e * 3 + (c0 < c1 ? t : 2 - t);
    }
    return out;
  }
  function fxRubik(c, g) {
    var m = CubeFX.math, e, k;
    var s = c.state(function () { return { last: 0, moveAt: -1e9, st: new Uint8Array(36), hist: new Uint8Array(9), phase: 0, cnt: 0, nScr: 0, face: 255 }; });
    var rate = F(F(0.25) + F(c.speed * F(1.75 / 255)));
    if (c.call === 0) {
      s.last = Math.floor(c.beats * rate) >>> 0; s.moveAt = -1e9; s.phase = 0; s.cnt = 0; s.nScr = 0; s.face = 255;
      for (e = 0; e < NUM_EDGES; e++) for (k = 0; k < 3; k++) s.st[e * 3 + k] = EM_RUBIK_OWN[e];
    }
    var tk = Math.floor(c.beats * rate) >>> 0;
    if (tk < s.last) s.last = tk;
    if (tk > s.last) {
      s.last = tk;
      var n = 2 + Math.floor((c.intensity * 7) / 255), mv = 255;
      if (s.phase === 0) {
        if (s.cnt >= n) { s.nScr = s.cnt; s.phase = 1; s.cnt = 0; }
        else { mv = (m.rand8() * 12) >> 8; s.hist[s.cnt++] = mv; }
      } else if (s.phase === 2) {
        if (s.cnt > 0) { s.cnt--; mv = s.hist[s.cnt] ^ 1; }
        else { s.phase = 3; s.cnt = 0; }
      } else {
        if (++s.cnt >= 4) {
          s.cnt = 0;
          if (s.phase === 3) s.phase = 0;
          else if (!c.o2) { s.phase = 2; s.cnt = s.nScr; }
        }
      }
      if (mv < 12) {
        var f = mv >> 1, loop = emFaceLoop(g, f), old = [];
        if (mv & 1) loop.reverse();
        for (k = 0; k < 12; k++) old[k] = s.st[loop[k]];
        for (k = 0; k < 12; k++) s.st[loop[(k + 3) % 12]] = old[k];
        s.face = f; s.moveAt = c.beats;
      }
    }
    var flash = clamp01(F(1 - F(F(c.beats - s.moveAt) * 4))), flE = [];
    for (e = 0; e < NUM_EDGES; e++) flE[e] = (s.face < 6 && edgeOnFace(g, e, s.face)) ? flash : 0;
    var gap = F(F(0.7) + F(c.c1 * F(0.29 / 255))), A = accentCol(c, 255);
    for (var i = 0; i < c.len; i++) {
      var L = ledFor(c, g, i);
      if (L < 0) { c.set(i, 0); continue; }
      var ed = g.edge[L], u3 = F(F(g.t[L] * K255) * 3), kk = Math.trunc(u3); if (kk > 2) kk = 2;
      var ci = s.st[ed * 3 + kk], dm = F(wrapF(u3) - 0.5); if (dm < 0) dm = -dm; dm = F(dm * 2);
      var stick = !(dm > gap), col = 0;
      if (stick) col = c.o1 ? colorAt(c, u8(F(F(ci * F(1 / 6)) + F(0.08))), 255) : EM_RUBIK_COL[ci];
      var fl = flE[ed];
      if (fl > 0) { var a = u8(F(fl * F(0.6))); col = stick ? lerpC(col, A, a) : scale(A, a); }
      c.set(i, col);
    }
  }
  // AI: end

  // WLED metadata strings, copied from cube_fx.cpp (_data_CUBE_*).
  var FX = [
    ['Cube Test: Wire ID@,Brightness;;;1;ix=200', fxWireIdSolid],
    ['Cube Test: Wire ID Pulse@Pulse speed;;;1;sx=128', fxWireId],
    ['Cube Test: Edge Walker@Auto speed,Edge (max = auto);;;1;sx=128,ix=0', fxEdgeWalker],
    ['Cube Test: Axis Sweep@Speed;;;1;sx=128', fxAxisTest],
    ['Cube: Plane Sweep@Tilt,Thickness,Direction,Trail,,Bounce,Two planes;!,!,Accent;!;1;sx=60,ix=110,c1=0,c2=120,pal=0', fxPlaneSweep],
    ['Cube: Root Lightning@Growth,Branching,Corner,Root glow,,Random corner;!,!,Accent;!;1;sx=160,ix=190,c1=0,c2=128,o1=1,pal=0', fxRootLightning],
    ['Cube: Corner Pulse@Echoes,Thickness,Expansion,Wake,,Random corner;!,!,Accent;!;1;sx=100,ix=90,c1=93,c2=0,pal=0', fxCornerPulse],
    ['Cube: Interference@Spacing,Contrast,Wavelength,Drift,,Three sources;!,!,Accent;!;1;sx=128,ix=96,c1=100,c2=128,pal=0', fxInterference],
    ['Cube: Noise Field@Drift,Contrast,Scale,Sparse,,Rise;!,!,Accent;!;1;sx=64,ix=96,c1=96,c2=0,o1=1,pal=0', fxNoiseField],
    ['Cube: BPM Strobe@Burst,Decay,Chase,Flicker,,Accent only,Random order;!,!,Accent;!;1;sx=0,ix=96,c1=0,c2=0,pal=0', fxBpmStrobe],
    ['Cube: Waveguide@Travel speed,Damping,Pulse width,Pluck every,,Random edge,Signed colours;!,!,Accent;!;1;sx=140,ix=40,c1=110,c2=0,o2=1,pal=0', fxWaveguide],
    ['Cube: Synchrony@Beat pull,Coupling,Spread,Pulse width,,Scramble 8 beats,Antiphase,Colour by phase;!,!,Accent;!;1;sx=128,ix=100,c1=200,c2=100,pal=0', fxSynchrony],
    ['Cube: Edge Modes@Pluck strength,Spread,Harmonics,Beating,,Pluck on beat,Signed colours,Depth modes;!,!,Accent;!;1;sx=96,ix=70,c1=30,c2=40,o2=1,pal=0', fxEdgeModes],
    ['Cube: Face Walk@Faces lit,Fade,Jump,Hot spot,,No flash,No backtrack;!,!,Accent;!;1;sx=100,ix=100,c1=40,c2=40,o2=1,pal=0', fxFaceWalk],
    ['Cube: Root EQ@Tilt,Gain,Mode,Decay,,Peak hold,Sparkle,Idle glow;!,!,Accent;!;1f;sx=128,ix=100,c1=0,c2=60,o3=1,pal=0', fxRootEq],
    ['Cube: Neurons@Refractory,Excitability,Leak,Spike speed,,Beat fires root,Feed-forward,Inhibitory edges;!,!,Accent;!;1;sx=64,ix=128,c1=100,c2=80,o1=1,pal=0', fxNeurons],
    ['Cube: Face Strobe@Spread,Flash length,Faces/hit,Skip,,Flicker,Opposite pair;!,!,Accent;!;1;sx=100,ix=100,c1=0,c2=0,pal=0', fxFaceStrobe],
    ['Cube: Subtractive@Drift,Band width,Blur,Moire,,Step on beat,Reverse Y,Wide gaps;!,!,Accent;!;1;sx=90,ix=140,c1=90,c2=60,pal=0', fxSubtractive],
    ['Cube: Sync Roll@Roll,Tear,Split,Glitch rate,,Glitch on beat,Freeze,Mono;!,!,Accent;!;1;sx=100,ix=120,c1=100,c2=140,pal=0', fxSyncRoll],
    ['Cube: Pendulum Wave@Realign,Trail,Dot size,Spread,,Heads only,Antiphase,Colour by edge;!,!,Accent;!;1;sx=51,ix=110,c1=60,c2=0,pal=0', fxPendulumWave],
    ['Cube: Walsh@Ease,Contrast,Pattern,Mix,,Step on beat,Heat mode,Invert;!,!,Accent;!;1;sx=200,ix=96,c1=0,c2=0,pal=0', fxWalsh],
    // AI: below section was generated by an AI
    ['Cube: Midpoint Tide@Travel,Band width,Trail,Bands,,Inward;!,!,Accent;!;1;sx=64,ix=110,c1=100,c2=70,pal=0', fxMidTide],
    ['Cube: Flame Posts@Flicker,Height,Creep,Base glow,,Palette colours,Top embers;!,!,Accent;!;1;sx=100,ix=128,c1=100,c2=100,pal=0', fxFlamePosts],
    ['Cube: Corner Burst@Travel,Width,Tail,Bursts,,Flash on meet;!,!,Accent;!;1;sx=128,ix=100,c1=100,c2=0,o1=1,pal=0', fxCornerBurst],
    ['Cube: Rubik@Turns per beat,Scramble length,Sticker gaps,,,Palette colours,Stay scrambled;!,!,Accent;!;1;sx=128,ix=64,c1=100,c2=0,pal=0', fxRubik]
    // AI: end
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
  Ctx.prototype.reset = function () { this.step = 0; this.aux0 = 0; this.aux1 = 0; this.buf = null; this.st = null; this.call = 0; };
  Ctx.prototype.state = function (init) { if (!this.st) this.st = init(); return this.st; };
  Ctx.prototype.accent = function () { return this.accentC; };
  Ctx.prototype.audio = function (out) { if (!this.bands) return false; out.set(this.bands.subarray(0, 16)); return true; };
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
        ctx.o1 = !!p.o1; ctx.o2 = !!p.o2; ctx.o3 = !!p.o3; ctx.usePal = !!p.usePal;
        ctx.bpm = p.bpm > 0 ? p.bpm : 120;                        // show pulse = BPM x rate (default 120)
        ctx.beats = p.beats != null ? p.beats : ctx.now * ctx.bpm / 60000;   // beat clock position in pulses (double)
        ctx.accOn = p.accOn !== false;                            // accent colour on/off
        ctx.accLvl = p.accLvl != null ? Math.max(0, Math.min(255, p.accLvl | 0)) : 255;   // accent level 0..255
        ctx.pal = p.pal || roots; ctx.accentC = (p.accent >>> 0) || 0xFFFFFF; ctx.bands = p.bands || null; ctx.out = outRGB; ctx.start = 0; ctx.len = Math.min(geo.count, Math.floor(outRGB.length / 3));
        fx.fn(ctx, geo, cfg);
        ctx.call = (ctx.call + 1) >>> 0;
        return outRGB;
      }
    };
  }

  // ---------- touch overlay (cube::TouchState) ----------
  var Touch = {
    create: function () {
      var t = []; for (var i = 0; i < MAX_TOUCH; i++) t.push({ t0: 0, dur: 0, kind: 0, id: 0, col: 0, pos: 0.5, seed: 0, lm: null });
      return { t: t, next: 0 };
    },
    // kind 1 = edge, 2 = corner, 3 = face (id = axis*2 + side), 0 = free; dur 0 = hold until cleared.
    // pos (edge touches): 0 at corner edgeA .. 1 at corner edgeB, default 0.5; seed 0..1 per touch, default random.
    add: function (s, kind, id, col, dur, now, pos, seed) {
      var t = s.t[s.next]; s.next = (s.next + 1) % MAX_TOUCH;
      t.t0 = (now >>> 0) || 1; t.kind = kind; t.id = id & 255; t.col = col >>> 0; t.dur = dur & 0xFFFF;
      // pos and seed are 16 bit in the firmware (uint16 / 65535): quantize the same way so the preview matches
      var q = function (v) { return F(Math.round(v * 65535) * F(1 / 65535)); };
      t.pos = kind === 1 ? q(pos == null ? 0.5 : pos) : 0; t.seed = q(seed == null ? Math.random() : seed); t.lm = null;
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
        else if (t.kind === 3 && g.edge[i] < NUM_EDGES && edgeOnFace(g, g.edge[i], t.id)) e = life;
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

  // ---------- touch effects (TouchFX) ----------
  // JS twins of the touch-layer scripts cube/scripts/touch_*.cvs (and touch.cvs for 'rings'). Same maths as the VM: float32
  // rounding via F() at every operation, same hash, same per-pixel formulas, so frames match the firmware within rounding.
  // TouchFX.apply(id, s, g, outRGB, now, k) adds effect `id` for the touches in s (Touch.create) onto outRGB (Uint8Array rgb);
  // k = [k0..k3] touch knobs 0..1 (VM inputs k1..k4). All active touches are drawn (no cap).
  var TouchFX = (function () {
    var f32 = new Float32Array(1), u32 = new Uint32Array(f32.buffer);
    function hash(x) {                                    // cvm::hash01
      f32[0] = x; var u = u32[0];
      u ^= u >>> 16; u = Math.imul(u, 0x7feb352d) >>> 0; u ^= u >>> 15; u = Math.imul(u, 0x846ca68b) >>> 0; u ^= u >>> 16;
      return F((u >>> 8) * (1 / 16777216));
    }
    function sat(x) { return x > 0 ? (x < 1 ? x : 1) : 0; }
    function mn(a, b) { return a < b ? a : b; }
    function mx(a, b) { return a > b ? a : b; }
    function pw(a, b) { return F(Math.pow(Math.abs(a), b)); }
    function sq(x) { return F(Math.sqrt(Math.abs(x))); }
    var c01 = F(0.1), c03 = F(0.3), c12 = F(0.12);
    // Palette mode: curPal = 256 RGB byte triples (the active palette) or null = every effect uses the touch's accent colour.
    var curPal = null;
    function mirror(x) { var f = F(x - Math.floor(x)); return f < 0.5 ? F(f * 2) : F(2 - F(f * 2)); }
    function palAt(p, c) {
      var i = Math.trunc(F(F(sat(p) * 255) + F(0.5)));
      c[0] = F(curPal[i * 3] * K255); c[1] = F(curPal[i * 3 + 1] * K255); c[2] = F(curPal[i * 3 + 2] * K255);
    }
    // Colour of a touch at graph distance D from the tap: the accent, or the palette at seed + 0.3 * D (mirrored).
    function tint(t, D, c) {
      if (curPal) palAt(mirror(F(t.seed + F(D * c03))), c); else { c[0] = t.r; c[1] = t.g; c[2] = t.b; }
    }

    // Active touches as the firmware's fillFrame reports them (slot order kept).
    function activeTouches(s, now) {
      var out = [];
      for (var j = 0; j < MAX_TOUCH; j++) {
        var t = s.t[j]; if (!t.kind) continue;
        var ageMs = (now - t.t0) >>> 0; if (ageMs > 0x7fffffff) ageMs = 0; var  life = t.dur ? clamp01(F(1 - F(ageMs / t.dur))) : 1;
        if (life <= 0) continue;
        out.push({
          j: j, rec: t, kind: t.kind, id: t.id, ageMs: ageMs, age: F(F(ageMs) * F(0.001)), life: life,
          r: F(((t.col >>> 16) & 255) * K255), g: F(((t.col >>> 8) & 255) * K255), b: F((t.col & 255) * K255),
          pos: t.kind === 1 ? t.pos : 0, seed: t.seed
        });
      }
      return out;
    }
    // All active touches (slot order). A, B: edge touch = its corners, corner touch = A = B = corner, face touch = A = bit of the face axis, B = side.
    function drawList(g, act) {
      var list = [];
      for (var n = 0; n < act.length; n++) {
        var e = act[n];
        if (e.kind === 3) { if (e.id >= 6) continue; e.A = 4 >> (e.id >> 1); e.B = e.id & 1; }
        else if (e.kind === 2) { if (e.id >= 8) continue; e.A = e.B = e.id; }
        else { if (e.id >= NUM_EDGES) continue; e.A = g.edgeA[e.id]; e.B = g.edgeB[e.id]; }
        list.push(e);
      }
      return list;
    }
    // Graph distance (edge units) from the touch origin to LED i (edge touch: from the tap point).
    function distD(g, i, e) { return distEU(g, g.edge[i], F(g.t[i] * K255), e); }
    function distEU(g, edge, u, e) {
      var ca = g.edgeA[edge], cb = g.edgeB[edge], A = e.A, B = e.B;
      if (e.kind === 3) {
        var s = Math.floor(ca / A) & 1, t = Math.floor(cb / A) & 1, off = s === B ? 0 : 1;
        if (s !== t) return F(u + F(off * F(1 - F(2 * u))));
        return F(off * F(1 + mn(u, F(1 - u))));
      }
      var pos = e.pos;
      // gdist(c) = min(popc(ca^c) + u, popc(cb^c) + (1 - u))
      function gd(c) { var a1 = F(popcount3(ca ^ c) + u), b1 = F(popcount3(cb ^ c) + F(1 - u)); return a1 < b1 ? a1 : b1; }
      var D = mn(F(gd(A) + pos), F(F(gd(B) + 1) - pos));
      if (e.kind === 1 && edge === e.id) D = mn(D, Math.abs(F(u - pos)));
      return D;
    }
    function pack(o) { return Math.trunc(F(F(sat(o) * 255) + 0.5)); }
    // Runs per-LED function px(i, list, out3) and adds the result on outRGB (saturating, like color_add).
    function run(s, g, outRGB, now, P, pixel) {
      var list = drawList(g, activeTouches(s, now));
      if (!list.length) return;
      var o = [0, 0, 0];
      for (var i = 0; i < g.count && i * 3 + 2 < outRGB.length; i++) {
        if (g.edge[i] >= NUM_EDGES) continue;
        o[0] = o[1] = o[2] = 0;
        pixel(i, list, o, P);
        for (var c = 0; c < 3; c++) {
          var v = o[c] - o[c] === 0 ? pack(o[c]) : 0, a = outRGB[i * 3 + c] + v;
          outRGB[i * 3 + c] = a > 255 ? 255 : a;
        }
      }
    }
    function kf(k) { return [F(k[0] || 0), F(k[1] || 0), F(k[2] || 0), F(k[3] || 0)]; }

    // ---- glow and rings (shared fade shape life^p, p = 0.25 + 1.5*(1-k)) ----
    function fadeExp(k) { return F(F(0.25) + F(F(1.5) * F(1 - k))); }
    function fadedLife(t, pe) { return t.life < 1 ? F(Math.pow(t.life, pe)) : 1; }
    // glow: a soft bloom around the tap that fades in and out in place (see TfxGlow in cube_touchfx.h)
    function glow(s, g, outRGB, now, k) {
      k = kf(k);
      var R = F(F(0.25) + F(F(2.75) * k[0])), soft = k[1], tinv = F(1 / F(F(0.15) + F(F(1.85) * k[2]))), gain = F(F(0.1) + F(F(1.4) * k[3])), c = [0, 0, 0];
      run(s, g, outRGB, now, null, function (i, list, o) {
        for (var m = 0; m < list.length; m++) {
          var t = list[m];
          if (t.gv === undefined) {
            var x = F(t.age * tinv), a;
            if (x >= 1) t.gv = 0;
            else { a = x < F(0.2) ? F(x * 5) : F(F(1 - x) * F(1.25)); t.gv = F(F(F(a * a) * F(3 - F(2 * a))) * gain); }
          }
          if (t.gv === 0) continue;
          var D = distD(g, i, t);
          if (D >= R) continue;
          var f = sat(F(1 - F(D / R)));
          var e1 = F(F(F(F(1 - soft) * sat(F(f * 4))) + F(soft * F(F(f * f) * F(3 - F(2 * f))))) * t.gv);
          tint(t, D, c);
          o[0] = F(o[0] + F(c[0] * e1)); o[1] = F(o[1] + F(c[1] * e1)); o[2] = F(o[2] + F(c[2] * e1));
        }
      });
    }
    function rings(s, g, outRGB, now, k) {
      k = kf(k);
      var w = F(F(0.1) + F(F(0.5) * k[0])), speed = F(1 + F(6 * k[1])), pe = fadeExp(k[3]), n = 1 + Math.trunc(F(sat(F(F(k[2] - F(0.5)) * 2)) * F(3.999)));
      var amp = [1]; for (var j = 1; j < 4; j++) amp[j] = F(amp[j - 1] * F(0.6));
      run(s, g, outRGB, now, null, function (i, list, o) {
        for (var m = 0; m < list.length; m++) {
          var t = list[m], edge = g.edge[i], l2 = fadedLife(t, pe), e1 = l2;
          if (t.kind === 2) {
            var d = distD(g, i, t), r = F(t.age * speed), sm = 0;
            for (var q = 0; q < n; q++) sm = F(sm + F(sat(F(1 - F(Math.abs(F(d - F(r - q))) / w))) * amp[q]));
            e1 = F(sm * l2);
          } else if (t.kind === 3) e1 = edgeOnFace(g, edge, t.id) ? l2 : 0;
          else e1 = edge === t.id ? l2 : 0;
          var cc = [t.r, t.g, t.b]; if (curPal) tint(t, distD(g, i, t), cc);
          o[0] = F(o[0] + F(cc[0] * e1)); o[1] = F(o[1] + F(cc[1] * e1)); o[2] = F(o[2] + F(cc[2] * e1));
        }
      });
    }

    // ---- sparkle ----
    function sparkle(s, g, outRGB, now, k) {
      k = kf(k);
      var P = [F(F(0.6) + F(F(3.4) * k[0])), F(c01 + F(F(0.8) * k[1])), F(3 + F(17 * k[2])), F(1 / F(c01 + F(F(0.9) * k[3])))];
      run(s, g, outRGB, now, P, function (i, list, o, P) {
        for (var m = 0; m < list.length; m++) {
          var t = list[m], D = distD(g, i, t), x, y, sv, tv;
          if (D < c03) {
            x = F(F(sat(F(1 - F(D / c03))) * sat(F(1 - F(t.age * 4)))) * F(0.7));
            var c0 = [t.r, t.g, t.b]; if (curPal) palAt(mirror(t.seed), c0);
            o[0] = F(o[0] + F(c0[0] * x)); o[1] = F(o[1] + F(c0[1] * x)); o[2] = F(o[2] + F(c0[2] * x));
          }
          if (D >= P[0]) continue;
          x = sat(F(t.life * P[3]));
          y = sat(F(1 - F(D / P[0])));
          y = F(F(F(P[1] * y) * sq(y)) * x);
          sv = F(hash(F(F(i + F(t.seed * 977)) + F(0.5))) * 8);
          tv = F(F(t.age * P[2]) + sv);
          sv = Math.floor(tv);
          if (hash(F(F(F(F(i * F(0.7311)) + F(sv * F(13.37))) + F(t.seed * 100)) + F(7.7))) >= y) continue;
          var cs = [t.r, t.g, t.b];
          if (curPal) palAt(hash(F(F(F(F(i * F(0.5171)) + F(sv * F(9.13))) + F(t.seed * 70)) + F(2.9))), cs);   // each spark picks its own palette colour
          tv = F(tv - sv);
          y = F(F(F(1 - tv) * F(1 - tv)) * F(F(0.4) + F(F(0.6) * x)));
          sv = curPal ? F(F(F(y * y) * y) * F(0.4)) : 0;   // white-hot peak only with the full palette
          o[0] = F(F(o[0] + F(cs[0] * y)) + sv); o[1] = F(F(o[1] + F(cs[1] * y)) + sv); o[2] = F(F(o[2] + F(cs[2] * y)) + sv);
        }
      });
    }

    // ---- wave ----
    var LAP = F(3.2);
    function wave(s, g, outRGB, now, k) {
      k = kf(k);
      var P = [F(F(2.5) + F(F(7.5) * k[1])), F(1 + Math.floor(F(k[0] * F(5.999)))), F(F(0.15) + F(F(1.1) * k[2])), F(F(0.95) - F(F(0.7) * k[3]))];
      run(s, g, outRGB, now, P, function (i, list, o, P) {
        for (var m = 0; m < list.length; m++) {
          var t = list[m], D = distD(g, i, t), x, y, sv, tv;
          x = F(F(F(t.age * P[0]) - D) + c12);
          if (x < 0) continue;
          y = Math.floor(F(x / LAP));
          if (y >= P[1]) continue;
          x = F(F(x - F(y * LAP)) - c12);
          sv = F(F((x < 0 ? 1 : 0) * sat(F(1 + F(x / c12)))) + F((x >= 0 ? 1 : 0) * sat(F(1 - F(x / P[2])))));
          var dp = 1; for (var q = 0; q < y; q++) dp = F(dp * P[3]);
          sv = F(F(F(sv * sv) * dp) * sat(F(t.life * 4)));
          tv = curPal ? F(F(F(F(sv * sv) * sv) * sv) * c03) : 0;   // white core only with the full palette
          var cw = [0, 0, 0]; tint(t, D, cw);
          o[0] = F(F(o[0] + F(cw[0] * sv)) + tv); o[1] = F(F(o[1] + F(cw[1] * sv)) + tv); o[2] = F(F(o[2] + F(cw[2] * sv)) + tv);
        }
      });
    }

    // ---- lightning ----
    // Edge mask of a touch (computed once, cached on the touch): bit A*3+axis for each edge the bolt takes, A = lower corner.
    function lightningMask(e, bp) {
      var A = e.A, B = e.B, kind = e.kind, pos = e.pos, seed = e.seed, msk = 0, Dc = [], R = [], down = [0, 0, 0], x, k, q, n, key;
      function setbit(key) { var p = Math.pow(2, key); if (Math.floor(msk / p) % 2 === 0) msk += p; }
      for (x = 0; x < 8; x++) {
        if (kind === 3) { var t = (Math.floor(x / A) & 1) !== B ? 1 : 0; Dc[x] = t; R[x] = 1 - t; }
        else { Dc[x] = mn(F(pos + popcount3(x ^ A)), F(F(1 - pos) + popcount3(x ^ B))); R[x] = 0; }
      }
      if (kind !== 3) { R[A] = 1; R[B] = 1; }
      for (var p = 0; p < 4; p++) for (x = 0; x < 8; x++) {
        if (R[x] !== 1) continue;
        R[x] = 2;
        for (k = 0, q = 4; k < 3; k++, q /= 2) {
          n = x ^ q; key = mn(x, n) * 3 + 2 - k;
          if ((Dc[x] === 0 && Dc[n] === 0) || (kind === 1 && x + n === A + B && Math.abs(x - n) === B - A)) { setbit(key); down[k] = 0; }
          else down[k] = Dc[n] >= Dc[x] ? 1 : 0;
        }
        var pb = Math.floor(F(hash(F(F(seed + F(x * F(1.37))) + F(3.1))) * 3)), main = -1;
        for (k = 0; k < 3; k++) { var tt = (pb + k) % 3; if (main >= 0) continue; if (!down[tt]) continue; main = tt; }
        for (k = 0, q = 4; k < 3; k++, q /= 2) {
          if (!down[k]) continue;
          if (k !== main && hash(F(F(F(F(seed * F(7.3)) + x * 3) + k) + F(0.77))) >= bp) continue;
          n = x ^ q; key = mn(x, n) * 3 + 2 - k; setbit(key);
          R[n] = mx(R[n], 1);
        }
      }
      return msk;
    }
    function lightning(s, g, outRGB, now, k) {
      k = kf(k);
      var bp = F(c01 + F(F(0.75) * k[2])), P = [F(F(0.6) + F(F(4.4) * k[0])), F(3 + F(12 * k[1])), bp, k[3]];
      var act = activeTouches(s, now);
      for (var n = 0; n < act.length; n++) {          // cache each touch's bolt shape the first time it is drawn
        var e = act[n], rec = e.rec;
        if (e.kind === 3) { if (e.id >= 6) continue; e.A = 4 >> (e.id >> 1); e.B = e.id & 1; }
        else if (e.kind === 2) { if (e.id >= 8) continue; e.A = e.B = e.id; }
        else { if (e.id >= NUM_EDGES) continue; e.A = g.edgeA[e.id]; e.B = g.edgeB[e.id]; }
        if (!rec.lm || rec.lm.t0 !== rec.t0 || rec.lm.seed !== rec.seed || rec.lm.id !== rec.id || rec.lm.kind !== rec.kind) rec.lm = { t0: rec.t0, seed: rec.seed, id: rec.id, kind: rec.kind, mask: lightningMask(e, bp) };
      }
      run(s, g, outRGB, now, P, function (i, list, o, P) {
        var edge = g.edge[i], p2 = Math.pow(2, g.edgeA[edge] * 3 + (g.edgeB[edge] - g.edgeA[edge] > 1 ? 1 : 0) + (g.edgeB[edge] - g.edgeA[edge] > 2 ? 1 : 0));
        for (var m = 0; m < list.length; m++) {
          var t = list[m];
          if (Math.floor(t.rec.lm.mask / p2) % 2 === 0) continue;
          var D = distD(g, i, t);
          if (D > P[0]) continue;
          var x = F(t.age * P[1]);
          x = F(x + F(F(hash(F(F(F(i * F(0.317)) + F(t.seed * 53)) + F(0.3))) - F(0.5)) * F(0.2)));
          if (D > x) continue;
          var y = sat(F(1 - F(F(x - D) / F(0.5)))), sv = Math.floor(F(t.age * 30)), tv;
          tv = F(F(1 - F(F(P[3] * F(0.85)) * hash(F(F(F(F(edge * F(1.31)) + F(sv * F(0.7))) + F(t.seed * 31)) + F(0.5))))) *
                 F(1 - F(F(P[3] * F(0.4)) * hash(F(F(F(F(i * F(0.173)) + F(sv * F(1.7))) + F(t.seed * 17)) + F(0.25))))));
          tv = F(F(F(tv * F(F(0.45) + F(F(0.55) * y))) * t.life) * sq(t.life));
          sv = F(y * F(0.6));
          var cl = [0, 0, 0]; tint(t, D, cl);
          if (curPal) {
            o[0] = F(o[0] + F(F(cl[0] + F(F(1 - cl[0]) * sv)) * tv));
            o[1] = F(o[1] + F(F(cl[1] + F(F(1 - cl[1]) * sv)) * tv));
            o[2] = F(o[2] + F(F(cl[2] + F(F(1 - cl[2]) * sv)) * tv));
          } else {   // accent only: a brighter head in the accent, no white
            o[0] = F(o[0] + F(F(cl[0] * F(1 + sv)) * tv)); o[1] = F(o[1] + F(F(cl[1] * F(1 + sv)) * tv)); o[2] = F(o[2] + F(F(cl[2] * F(1 + sv)) * tv));
          }
        }
      });
    }

    // ---- glitch: CRT-style glitching of the pixels already in outRGB around the tap (see tfxGlitch in cube_touchfx.h) ----
    // knobs: intensity, spread, shift (LEDs the tears / RGB split slide), rate (glitch re-randomizes 4..30 per s)
    function edgeLists(g) {
      if (g._tfxIx && g._tfxIx.n === g.count) return g._tfxIx.l;
      var l = []; for (var e = 0; e < NUM_EDGES; e++) l.push([]);
      for (var i = 0; i < g.count; i++) if (g.edge[i] < NUM_EDGES) l[g.edge[i]].push(i);
      g._tfxIx = { n: g.count, l: l }; return l;
    }
    function dmin(g, t, e) {
      if (t.kind === 1 && e === t.id) return 0;
      return mn(distEU(g, e, 0, t), distEU(g, e, 1, t));
    }
    function hh(base, a, mul, add) { return hash(F(F(base + F(a * F(mul))) + F(add))); }
    function cl255(v) { return v < 0 ? 0 : (v > 255 ? 255 : v); }
    function glitch(s, g, outRGB, now, k) {
      k = kf(k);
      var list = drawList(g, activeTouches(s, now)), ix = edgeLists(g);
      var I0 = F(F(0.15) + F(F(0.85) * k[0])), S = F(F(0.6) + F(F(3.4) * k[1])), maxSh = F(1 + F(15 * k[2])), rate = F(4 + F(26 * k[3])), nc = [0, 0, 0];
      for (var m = 0; m < list.length; m++) {
        var t = list[m], amp = F(F(I0 * t.life) * sat(F(t.age * 20))), fr = Math.floor(F(t.age * rate)), base = F(F(t.seed * 97) + F(fr * F(1.731)));
        for (var e = 0; e < NUM_EDGES; e++) {
          if (!(F(dmin(g, t, e) - F(0.01)) < S)) continue;
          var ids = ix[e], cnt = ids.length;
          if (cnt <= 0 || cnt > 192) continue;
          var src = [], dst = [], touched = [], q;
          for (q = 0; q < cnt; q++) { var j = ids[q] * 3; src.push([outRGB[j], outRGB[j + 1], outRGB[j + 2]]); touched.push(false); dst.push(null); }
          var fe = e;
          var tearE = hh(base, fe, 3.37, 0.11) < F(F(0.15) + F(F(0.7) * amp));
          var bc = hh(base, fe, 1.9, 0.7), bw = F(F(0.15) + F(F(0.35) * hh(base, fe, 6.1, 1.4)));
          var sh = Math.floor(F(F(F(hh(base, fe, 5.1, 2.3) * 2) - 1) * F(maxSh * F(F(0.4) + F(F(0.6) * amp)))));
          var splitE = hh(base, fe, 2.2, 4.4) < F(F(0.3) + F(F(0.6) * amp));
          var hf = hh(base, fe, 0.9, 3.3), dropE = hh(base, fe, 4.1, 6.6) < F(amp * F(0.12)), dc = hh(base, fe, 8.8, 7.1);
          for (q = 0; q < cnt; q++) {
            var i = ids[q], u = F(g.t[i] * K255), D = distEU(g, e, u, t);
            if (D >= S) { dst[q] = src[q]; continue; }
            var w = sat(F(1 - F(D / S))); w = F(F(w * w) * F(3 - F(2 * w)));
            var wi = F(w * amp), band = tearE && Math.abs(F(u - bc)) < bw, off = band ? sh : 0;
            var sp = (splitE && curPal) ? Math.floor(F(wi * F(F(0.5) + F(maxSh * F(0.4))))) : 0;
            var r = src[clampI(q + off - sp, cnt)][0], gg = src[clampI(q + off, cnt)][1], b = src[clampI(q + off + sp, cnt)][2];
            var blk = q >> 2;
            if (hash(F(F(F(base + F(fe * F(7.7))) + F(blk * F(1.93))) + F(5.5))) < F(wi * F(0.4))) {
              var hc = hash(F(F(F(base + F(fe * F(2.9))) + F(blk * F(3.3))) + F(9.9)));
              if (hc < F(0.25)) { r = gg = b = 0; }
              else {
                var nb = F(F(0.35) + F(F(0.65) * hash(F(F(F(base + F(q * F(0.77))) + fe) + F(1.3)))));
                if (curPal) palAt(hc, nc); else { nc[0] = t.r; nc[1] = t.g; nc[2] = t.b; }
                nb = F(nb * 255);
                r = F(r + F(nc[0] * nb)); gg = F(gg + F(nc[1] * nb)); b = F(b + F(nc[2] * nb));
              }
            }
            if (band && off !== 0) {
              var gh = F(F(wi * F(0.25)) * 255); tint(t, D, nc);
              r = F(r + F(nc[0] * gh)); gg = F(gg + F(nc[1] * gh)); b = F(b + F(nc[2] * gh));
            }
            if (dropE && Math.abs(F(u - dc)) < F(0.2) && w > F(0.2)) { r = gg = b = 0; }
            var fac = F(((((q + fr) & 3) === 0) ? F(1 - F(F(0.55) * wi)) : 1) * F(1 - F(F(F(0.35) * hf) * wi)));
            dst[q] = [Math.trunc(F(cl255(F(r * fac)) + F(0.5))), Math.trunc(F(cl255(F(gg * fac)) + F(0.5))), Math.trunc(F(cl255(F(b * fac)) + F(0.5)))];
            touched[q] = true;
          }
          for (q = 0; q < cnt; q++) if (touched[q]) { var o = ids[q] * 3; outRGB[o] = dst[q][0]; outRGB[o + 1] = dst[q][1]; outRGB[o + 2] = dst[q][2]; }
        }
      }
    }
    function clampI(q, n) { return q < 0 ? 0 : (q >= n ? n - 1 : q); }

    var list = [
      { id: 'glow', name: 'Glow', knobs: ['spread', 'softness', 'pulse', 'bright'], desc: 'A soft bloom around the tap that fades in and out in place.' },
      { id: 'rings', name: 'Touch Rings', knobs: ['width', 'speed', 'rings', 'fade'], desc: 'Corner taps send rings along the edges, edge taps glow the edge.' },
      { id: 'lightning', name: 'Lightning', knobs: ['reach', 'speed', 'branches', 'flicker'], desc: 'Bolts race out along the edges and fork at corners, different every tap.' },
      { id: 'sparkle', name: 'Sparkle', knobs: ['spread', 'density', 'twinkle', 'fade'], desc: 'Twinkling sparks around the tap, thinning with distance and time.' },
      { id: 'wave', name: 'Wave', knobs: ['laps', 'speed', 'width', 'decay'], desc: 'A pulse expands from the tap and laps the cube, dimmer each time.' },
      { id: 'glitch', name: 'Glitch', knobs: ['intensity', 'spread', 'shift', 'rate'], desc: 'CRT glitch around the tap: tearing, color split, noise blocks, dropouts.' }
    ];
    var ids = { glow: 0, rings: 1, lightning: 2, sparkle: 3, wave: 4, glitch: 5 };   // {"cube":{"tfx":N}} numbers
    var fns = { glow: glow, rings: rings, lightning: lightning, sparkle: sparkle, wave: wave, glitch: glitch };
    return {
      list: list, ids: ids,
      // id: name ('rings') or number (1, the firmware's tfx value); unknown = glow. k = 4 knobs 0..1.
      // pal (optional) = 256 RGB byte triples: colour the effect from the palette instead of the accent (firmware {"cube":{"tpal":true}}).
      // Glitch rewrites the pixels already in outRGB, so call it after the base effect is drawn.
      apply: function (id, s, g, outRGB, now, k, pal) {
        if (typeof id === 'number') id = list[id] ? list[id].id : 'glow';
        curPal = pal && pal.length >= 768 ? pal : null;
        (fns[id] || glow)(s, g, outRGB, now >>> 0, k || [0.5, 0.5, 0.5, 0.5]);
        curPal = null;
      }
    };
  })();

  // Rotates the hue of every pixel of an RGB byte buffer in place by h/256 of a turn (h 0..255, wraps), keeping value and saturation.
  // Integer-only twin of cube::hueRotate in cube_lfo.h (exactly equal output). count = pixels (default buf.length / 3). Returns buf.
  function hueRotate(buf, h, count) {
    h &= 255;
    if (!h) return buf;
    var n = count != null ? count : Math.floor(buf.length / 3), add = 1536 + 6 * h;
    for (var i = 0; i < n; i++) {
      var j = i * 3, R = buf[j], G = buf[j + 1], B = buf[j + 2], v = Math.max(R, G, B), mn = Math.min(R, G, B), d = v - mn, hh;
      if (!d) continue;
      if (v === R) hh = ((G - B) * 256 / d) | 0; else if (v === G) hh = 512 + (((B - R) * 256 / d) | 0); else hh = 1024 + (((R - G) * 256 / d) | 0);   // | 0 truncates toward zero like C++
      hh = (hh + add) % 1536;
      var f = hh & 255, up = mn + (((d * f + 127) / 255) | 0), dn = mn + (((d * (255 - f) + 127) / 255) | 0);
      switch (hh >> 8) {
        case 0: buf[j] = v; buf[j + 1] = up; buf[j + 2] = mn; break;
        case 1: buf[j] = dn; buf[j + 1] = v; buf[j + 2] = mn; break;
        case 2: buf[j] = mn; buf[j + 1] = v; buf[j + 2] = up; break;
        case 3: buf[j] = mn; buf[j + 1] = dn; buf[j + 2] = v; break;
        case 4: buf[j] = up; buf[j + 1] = mn; buf[j + 2] = v; break;
        default: buf[j] = v; buf[j + 1] = mn; buf[j + 2] = dn; break;
      }
    }
    return buf;
  }

  var CubeFX = {
    hueRotate: hueRotate,
    buildGeo: buildGeo, effects: effects, createRunner: createRunner, presetsFromMeta: presetsFromMeta, Touch: Touch, TouchFX: TouchFX,
    touchColor: Touch.color, addTouch: Touch.add, math: math, seedRand: seedRand,
    WIRE_COLOR: WIRE_COLOR, WIRE_PATH: WIRE_PATH, GRP: GRP, roots: roots, graphDist: graphDist, defaultCfg: defaultCfg
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = CubeFX;
  root.CubeFX = CubeFX;
})(typeof globalThis !== 'undefined' ? globalThis : (typeof self !== 'undefined' ? self : this));
// AI: end
