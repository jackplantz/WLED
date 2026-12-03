exec(open("boards.py").read())
TH=[("01","field","op-1 field palette. wide variable display that stretches on hover, mono labels.","'Anybody', sans-serif","'Space Mono', monospace","anybody (wdth 50–150, wght) + space mono",
     ["#5B7CFF","#3FD08A","#FFFFFF","#FF4D5E","#9B7BFF","#F2B33D"],["blue","green","white","coral","purple","amber"],"lowercase"),
    ("02","instrument","one typeface, one hot colour. monospace everywhere, width and weight do the work.","'Martian Mono', monospace","'Martian Mono', monospace","martian mono (wdth 75–112.5, wght) alone",
     ["#FF5F1F","#C9C9C9","#FFFFFF","#4C7DFF"],["signal","grey","white","blue"],"lowercase"),
    ("03","mission","flight-deck clarity. geometric display caps, precise mono numbers, the roots colours.","'Unbounded', sans-serif","'Geist Mono', monospace","unbounded (wght) + geist mono + inter tight",
     ["#00E6C8","#FF7A10","#FFFFFF","#7FA7FF"],["teal","orange","white","sky"],"uppercase")]
cols=[]
for num,name,desc,disp,mono,fonts,sw,swn,tr in TH:
  swatches="".join(f'<div style="display:flex;flex-direction:column;gap:6px;min-width:0"><div style="height:44px;border-radius:4px;background:{c};border:1px solid #2a2a2e"></div><div style="font-family:{mono};font-size:11px;color:#a0a0a6">{n}<br>{c.lower()}</div></div>' for c,n in zip(sw,swn))
  nums="".join(f'<span style="color:{c}">{v}</span>' for c,v in zip(sw,["02","34","45","23"]))
  cols.append(f'''<div style="display:flex;flex-direction:column;gap:22px;padding:28px;border:1px solid #26262a;border-radius:10px;min-width:0">
<div style="display:flex;justify-content:space-between;font-family:{mono};font-size:12px;color:#a0a0a6"><span>theme {num}</span><span>{fonts}</span></div>
<div class="vh" style="font-family:{disp};font-size:52px;font-weight:300;line-height:1;color:#fff;text-transform:{tr}">{name}</div>
<p style="margin:0;font-family:{mono};font-size:13px;line-height:1.6;color:#c4c4c8;max-width:40ch">{desc}</p>
<div style="display:grid;grid-template-columns:repeat({len(sw)},minmax(0,1fr));gap:8px">{swatches}</div>
<div class="vh" style="font-family:{disp};font-size:76px;font-weight:150;line-height:1;letter-spacing:-.01em;display:flex;gap:18px;font-variant-numeric:tabular-nums">{nums}</div>
<div style="display:flex;flex-direction:column;gap:6px;border-top:1px solid #26262a;padding-top:16px">
 <div class="vh" style="font-family:{disp};font-size:24px;font-weight:400;color:#fff;text-transform:{tr}">root lightning</div>
 <div style="font-family:{mono};font-size:12px;color:#a0a0a6;text-transform:{tr};letter-spacing:.06em">growth · strike rate · corner · root glow</div>
 <div style="font-family:{mono};font-size:13px;color:#c4c4c8">bpm 128 · bri 128 · 1032 led · v16.0.0</div></div>
</div>''')
W,H=1440,820
body=f'''<div style="width:{W}px;height:{H}px;background:#000;color:#fff;box-sizing:border-box;padding:48px 56px;display:flex;flex-direction:column;gap:28px">
<div style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px">
 <div><div style="font-family:'Space Mono',monospace;font-size:12px;color:#a0a0a6">cube control · theme options · hover the big type</div>
 <h1 class="vh" style="margin:6px 0 0;font-family:'Anybody',sans-serif;font-weight:250;font-size:48px;line-height:1">three themes, one black stage</h1></div>
 <p style="margin:0;font-family:'Space Mono',monospace;font-size:12px;line-height:1.6;color:#a0a0a6;max-width:52ch">every layout on this canvas has a theme switch in tweaks. bandeins strange isn't on google fonts and its licence is non-commercial, so anybody stands in for it.</p></div>
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;flex:1">{"".join(cols)}</div>
</div>'''
html=(HEAD%"Theme options")+body+'''
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1440,"height":820}}'>
class Component extends DCLogic { renderVals(){ return {}; } }
</script>
</body>
</html>'''
open("project/Main.dc.html","w").write(html); print(len(html))
import datetime
now=datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
canvas={"v":3,"createdOnFiles":{"v":1,"at":now},"title":"Cube Control: themes and layouts","launch":{"view":"canvas"},"pages":[],
 "boards":{"Main.dc.html":{"x":0,"y":0,"w":1440,"h":820,"title":"Theme options"},
  "IpadConsole.dc.html":{"x":0,"y":1180,"w":1180,"h":820,"title":"iPad A · console","is_interactive":True},
  "IpadStage.dc.html":{"x":1260,"y":1180,"w":1180,"h":820,"title":"iPad B · stage + pad drawer","is_interactive":True},
  "IpadDeck.dc.html":{"x":2520,"y":1180,"w":820,"h":1180,"title":"iPad C · pad deck (portrait)","is_interactive":True},
  "WebWorkbench.dc.html":{"x":0,"y":2720,"w":1440,"h":900,"title":"Browser A · workbench","is_interactive":True},
  "WebInstrument.dc.html":{"x":1520,"y":2720,"w":1440,"h":900,"title":"Browser B · instrument panel","is_interactive":True}},
 "order":["Main.dc.html","IpadConsole.dc.html","IpadStage.dc.html","IpadDeck.dc.html","WebWorkbench.dc.html","WebInstrument.dc.html"],
 "notes":{"tThemes":{"x":0,"y":-260,"text":"Themes","kind":"title1","maxW":1440},
          "tIpad":{"x":0,"y":920,"text":"iPad layouts","kind":"title1","maxW":3340},
          "tWeb":{"x":0,"y":2460,"text":"Browser layouts","kind":"title1","maxW":2960}},
 "designSystems":[]}
json.dump(canvas,open("project/canvas.json","w"),indent=1)
