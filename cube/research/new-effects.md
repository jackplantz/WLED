# New effect concepts for the Nonstandard LED cube

Research and concepts only. No code written. Date: 2026-11-28.

## 1. Summary

The cube is a graph (8 corner nodes of degree 3, 12 edges) with about 43 LEDs per strip per edge, so the best new effects treat it as a network, not a screen. Most of the 15 concepts below are small simulations that run on the graph: signals travelling along edges and splitting at corners (Neurons, Waveguide, Root EQ), networks that adapt and thicken like slime mold or roots (Slime Veins, Turing Coral, Rule Wire, Lichtenberg), and spectral or oscillator maths that makes the whole frame breathe (Walsh, Harmonics, Edge Modes, Synchrony). A second group covers Jack's visual taste: op-art gradient bands in CMYK (Subtractive, after Felipe Pantone), analog glitch (Sync Roll), and fractal dust (Cantor). The existing set already covers pulses, planes, waves and noise, so these lean on state and memory (things that grow, adapt, remember or discharge). They stay cheap: every one needs under about 4 KB, and the heaviest operation is a few multiply-adds per LED or one 8-node relaxation per frame. WLED 16 already ships 1D particle effects, Lightning, Fireworks 1D, Pacifica and a user_fx usermod path for custom effects, so none of these duplicate stock effects. All of them use graph-aware logic WLED's 1D/2D model cannot express.

Conventions used below. "Edge field" means one byte per LED position per edge, 12 x 43 = 516 bytes. Each edge has two parallel strips; unless stated, both strips show the same value, and "split strips" is a possible option (second strip phase-shifted or complementary). "Depth" of a corner = number of 1s in its XYZ code (000 = 0, 111 = 3), which is its distance from the root along the tree. Colour slots: C1 = primary accent, C2 = secondary, C3 = background or third.

Source notes: I read only the art, design, light, music and visual-taste parts of Jack's interests doc (generative art and TouchDesigner, light and installation, analog video and glitch, music, graphic design, math and geometry sections, found by keyword search, not a full read). Concepts nod to these themes (reaction-diffusion, cellular automata, audio-reactive visuals, glitch, light as material). No personal details used.

---

## 2. Concepts

### 1. Slime Veins
- Look: Dim network where a few edges swell into bright "veins" carrying flow between two food corners, and unused edges fade out; the vein pattern re-routes when the food moves.
- System: Physarum solver (Tero, Kobayashi, Nakagaki): tube conductivity D adapts toward the flux |Q| it carries; solve node pressures from the graph Laplacian, flux = D x pressure difference / length, then D grows with |Q| and decays otherwise.
- Cube map: Nodes = 8 corners, edges = 12 tubes with a conductivity each. Food sources = chosen corners (default 000 as source, a far corner as sink). Brightness along an edge = D; moving dashes along the edge show flow direction and speed = Q.
- Sliders: 1 Speed (adaptation rate); 2 Sharpness (exponent on flux feedback, higher = fewer, winner-take-all veins); 3 Sources (1 to 4 food corners); 4 Flow pulse (strength of the travelling dashes); 5 Decay (how fast unused edges fade).
- Options: Move food on beat; Split strips (one strip shows D, other shows flux dashes); Reverse flow.
- Palette: C1 = vein core (white-hot), C2 = vein glow (teal); palette maps D from dark to hot.
- Beat/audio: Beat relocates a food corner (the network re-grows toward it); volume scales flow dashes.
- ESP32 cost: Low. State about 20 floats (12 conductivities, 8 pressures) plus a small source list, under 200 bytes. 5 to 10 Jacobi sweeps over 8 nodes per frame.
- Effort: M.
- Roots Underground fit: Yes.
- Inspiration: Physarum solver, https://eprints.lib.hokudai.ac.jp/repo/huscap/all/38533/TheoBiosci20080130.pdf

