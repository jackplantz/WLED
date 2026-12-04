# Shared cube code

Plain JavaScript (no modules, no dependencies) used by the mini cube app (`mini/`) and, next, the app that runs both cubes (`duo/`). Written with AI (Claude); sections are marked `// AI:`.

- `js/cube_geo.js` (`CubeGeo`): a wiring profile per cube. Each data line is a list of edge strips: `{a, b, n, skip}` = from corner, to corner, LEDs, dark LEDs before it. `CubeGeo.build(profile)` makes the same geometry arrays as `CubeFX.buildGeo`, so every cube effect runs on any profile. Profiles: `big` (6 lines × 4 edges × 43, matches the measured big cube exactly) and `mini` (2 lines × 12 edges). Needs `CubeFX` (cube/js/cube_fx.js) loaded first.
- `js/cube_sense.js` (`CubeSense`): one motion input bus. Sources (sim tilt pad, a phone's motion sensor, the mini cube over the websocket, later another cube over the network) feed acceleration in g; the bus gives effects `down`, `tilt`, `lin`, `shake`, `tap`, `still`. The maths is kept simple so the firmware can match it.

Corner labels everywhere: 1 = controller corner, 1–4 clockwise round the bottom seen from above, 5–8 directly above 1–4.
- `js/cube_basicfx.js` (`CubeBasicFX`): building-block effects made to be modulated: Solid, Gradient (turn + tilt knobs, glides through diagonals, smooth flip), Slice, Orb, Groups.
- `js/cube_edgefx.js` (`CubeEdgeFX`): edge-based beat effects that look crisp at 6 LEDs per edge and detailed at 43: Edge Step, Snake, Two Layers, Die Roll, Rain.
