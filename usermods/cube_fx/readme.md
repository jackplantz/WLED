# Cube FX

3D effects for a 12-edge LED cube (the Nonstandard Sound DJ booth): six data wires of 172 LEDs, all starting at one corner.
Each LED gets a position in space from the wiring map, so effects can sweep planes, grow lightning along the edges
and pulse from corners. Written with AI assistance (Claude); reviewed by Jack Plantz.

## Effects
Test: Wire ID, Edge Walker, Axis Sweep. Show: Plane Sweep, Root Lightning, Corner Pulse, Interference, Noise Field, BPM Strobe.
Palette "Default" uses a built-in teal / white / orange ramp; any other palette works too.

Use the effects on one segment covering the whole strip, with no reverse, mirror, grouping or ledmap.

## Settings (Config > Usermods > Cube FX)
- ledsPerWire, ledsPerEdge, cornerGap: LED counts
- order: which wire path each WLED output carries, e.g. `123456`
- reversed: `1` where data runs backwards on that output, e.g. `000000`
- up / front: cube axis that points up and the face that points at the crowd

## JSON API
- `{"cube":{"touch":{"e":3,"col":"00E6C8","dur":1200}}}` glow an edge (0-11); `{"c":5}` pulse from a corner (0-7)
- `{"cube":{"bpm":128}}` tempo for Corner Pulse and BPM Strobe (`0` = speed slider)
- `{"cube":{"layout":{"up":4,"front":2},"save":true}}` change the layout live and save it
- State includes a `cube` object with the current layout.

Corner index = X*4 + Y*2 + Z. Edges are numbered by corner a = 0..7, then bit 4, 2, 1 where the bit is clear in a.