### 2. Turing Coral
- Look: Spots and stripes of light that self-organise along the edges, creep, split and settle into a coral-like pattern that keeps slowly rearranging.
- System: Gray-Scott (or Gierer-Meinhardt) reaction-diffusion, two chemicals, discretised on the edge graph. Diffusion uses neighbours along the edge, and at corners the three incident edges share a junction node (graph Laplacian), so patterns flow around corners.
- Cube map: Two edge fields (u, v) over all 516 positions per strip; corner junctions average the three edge ends. Brightness = v, colour from palette by v.
- Sliders: 1 Speed (steps per frame); 2 Feed; 3 Kill (together these pick spots vs stripes vs maze); 4 Diffusion ratio; 5 Contrast.
- Options: Reseed now (checkbox acts as a trigger); Beat feeds a seed at a random corner; Wrap strips as opposite phase.
- Palette: Palette indexed by v; C3 background.
- Beat/audio: Beat injects a drop of v at a corner or random edge, which then grows or dies depending on feed and kill.
- ESP32 cost: Medium. Two byte or 16-bit fields per edge, about 1 to 2 KB total; a few iterations per frame of simple integer stencil math on 516 cells (not 1032).
- Effort: M.
- Roots Underground fit: Yes (coral and root growth).
- Inspiration: Turing patterns on networks, https://arxiv.org/pdf/1903.03845 and McCullen and Wagenknecht, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4895380/

### 3. Rule Wire
- Look: Glitchy digital lattice: rows of lit and dark cells that unfold from corners like a printed CA, with Sierpinski-like triangles that wrap around the cube.
- System: One-dimensional cellular automaton (elementary or outer-totalistic rule) run on the edge graph. Each edge is cut into cells (about 8 to 16 per edge). A cell's neighbours are along the edge, and cells at an edge end also see the cells at the other two edges of that corner (outer-totalistic on a graph, as in Marr and Huett).
- Cube map: Cell state as a bit per cell (96 to 192 cells). Each cell lights its LED run; new state is a full frame of the CA step.
- Sliders: 1 Step rate (steps per second, or per beat if synced); 2 Rule (0 to 255 elementary rule, or preset rules); 3 Cell size; 4 Fade (how long a dead cell glows); 5 Noise (random flips).
- Options: Step on beat; Totalistic mode (count neighbours, Game of Life style); Reseed when stuck.
- Palette: Live cell = C1; recently dead = C2 fade; C3 background. A glitch option can offset RGB planes by one cell.
- Beat/audio: Steps on beat; kick reseeds a single cell at corner 000.
- ESP32 cost: Low. State under 100 bytes of bits plus a fade byte per cell (about 200 bytes).
- Effort: S.
- Roots Underground fit: No (more digital than organic), but great for tech and glitch sets.
- Inspiration: Outer-totalistic CA on graphs, https://arxiv.org/pdf/0812.2408 ; Life-like network automata, https://www.arxiv.org/pdf/2506.21226

### 4. Synchrony
- Look: Corners blink out of step, then edges start passing pulses and the whole cube slowly locks into one pulse on the beat; sliders pull it apart again.
- System: Kuramoto or pulse-coupled (firefly) oscillators, one per corner, coupled along the 12 edges. Each corner has a phase that advances at its own natural rate; neighbours nudge it toward theirs.
- Cube map: 8 phases (one per corner). An edge shows a blend of its two end phases, so a lit band travels between corners that are out of phase and goes quiet when they sync.
- Sliders: 1 Coupling strength (0 = chaos, max = locked); 2 Spread (spread of natural frequencies); 3 Pulse width; 4 Speed (base frequency; locks to BPM when synced); 5 Edge glow (how much of the edge, not just corner, lights).
- Options: BPM lock (base frequency = BPM); Kick scrambles phases; Antiphase (corners with odd parity run opposite phase, a checker pattern of the cube).
- Palette: Phase maps through palette (colour wheel of phase); C1 for the sync flash.
- Beat/audio: Base rate from BPM; on beat optional kick that randomises phases so it re-syncs over the next bar (tension and release).
- ESP32 cost: Low. State 8 floats and 8 spreads, under 100 bytes.
- Effort: S.
- Roots Underground fit: No (but good for house/UKG, pure rhythm).
- Inspiration: Kuramoto model on graphs, https://arxiv.org/pdf/1805.03786 ; firefly cellular automata, https://arxiv.org/pdf/2012.14048

