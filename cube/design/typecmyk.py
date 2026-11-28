exec(open("boards.py").read())
def palcube(cols,uid,w=300,h=250,s=70):
  ec={e:[cols[e%len(cols)],cols[(e+1)%len(cols)],cols[(e+2)%len(cols)]] for e in range(12)}
  return cube_svg(ec,w,h,s,uid)
P1=[("cyan","#00AEEF"),("magenta","#EC008C"),("yellow","#FFF200"),("key","#FFFFFF")]
P2=P1+[("purple","#9B5CFF"),("green","#2FD36B"),("red","#FF3B30")]
def palette(title,sub,pal,uid,nums):
  sw="".join(f'<div style="display:flex;flex-direction:column;gap:6px;min-width:0"><div style="height:56px;border-radius:4px;background:{c};border:1px solid #2a2a2e"></div><div style="font-family:\'Geist Mono\',monospace;font-size:11px;color:#a0a0a6;text-transform:uppercase;letter-spacing:.05em">{n}<br>{c.lower()}</div></div>' for n,c in pal)
  numerals="".join(f'<span style="color:{c}">{v}</span>' for (n,c),v in zip(pal,nums))
  return f'''<div style="border:1px solid #26262a;border-radius:10px;padding:24px;display:flex;flex-direction:column;gap:18px;min-width:0">
<div style="display:flex;justify-content:space-between;align-items:baseline"><h2 style="margin:0;font-family:'Anybody',sans-serif;font-stretch:150%;font-weight:800;font-size:26px;text-transform:uppercase;letter-spacing:.01em">{title}</h2><span style="font-family:'Space Mono',monospace;font-size:12px;color:#a0a0a6">{sub}</span></div>
<div style="display:grid;grid-template-columns:repeat({len(pal)},minmax(0,1fr));gap:8px">{sw}</div>
<div style="display:flex;align-items:center;gap:20px;min-width:0"><div class="vh" style="font-family:'Martian Mono',monospace;font-weight:200;font-size:44px;line-height:1.05;display:flex;gap:14px;flex-wrap:wrap;font-variant-numeric:tabular-nums slashed-zero">{numerals}</div><div style="margin-left:auto;flex:none">{palcube([c for n,c in pal],uid,210,160,44)}</div></div>
</div>'''
W,H=1440,900
body=f'''<div style="width:{W}px;height:{H}px;background:#000;color:#fff;box-sizing:border-box;padding:48px 56px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:36px">
<div style="display:flex;flex-direction:column;gap:26px;min-width:0">
 <div style="font-family:'Space Mono',monospace;font-size:12px;color:#a0a0a6">04 · nonstandard type system · hover the big lines</div>
 <div><h1 class="vh" style="margin:0;font-family:'Anybody',sans-serif;font-stretch:150%;font-weight:800;font-size:58px;line-height:.95;text-transform:uppercase">Nonstandard<br>cube</h1>
  <div style="font-family:'Space Mono',monospace;font-size:12px;color:#a0a0a6;margin-top:10px">headings · druk wide bold · shown with a stand-in: anybody, widest and heaviest</div></div>
 <div style="border-top:1px solid #26262a;padding-top:18px"><h2 style="margin:0;font-family:'Space Mono',monospace;font-weight:400;font-size:20px">02 · effects</h2>
  <div style="font-family:'Space Mono',monospace;font-size:12px;color:#a0a0a6;margin-top:6px">subheadings · space mono</div></div>
 <div style="border-top:1px solid #26262a;padding-top:18px"><div class="vh" style="font-family:'Martian Mono',monospace;font-size:30px;font-weight:400">root lightning</div>
  <div style="font-family:'Space Mono',monospace;font-size:12px;color:#a0a0a6;margin-top:6px">effect names · martian mono, lowercase</div></div>
 <div style="border-top:1px solid #26262a;padding-top:18px"><div style="font-family:'Geist Mono',monospace;font-size:14px;letter-spacing:.08em;text-transform:uppercase">growth · strike rate · corner · root glow</div>
  <div style="font-family:'Space Mono',monospace;font-size:12px;color:#a0a0a6;margin-top:6px">parameter labels · geist mono, all caps</div></div>
 <div style="border-top:1px solid #26262a;padding-top:18px;display:flex;align-items:flex-end;gap:22px"><div><div style="font-family:'Geist Mono',monospace;font-size:12px;letter-spacing:.08em;color:#a0a0a6">BPM</div><div class="vh" style="font-family:'Martian Mono',monospace;font-weight:200;font-size:72px;line-height:.95;font-variant-numeric:tabular-nums slashed-zero">128</div></div>
  <div class="vh" style="font-family:'Martian Mono',monospace;font-weight:200;font-size:40px;line-height:1;color:#a0a0a6;font-variant-numeric:tabular-nums slashed-zero">100 · 030 · 000</div></div>
 <div style="font-family:'Space Mono',monospace;font-size:12px;color:#a0a0a6">numbers · martian mono with the slashed zero</div>
</div>
<div style="display:flex;flex-direction:column;gap:20px;min-width:0">
 {palette("CMYK","04a · the four primaries",P1,"pA",["02","34","45","23"])}
 {palette("CMYK+","04b · plus purple, green, red",P2,"pB",["02","34","45","23","16","88","07"])}
</div></div>'''
html=(HEAD%"Nonstandard type and CMYK")+body+'''
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1440,"height":900}}'>
class Component extends DCLogic { renderVals(){ return {}; } }
</script>
</body>
</html>'''
open("project/TypeCmyk.dc.html","w").write(html); print(len(html))
