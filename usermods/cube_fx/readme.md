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
- `{"cube":{"bpm":128}}` clock BPM (default 120; `0` resets to 120). `{"cube":{"rate":2}}` pulse rate = pulses per beat, any value from 1/32 to 8 (clamped, not snapped; e.g. 1.5 for a 1/4 triplet cycle).
  The show pulse = BPM x rate drives every effect (phase continuous when either changes). `down`: true sets beat 1 now, `nudge`: ms shifts the beats.
- `{"cube":{"acc":0}}` accent colour off (1 = on, default); effects then add no accent.
- `{"cube":{"autobpm":true}}` follow the tempo estimated from kick onsets (needs the audio-reactive usermod); the clock BPM is
  corrected gently, phase continuous, only while the confidence is 0.6 or more.
- `{"cube":{"layout":{"up":4,"front":2},"save":true}}` change the layout live and save it
- LFO stack (engine in `cube_lfo.h`, JS twin `cube/js/cube_lfo.js`; nothing is saved to flash, the page resends it with each cue item):
  - `{"cube":{"lfo":[{"w":0,"r":6,"a":100},...]}}` up to 6 LFOs, array length = active count, `[]` with no cables turns the engine off (the pulse can still drive knobs with 0 LFOs). `w` wave: 0 sine, 1 triangle, 2 saw up,
    3 saw down, 4 square, 5 random steps, 6 smooth random. `r` rate index 0..12 = 8/1 4/1 2/1 1/1 1/2 1/2T 1/4 1/4T 1/8 1/8T 1/16 1/16T 1/32 (beats per cycle 32 16 8 4 2 4/3 1 2/3 1/2 1/3 1/4 1/6 1/8).
    `a` amp 0..100. Phases free-run on the beat clock and are kept for slots that stay when the array is replaced.
  - `{"cube":{"pls":{"s":0,"k":50,"a":100}}}` pulse source: shape `s` 0 spike, 1 gate, 2 duck, 3 swell, 4 bounce; `k` shape slider 0..100; `a` amp 0..100.
    It cycles at the show-pulse rate (BPM x `rate`).
  - `{"cube":{"pt":[[0,1],[6,16]]}}` cables `[src,dst]` (max 32, self-patching allowed). src 0..5 = LFO, 6 = pulse. dst 1..5 = effect knobs
    (speed, intensity, c1, c2, c3; adds out x 127 to the knob, like a relative modulator), 16+i = LFO i frequency (+/- 6 rate steps), 32+i = LFO i amp (+/- 0.5).
  - Master speed: the show `rate` (cycles per beat, 1 = 1/4) is the master speed for every LFO. An LFO phase advances by beats x rate / division, so at rate 1 the LFO divisions are as labelled,
    at rate 2 (1/8) every LFO runs twice as fast, at 0.5 (1/2) half as fast. FREQ cables still shift the division index on top.
  - `{"cube":{"seq":[127,0,64,...]}}` 16-step sequencer for the pulse output: each step 0..127 (0 = off, otherwise the step height, e.g. pad velocity); shorter arrays are padded with 0, extras ignored.
    `[]` or absent = no sequence (the pulse fires every cycle at full height, as before). Step length = (1 / rate) / 4 beats, so 16 steps = 4 master cycles (one 4/4 bar at 1/4).
    The step clock is free-running (beats x rate x 4, never reset). Inside an active step the pulse shape `s` / `k` plays over the step's own 0..1 phase, scaled by height/127 (duck scales the dip depth instead);
    inactive steps output the rest value (0, or 1 for duck = no dip). The `seq` key is echoed in state (`[]` when none). The engine exposes `stepIdx()` (0..15, -1 = no sequence) for a step highlight.
  - Every frame the effective rates and amps come from the previous frame's outputs, so feedback loops are safe. State echoes `lfo`, `pls` and `pt`.
  - Mic EQ bands (src 17..22, AI-written): `{"cube":{"eq":[5,10]}}` = cutoffs, the first GEQ bin (1..15) of each band after the first, at most 5 (6 bands), `[]` = one band; default 3 bands. Band level = mean of its bins / 255,
    smoothed (attack 20 ms, release 120 ms). Bands read the AudioReactive GEQ bins (zero without audio). `{"cube":{"eqs":true}}` makes the cube send the 16 bins to the page about 20 times a second as a binary websocket
    message (`'E'` + 16 bytes). Cables from vanished bands are dropped.
  - Corner inputs (dst 128..135 = cube corner 0..7): when the summed signal rises to the corner's threshold (`{"cube":{"ct":[50,50,...]}}`, percent, 5..95, default 50) the cube fires that corner's touch once, in the accent colour;
    the signal level (0..1) sets the strength (colour x 0.2..1, length x 0.5..1). A corner re-arms 0.05 below its threshold; a corner without a cable never fires and a new cable waits for the signal to fall first.
    `{"cube":{"tdur":2000}}` = touch length in ms, `{"cube":{"tcf":false}}` = corner cables do not fire. State echoes `eq` and `ct`.
- State includes a `cube` object with the current layout, `bpm`, `rate`, `beat`, `acc`, `autobpm`, `abpm` (estimated tempo) and `aconf` (0..1), plus the `lfo`, `pls`, `pt`, `seq` echo.

Corner index = X*4 + Y*2 + Z. Edges are numbered by corner a = 0..7, then bit 4, 2, 1 where the bit is clear in a.