### 5. Edge Modes
- Look: Every edge vibrates like a plucked string: glowing antinodes, dark nodes, with different harmonics on each edge, so the cube looks like a tuned instrument.
- System: Standing waves on a string fixed at both ends: brightness = |sin(n pi t) x cos(w_n time)|, with mode number n (1 to 8) and frequency per edge. Optionally a sum of two modes for beating and Lissajous-like breathing.
- Cube map: Fixed ends at the corners (always dark), so corners act as nodes. Mode numbers per edge picked by axis (X edges n=1, Y edges n=2, Z edges n=3), or by tree depth, or random walk.
- Sliders: 1 Mode (base harmonic); 2 Speed; 3 Mode spread (how different the edges are from each other); 4 Sharpness (narrows antinodes); 5 Beating (second mode mix).
- Options: Axis modes vs tree-depth modes; Pluck on beat (amplitude decays); Colour by phase sign (positive = C1, negative = C2).
- Palette: Sign of the displacement picks C1 or C2; brightness from amplitude.
- Beat/audio: Beat plucks: amplitude jumps to 1 and decays; BPM sets fundamental frequency in rhythmic divisions.
- ESP32 cost: Low. Lookup table for sin; state about 12 amplitudes and phases (under 100 bytes).
- Effort: S.
- Roots Underground fit: Yes, as an ambient or build-up layer.
- Inspiration: Chladni and string modes; also LIFX standing-wave effect, https://djelibeybi.github.io/lifx-async/user-guide/effects-gallery

### 6. Lichtenberg
- Look: A leader forms at the root corner, probes toward a "ground" corner, forks along competing branches; when one reaches ground, a flash runs the whole discharge path white, then it decays into teal afterglow.
- System: Dielectric breakdown model (Niemeyer-Pietronero-Wiesmann): growth probability proportional to a power (eta) of the local potential difference; solve a Laplace-like potential over the graph nodes, grow along the highest-potential-gradient frontier edges. Clearly different from Root Lightning: this has a target, competing branches, a return stroke, and persistent afterglow.
- Cube map: Source = chosen corner (default 000), ground = opposite corner (111) or random. Growth proceeds edge by edge over the 12 edges, each edge sub-grown cell by cell (43 steps).
- Sliders: 1 Growth speed; 2 Eta (low = bushy and random, high = a single bolt); 3 Fork chance; 4 Afterglow length; 5 Return-stroke brightness.
- Options: Random ground each strike; Strike on beat; Both strips as separate leaders.
- Palette: Leader tips = C1 white-hot; return stroke = white; afterglow = C2 teal fading to C3.
- Beat/audio: Strike on beat or on kick peak; BPM divides into strike interval (every bar by default).
- ESP32 cost: Low to medium. State: 12 edge growth counters, 8 potentials, 12-byte afterglow fields (about 600 bytes).
- Effort: M.
- Roots Underground fit: Yes.
- Inspiration: Dielectric breakdown and Laplacian growth, https://gamma.cs.unc.edu/FRAC/laplacian_small.pdf ; https://en.wikipedia.org/wiki/Diffusion-limited_aggregation

