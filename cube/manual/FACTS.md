# CUBE_3Engine (V3) — fact sheet for the manual

Source of truth for every writer. If something isn't here, don't invent it; mark it `<!--TODO: …-->`.

## The physical cube
- A 7 ft LED cube DJ booth Jack Plantz built for Nonstandard Sound (Boulder, CO). The DJ stands inside it.
- 12 edges (tubes), each 7 ft / 2.15 m, each tube carries 2 LED strips → 24 strips.
- LEDs: WS2811 12 V FCOB strip, 720 LEDs/m but 20 addressable pixels/m → 43 pixels per edge strip, 172 pixels per wire, 6 wires, 1,032 pixels total.
- Controller: QuinLED Dig-Octa Brainboard-32-8L v4 (ESP32, 16 MB flash, Ethernet, 8 level-shifted outputs), running WLED (open-source LED firmware) with our own "Cube FX" usermod. Onboard PDM microphone (for beat detect / audio).
- Power: 12 V 600 W supply, injected at the corners. Full white ≈ 620 W.
- Corners: 1 = controller corner (bottom). Bottom corners 1-2-3-4 go clockwise seen from above; 5-6-7-8 sit directly above 1-2-3-4. Model coords (X Y Z, Z up): 1=000, 2=010, 3=110, 4=100, 5=001, 6=011, 7=111, 8=101.
- 6 data wires, all start at corner 1, each runs 4 edges (172 px):
  - Wire 1 (white): 1-2-3-4-8
  - Wire 2 (brown): 1-5-8-7-6
  - Wire 3 (yellow): 1-2-6-7-3
  - Wire 4 (purple): 1-4-3-7-8
  - Wire 5 (green): 1-4-8-5-6
  - Wire 6 (orange): 1-5-6-2-3
  - WLED outputs 1–6 = wires 1–6. Every edge carries exactly 2 strips.

