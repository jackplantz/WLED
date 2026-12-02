// Parity: runs TouchFX (cube_fx.js) for a scenario and compares with the VM output written by touch_run.
// node parity.js <effect id> <scenario.txt> <vm out.bin>     prints max / mean channel difference per dump and overall.
// Scenario format: see touch_run.cpp.
'use strict';
const fs = require('fs'), path = require('path');
const CubeFX = require(path.join(__dirname, '../../js/cube_fx.js'));
const [id, scen, binf, palArg] = process.argv.slice(2);   // palArg 1 = test palette (same table as tfx_run.cpp), default accent only
let pal = null; if (palArg === '1') { pal = new Uint8Array(768); for (let i = 0; i < 256; i++) for (let c = 0; c < 3; c++) pal[i * 3 + c] = Math.abs(((i + c * 85) % 256) * 2 - 255); }
const lines = fs.readFileSync(scen, 'utf8').split('\n');
let knobs = [0.5, 0.5, 0.5, 0.5]; const touches = []; const dumps = [];
for (const l of lines) {
  const w = l.trim().split(/\s+/);
  if (w[0] === 'knobs') knobs = w.slice(1, 5).map(Number);
  else if (w[0] === 'touch') touches.push(w.slice(1).map(Number));
  else if (w[0] === 'dump') dumps.push(+w[1]);
}
const geo = CubeFX.buildGeo({}, 1032);
const d = fs.readFileSync(binf);
const n = d.readUInt32LE(0);
if (n !== geo.count) throw new Error('LED count mismatch ' + n + ' vs ' + geo.count);
let geoBad = 0; for (let i = 0; i < n; i++) if (d[4 + 2 * i] !== geo.edge[i] || d[5 + 2 * i] !== geo.t[i]) geoBad++;
if (geoBad) console.log('WARNING: geometry differs in', geoBad, 'LEDs (edge/t)');
let off = 4 + 2 * n;
const s = CubeFX.Touch.create();
let nextT = 0, worst = 0, sumAll = 0, cntAll = 0, over = 0;
const vm = {};
while (off < d.length) { const t = d.readUInt32LE(off); vm[t] = d.subarray(off + 4, off + 4 + 3 * n); off += 4 + 3 * n; }
const out = new Uint8Array(n * 3), OFF = 1000;   // Touch.add maps t0 = 0 to 1, so run the JS clock 1 s ahead
const col = (r, g, b) => ((Math.round(r * 255) << 16) | (Math.round(g * 255) << 8) | Math.round(b * 255)) >>> 0;
const res = [];
for (let now = 0; now <= 3000; now += 25) {
  // touches start at their t0 (use now+1 style offset: the firmware uses strip.now directly; keep t0 as given, 0 -> 1 in add())
  while (nextT < touches.length && touches[nextT][0] <= now) {
    const [t0, kind, tid, pos, seed, r, g, b, dur] = touches[nextT++];
    CubeFX.Touch.add(s, kind, tid, col(r, g, b), dur, t0 + OFF, pos, seed);
  }
  if (dumps.indexOf(now) < 0) continue;
  out.fill(0);
  if (id === 'glitch') for (let i = 0; i < n; i++) { out[i * 3] = (i * 7) & 255; out[i * 3 + 1] = (i * 13 + 90) & 255; out[i * 3 + 2] = (i * 5) % 200; }   // same background as tfx_run.cpp
  CubeFX.TouchFX.apply(id, s, geo, out, now + OFF, knobs, pal);
  const v = vm[now]; let mx = 0, sum = 0, lit = 0, bad = 0;
  for (let i = 0; i < out.length; i++) { const dd = Math.abs(out[i] - v[i]); if (dd > mx) mx = dd; sum += dd; if (out[i] > 6) lit++; if (dd > 4) bad++; }
  res.push({ now, mx, mean: sum / out.length, lit, bad });
  worst = Math.max(worst, mx); sumAll += sum; cntAll += out.length; over += bad;
}
for (const r of res) console.log(`  t=${String(r.now).padStart(4)}  max diff ${String(r.mx).padStart(3)}  mean ${r.mean.toFixed(4)}  lit ${r.lit}  channels >4: ${r.bad}`);
console.log(`${id}: MAX channel diff ${worst}/255, mean ${(sumAll / cntAll).toFixed(4)}, channels over 4: ${over}`);
