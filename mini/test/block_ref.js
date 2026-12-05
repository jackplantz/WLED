// Renders the JS block effects (cube_basicfx.js, cube_edgefx.js) for the scenarios the C++ test compares against.
// usage: node block_ref.js outDir     writes outDir/scen.txt and outDir/ref.bin (see block_test.cpp for the formats)
'use strict';
const fs = require('fs'), path = require('path');
const W = '../..';
const FX = require(W + '/cube/js/cube_fx.js');
const Geo = require(W + '/shared/js/cube_geo.js');
try { require(W + '/shared/js/cube_sense.js'); } catch (e) { /* not needed by these effects */ }
require(W + '/shared/js/cube_basicfx.js');
require(W + '/shared/js/cube_edgefx.js');
const outDir = process.argv[2] || '.';
const first = [globalThis.CubeBasicFX.first, globalThis.CubeEdgeFX.first];
const ID = i => (i < 5 ? first[0] + i : first[1] + i - 5);
const NAMES = ['Solid', 'Gradient', 'Slice', 'Orb', 'Groups', 'Edge Step', 'Snake', 'Two Layers', 'Die Roll', 'Rain'];
const geos = [Geo.build(Geo.PROFILES.big), Geo.build(Geo.PROFILES.mini)];
const ACCENT = 0x40C0FF;
const testPal = i => (((i & 255) << 16) | ((255 - (i & 255)) << 8) | (((i & 255) * 3) & 255)) >>> 0;

// scenario: [fx, geom, sx, ix, c1, c2, c3, o1, o2, o3, usePal, acc, accLvl, sx2, o1b, label]
const S = [];
function add(fx, sx, ix, c1, c2, o, extra, label) {
  extra = extra || {};
  for (let gm = 0; gm < 2; gm++) for (const up of (extra.pal === 0 ? [0] : [1, 0]))
    S.push([fx, gm, sx, ix, c1, c2, 0, o[0] | 0, o[1] | 0, o[2] | 0, up, extra.acc == null ? 1 : extra.acc, extra.lvl == null ? 255 : extra.lvl,
      extra.sx2 == null ? sx : extra.sx2, extra.o1b == null ? (o[0] | 0) : extra.o1b, label]);
}
add(0, 60, 255, 0, 0, [0, 0, 0], null, 'default');
add(0, 200, 128, 128, 0, [0, 0, 0], null, 'mix');
add(0, 10, 200, 255, 0, [0, 0, 0], { lvl: 128 }, 'mix255');
add(0, 60, 255, 0, 0, [1, 0, 0], null, 'accent only');
add(0, 60, 255, 0, 0, [1, 0, 0], { acc: 0 }, 'accent only, acc off');
add(1, 0, 128, 0, 0, [0, 0, 0], null, 'default');
add(1, 70, 200, 100, 60, [0, 0, 0], null, 'angled');
add(1, 33, 90, 255, 130, [0, 1, 0], null, 'mirror');
add(1, 0, 128, 40, 120, [0, 0, 1], null, 'scroll');
add(1, 20, 128, 0, 0, [0, 0, 0], { sx2: 150, o1b: 1 }, 'turn + flip mid run');
add(2, 0, 255, 128, 50, [0, 0, 0], null, 'default');
add(2, 40, 100, 200, 120, [1, 0, 0], null, 'hard');
add(2, 90, 180, 60, 90, [0, 1, 0], null, 'invert');
add(2, 10, 255, 128, 120, [0, 0, 1], null, 'palette across');
add(2, 10, 255, 128, 50, [0, 0, 0], { sx2: 140 }, 'turn mid run');
add(3, 128, 128, 128, 150, [0, 1, 0], null, 'default');
add(3, 60, 200, 30, 40, [1, 1, 0], null, 'shell');
add(3, 200, 90, 220, 255, [0, 0, 0], null, 'big plain');
add(4, 40, 255, 60, 0, [0, 1, 0], null, 'default');
add(4, 100, 200, 10, 80, [1, 0, 0], null, 'accent no fade');
add(4, 250, 255, 100, 40, [0, 1, 0], null, 'top+bottom');
add(4, 40, 255, 60, 0, [0, 1, 0], { sx2: 150 }, 'group change mid run');
add(5, 64, 90, 0, 90, [1, 0, 0], null, 'default');
add(5, 64, 90, 64, 90, [1, 0, 0], null, 'path 1');
add(5, 200, 255, 128, 20, [0, 0, 0], null, 'path 2');
add(5, 128, 200, 192, 150, [1, 0, 0], null, 'path 3 walk');
add(5, 0, 30, 0, 0, [1, 0, 0], null, 'slow');
add(6, 90, 90, 0, 0, [0, 0, 0], null, 'default');
add(6, 90, 90, 0, 0, [1, 0, 0], null, 'grow');
add(6, 200, 255, 0, 0, [0, 0, 0], null, 'fast long');
add(6, 20, 10, 0, 0, [0, 0, 0], null, 'slow short');
add(7, 90, 60, 110, 80, [1, 0, 0], null, 'default');
add(7, 90, 60, 110, 80, [0, 0, 0], null, 'no swap');
add(7, 200, 255, 255, 255, [1, 0, 0], null, 'busy');
add(7, 20, 0, 0, 0, [0, 0, 0], null, 'min');
add(8, 128, 80, 110, 0, [0, 0, 0], null, 'default');
add(8, 128, 255, 255, 0, [1, 0, 0], null, 'pips accent');
add(8, 128, 0, 0, 0, [0, 0, 0], null, 'no roll');
add(9, 110, 90, 70, 0, [1, 0, 0], null, 'default');
add(9, 110, 90, 70, 0, [0, 0, 0], null, 'smooth');
add(9, 255, 255, 255, 0, [0, 0, 0], null, 'heavy');
add(9, 0, 255, 0, 0, [1, 0, 0], null, 'slow short');

