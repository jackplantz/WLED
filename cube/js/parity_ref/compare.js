// Compares CubeFX (JS) frames against the C++ reference dump from sim_ref.cpp.
// Usage: node compare.js [ref_frames.bin]
'use strict';
const fs = require('fs'), path = require('path');
const CubeFX = require('../cube_fx.js');
const ref = fs.readFileSync(process.argv[2] || path.join(__dirname, 'ref_frames.bin'));
const N = 1032, FRAMES = 60, TOL = 8;
const geo = CubeFX.buildGeo({}, N), cfg = CubeFX.defaultCfg({});
// geometry check against the C++ dump
const csv = fs.readFileSync(path.join(__dirname, 'ref_frames.bin.geo.csv'), 'utf8').trim().split('\n').slice(1);
let geoBad = 0;
csv.forEach(l => { const [i, w, d, e, t, x, y, z] = l.split(',').map(Number);
  if (geo.wire[i] !== w || geo.dataIdx[i] !== d || geo.edge[i] !== e || geo.t[i] !== t || geo.x[i] !== x || geo.y[i] !== y || geo.z[i] !== z) geoBad++; });
console.log('geometry mismatches vs C++:', geoBad, 'of', N);
let allOk = geoBad === 0;
console.log('effect'.padEnd(18), 'maxdiff', '%ch<=8'.padStart(8), '%LEDs>8'.padStart(8));
CubeFX.effects.forEach((fx, idx) => {
  const run = CubeFX.createRunner(geo, cfg), out = new Uint8Array(N * 3);
  const d = CubeFX.presetsFromMeta(fx.meta).defaults;
  const p = { speed: d.sx, intensity: d.ix, c1: d.c1, c2: d.c2, c3: d.c3, o1: d.o1, o2: d.o2, o3: d.o3, usePal: false, bpm: 0 };
  CubeFX.seedRand(12345 + idx);
  let maxd = 0, chOk = 0, chTot = 0, ledBad = 0, ledTot = 0, rec = 0;
  for (let fr = 0; fr < 180; fr++) {
    const now = 1000 + Math.floor(fr * 1000 / 60);
    run.render(fx.id, p, now, out);
    if (fr % 3) continue;
    const base = (idx * FRAMES + rec) * N * 3; rec++;
    for (let i = 0; i < N; i++) {
      let bad = false;
      for (let ch = 0; ch < 3; ch++) {
        const df = Math.abs(out[i * 3 + ch] - ref[base + i * 3 + ch]);
        if (df > maxd) maxd = df;
        chTot++; if (df <= TOL) chOk++; else bad = true;
      }
      ledTot++; if (bad) ledBad++;
    }
  }
  const pct = 100 * chOk / chTot, ok = pct >= 99; allOk = allOk && ok;
  console.log(fx.name.padEnd(26), String(maxd).padStart(4), pct.toFixed(2).padStart(8), (100 * ledBad / ledTot).toFixed(2).padStart(8), ok ? 'PASS' : 'FAIL');
});
console.log(allOk ? 'ALL PASS' : 'SOME FAIL');
process.exit(allOk ? 0 : 1);