### 7. Neurons
- Look: Corners charge up like neurons, fire, and send sharp spikes down all three edges; spikes arrive, charge neighbours, and chains of firing cascade around the cube like a thinking network.
- System: Leaky integrate-and-fire network. Each corner has a membrane value that leaks and accumulates; crossing a threshold sends a spike on each outgoing edge, which travels at fixed speed and, on arrival, adds charge to the corner at the far end. Refractory period after firing.
- Cube map: 8 neurons (corners), 12 edges as axons (bidirectional, or directed outward from 000 for a feed-forward "tree" mode). Spikes are short bright dashes with a decaying tail along the edge; corners flash when they fire.
- Sliders: 1 Excitability (how much each arriving spike charges a corner); 2 Leak; 3 Spike speed; 4 Trail length; 5 Noise (random background stimulation).
- Options: Feed-forward from 000 (tree) vs recurrent (any direction); Beat stimulates 000; Inhibitory edges (some spikes subtract charge, creating gaps).
- Palette: Spike head = C1 (white-hot); trail fades through palette toward C2 (teal); corners flash C1; C3 background.
- Beat/audio: Beat injects a large stimulus at 000 (or a random corner), launching a cascade; volume scales Noise; high band could raise excitability.
- ESP32 cost: Low. 8 charges plus a pool of up to about 48 spikes (position, edge, direction): under 500 bytes.
- Effort: M.
- Roots Underground fit: Yes (neural network theme).
- Inspiration: WLED v16 1D particle effects (Chase, Sonic Stream) as travelling-dash precedents, https://kno.wled.ge/features/particle-system/ ; Kuramoto/pulse-coupled models above.