const geoBytes = [];
geos.forEach(g => {
  const b = Buffer.alloc(4 + g.count * 7); b.writeUInt32LE(g.count, 0);
  for (let i = 0; i < g.count; i++) {
    b.writeInt8(g.x[i], 4 + i * 7); b.writeInt8(g.y[i], 5 + i * 7); b.writeInt8(g.z[i], 6 + i * 7);
    b[7 + i * 7] = g.edge[i]; b[8 + i * 7] = g.t[i]; b[9 + i * 7] = g.wire[i]; b[10 + i * 7] = g.run[i] < 0 ? 255 : g.run[i];
  }
  geoBytes.push(b);
});
const chunks = [Buffer.from(new Uint32Array([2]).buffer), ...geoBytes, Buffer.from(new Uint32Array([S.length]).buffer)];
const lines = [];
S.forEach((s, si) => {
  const [fx, gm, sx, ix, c1, c2, c3, o1, o2, o3, up, acc, lvl, sx2, o1b, label] = s;
  const g = geos[gm], run = FX.createRunner(g, {}), out = new Uint8Array(g.count * 3), frames = [];
  for (let fr = 0; fr < 320; fr++) {
    const now = fr * 25;
    run.render(ID(fx), { speed: fr >= 160 ? sx2 : sx, intensity: ix, c1, c2, c3, o1: fr >= 160 ? o1b : o1, o2, o3, usePal: !!up, pal: testPal, accent: ACCENT, bpm: 120, accOn: !!acc, accLvl: lvl }, now, out);
    if (fr % 10 === 0) frames.push(Buffer.from(out));
  }
  chunks.push(Buffer.from(new Uint32Array([frames.length]).buffer), ...frames);
  lines.push(['sc', fx, gm, sx, ix, c1, c2, c3, o1, o2, o3, up, acc, lvl, sx2, o1b, NAMES[fx] + ' / ' + (gm ? 'mini' : 'big') + ' / ' + label + (up ? ' / pal' : ' / roots')].join(' '));
});
fs.writeFileSync(path.join(outDir, 'ref.bin'), Buffer.concat(chunks));
fs.writeFileSync(path.join(outDir, 'scen.txt'), lines.join('\n') + '\n');
console.log('wrote ' + S.length + ' scenarios');
