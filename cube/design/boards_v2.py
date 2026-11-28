import json, math, datetime
exec(open("gen.py").read().split('FX=[')[0])  # reuse geometry helpers
EC=json.load(open("edgecols.json")); EC={k:{int(e):v for e,v in d.items()} for k,d in EC.items()}
FX=[("Wire ID","test"),("Wire Pulse","test"),("Edge Walk","test"),("Axis Sweep","test"),("Plane Sweep","show"),("Root Lightning","show"),("Corner Pulse","show"),("Interference","show"),("Noise Field","show"),("BPM Strobe","show")]
def thumb(name,w,h,s,uid):
  ec=EC[name]; ox,oy=w/2,h*0.52; out=[f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true" style="display:block"><defs>']
  for e,(a,b) in enumerate(EDGES):
    A=P(cw(a),s,ox,oy);B=P(cw(b),s,ox,oy)
    out.append(f'<linearGradient id="t{uid}{e}" gradientUnits="userSpaceOnUse" x1="{A[0]:.0f}" y1="{A[1]:.0f}" x2="{B[0]:.0f}" y2="{B[1]:.0f}"><stop offset="0" stop-color="{ec[e][0]}"/><stop offset="1" stop-color="{ec[e][2]}"/></linearGradient>')
  out.append('</defs>')
  for e,(a,b) in enumerate(EDGES):
    A=P(cw(a),s,ox,oy);B=P(cw(b),s,ox,oy)
    out.append(f'<line x1="{A[0]:.0f}" y1="{A[1]:.0f}" x2="{B[0]:.0f}" y2="{B[1]:.0f}" stroke="#1d1d20" stroke-width="2"/><line x1="{A[0]:.0f}" y1="{A[1]:.0f}" x2="{B[0]:.0f}" y2="{B[1]:.0f}" stroke="url(#t{uid}{e})" stroke-width="2" stroke-linecap="round"/>')
  out.append('</svg>'); return "".join(out)

HEAD='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>%s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Anybody:wdth,wght@50..150,100..900&amp;family=Martian+Mono:wdth,wght@75..112.5,100..800&amp;family=Unbounded:wght@200..900&amp;family=Geist+Mono:wght@100..900&amp;family=Inter+Tight:wght@300..700&amp;family=Space+Mono:wght@400;700&amp;family=Lexend+Zetta:wght@100..900&amp;family=Tomorrow:wght@100;200;300&amp;display=swap" rel="stylesheet">
<style>
body{margin:0;background:#000}
button{font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer;text-align:left}
button:focus-visible{outline:2px solid #fff;outline-offset:2px}
.vh{transition:font-stretch .35s ease,font-weight .35s ease,letter-spacing .35s ease}
.vh:hover,button:hover .vh{font-stretch:150%%;font-weight:600;letter-spacing:.02em}
.pad{transition:background .2s,border-color .2s}.pad:hover{background:#111114}
</style>
</helmet>
'''
THEMES_JS='''const DRUK="'Anybody', sans-serif",SM="'Space Mono', monospace",MM="'Martian Mono', monospace",GM="'Geist Mono', monospace";
const NS={head:DRUK,hs:'150%',hw:'200',sub:SM,name:MM,num:MM,label:GM,ltr:'uppercase',ntr:'lowercase'};
const old=(d,s,tr)=>({head:d,hs:'100%',hw:'500',sub:s,name:d,num:d,label:s,ltr:tr,ntr:tr});
const THEMES={
 Field:Object.assign({bg:'#000000',ink:'#F4F4F2',dim:'#8E8E93',line:'#26262A',panel:'#09090A',a1:'#5B7CFF',a2:'#3FD08A',a3:'#FFFFFF',a4:'#FF4D5E',a5:'#9B7BFF',a6:'#F2B33D'},old("'Anybody', sans-serif",SM,'lowercase')),
 Instrument:Object.assign({bg:'#000000',ink:'#EDEDED',dim:'#8C8C8C',line:'#2A2A2A',panel:'#0B0B0B',a1:'#FF5F1F',a2:'#C9C9C9',a3:'#FFFFFF',a4:'#4C7DFF',a5:'#FF5F1F',a6:'#C9C9C9'},old(MM,MM,'lowercase')),
 Mission:Object.assign({bg:'#000000',ink:'#FFFFFF',dim:'#8F949C',line:'#24272C',panel:'#08090B',a1:'#00E6C8',a2:'#FF7A10',a3:'#FFFFFF',a4:'#7FA7FF',a5:'#00E6C8',a6:'#FF7A10'},old("'Unbounded', sans-serif",GM,'uppercase')),
 CMYK:Object.assign({bg:'#000000',ink:'#FFFFFF',dim:'#9A9AA0',line:'#26262A',panel:'#09090A',a1:'#00AEEF',a2:'#EC008C',a3:'#FFF200',a4:'#FFFFFF',a5:'#00AEEF',a6:'#FFF200'},NS),
 'CMYK+':Object.assign({bg:'#000000',ink:'#FFFFFF',dim:'#9A9AA0',line:'#26262A',panel:'#09090A',a1:'#00AEEF',a2:'#EC008C',a3:'#FFF200',a4:'#2FD36B',a5:'#9B5CFF',a6:'#FF3B30'},NS)};
function arc(v,r){const a0=Math.PI*0.75,a1=a0+Math.PI*1.5*(v/255),cx=r+4,cy=r+4,p=a=>[cx+r*Math.cos(a),cy+r*Math.sin(a)];const s=p(a0),e=p(a1),E=p(a0+Math.PI*1.5);const L=(a1-a0)>Math.PI?1:0;
 return {track:`M${s[0].toFixed(1)} ${s[1].toFixed(1)} A${r} ${r} 0 1 1 ${E[0].toFixed(1)} ${E[1].toFixed(1)}`,val:`M${s[0].toFixed(1)} ${s[1].toFixed(1)} A${r} ${r} 0 ${L} 1 ${e[0].toFixed(1)} ${e[1].toFixed(1)}`,kx:e[0].toFixed(1),ky:e[1].toFixed(1),cx,cy}}
'''
def logic(nfx=10, extra=""):
  return '''<script type="text/x-dc" data-dc-script data-props='{"theme":{"editor":"enum","options":["CMYK+","CMYK"],"default":"CMYK+"},"$preview":{"width":%%W%%,"height":%%H%%}}'>
'''+THEMES_JS+'''class Component extends DCLogic {
 renderVals(){const t=THEMES[this.props.theme]||THEMES['CMYK+'];const sel=(this.state&&this.state.sel!=null)?this.state.sel:5;
  const NAMES=%s;const v={t,selName:NAMES[sel],selNum:String(sel+1).padStart(2,'0')};
  for(let i=0;i<%d;i++){v['p'+i]=()=>this.setState({sel:i});v['b'+i]=i===sel?t.a1:t.line;v['g'+i]='transparent'}
  const knobs=[[96,'a1'],[110,'a2'],[52,'a3'],[120,'a4']];knobs.forEach(([val,c],k)=>{const r=arc(val,%%R%%);v['k'+k]=r;v['kc'+k]=t[c];v['kv'+k]=String(val).padStart(3,'0')});
  %s
  return v}}
</script>
</body>
</html>''' % (json.dumps([f[0] for f in FX]), nfx, extra)

def knob(k,label,R,num=40):
  return f'''<div style="display:flex;flex-direction:column;align-items:center;gap:4px;min-width:0">
<svg width="{2*R+8}" height="{2*R+8}" aria-hidden="true"><path d="{{{{k{k}.track}}}}" fill="none" stroke="{{{{t.line}}}}" stroke-width="2" stroke-linecap="round"/><path d="{{{{k{k}.val}}}}" fill="none" stroke="{{{{kc{k}}}}}" stroke-width="1.5" stroke-linecap="round"/><line x1="{{{{k{k}.cx}}}}" y1="{{{{k{k}.cy}}}}" x2="{{{{k{k}.kx}}}}" y2="{{{{k{k}.ky}}}}" stroke="{{{{kc{k}}}}}" stroke-width="2" stroke-linecap="round"/><circle cx="{{{{k{k}.cx}}}}" cy="{{{{k{k}.cy}}}}" r="3" fill="none" stroke="{{{{t.ink}}}}" stroke-width="1"/></svg>
<div class="vh" style="font-family:{{{{t.num}}}};font-weight:200;font-size:{num}px;line-height:1;color:{{{{kc{k}}}}};font-variant-numeric:tabular-nums slashed-zero">{{{{kv{k}}}}}</div>
<div style="font-family:{{{{t.label}}}};font-size:12px;color:{{{{t.dim}}}};text-transform:{{{{t.ltr}}}};letter-spacing:.06em">{label}</div></div>'''

def pads(cols, tw, th, ts, uidp, num=True, kindrow=True):
  out=[]
  for i,(n,k) in enumerate(FX):
    out.append(f'''<button class="pad" onClick="{{{{p{i}}}}}" aria-label="{n}" style="display:flex;flex-direction:column;gap:6px;padding:10px;border:1px solid {{{{b{i}}}}};background:{{{{g{i}}}}};border-radius:6px;min-height:44px;min-width:0">
<div style="display:flex;justify-content:space-between;align-items:baseline;font-family:{{{{t.small}}}};font-size:11px;color:{{{{t.dim}}}}"><span>{i+1:02d}</span><span style="text-transform:{{{{t.tr}}}};color:{'{{t.a6}}' if k=='test' else '{{t.dim}}'}">{k}</span></div>
{thumb(n,tw,th,ts,f"{uidp}{i}")}
<div class="vh" style="font-family:{{{{t.name}}}};font-size:14px;font-weight:250;color:{{{{t.ink}}}};text-transform:{{{{t.ntr}}}};white-space:nowrap;overflow:hidden">{n}</div></button>''')
  return f'<div style="display:grid;grid-template-columns:repeat({cols},minmax(0,1fr));gap:8px">'+"".join(out)+'</div>'

def topbar(extra=""):
  return '''<div style="display:flex;align-items:center;gap:18px;padding:14px 22px;border-bottom:1px solid {{t.line}};font-family:{{t.small}};font-size:12px;color:{{t.dim}};flex-wrap:wrap">
<span style="display:flex;align-items:center;gap:8px;color:{{t.ink}}"><span style="width:8px;height:8px;border-radius:50%;border:1px solid {{t.a1}};box-sizing:border-box"></span><span class="vh" style="font-family:{{t.head}};font-stretch:{{t.hs}};font-weight:{{t.hw}};font-size:18px;text-transform:uppercase">cube</span></span>
<span>dig-octa · v16.0.0 · 1032 led</span><span style="margin-left:auto;display:flex;gap:16px;align-items:center">'''+extra+'''<span style="color:{{t.a2}}">● live</span><span>bri 128</span></span></div>'''

def bpm(size=56):
  return f'''<div style="display:flex;align-items:flex-end;gap:12px"><div><div style="font-family:{{{{t.label}}}};font-size:12px;color:{{{{t.dim}}}};text-transform:{{{{t.ltr}}}}">bpm</div><div class="vh" style="font-family:{{{{t.num}}}};font-variant-numeric:slashed-zero;font-weight:200;font-size:{size}px;line-height:.95;color:{{{{t.ink}}}}">128</div></div>
<button style="border:1px solid {{{{t.a2}}}};color:{{{{t.a2}}}};border-radius:6px;padding:10px 14px;min-height:44px;font-family:{{{{t.small}}}};font-size:13px;text-transform:{{{{t.tr}}}}">tap</button></div>'''

def nav(items, active=0, vertical=False):
  d="column" if vertical else "row"
  out=[f'<nav style="display:flex;flex-direction:{d};gap:6px">']
  for i,it in enumerate(items):
    col='{{t.ink}}' if i==active else '{{t.dim}}'; bd='{{t.ink}}' if i==active else '{{t.line}}'
    out.append(f'<a href="#" style="display:flex;align-items:center;min-height:44px;padding:0 14px;border:1px solid {bd};border-radius:6px;color:{col};text-decoration:none;font-family:{{{{t.sub}}}};font-size:13px;letter-spacing:.02em">{it}</a>')
  out.append('</nav>'); return "".join(out)

def readout():
  return '''<div><div style="font-family:{{t.sub}};font-size:12px;color:{{t.dim}}">effect {{selNum}}</div><div class="vh" style="font-family:{{t.name}};font-weight:200;font-size:30px;line-height:1.1;color:{{t.ink}};text-transform:{{t.ntr}}">{{selName}}</div></div>'''

def wrap(title,W,H,body,R=34):
  return (HEAD%title)+body+"\n</x-dc>\n"+logic().replace("%%W%%",str(W)).replace("%%H%%",str(H)).replace("%%R%%",str(R)).replace("%R%",str(R))

exec(open("tube.py").read().split("if __name__")[0])
MAIN_CUBE=lambda w,h,s,u: tube_svg(EC["Root Lightning"],w,h,s,u)

# ---------- iPad A: Console (landscape) ----------
W,H=1180,820
body=f'''<div style="width:{W}px;height:{H}px;background:{{{{t.bg}}}};color:{{{{t.ink}}}};display:flex;flex-direction:column;overflow:hidden">
{topbar(nav(["perform","test","layout"]))}
<div style="flex:1;display:grid;grid-template-columns:300px minmax(0,1fr) 230px;min-height:0">
 <div style="border-right:1px solid {{{{t.line}}}};padding:16px;overflow:hidden">{pads(2,120,48,12,"ca")}</div>
 <div style="position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center">
  <div style="position:absolute;left:24px;top:20px">{readout()}</div>
  <div style="position:absolute;right:24px;top:20px;font-family:{{{{t.small}}}};font-size:12px;color:{{{{t.dim}}}};text-align:right">drag to orbit<br>tap an edge to light it</div>
  {MAIN_CUBE(600,560,150,"cA")}
  <div style="position:absolute;left:24px;right:24px;bottom:18px;display:flex;justify-content:space-between;font-family:{{{{t.small}}}};font-size:11px;color:{{{{t.dim}}}};text-transform:{{{{t.tr}}}}"><span>crowd ↓</span><span>000 data in</span></div>
 </div>
 <div style="border-left:1px solid {{{{t.line}}}};padding:18px 16px;display:flex;flex-direction:column;gap:18px;align-items:center">
  {knob(0,"growth",34)}{knob(1,"strike rate",34)}{knob(2,"corner",34)}{knob(3,"root glow",34)}
 </div>
</div>
<div style="border-top:1px solid {{{{t.line}}}};padding:12px 22px;display:flex;align-items:center;gap:24px">{bpm(44)}
 <div style="flex:1;display:flex;flex-direction:column;gap:6px"><div style="font-family:{{{{t.small}}}};font-size:12px;color:{{{{t.dim}}}};text-transform:{{{{t.tr}}}}">brightness</div><div style="height:4px;border-top:1px solid {{{{t.line}}}}"><div style="width:50%;height:4px;border-top:1px solid {{{{t.a3}}}}"></div></div></div>
 <button style="border:1px solid {{{{t.a4}}}};color:{{{{t.a4}}}};border-radius:6px;padding:10px 16px;min-height:44px;font-family:{{{{t.small}}}};font-size:13px;text-transform:{{{{t.tr}}}}">blackout</button></div>
</div>'''
open("project/IpadConsoleV2.dc.html","w").write(wrap("iPad console",W,H,body))

# ---------- iPad B: Stage + pad drawer ----------
body=f'''<div style="width:{W}px;height:{H}px;background:{{{{t.bg}}}};color:{{{{t.ink}}}};position:relative;overflow:hidden">
 <div style="position:absolute;inset:0 0 290px 0;display:flex;align-items:center;justify-content:center">{MAIN_CUBE(720,560,155,"cB")}</div>
 <div style="position:absolute;left:28px;top:24px">{readout()}</div>
 <div style="position:absolute;right:28px;top:24px">{bpm(64)}</div>
 <div style="position:absolute;right:24px;top:200px;display:flex;flex-direction:column;gap:14px">{knob(0,"growth",26,30)}{knob(1,"strike",26,30)}{knob(3,"glow",26,30)}</div>
 <div style="position:absolute;left:28px;top:150px">{nav(["perform","test","layout"],0,True)}</div>
 <div style="position:absolute;left:0;right:0;bottom:0;height:290px;background:#000;border-top:1px solid {{{{t.line}}}};padding:10px 18px 16px;box-sizing:border-box">
  <div style="display:flex;justify-content:center;margin-bottom:8px"><span style="width:48px;height:0;border-top:2px solid {{{{t.line}}}}"></span></div>
  <div style="display:flex;justify-content:space-between;font-family:{{{{t.small}}}};font-size:12px;color:{{{{t.dim}}}};margin-bottom:8px;text-transform:{{{{t.tr}}}}"><span>effects · tap to fire</span><span>swipe up for presets</span></div>
  {pads(5,180,34,9,"cb")}
 </div>
</div>'''
open("project/IpadStageV2.dc.html","w").write(wrap("iPad stage",W,H,body))

# ---------- iPad C: Pad deck (portrait) ----------
W2,H2=820,1180
body=f'''<div style="width:{W2}px;height:{H2}px;background:{{{{t.bg}}}};color:{{{{t.ink}}}};display:flex;flex-direction:column;overflow:hidden">
{topbar()}
<div style="position:relative;height:380px;display:flex;align-items:center;justify-content:center">{MAIN_CUBE(560,380,105,"cC")}
 <div style="position:absolute;left:24px;top:18px">{readout()}</div><div style="position:absolute;right:24px;top:18px">{bpm(52)}</div></div>
<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;padding:8px 24px 16px;border-bottom:1px solid {{{{t.line}}}}">{knob(0,"growth",30,34)}{knob(1,"strike",30,34)}{knob(2,"corner",30,34)}{knob(3,"glow",30,34)}</div>
<div style="padding:16px 24px;flex:1">{pads(4,170,70,17,"cc")}</div>
<div style="padding:12px 24px;border-top:1px solid {{{{t.line}}}}">{nav(["perform","test","layout"])}</div>
</div>'''
open("project/IpadDeckV2.dc.html","w").write(wrap("iPad deck",W2,H2,body,30))

# ---------- Browser A: Workbench ----------
W3,H3=1440,900
body=f'''<div style="width:{W3}px;height:{H3}px;background:{{{{t.bg}}}};color:{{{{t.ink}}}};display:flex;flex-direction:column;overflow:hidden">
{topbar('<span>192.168.1.40</span>')}
<div style="flex:1;display:grid;grid-template-columns:200px minmax(0,1fr) 360px;min-height:0">
 <div style="border-right:1px solid {{{{t.line}}}};padding:18px;display:flex;flex-direction:column;gap:22px">{nav(["perform","effects","test","layout","presets"],1,True)}
  <div style="font-family:{{{{t.small}}}};font-size:12px;color:{{{{t.dim}}}};line-height:1.7;margin-top:auto">wires 6 × 172<br>edge 43 led<br>up +z · crowd +y</div></div>
 <div style="position:relative;display:flex;align-items:center;justify-content:center">{MAIN_CUBE(760,640,180,"cD")}
  <div style="position:absolute;left:28px;top:22px">{readout()}</div><div style="position:absolute;right:28px;top:22px">{bpm(56)}</div></div>
 <div style="border-left:1px solid {{{{t.line}}}};padding:18px;display:flex;flex-direction:column;gap:18px;min-height:0">
  <div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px">{knob(0,"growth",28,28)}{knob(1,"strike",28,28)}{knob(2,"corner",28,28)}{knob(3,"glow",28,28)}</div>
  <div style="overflow:hidden">{pads(2,150,56,13,"cd")}</div></div>
</div></div>'''
open("project/WebWorkbenchV2.dc.html","w").write(wrap("Browser workbench",W3,H3,body,28))

# ---------- Browser B: Instrument panel ----------
body=f'''<div style="width:{W3}px;height:{H3}px;background:{{{{t.bg}}}};color:{{{{t.ink}}}};display:flex;flex-direction:column;overflow:hidden">
{topbar(nav(["perform","test","layout"]))}
<div style="flex:1;display:grid;grid-template-columns:330px minmax(0,1fr) 260px;gap:0;min-height:0">
 <div style="padding:18px;border-right:1px solid {{{{t.line}}}};overflow:hidden">{pads(2,135,52,12,"ce")}</div>
 <div style="display:flex;flex-direction:column;padding:22px 28px;gap:18px;min-height:0">
  <div style="flex:1;position:relative;border:1px solid {{{{t.line}}}};border-radius:14px;display:flex;align-items:center;justify-content:center;min-height:0">{MAIN_CUBE(640,470,140,"cE")}
   <div style="position:absolute;left:22px;top:18px">{readout()}</div>
   <div style="position:absolute;right:22px;top:18px;font-family:{{{{t.small}}}};font-size:12px;color:{{{{t.dim}}}};text-transform:{{{{t.tr}}}}">screen · live</div></div>
  <div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px">{knob(0,"growth",40,48)}{knob(1,"strike rate",40,48)}{knob(2,"corner",40,48)}{knob(3,"root glow",40,48)}</div></div>
 <div style="padding:22px 18px;border-left:1px solid {{{{t.line}}}};display:flex;flex-direction:column;gap:26px">{bpm(72)}
  <div style="font-family:{{{{t.small}}}};font-size:12px;color:{{{{t.dim}}}};line-height:2;text-transform:{{{{t.tr}}}}">fps <span style="color:{{{{t.ink}}}}">42</span><br>power <span style="color:{{{{t.a6}}}}">61%</span><br>wires <span style="color:{{{{t.ink}}}}">6</span><br>layout <span style="color:{{{{t.a2}}}}">ok</span></div>
  <button style="margin-top:auto;border:1px solid {{{{t.a4}}}};color:{{{{t.a4}}}};border-radius:6px;padding:12px;min-height:44px;font-family:{{{{t.small}}}};font-size:13px;text-transform:{{{{t.tr}}}}">blackout</button></div>
</div></div>'''
open("project/WebInstrumentV2.dc.html","w").write(wrap("Browser instrument panel",W3,H3,body,40))
import os
print("v2 done")
