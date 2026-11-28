exec(open("boards_v2.py").read().split("# ---------- iPad A")[0])
W,H=1440,900; SQ=800
OUT="'Outfit',sans-serif"; GM="'Geist Mono',monospace"; ANY="'Anybody',sans-serif"
FONTS='<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@100..400&amp;family=Geist+Mono:wght@100..400&amp;family=Anybody:wdth,wght@50..150,100..400&amp;display=swap" rel="stylesheet">'
TABS=["perform","effects","test","layout","presets"]
tabs="".join(f'<a href="#" class="tab" style="font-family:{OUT};font-weight:200;font-size:15px;color:{"{{t.ink}}" if i==1 else "{{t.dim}}"};text-decoration:none">{x}</a>' for i,x in enumerate(TABS))
FOLDERS=[("roots",[5],True),("space",[4,7,8],True),("beat",[6,9],True),("tests",[0,1,2,3],False)]
chev_open='<svg width="10" height="10" aria-hidden="true"><path d="M1 3 L5 7 L9 3" fill="none" stroke="currentColor" stroke-width="1"/></svg>'
chev_closed='<svg width="10" height="10" aria-hidden="true"><path d="M3 1 L7 5 L3 9" fill="none" stroke="currentColor" stroke-width="1"/></svg>'
fold=[]
for name,ids,open_ in FOLDERS:
  fold.append(f'''<button aria-expanded="{str(open_).lower()}" style="display:flex;align-items:center;gap:10px;min-height:32px;color:{{{{t.dim}}}};font-family:{GM};font-weight:200;font-size:11px;letter-spacing:.1em;text-transform:uppercase">{chev_open if open_ else chev_closed}<span>{name}</span><span style="color:{{{{t.a{ {"roots":1,"space":3,"beat":2,"tests":6}[name] }}}}}">{len(ids):02d}</span></button>''')
  if open_:
    its=[]
    for i in ids:
      n=FX[i][0]
      its.append(f'''<button onClick="{{{{p{i}}}}}" aria-label="{n}" style="display:flex;flex-direction:column;gap:4px;min-width:0;min-height:44px">
<span class="vh" style="font-family:{OUT};font-weight:200;font-size:16px;color:{{{{b{i}}}}};white-space:nowrap;overflow:hidden">{n.lower()}</span>
{thumb(n,260,84,19,f"w3{i}")}</button>''')
    fold.append('<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:24px;row-gap:12px;margin-bottom:6px">'+"".join(its)+'</div>')
