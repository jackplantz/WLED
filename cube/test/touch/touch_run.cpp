// Desktop harness for touch-layer .cvm scripts on the real cube geometry, with pos/seed/face touches and touch knobs.
// Build/run: see cube/test/touch/README (run_all.sh does it all).
//   touch_run script.cvm scenario.txt out.bin [perf]
// Scenario lines (ms times, 40 fps frames from 0 to 3000):
//   knobs k0 k1 k2 k3                 touch knobs 0..1 (default 0.5)
//   touch t0 kind id pos seed r g b dur     kind 1 edge, 2 corner, 3 face; r g b 0..1; goes into the next slot (0..11)
//   dump t                            write the frame at time t (must be a multiple of 25) to out.bin
// out.bin: u32 LED count, then count x (u8 edge, u8 t) geometry, then per dump: u32 t, then count*3 bytes (packed like the firmware: uint8(v*255+0.5)).
// Prints load result, max ops per frame section and per pixel (needs the patched cube_vm.h, see run_all.sh), average us/frame.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <chrono>
#include <algorithm>
static int16_t simSin16(uint16_t x) { return int16_t(32767.0 * std::sin(x * (2.0 * M_PI / 65536.0))); }
static uint8_t simNoise8(uint16_t x, uint16_t y, uint16_t z) { return uint8_t((x ^ (y * 3) ^ (z * 7)) >> 8); }
static uint8_t simRand8() { static uint32_t r = 1; r ^= r << 13; r ^= r >> 17; r ^= r << 5; return uint8_t(r >> 8); }
#define CUBE_SIN16(x)      simSin16(x)
#define CUBE_NOISE8(x,y,z) simNoise8((x), (y), (z))
#define CUBE_RAND8()       simRand8()
#define CUBE_SQRTF(x)      std::sqrt(x)
#include "cube_core.h"
#include "cube_vm.h"

static cube::Geo geo;
static float noiseF(float x, float y, float z) { return 0.5f + 0.5f * std::sin(x * 1.7f + y * 2.3f + z * 3.1f); }
static float randF() { return simRand8() / 255.f; }
static void palF(float i, float rgb[3]) { rgb[0] = i; rgb[1] = 1.f - i; rgb[2] = 0.5f; }
static void slotF(int k, float rgb[3]) { rgb[0] = k == 0; rgb[1] = k == 1; rgb[2] = k == 2; }
static const cvm::Host host = { noiseF, randF, palF, slotF };

struct T { uint32_t t0; int kind, id; float pos, seed, r, g, b; uint32_t dur; };

