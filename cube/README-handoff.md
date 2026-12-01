# Cube handoff files (AI-generated with Claude, Nov 2026)

- `cube.htm` — control page, built from the locked design Browser A v4 caps (Nov 28). Tabs PERFORM / EFFECTS / TEST / LAYOUT / PRESETS. 3D cube via Three.js (`vendor/three.js`, r160 wrapped as a classic script), 2D canvas fallback, live view from WLED, demo mode with no controller. Works on stock WLED for the wiring test.
- `build_www.py` — builds `www/upload/` (the 6 files to upload to the controller, ~211 KB) and `www/cube-demo.html` (single-file demo). Run after any change to cube.htm, js/cube_fx.js or vendor/.
- `vendor/` — Three.js r160 (MIT) and the fonts Jura 300, Tomorrow Thin, Geist Mono 200 (OFL), subset to Latin, with licences.
- `cube-old.htm` — the previous functional page, kept for reference.
- `js/cube_fx.js` — JavaScript port of `usermods/cube_fx/cube_core.h` (geometry + 10 effects). Global `CubeFX`.
  Parity test: `cd cube/js/parity_ref && g++ -O2 -std=c++17 -include algorithm -include cstdint -o sim_ref sim_ref.cpp && ./sim_ref ref_frames.bin && node compare.js`
- `design/WebWorkbenchV4Caps.dc.html` — locked UI design (Browser A v4, all-caps titles). Rendered reference.
  `design/*.py` are the generators that produced it (`workbench_v4.py` + helpers; `tube.py` = tube-rendered cube SVG).
- `design/preview.tpl.html`, `build_preview.py` — old 2D canvas effects preview (2D renderer reference).
- `research/new-effects.md` — 15 new effect concepts (Sonnet research agent).
- `test/mockwled.py`, `test/ui_test.py` — mock WLED server (serves `www/upload/`) and a Playwright UI test; run from the repo root after build_www.py.
- `release_name.txt` — put the controller's current WLED release name here before the flash build.
