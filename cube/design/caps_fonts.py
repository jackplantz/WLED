import json
F=[("Saira Thin (current)","'Saira',sans-serif",100,"Saira:wght@100"),
   ("Advent Pro Thin","'Advent Pro',sans-serif",100,"Advent+Pro:wght@100"),
   ("Exo 2 Thin","'Exo 2',sans-serif",100,"Exo+2:wght@100"),
   ("Tomorrow Thin","'Tomorrow',sans-serif",100,"Tomorrow:wght@100"),
   ("Lexend Zetta Thin","'Lexend Zetta',sans-serif",100,"Lexend+Zetta:wght@100"),
   ("Josefin Sans Thin","'Josefin Sans',sans-serif",100,"Josefin+Sans:wght@100")]
link="https://fonts.googleapis.com/css2?"+"&amp;".join("family="+f[3] for f in F)+"&amp;family=Geist+Mono:wght@200&amp;display=swap"
NAMES="Root Lightning · Plane Sweep · Corner Pulse"
GM="'Geist Mono',monospace"
rows=[]
for name,fam,w,_ in F:
  cells="".join('<div style="display:flex;flex-direction:column;gap:6px;min-width:0">'+"".join(f'<div style="font-family:{fam};font-weight:{w};font-size:16px;line-height:20px;letter-spacing:{ls};text-transform:{tt};color:#fff;white-space:nowrap">{x}</div>' for x in ("Root Lightning","Plane Sweep","Corner Pulse"))+'</div>' for tt,ls in (("uppercase",".06em"),("none","0"),("lowercase","0")))
  rows.append(f'''<div style="display:grid;grid-template-columns:200px repeat(3,minmax(0,1fr));gap:24px;align-items:center;border-top:1px solid #3A3A40;padding:16px 0">
<div style="font-family:{fam};font-weight:{w};font-size:20px;color:#00AEEF">{name}</div>{cells}</div>''')
W,H=1440,800
head="".join(f'<div style="font-family:{GM};font-weight:200;font-size:10px;letter-spacing:.1em;color:#a0a0a6">{t}</div>' for t in ("FONT","ALL CAPS","TITLE CASE","LOWERCASE"))
html=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Effect title fonts</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="{link}" rel="stylesheet">
<style>
body{{margin:0;background:#000}}
</style>
</helmet>
<div style="width:{W}px;height:{H}px;background:#000;color:#fff;box-sizing:border-box;padding:40px 48px">
<div style="font-family:{GM};font-weight:200;font-size:11px;letter-spacing:.1em;color:#a0a0a6">EFFECT TITLE FONTS · THINNEST WEIGHT · 16 PX</div>
<div style="display:grid;grid-template-columns:200px repeat(3,minmax(0,1fr));gap:24px;margin:22px 0 6px">{head}</div>
{"".join(rows)}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{ renderVals(){{ return {{}}; }} }}
</script>
</body>
</html>'''
open("project/TitleFonts.dc.html","w").write(html)
c=json.load(open("project/canvas.json"))
c["boards"]["TitleFonts.dc.html"]={"x":3040,"y":0,"w":W,"h":H,"title":"Effect title fonts · caps / title / lower","page":"v2"}
c["order"].append("TitleFonts.dc.html"); c["notes"]["t2Title"]["maxW"]=4480
json.dump(c,open("project/canvas.json","w"),indent=1)
print(len(html))
