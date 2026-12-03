# Manual writing guide (CUBE³ ENGINE)

## Voice
- Teenage Engineering manual voice: short, plain, confident, a little playful. Second person ("tap", "drag"). No filler, no marketing.
- Explain the why in one line when it helps intuition ("an LFO is a knob that turns itself").
- UI labels in small caps via `<b class="ui">LABEL</b>` (write the label as it appears, e.g. GO LIVE, + LFO).
- US spelling ("color"). No emoji. Numbers as digits.
- Be concise but cover every feature listed in FACTS.md for your sections. Don't invent features; if unsure use `<!--TODO: …-->`.

## HTML you write (fragments only, no <html>/<head>/<style>)
Each section is one file starting with:
```html
<section class="sec" id="s-SLUG">
  <header class="sh"><span class="sn">NN</span><h1>SECTION TITLE</h1><span class="sk">short kicker line</span></header>
  ...
  <div class="links"><h3>further</h3><!--LINKS:SLUG--></div>
</section>
```
Building blocks (use only these classes):
- `<h2>` subsection, `<h3>` minor heading, `<p>`.
- Steps: `<ol class="steps"><li>…</li></ol>` (rendered as big numbered steps).
- Bullets: `<ul class="dots"><li>…</li></ul>`.
- Two columns: `<div class="cols"><div>…</div><div>…</div></div>`.
- Tip / note boxes: `<aside class="tip"><b>tip</b> …</aside>`, `<aside class="note"><b>note</b> …</aside>`, `<aside class="warn"><b>careful</b> …</aside>`.
- Key/value table: `<table class="kv"><tr><th>KEY</th><td>what it does</td></tr></table>`.
- Screenshot: `<figure class="shot"><img src="img/NAME.png" alt="…"><figcaption>…</figcaption></figure>` — available: workspace.png, lfo_open.png, colors.png, pad.png, tab_test.png, tab_layout.png (= SETTINGS), tab_presets.png, intro.png, phone.png.
- Diagram placeholder (the lead draws it): `<figure class="dg" data-dg="NAME"><figcaption>…</figcaption></figure>` with NAME from: workspace-map, live-preview-flow, cue-flow, signal-chain, lfo-waves, pulse-shapes, modulation-range, stacking, corner-trigger, pad-layout, pad-banks, wiring, data-chase, tech-stack, app-cube-link, firmware-vs-script, color-model, touch-flow.
- Code / prompt text: `<pre class="code">…</pre>`; inline `<code>`.
- Page breaks: the section starts a new page automatically; to force one inside a section use `<div class="pb"></div>` (rarely).

## Length
- Aim for roughly 2–4 printed pages per section (US Letter, 10.5 pt body). Dense but airy: short paragraphs, lots of steps and tables.