listhtml='<div style="display:flex;flex-direction:column;gap:6px">'+"".join(fold)+'</div>'
def knob3(k,label,R=30):
  return f'''<div style="display:flex;flex-direction:column;align-items:center;gap:4px;min-width:0">
<svg width="{2*R+8}" height="{2*R+8}" aria-hidden="true"><path d="{{{{k{k}.track}}}}" fill="none" stroke="{{{{t.line}}}}" stroke-width="1" stroke-linecap="round"/><path d="{{{{k{k}.val}}}}" fill="none" stroke="{{{{kc{k}}}}}" stroke-width="1.2" stroke-linecap="round"/><line x1="{{{{k{k}.cx}}}}" y1="{{{{k{k}.cy}}}}" x2="{{{{k{k}.kx}}}}" y2="{{{{k{k}.ky}}}}" stroke="{{{{kc{k}}}}}" stroke-width="1" stroke-linecap="round"/></svg>
<div style="font-family:{OUT};font-weight:100;font-size:34px;line-height:1;color:{{{{kc{k}}}}};font-variant-numeric:tabular-nums">{{{{kv{k}}}}}</div>
<div style="font-family:{GM};font-weight:200;font-size:10px;letter-spacing:.1em;color:{{{{t.dim}}}};text-transform:uppercase">{label}</div></div>'''
body=f'''<div style="width:{W}px;height:{H}px;background:{{{{t.bg}}}};color:{{{{t.ink}}}};position:relative;overflow:hidden">
<div style="display:grid;grid-template-columns:{SQ+8}px minmax(0,1fr);column-gap:40px;align-items:end;padding:18px 24px 0 24px">
 <div style="display:flex;align-items:flex-end;gap:22px;min-width:0">
  <div style="display:flex;align-items:baseline;gap:12px;padding-bottom:10px"><span class="vh" style="font-family:{ANY};font-stretch:150%;font-weight:100;font-size:22px;letter-spacing:.04em">CUBE</span>
   <span style="font-family:{GM};font-weight:200;font-size:10px;letter-spacing:.1em;color:{{{{t.dim}}}};text-transform:uppercase">dig-octa · v16.0.0 · 1032 led · <span style="color:{{{{t.a6}}}}">live</span></span></div>
  <nav style="display:flex;gap:2px">{tabs}</nav></div>
 <label style="display:block;padding-bottom:4px"><span style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">search effects</span>
  <input type="search" placeholder="search effects" style="width:100%;box-sizing:border-box;font-family:{OUT};font-weight:200;font-size:16px;color:{{{{t.ink}}}};background:transparent;border:1px solid {{{{t.line}}}};border-radius:4px;min-height:44px;padding:0 12px"></label>
</div>
<div style="display:grid;grid-template-columns:{SQ}px minmax(0,1fr);column-gap:48px;padding:10px 24px 0 8px">
 <div style="position:relative;width:{SQ}px;height:{SQ}px">{MAIN_CUBE(SQ,SQ,205,"w3C")}
  <div style="position:absolute;left:16px;top:6px">
   <div style="font-family:{GM};font-weight:200;font-size:10px;letter-spacing:.1em;color:{{{{t.dim}}}};text-transform:uppercase">effect {{{{selNum}}}}</div>
   <div class="vh" style="font-family:{OUT};font-weight:100;font-size:34px;line-height:1.1;color:{{{{t.ink}}}}">{{{{selLower}}}}</div></div>
 </div>
 <div style="min-width:0;max-height:660px;overflow:hidden;padding-top:4px">{listhtml}</div>
</div>
<div style="position:absolute;left:24px;bottom:22px;display:flex;align-items:flex-end;gap:16px">
 <div><div style="font-family:{GM};font-weight:200;font-size:10px;letter-spacing:.1em;color:{{{{t.dim}}}}">BPM</div><div class="vh" style="font-family:{OUT};font-weight:100;font-size:72px;line-height:.9;color:{{{{t.ink}}}}">128</div></div>
 <button style="border:1px solid {{{{t.a2}}}};color:{{{{t.a2}}}};border-radius:4px;padding:0 16px;min-height:44px;font-family:{OUT};font-weight:200;font-size:15px">tap</button></div>
<div style="position:absolute;right:24px;bottom:20px;display:flex;flex-direction:row-reverse;gap:22px">{knob3(0,"growth")}{knob3(1,"strike rate")}{knob3(2,"corner")}{knob3(3,"root glow")}{knob3(4,"palette")}</div>
</div>'''
extra="const r4=arc(140,30);v.k4=r4;v.kc4=t.a5;v.kv4='140';v.selLower=v.selName.toLowerCase();for(let i=0;i<10;i++){v['b'+i]=i===sel?t.a1:t.ink}const k4v=[96,110,52,120];for(let k=0;k<4;k++){v['kv'+k]=String(k4v[k])}"
head=(HEAD%"Browser workbench v3").replace('<link rel="preconnect" href="https://fonts.googleapis.com">','<link rel="preconnect" href="https://fonts.googleapis.com">\n'+FONTS)
head=head.replace(".pad{transition",".tab{display:block;padding:10px 14px;border:1px solid transparent;border-bottom:0;border-radius:4px 4px 0 0;transition:border-color .2s}.tab:hover{border-color:#ffffff}\n.vh:hover{font-weight:300}\n.pad{transition")
html=head+body+"\n</x-dc>\n"+logic(extra=extra).replace("%%W%%",str(W)).replace("%%H%%",str(H)).replace("%%R%%","30").replace("%R%","30")
open("project/WebWorkbenchV3.dc.html","w").write(html); print(len(html))