int main(int argc, char** argv) {
  if (argc < 4) { fprintf(stderr, "usage: touch_run script.cvm scenario.txt out.bin [perf]\n"); return 2; }
  bool perf = argc > 4;
  cube::Config cfg; cube::build(geo, cfg, 1032);
  FILE* fp = fopen(argv[1], "rb"); if (!fp) { printf("cannot open %s\n", argv[1]); return 2; }
  std::vector<uint8_t> buf(8192); size_t n = fread(buf.data(), 1, buf.size(), fp); fclose(fp);
  static cvm::Program p; static cvm::State st;
  uint8_t e = cvm::load(p, buf.data(), n);
  printf("%s: load %s, name \"%s\", flags %u, %zu bytes\n", argv[1], cvm::errName(e), p.name, p.flags, n);
  if (e) return 1;
  float knob[4] = {0.5f, 0.5f, 0.5f, 0.5f};
  std::vector<T> touches; std::vector<uint32_t> dumps;
  { FILE* sf = fopen(argv[2], "r"); if (!sf) { printf("cannot open %s\n", argv[2]); return 2; }
    char line[256];
    while (fgets(line, sizeof line, sf)) {
      T t; unsigned t0, dur, d; int kd, id;
      if (sscanf(line, "knobs %f %f %f %f", &knob[0], &knob[1], &knob[2], &knob[3]) == 4) continue;
      if (sscanf(line, "touch %u %d %d %f %f %f %f %f %u", &t0, &kd, &id, &t.pos, &t.seed, &t.r, &t.g, &t.b, &dur) == 9) {
        auto q = [](float v) { return std::round(v * 255.f) * (1.f / 255.f); }; t.r = q(t.r); t.g = q(t.g); t.b = q(t.b);   // colours are bytes in the firmware
        t.t0 = t0; t.kind = kd; t.id = id; t.dur = dur; touches.push_back(t); continue; }
      if (sscanf(line, "dump %u", &d) == 1) dumps.push_back(d);
    }
    fclose(sf); }
  FILE* of = fopen(argv[3], "wb"); uint32_t cnt = geo.count; fwrite(&cnt, 4, 1, of);
  for (uint16_t i = 0; i < geo.count; i++) { uint8_t b[2] = {geo.led[i].edge, geo.led[i].t}; fwrite(b, 1, 2, of); }
  cvm::reset(st);
  static cvm::FrameIn f; memset(&f, 0, sizeof(f));
  f.bpm = 120; f.count = geo.count; for (int k = 0; k < 4; k++) f.k[k] = knob[k]; f.k[4] = 0.5f;
  double usTotal = 0; int frames = 0, fails = 0;
  for (uint32_t now = 0; now <= 3000; now += 25) {          // 40 fps
    f.t = now * 0.001f; f.dt = 0.025f; f.frame = float(frames); f.beats = f.t * 2; f.beat = f.beats - floorf(f.beats);
    for (int k = 0; k < cvm::NTOUCH; k++) {                 // same as fillFrame in cube_fx.cpp
      cvm::TouchIn& o = f.touch[k]; o = cvm::TouchIn{};
      if (k >= (int)touches.size() || now < touches[k].t0) continue;
      const T& t = touches[k]; float age = float(now - t.t0);
      float life = t.dur ? std::min(1.f, std::max(0.f, 1.f - age / t.dur)) : 1.f;
      if (life <= 0.f) continue;
      o.active = 1; o.kind = t.kind; o.id = t.id; o.age = age * 0.001f; o.life = life; o.r = t.r; o.g = t.g; o.b = t.b;
      o.dur = t.dur * 0.001f; o.pos = t.pos; o.seed = t.seed;
    }
    bool dump = std::find(dumps.begin(), dumps.end(), now) != dumps.end();
    if (dump) fwrite(&now, 4, 1, of);
    auto t0 = std::chrono::steady_clock::now();
    cvm::runFrame(p, st, f, host);
    std::vector<uint8_t> frame(geo.count * 3, 0);
    for (uint16_t i = 0; i < geo.count && p.ok; i++) {
      const cube::Led& L = geo.led[i];
      if (L.edge >= cube::NUM_EDGES) continue;
      cvm::PixIn px;
      px.x = cube::wx(L); px.y = cube::wy(L); px.z = cube::wz(L); px.u = L.t * (1.f / 255.f);
      px.edge = L.edge; px.ca = geo.edgeA[L.edge]; px.cb = geo.edgeB[L.edge]; px.wire = L.wire;
      px.axis = cube::edgeAxis(geo, L.edge); px.group = geo.edgeGroup[L.edge]; px.dataIdx = L.dataIdx; px.idx = i;
      px.pr = px.pg = px.pb = 0;
      float o[3]; cvm::runPixel(p, st, f, px, host, o);
      for (int c = 0; c < 3; c++) frame[i * 3 + c] = uint8_t(o[c] * 255.f + 0.5f);
    }
    usTotal += std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - t0).count(); frames++;
    if (!p.ok) { printf("runtime error %s at pc %u (t=%u ms)\n", cvm::errName(p.err), p.errPc, now); fails++; break; }
    if (dump) fwrite(frame.data(), 1, frame.size(), of);
    if (getenv("DUMPG") && now == (uint32_t)atoi(getenv("DUMPG"))) { for (int i = 0; i < 64; i++) printf("g%d=%g%s", i, st.g[i], i % 8 == 7 ? "\n" : " "); }
  }
  fclose(of);
  printf("  avg %.0f us per frame (frame+%u LEDs, desktop -O2)\n", usTotal / frames, (unsigned)geo.count);
#ifdef CVM_COUNT_OPS
  printf("  max ops: frame section %u, pixel section %u (budgets %u / %u)\n", cvmMaxOps[0], cvmMaxOps[1], (unsigned)cvm::MAX_FRAME_OPS, (unsigned)cvm::MAX_PIXEL_OPS);
#endif
  (void)perf;
  return fails ? 1 : 0;
}