## What the app is
- A browser control surface for the cube: play/cue effects, colors, modulation (LFOs, pulse, mixers), touch effects, MIDI pad, a live 3D preview of the cube (three.js / WebGL) with a dancing DJ.
- Runs from the cube itself (http://<cube-ip>/CUBE_3Engine.htm) or as one standalone file (CUBE_3Engine.html) in demo mode with a simulated cube. Name: CUBE³ ENGINE (V3, "CUBE_3Engine"). Firmware: CUBE_3Firmware.
- Best in Chrome or Edge. Firefox works (MIDI needs a site-permission add-on). Safari works but has no Web MIDI (no pad).
- Everything previews in the browser with the same math as the firmware (C++ effects have JavaScript twins checked by parity tests).

## Start screen (intro)
- CUBE³ / ENGINE title, "BY JACK PLANTZ", ENTER (green outline), then start choices: CONTINUE LAST SESSION, DEFAULT, BLANK, LOAD SHOW.
- The cube spins on two axes behind the title; drag to spin it, flick it and it keeps spinning with momentum; it gently steers its corners away from the title.
- It opens on the effect ENGINE; each click on a start choice moves the spinning cube to the next effect in the cue.
- LOAD SHOW opens the file browser straight away.
- ENTER: the camera turns to a 3/4 view of the DJ's front, the DJ fades in during the turn, then the decks and table fade in after it lands. Wires start hidden and LFOs collapsed.
- Clicking the CUBE logo (top left) goes back to the start screen.
- DEFAULT loads Jack's baked-in setup; BLANK an empty show (settings kept); CONTINUE keeps everything from last time.

## Workspace (laptop layout)
- Top row: CUBE³ logo (mode label under it: LIVE or PREVIEW), status (DEMO · SIMULATED / CONNECT to type the cube IP · SMC-PAD connected or not), tabs PERFORM / TEST / SETTINGS / PRESETS, SEARCH over the sidebar, HIDE → collapses the sidebar.
- Centre: the 3D cube (drag to orbit, tap an edge/corner/face to fire a touch effect). DJ inside.
- Right of the cube: MASTER (brightness), ACCENT (accent level), HUE (hue rotation of the whole output) knobs; undo / redo arrows above them; COLOR tab opens the color drawer.
- Effect knobs (4) stack vertically at the right, with the effect's option buttons (e.g. RANDOM CORNER, BOUNCE, TWO PLANES).
- Left: LFO stack (+ LFO, COLLAPSE/EXPAND, HIDE/SHOW WIRES, CLEAR WIRES), then the tempo row: BPM square (TAP, BPM knob inside, BEAT DETECT mic button), TIMING knob (8/1 … 1/32, triplets, default 1/4), SWING, PULSE graph with shapes and KICK / SNARE / HATS toggles, + MIXER.
- Bottom strip: LIVE square, PREVIEW square, SAVE, GO LIVE, the cue (squares 13-16 visible; the cue scrolls), PLAY (auto-advance every N bars), CUT (scissors) / FADE (in bars), and the ^ arrow that opens the pad view.
- Right sidebar (PERFORM tab): active effect title, EFFECTS (grid or list view; list shows each effect's firmware size), folders: CUSTOM (your saved effects), SIMPLE (ENGINE), ROOTS, SPACE, BEAT, AUDIO, EMMA, TESTS, SCRIPTS; then the TOUCH section.
- Smaller screens: tablets sideways get the laptop layout scaled; phones and upright tablets get a compact layout (cube on top, CUE / KNOBS / TEMPO / EFFECTS tabs). Phone sideways asks you to turn it upright. LFOs, mixers, wires and the pad drawing are big-screen only.

## Effects (built into CUBE_3Firmware; every effect has 4 knobs + up to 3 options, colors from the palette, accent = color slot 3)
- ROOTS: Root Lightning (strikes grow from a corner along edges, branches, flash, root glow), Waveguide, Neurons.
- SPACE: Plane Sweep (glowing plane through the cube; Thickness, Tilt, Trail, Direction; Bounce, Two planes), Interference (2-3 wave sources), Noise Field (3D noise drifting up), Edge Modes (standing waves; harmonic order), Face Walk (lights a face, walks to neighbours), Subtractive (color bands, blur knob), Walsh (Walsh-function patterns).
- BEAT: Corner Pulse (sphere shell from a corner each beat), BPM Strobe, Synchrony, Face Strobe, Sync Roll, Pendulum Wave.
- AUDIO: Root EQ (tree / edge centres / posts modes; simulated spectrum on the BPM when no mic).
- EMMA (Emma's effects, built into firmware, 20-90× faster than as scripts): Midpoint Tide, Flame Posts, Corner Burst, Rubik.
- TESTS: Wire ID, Wire ID Pulse, Edge Walker, Axis Sweep.
- SCRIPTS: uploaded .cvm script effects (examples: Beat 2 and 4, Comet Trails, Kick Snare Hat, Rainbow Test).
- SIMPLE: ENGINE (a saved Plane Sweep look, the start-up effect; always there, can't be deleted).
- Effect knobs are never "brightness" — brightness is MASTER only. Every effect follows the shared BPM clock (BPM × TIMING).

## Live, preview, cue
- LIVE = what the real cube is showing. PREVIEW = a private second slot: pick and tweak effects without touching the cube; touch effects in preview only play on the 3D model.
- The mode label under the logo reads LIVE or PREVIEW. Swipe between LIVE, PREVIEW and cue squares.
- Tap a sidebar effect: in LIVE it plays right away; in PREVIEW it loads into the preview.
- GO LIVE: sends the previewed effect live (like tapping LIVE while in preview).
- SAVE: saves the current effect (effect + knobs + options + colors + touch + LFOs) into CUSTOM and adds it to the end of the cue.
- Cue: a row of squares; tapping a square plays it (with the current CUT or FADE). Red outline = playing live, white outline = in preview. Edit icon (bottom-left of a square) opens it in the editor; × removes. Drag effects from the sidebar into the cue; drag to reorder.
- CUT = instant change; FADE = crossfade over the set number of bars (WLED transition time).
- PLAY: auto-advances through the cue every N bars (4 bar default).
- Saved CUSTOM effects: double-click the title to rename; × deletes; EXPORT / IMPORT EFFECTS in PRESETS.
- Undo / redo: every change, last 100 steps (cleared on reload); undo on LIVE re-sends the old value. Playing a cue item isn't undoable.

## Colors (COLOR drawer)
- Color wheel with HUE / SAT / VAL sliders, quick color swatches, hex field, HARMONY button, ACCENTS ON toggle.
- PALETTE row shows the current palette's stops; EDIT to change stops; the accent is a separate swatch (color slot 3).
- SCHEMES: library folders (ROOTMAN first, SIMPLE, ROOTS (DEFAULT), COOL, WARM, SUNSET, NEON, SPECTRUM, LUSH, plus CUSTOM / + FOLDER). List or icon view. Drag schemes between folders.
- Picking a scheme sets the palette and its accent; hue rotation resets to 0 for a new scheme.
- SEND TO CUBE: uploads custom palettes as WLED custom palette files before the show (a note says how many aren't on the cube yet).
- Live colors: one shared look for LIVE; cue items and saved effects keep their own colors (snapshotted when added).
- Global knobs: MASTER = overall brightness; ACCENT = accent amount; HUE = rotates every color (can be modulated).

## Touch effects (TOUCH section in the sidebar)
- Tap an edge, corner or face of the 3D cube → a touch effect plays there on the real cube (and the model). Effects: GLOW, RINGS, LIGHTNING, SPARKLE, WAVE, GLITCH. 4 knobs: SPREAD, SOFTNESS, PULSE, BRIGHT.
- Color source: ACCENT (uses the accent) or PALETTE (whole palette) — two buttons, the chosen one outlined.
- Round swatch left of the buttons = the touch accent; click it for a hue ring. Drag a color scheme from the COLOR drawer onto the swatch to give this effect its own touch palette (its icon replaces the dot, × removes it). Without one, touches use the active effect's palette and accent. Accent mode with a touch palette uses that palette's accent. (On the real cube, a separate touch palette in PALETTE mode needs a future firmware; accent colors already work.)
- Touch settings are saved per effect. TOUCH EFFECTS ON/OFF in SETTINGS.
- Cables into cube corners fire the corner's touch effect (see signal flow). Pads can fire corner touches.

## Making an effect
- Two kinds: firmware effects (C++ in the Cube FX usermod, compiled into CUBE_3Firmware; fast, full speed for 1,032 LEDs, need a firmware update to add) and script effects (.cvm files uploaded to the cube, played by a small interpreter in the firmware; no reflash, but slower).
- Script engine: float stack machine, 64 persistent globals, 16 locals, a frame section (runs once per frame) and a pixel section (runs per LED). Budgets: 20,000 ops per frame section, 1,000 ops per pixel. Real board measured ~200-330× slower than a desktop: Rainbow Test 11.3 ms/frame, Noise Bench 24.7 ms, Midpoint Tide v1 50.2 ms (smooth needs ~10 ms). Rule: put as much as possible in the frame section, keep per-LED work tiny; no pow/divide per LED. Upload in PRESETS → SCRIPTS (any number; they load into slots on demand; no restart). Touch scripts go to the touch layer. A broken script shows a dim red cube.
- Firmware effects: per-effect memory under ~2 KB, no heap allocation per frame; each effect 0.2–2.1 KB of flash; whole cube code ≈ 65 KB. WLED caps effects at about 255.
- Custom effects in the app = any effect + your knob settings, options, colors, touch and LFOs, saved with SAVE (no code).
- Making new code effects with Claude: describe the look, the system behind it (a simulation, equation, dataset), how it maps to the cube (edges, corners, faces, posts, the root tree out of corner 1), the 4 knobs and up to 3 options, palette use and accent, beat behaviour, and the ESP32 budget.
- Example prompt lines used for the current effects (Jack's words, Nov 28):
  - "Edge Modes: … plus a knob that raises the number of nodes (harmonic order), so at high settings the pattern reads as standing waves across the whole cube, close to spherical harmonics."
  - "Face Walk: lights one face (its 4 edges), then a random adjacent face while the previous one fades out, walking around the cube."
  - "Root EQ: audio reactive … Tree: bass at the root corner and lower roots, mids on the middle branches, highs at the far tips. Edge centres: each of the 12 edges pulses from its centre outward … Posts: the 4 vertical edges are bar meters rising from the floor … when a bar reaches the top, only that post's top corner flashes a pulse."
  - "Subtractive: … the colour band transitions are soft, not razor sharp: one knob sets the blur width (0 = sharp, max = wide soft gradients)."
  - "Face Strobe: strobes random faces of the cube."
  - Rules given with them: exactly 4 knobs, no brightness knob, colours from the palette never hard-coded, accent = colour slot 3, follow the cube BPM, work for any layout (never assume 43 LEDs per edge), under ~2 KB state, no per-frame heap allocation, mark AI-written code.
- Aesthetic direction from Jack's brief: start from a system (simulation, equation, dataset) and let the light be what it produces; branching root/coral/lightning structures; black and white with one hot accent; saturated CMYK color; glitch / analog video feel.
- AI disclosure: the effects code and this app were written with AI (Claude), directed and designed by Jack.

## Signal flow (LFOs, pulse, mixers, cables)
- Up to 6 LFOs (rows). Each: wave picker (sine, triangle, saw — tap again for saw down, square, random steps, smooth random), FREQ knob (rate synced to BPM, 1/32 to 8 cycles… shown in note values), AMP knob, a graph, an output level slider left of its output jack, ×. Colors cyan, magenta, yellow, green, orange, purple.
- LFOs are synced to the BPM and never reset (they keep their phase).
- Pulse row: BPM, TIMING (8/1, 4/1, 2/1, 1/1, 1/2, 1/2T, 1/4, 1/4T, 1/8, 1/8T, 1/16, 1/16T, 1/32; 1/4 = one per beat), SWING, pulse AMP (input jack on the amount slider), pulse graph. Shapes: spike, gate, duck, swell, bounce; a slider sets spike decay / gate duty (5–95%) / duck recovery / swell curve / bounce width. Drum toggles KICK (beats 1+3), SNARE (2+4), HATS (8ths, with swing) follow the main pulse; their ticks show behind the pulse graph (LFO graphs show kick and snare only).
- Graphs scroll right-to-left showing recent history.
- Mixers (+ MIXER): up to 7. Each starts with 2 inputs (a 3rd appears once both are wired, up to 5), a gain fader per input and an output level; output = sum of inputs × gains × output level, clamped. A mixer's color = average of the colors wired into it.
- Cables: drag from an output jack (circle right of a graph) to an input dot. Inputs: every effect knob, every LFO FREQ / AMP / output level, mixer inputs, the HUE knob, the pulse amount, and the 8 cube corners. One source can feed many inputs; each input takes one cable (a new one replaces it). Click a cable then Delete, or drag its end off. CLEAR WIRES removes all cables and mixers (LFOs stay; undo brings them back).
- Self-patching (an LFO into its own FREQ or AMP) is allowed and drawn dashed. Each source is computed once per frame from the previous frame's values and everything is clamped, so loops can't run away. Rates above ~20 Hz alias on the cube's ~40 fps.
- Full-strength cable moves the target by ±50% of its range.
- Modulated knobs show a grey pointer at the set value (the number stays steady) and two faint lines in the cable's color marking the lowest and highest point the modulation reaches — that's how to see the modulation range.
- Stacking: LFO → another LFO's FREQ (wobbling speed), LFO → AMP (tremolo of the modulation), pulse → LFO AMP (beat-gated wobble), mixers to sum or scale several sources.
- Corner inputs (touch triggers): cables can go to any of the 8 cube corners. No circles show until a cable is dragged; when wired the corner shows a dot in the cable's color and a small threshold fader to its right. When the signal rises past the threshold (default 0.5) the corner's touch effect fires once, strength = signal level.
- COLLAPSE folds all LFO lines onto the pulse graph (outputs in a column); mixers fold into one graph.
- HIDE WIRES fades cables to ~20%; cables into the cube fade out completely (wired corners keep their dot). Hidden cables still work.
- LFOs carry over when you switch effects; cables into effect knobs are removed, cables into LFO knobs stay. An item with its own LFOs brings them when played. LFOs are saved with each cue item / custom effect.
- Engine runs on the cube (firmware) and in the page (identical JS twin), so the cube keeps modulating with the laptop closed. JSON: {"cube":{"lfo":[…],"pls":{…},"pt":[[src,dst]],"mix":[…]}}.
- (EQ: a mic EQ section exists but is hidden in V3.)

## SMC-PAD (M-VAVE SMC-PAD MIDI controller)
- Connects over Bluetooth MIDI (or USB). Needs Web MIDI: Chrome/Edge on a laptop. The status shows SMC-PAD connected / not connected.
- Layout: 16 velocity pads (4×4, PAD1 bottom-left, PAD16 top-right), 8 endless knobs (2 columns × 4 rows, knobs 1-2 at the bottom, 7-8 at the top), right column buttons: BT, PAD BANK, KNOB BANK, <, >, PLAY, PAUSE, RECORD, SHIFT, NOTE REPEAT.
- MIDI: pads bank A = notes 36–51 (ch 10), bank B = 52–67; knobs bank A = CC 30–37 (ch 1), bank B = CC 38–45; buttons CC: < 25, > 26, PLAY 27, PAUSE 28, RECORD 29. BT, PAD BANK, KNOB BANK, SHIFT, NOTE REPEAT send nothing (the app knows the bank from the message numbers).
- Pad view: the ^ arrow in the strip opens a drawing of the pad (cue squares become its top row 13-16). Each pad and knob has a port; drag a cable from a port to any control: knobs → knobs (effect knobs follow whatever effect you're viewing; also BPM, master, LFO knobs, fade), pads → buttons, effects, cue items, corners (touch). HIDE WIRES in the pad view hides pad wires (they still work).
- Banks: A and B for pads and knobs, shown as tabs; the bank buttons show the other bank's color; the drawing jumps to the bank of the last message.
- Defaults: knob A7 MASTER, A5 HUE, A3 TIMING, A1 unassigned; bank B left knob column unassigned; REC = SAVE; LIVE/PREVIEW on buttons; pads play cue items; bank B pads fire corner touches.
- Pads wired to a knob pulse it with the main pulse shape (AMP per pad).
- Knob turns use only the change between messages, so values never jump.
- Saved pad layouts: SAVE PADS stores one bank (16 pads + its wiring + its knob bank's wiring + the effects used); saved layouts show as squares in a column (bank A pink outlines, bank B blue); click to load (replaces that bank only); editing a loaded layout auto-saves into "<name> edit". EXPORT / IMPORT PADS (.cubepads.json).
- Pad lights follow the pad's factory colors (host can't set them over Bluetooth).
- iPad: no browser has Web MIDI (apps like Web MIDI Browser may work, untested).

## SETTINGS tab
- DISPLAY: TOUCH EFFECTS ON, ANIMATE PREVIEWS (off = still tile previews), DJ DANCING, SHOW DJ, DJ FACES (which face the DJ looks at: corners 2 3 6 7 / 3 4 7 8 / 1 4 5 8 / 1 2 5 6), DJ (male / female / michelin man), DJ SPEED.
- BACKUPS: AUTOSAVE BACKUPS (off by default): snapshots every minute (last 10 + one a day for a week) and, when connected, a copy on the cube every 5 min; BACK UP NOW; RESTORE FROM CUBE; list of backups to restore. Leave off while several people share the cube. The browser always keeps your session regardless.
- CORNERS: corner numbers shown on the 3D cube while the tab is open.
- CUBE LAYOUT: LEDS PER WIRE, LEDS PER EDGE, DARK PER CORNER, UP IS (±X ±Y ±Z), FACING CROWD; APPLY TO MODEL; SAVE TO CUBE (needs the Cube FX firmware).

## PRESETS tab
- SHOW: name, SAVE, NEW SHOW, EXPORT FILE / IMPORT FILE (.cubeshow.json — whole show: effects, cue, pads, palettes, BPM), EXPORT / IMPORT EFFECTS (.cubefx.json), EXPORT / IMPORT PADS, COPY WHOLE SETUP (copies every saved setting as text), SYNC TO CUBE / LOAD FROM CUBE (show file on the cube).
- SAVED SHOWS (on this device). PRESETS ON THE CUBE (WLED presets, when connected).
- SCRIPTS: upload .cvm files (any number), UPLOAD · RUN, STATUS (each slot's name, ok/error, render time), REMOVE ALL SCRIPTS (tap twice).
- Shows live on the device (browser storage); export a file to move to another device. Downloads don't work inside the claude.ai demo viewer, only from the cube or the standalone file.

## TEST tab
- Works on the firmware already on the controller. Opening it saves the current look; leaving restores it.
- PATTERNS: WIRE COLORS (each wire in its color: white, brown, yellow, purple, green, orange), DATA CHASE (a pulse leaves the controller corner and runs the data direction), EDGE STARTS (white LED at the data-entry end of each edge), TAPPED EDGE, WALK EDGES, ALL OFF, CYCLE WIRES, W1–W6 (one wire at a time).
- WIRING: EDIT WIRING (editor for wire routes; validator checks every edge has exactly 2 strips).
- WHAT TO CHECK list; if anything is off, fix it in SETTINGS → CUBE LAYOUT and test again.
- Troubleshooting with the real cube: one wire at a time (W1–W6) to find a swapped output; DATA CHASE for direction; EDGE STARTS for reversed strips; LEDS PER EDGE / DARK PER CORNER for offsets; UP IS / FACING CROWD for orientation; WLED Info page for total LEDs (1032), Filesystem size, release name; WLED LED Preferences for outputs and current limit (recommended 50 mA per LED, 40 A max).

## Deep technical
- WLED 16 (open-source ESP32 LED firmware, JSON API over HTTP and WebSocket, effects + segments + palettes + presets, usermods). Our usermod "cube_fx" adds: cube geometry (12 edges, corners, faces, layout settings), the Cube effects (registered with addEffect), script VM (cube_vm.h), LFO/pulse/mixer engine (cube_lfo.h), touch effects, beat clock (BPM, downbeat, nudge, rate), audio (kick/snare/hat detection from AudioReactive's 16 GEQ bands), hue rotation, corner triggers.
- JSON API extension: {"cube":{…}} — bpm, rate, touch, tfx, tk, tpal, lfo, pls, pt, mix, hue, reload, …; standard WLED keys for segments: fx, sx, ix, c1, c2, c3, o1-o3, pal, col; "tt" = transition time (FADE).
- The app talks to the cube over WLED's WebSocket (/ws) and JSON HTTP API (/json/state, /json/info), uploads files via /edit and /upload, reads live LED colors (live view) to mirror on the 3D model when connected.
- Firmware build: PlatformIO, GitHub Actions workflow "Cube FX firmware" builds 6 variants; release name Dig-Octa-v4 so OTA accepts it. Variants: slim (fits the board's current ~1.5 MB app slot, for over-the-air), 16M_eth (needs a one-time USB re-layout to 16 MB partitions), full. Install: WLED Config → Security & Updates → backup presets & config → Manual OTA update → pick the .bin → reboot. Release name must match.
- App upload: files in upload/ (CUBE_3Engine.htm.gz, cubefx.js.gz, three.js.gz, dj_m.bin.gz, dj_f.bin.gz, 3 fonts) go to http://<cube-ip>/edit; WLED serves the .gz when the plain name is asked for. Open /CUBE_3Engine.htm.
- Web stack: one HTML page, plain JavaScript (no framework), three.js for the 3D view (WebGL), custom GLSL shaders for tubes, glow, floor light pools and the glossy DJ; DJ = rigged glTF models (male/female) packed into binary files, animated with procedural IK (two-bone arms, finger curls, dances); cube_fx.js = JS twins of every firmware effect (parity-tested against the C++ to within a few /255); cube_lfo.js = JS twin of the modulation engine; Web MIDI for the pad; IndexedDB for backups; localStorage for the session; build_www.py bundles and gzips everything; Playwright UI test suites run against a mock WLED server (mockwled.py).
- Code lives at github.com/jackplantz/WLED, branch cube-v3; release CUBE_3Engine (V3) with CUBE_3Firmware binaries. Earlier versions in cube/archive.
- Fonts: Jura (headers, numbers), Tomorrow Thin (effect titles), Geist Mono (labels).
- App colors: black background; cyan #00AEEF, magenta #EC008C, yellow #FFF200, purple #9B5CFF, green #2FD36B, red #FF3B30, orange #FF7A1A; greys #3A3A40 (lines), #8E8E93 (dim).
