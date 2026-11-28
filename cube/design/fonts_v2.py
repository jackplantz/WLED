FONTS='<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Saira:wdth,wght@50..125,100..400&amp;family=Exo+2:wght@100..400&amp;family=Tomorrow:wght@100;200;300&amp;family=Jura:wght@300..500&amp;family=Geist+Mono:wght@200..400&amp;display=swap" rel="stylesheet">'
ROWS=[("Saira","'Saira',sans-serif","font-stretch:125%;font-weight:100","variable width 50–125 + weight 100–900 · can condense · recommended","#00AEEF"),
      ("Exo 2","'Exo 2',sans-serif","font-weight:100","variable weight 100–900 · softer corners","#EC008C"),
      ("Tomorrow","'Tomorrow',sans-serif","font-weight:100","weights 100–300 · squarer, narrower","#FFF200"),
      ("Jura","'Jura',sans-serif","font-weight:300","lightest weight 300 · rounder, technical","#2FD36B")]
GM="'Geist Mono',monospace"
rows=[]
for n,f,st,d,c in ROWS:
  rows.append(f'''<div style="display:grid;grid-template-columns:220px minmax(0,1fr) 380px;gap:32px;align-items:center;border-top:1px solid #ffffff;padding:22px 0">
<div><div style="font-family:{f};{st};font-size:26px;color:{c}">{n.lower()}</div><div style="font-family:{GM};font-weight:200;font-size:10px;letter-spacing:.1em;color:#a0a0a6;text-transform:uppercase;margin-top:6px;line-height:1.6">{d}</div></div>
<div style="min-width:0"><div class="vh" style="font-family:{f};{st};font-size:64px;line-height:1;color:#fff;white-space:nowrap">NONSTANDARD CUBE³</div>
<div style="font-family:{f};{st};font-size:20px;color:#fff;margin-top:12px">root lightning · plane sweep · corner pulse</div></div>
<div style="display:flex;align-items:flex-end;gap:20px"><div style="font-family:{f};{st};font-size:84px;line-height:.85;color:#fff">128</div>
<div style="font-family:{f};{st};font-size:18px;color:#a0a0a6;line-height:1.5">0123456789<br>GROWTH · STRIKE<br>abcdefghijklm</div></div></div>''')
benza='''<div style="display:grid;grid-template-columns:220px minmax(0,1fr) 380px;gap:32px;align-items:center;border-top:1px solid #ffffff;padding:22px 0">
<div><div style="font-family:'Geist Mono',monospace;font-weight:200;font-size:20px;color:#FF3B30">benza</div><div style="font-family:'Geist Mono',monospace;font-weight:200;font-size:10px;letter-spacing:.1em;color:#a0a0a6;text-transform:uppercase;margin-top:6px;line-height:1.6">etsy · otf · single thin weight · licence unclear</div></div>
<div style="font-family:'Geist Mono',monospace;font-weight:200;font-size:13px;line-height:1.7;color:#a0a0a6;max-width:60ch">can't be rendered until you have the file. the listing shows it wide and thin with squared, rounded corners: closest to saira at full width. <a href="https://www.etsy.com/listing/4300559674/" style="color:#fff">see the listing</a>.</div><div></div></div>'''
W,H=1440,980
body=f'''<div style="width:{W}px;height:{H}px;background:#000;color:#fff;box-sizing:border-box;padding:44px 56px">
<div style="font-family:{GM};font-weight:200;font-size:11px;letter-spacing:.1em;color:#a0a0a6;text-transform:uppercase">font samples · thin · hover the big lines</div>
<h1 style="margin:8px 0 24px;font-family:'Saira',sans-serif;font-stretch:125%;font-weight:100;font-size:40px">thin, wide, squared</h1>
{"".join(rows)}{benza}</div>'''
html=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Font samples</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONTS}
<style>
body{{margin:0;background:#000}}
a{{color:#fff}}a:hover{{color:#00AEEF}}
.vh{{transition:font-weight .35s ease}}.vh:hover{{font-weight:300}}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{ renderVals(){{ return {{}}; }} }}
</script>
</body>
</html>'''
open("project/FontSamples.dc.html","w").write(html); print(len(html))
import json
c=json.load(open("project/canvas.json"))
c["boards"]["FontSamples.dc.html"]={"x":1520,"y":0,"w":W,"h":H,"title":"Font samples · thin, wide, squared","page":"v2"}
c["order"].append("FontSamples.dc.html")
c["notes"]["t2Title"]["maxW"]=2960
json.dump(c,open("project/canvas.json","w"),indent=1)
