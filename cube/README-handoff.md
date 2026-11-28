# Cube handoff files (AI-generated with Claude, Nov 2026)

- `cube.htm` — current functional control/test page (pre-redesign). Works on stock WLED for the wiring test.
- `js/cube_fx.js` — JavaScript port of `usermods/cube_fx/cube_core.h` (geometry + 10 effects). Global `CubeFX`.
  Parity test: `cd cube/js/test && g++ -O2 -std=c++17 -include algorithm -include cstdint -o sim_ref sim_ref.cpp && ./sim_ref ref_frames.bin && node compare.js`
- `design/WebWorkbenchV4Caps.dc.html` — locked UI design (Browser A v4, all-caps titles). Rendered reference.
  `design/*.py` are the generators that produced it (`workbench_v4.py` + helpers; `tube.py` = tube-rendered cube SVG).
- `design/preview.tpl.html`, `build_preview.py` — old 2D canvas effects preview (2D renderer reference).
- `research/new-effects.md` — 15 new effect concepts (Sonnet research agent).
- `test/mockwled.py`, `test/ui_test.py` — mock WLED server for testing the page without a cube (run from repo root).
- `release_name.txt` — put the controller's current WLED release name here before the flash build.