### 8. Harmonics
- Look: Smooth lobed light patterns, positive lobes in one colour, negative in another, rotating and morphing slowly through the cube like a glowing atom orbital.
- System: Real spherical harmonics Y_lm evaluated at each LED's direction from the cube centre (l = 0 to 3), as polynomial in x, y, z. Slowly blend between (l, m) pairs and rotate.
- Cube map: Uses each LED's (x, y, z) relative to centre (so it works on edges the same as anything else). Axis setting decides the pole.
- Sliders: 1 Degree l (0 to 3); 2 Order m; 3 Rotation speed; 4 Morph speed (time to blend to next harmonic); 5 Edge sharpness (contrast curve).
- Options: Auto-cycle through harmonics; Show negative lobes (second colour) vs fold absolute value; Beat triggers a morph.
- Palette: Positive lobes = C1, negative = C2, node lines dark.
- Beat/audio: Beat steps to next (l, m); volume breathes the contrast.
- ESP32 cost: Low to medium. Per LED a few multiplies; state under 100 bytes. Precompute x, y, z per LED or reuse the position table.
- Effort: S to M.
- Roots Underground fit: No (but strongly in Jack's taste, good for another set).
- Inspiration: Spherical harmonics as light; WLED 3D noise approach in existing Noise Field.

### 9. Subtractive
- Look: Hard-edged moving bands of cyan, magenta and yellow that cross and mix into saturated overlaps with razor transitions, like a Felipe Pantone gradient painting that vibrates.
- System: Three layered banded gradients, one per axis, each posterised into stripes and moved along its own axis. Overlaps are additive in light, so cyan plus magenta etc. appear as brighter blends; add a moire term by slightly detuning stripe frequencies per layer.
- Cube map: Layer A along X, B along Y, C along Z, using each LED's world coordinate. Corner positions create natural "where bands meet" accents.
- Sliders: 1 Band width; 2 Speed; 3 Posterise (smooth gradient to hard steps); 4 Moire (frequency detune between layers); 5 Black gap (fraction of dark space).
- Options: CMYK fixed colours (ignore palette); Beat steps bands by one band width (hard jump); Reverse alternate layers.
- Palette: Default fixed C, M, Y primaries (override with C1 to C3); black background.
- Beat/audio: Beat advances all bands one step (stuttered motion); BPM maps to speed in bands per bar.
- ESP32 cost: Low. Per-LED integer math, almost no state.
- Effort: S.
- Roots Underground fit: No (saturated CMYK rather than teal and orange).
- Inspiration: Felipe Pantone Subtractive Variability and optical dynamism, https://www.thisiscolossal.com/2020/05/kinetic-sculpture-felipe-pantone/ ; https://visionartfestival.com/?p=232

### 10. Sync Roll
- Look: Analog-video failure: the whole image rolls past, edges tear sideways, red and blue ghost copies slide apart, then it snaps back.
- System: Treat the frame as a signal sampled by position, then apply time-displacement: roll offset (vertical hold), horizontal tear (per-edge offset along t), and RGB channel offsets (sample the base pattern at three slightly different positions). Base pattern is a simple gradient or a stripe.
- Cube map: Roll along the up axis; tear offsets per edge; channel split along edge t. Because each LED has a position, the base pattern is sampled analytically (no frame buffer needed).
- Sliders: 1 Roll speed; 2 Tear amount; 3 Channel split; 4 Glitch rate (how often events fire); 5 Base stripe width.
- Options: Beat triggers a tear burst; Freeze frames (stutter hold); Mono (white on black with one hot accent).
- Palette: Base uses C1 on C3; split ghosts use RGB primaries; mono option uses C1 only.
- Beat/audio: Beat fires a glitch burst; hold between beats stays clean. Sound-reactive: volume peak triggers tear.
- ESP32 cost: Low. Analytic sampling, state about 20 bytes.
- Effort: S.
- Roots Underground fit: No.
- Inspiration: Glitch and analog-video feel (Pantone glitch fragments, https://www.composition.gallery/art/felipe-pantone-optichromie-143-diptych-1/ ); WLED has no true sync-roll effect.

### 11. Pendulum Wave
- Look: A row of bright dots swinging along the edges at slightly different speeds, drifting from lock-step lines into spirals and chaos and back to perfect alignment at a set time.
- System: Pendulum wave: oscillator k has period such that it completes N + k cycles in the full cycle length, so the group realigns exactly once per cycle.
- Cube map: Twelve oscillators, one per edge (or 24 for both strips with the second strip in antiphase). Dot moves back and forth along its edge as sin; the trail fades.
- Sliders: 1 Cycle length (seconds until realignment); 2 Trail length; 3 Dot size; 4 Frequency spread; 5 Brightness decay.
- Options: Antiphase strips; Align on beat (restarts the cycle each bar); Use tree order for phase offsets.
- Palette: Dot colour by edge index through palette; C3 background.
- Beat/audio: BPM sets cycle length (one cycle = 8 or 16 bars); beat can pulse dot brightness.
- ESP32 cost: Low. State 12 phases.
- Effort: S.
- Roots Underground fit: No.
- Inspiration: Pendulum wave effect, https://djelibeybi.github.io/lifx-async/user-guide/effects-gallery

### 12. Waveguide
- Look: A pulse plucked on one edge travels to a corner, splits into the other two edges with a flash at the junction, bounces back, interferes with itself, and decays into ripples.
- System: 1D wave equation on each edge with junction conditions at corners (Kirchhoff: pressure equal at the node, flux conserved, so a wave arriving at a degree-3 junction transmits 2/3 and reflects -1/3 of its amplitude into the other edges). Damping term. Digital waveguide or finite difference.
- Cube map: Wave field along every edge (516 positions); signed value drawn as colour (positive C1, negative C2) with brightness = magnitude.
- Sliders: 1 Wave speed; 2 Damping; 3 Pulse width; 4 Pluck strength; 5 Junction reflection (shifts from open to fixed ends).
- Options: Pluck on beat; Random pluck location vs always at 000; Show envelope (absolute value) instead of signed value.
- Palette: Signed amplitude: positive = C1, negative = C2; zero = black.
- Beat/audio: Beat plucks; volume sets pluck strength; each band could pluck a different edge group (low = edges at 000, high = far edges).
- ESP32 cost: Low to medium. Two int16 arrays (current and previous) of 516 values = about 2 KB. About 5 integer ops per cell per step.
- Effort: M.
- Roots Underground fit: Yes (nerve impulses and root signalling).
- Inspiration: Sound-wave propagation on strings and networks; WLED v16 "PS Sonic Boom/Sonic Stream" as audio-reactive travelling-pulse precedents, https://kno.wled.ge/effects

### 13. Walsh
- Look: Big slow colour fields that live on the corners and flow along the edges, then flip sign in a sharp, symmetrical pattern, checkerboards, half-cube splits and diagonal twists in sequence.
- System: Graph spectral patterns. The cube graph's eigenvectors are Walsh/parity functions of the binary corner code (e.g. +-1 by bit x, bit y, x XOR y, XOR of all three). Show a blend of these over time; each edge interpolates linearly between its two corner values.
- Cube map: Value at each corner from the XYZ code; edge gradient between corners; sign flips happen at edge midpoints where values cross zero (bright or dark line there).
- Sliders: 1 Morph speed; 2 Pattern select (which Walsh function, or a blend); 3 Zero-line width; 4 Contrast; 5 Pattern mix (number of simultaneous functions).
- Options: Heat mode (inject heat at one corner and diffuse via the graph Laplacian instead of fixed patterns); Step through patterns on beat; Invert.
- Palette: Positive = C1, negative = C2 (teal and orange), zero = dark line.
- Beat/audio: Beat steps to the next Walsh pattern with a quick crossfade; in heat mode beat injects heat at a rotating corner.
- ESP32 cost: Low. State 8 floats; per LED one lerp.
- Effort: S.
- Roots Underground fit: No (more geometric than organic), but a good base layer.
- Inspiration: Spectral graph theory and the hypercube graph; Walsh functions on binary codes (Jack's binary XYZ corner coordinates).

### 14. Cantor
- Look: Dust of light along each edge, with gaps cut out of the middle thirds, then thirds of thirds, building a fractal as depth increases; stepping depth on beat looks like zooming into the structure.
- System: Cantor set / ruler sequence: LED at position t is lit if the base-3 digits of t contain no 1 up to the current depth (or use Thue-Morse or ruler function for variants).
- Cube map: Applied per edge using the along-edge position t; each edge's pattern is mirrored or inverted by tree direction, so patterns match across corners.
- Sliders: 1 Depth (1 to 5 levels); 2 Speed (slow shift along the edge); 3 Gap softness; 4 Base (3 for Cantor, 2 for ruler, 5 for sparse dust); 5 Edge offset (stagger between edges).
- Options: Step depth on beat; Mirror along edges; Pair with a travelling highlight.
- Palette: Lit segments = palette by depth level (level 1 big blocks, deeper levels smaller and hotter); C3 background.
- Beat/audio: Depth steps up on beat and resets on bar; volume sets brightness.
- ESP32 cost: Low. Integer digit extraction; no per-frame allocation; state under 50 bytes. Could precompute the mask for 43 positions per depth.
- Effort: S.
- Roots Underground fit: No.
- Inspiration: Fractals as ornament; Cantor set.

### 15. Root EQ
- Look: Bass thumps the root corner and the thick lower roots; mids light the middle branches; highs sparkle at the far tips. The tree is the spectrum, so the music visibly grows through the network.
- System: FFT bands mapped to tree depth: the six edges of the tree branching from 000 form levels by depth (edges at depth 1, 2, 3). Each level's brightness and travelling-pulse rate follow a band's energy, with attack and decay envelopes. Signals propagate outward from root as delayed echoes so a bass hit rolls out to the tips.
- Cube map: Root = corner 000. Level 1 edges (from 000) = bass; level 2 = mids; level 3 edges (into 111) = highs. Opposite-direction edges show a quieter mirrored or ambient layer.
- Sliders: 1 Sensitivity; 2 Decay; 3 Propagation delay (how fast energy rolls from root to tips); 4 Sparkle (high band glitter); 5 Ambient floor (idle glow).
- Options: Mirror to opposite-direction edges; Use beat peak instead of bands (works without audio input via BPM); Peak hold dots.
- Palette: Bass = C1, mid = palette mid, highs = white sparkle on C2; C3 background.
- Beat/audio: Requires audioreactive for full behaviour (WLED audioreactive provides volume and 16 FFT bands); falls back to BPM-driven synthetic envelope when no audio.
- ESP32 cost: Low. State 3 envelopes plus 3 delay buffers (under 200 bytes).
- Effort: M (depends on audio add-on wiring).
- Roots Underground fit: Yes.
- Inspiration: WLED v16 PS GEQ effects and the audioreactive usermod, https://kno.wled.ge/features/effects ; Boris Acket's linear audiovisual compositions, https://www.stirworld.com/see-features-boris-acket-s-installations-sit-within-a-constellation-of-light-sound-and-space

---

## 3. Top 5 for Roots Underground

1. Neurons: the most literal match for a glowing neural network; spikes and cascades read clearly on a sparse wireframe, and it is cheap.
2. Slime Veins: roots that actually adapt and re-route, with white-hot veins on teal; a system that looks organic but is real maths.
3. Waveguide: pulses that split at corners and interfere give the "signal running through roots" look and sync cleanly to the beat.
4. Root EQ: ties the music directly to the tree, with bass at the roots and highs at the tips (needs the audio add-on, but has a BPM fallback).
5. Turing Coral: slow self-organising coral and root texture that works as a background layer under lightning and neuron effects.

Honourable mention: Lichtenberg, if Root Lightning needs a bigger sibling with return strokes and afterglow.

Suggested build order by effort and payoff: Neurons, Waveguide, Slime Veins, then Root EQ (hold until audio input is live).

---

## 4. Sources

- WLED effects list (v16 additions, Lightning, Fireworks 1D, Drift, Pacifica): https://kno.wled.ge/features/effects
- WLED particle system: https://kno.wled.ge/features/particle-system/
- WLED custom effects usermod (user_fx): https://git.sebastienjean.net/jeans/WLED/src/commit/abb4124ab4c0f6ca84df081ed1a45a4981e828f0/usermods/user_fx
- WLED 16 what is new (Adafruit): https://learn.adafruit.com/wled-16-what-is-new
- WLED effects (older SR docs, reactive animations): https://mm.kno.wled.ge/WLEDSR/Reactive-Animations/
- FastLED 1D examples (Fire2012, Pacifica, Cylon): https://fastled.io/docs/dir_3c096064f75e33bbd0d7cdd12788e828.html
- LIFX effects gallery (pendulum wave, standing wave, plasma): https://djelibeybi.github.io/lifx-async/user-guide/effects-gallery
- Physarum solver (Tero et al.): https://eprints.lib.hokudai.ac.jp/repo/huscap/all/38533/TheoBiosci20080130.pdf ; https://arxiv.org/pdf/1106.0423
- Turing patterns on networks: https://arxiv.org/pdf/1903.03845 ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4895380/
- Cellular automata on graphs: https://arxiv.org/pdf/0812.2408 ; https://www.arxiv.org/pdf/2506.21226 ; https://arxiv.org/pdf/2111.01780.pdf
- Kuramoto on graphs and firefly CA: https://arxiv.org/pdf/1805.03786 ; https://arxiv.org/pdf/2012.14048
- Dielectric breakdown, DLA and Laplacian growth: https://gamma.cs.unc.edu/FRAC/laplacian_small.pdf ; https://en.wikipedia.org/wiki/Diffusion-limited_aggregation ; https://gamma.cs.unc.edu/LIGHTNING/lightning.pdf
- Felipe Pantone: https://www.thisiscolossal.com/2020/05/kinetic-sculpture-felipe-pantone/ ; https://visionartfestival.com/?p=232 ; https://www.composition.gallery/art/felipe-pantone-optichromie-143-diptych-1/
- Boris Acket: https://www.stirworld.com/see-news-boris-acket-plays-with-light-for-trans-f-a-dynamic-collaboration-with-beyond-space ; https://nxtmuseum.com/artist/duration-boris-acket ; https://spatialsoundinstitute.com/Skyline-2018
- Lachlan Turczan: https://www.dezeen.com/?p=2192849 ; https://www.designboom.com/design/interactive-halo-light-sculptures-lachlan-turczan-google-exhibition-milan-design-week-2025-interview-04-11-2025/
- Refik Anadol: https://refikanadol.com/event/living-architecture-casa-batllo
- LED cube and wireframe installations: Kit Webster Hypercube https://vimeo.com/kitw/hypercube ; HyperCube-SE https://mymodernmet.com/hypercube-se-led-light-display/ ; Audi LED Cubes https://vimeo.com/128186895

Not verified: I did not check exact per-frame timings on the ESP32; the cost labels are estimates from state size and operation counts. I did not run Jack's AR add-on, so Root EQ and the other audio behaviours assume the audioreactive usermod's volume, FFT band and beat values as described in the brief.
