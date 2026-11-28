exec(open("boards_v2.py").read().split("# ---------- iPad A")[0])
W,H=1440,900
SQ=800
TABS=["perform","effects","test","layout","presets"]
tabs="".join(f'<a href="#" class="tab" style="font-family:{{{{t.sub}}}};font-size:13px;color:{"{{t.ink}}" if i==1 else "{{t.dim}}"};text-decoration:none">{x}</a>' for i,x in enumerate(TABS))
items=[]
for i,(n,k) in enumerate(FX):
  items.append(f'''<button onClick="{{{{p{i}}}}}" aria-label="{n}" style="display:flex;flex-direction:column;gap:4px;min-width:0;min-height:44px">
<div style="display:flex;align-items:baseline;gap:8px;min-width:0"><span style="font-family:{{{{t.label}}}};font-weight:300;font-size:10px;color:{{{{t.dim}}}};font-variant-numeric:slashed-zero">{i+1:02d}</span>
<span class="vh" style="font-family:{{{{t.name}}}};font-weight:250;font-size:14px;color:{{{{b{i}}}}};white-space:nowrap;overflow:hidden">{n.lower()}</span></div>
{thumb(n,170,86,20,f"wb{i}")}</button>''')
listhtml='<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:18px;row-gap:16px">'+"".join(items)+'</div>'
body=f'''<div style="width:{W}px;height:{H}px;background:{{{{t.bg}}}};color:{{{{t.ink}}}};display:flex;flex-direction:column;overflow:hidden;position:relative">
<div style="display:flex;align-items:flex-end;gap:28px;padding:18px 24px 0">
 <div style="display:flex;align-items:baseline;gap:14px;padding-bottom:10px"><span class="vh" style="font-family:{{{{t.head}}}};font-stretch:150%;font-weight:200;font-size:22px;letter-spacing:.02em">CUBE</span>
  <span style="font-family:{{{{t.label}}}};font-weight:300;font-size:11px;letter-spacing:.06em;color:{{{{t.dim}}}};text-transform:uppercase">dig-octa · v16.0.0 · 1032 led · <span style="color:{{{{t.a6}}}}">live</span></span></div>
 <nav style="display:flex;gap:4px;margin-left:24px">{tabs}</nav>
</div>
<div style="flex:1;display:grid;grid-template-columns:{SQ}px minmax(0,1fr);gap:40px;padding:12px 24px 0 8px;min-height:0">
 <div style="position:relative;width:{SQ}px;height:{SQ}px">
  {MAIN_CUBE(SQ,SQ,205,"wbC")}
  <div style="position:absolute;right:8px;top:18px;text-align:right">
   <div style="font-family:{{{{t.sub}}}};font-size:12px;color:{{{{t.dim}}}}">effect {{{{selNum}}}}</div>
   <div class="vh" style="font-family:{{{{t.name}}}};font-weight:200;font-size:30px;line-height:1.1;color:{{{{t.ink}}}}">{{{{selLower}}}}</div></div>
 </div>
 <div style="display:flex;flex-direction:column;gap:18px;min-height:0;min-width:0;padding-top:6px">
  <label style="display:flex;flex-direction:column;gap:6px;font-family:{{{{t.label}}}};font-weight:300;font-size:11px;letter-spacing:.06em;color:{{{{t.dim}}}};text-transform:uppercase">search effects
   <input type="search" placeholder="root, plane, strobe…" style="font-family:{{{{t.name}}}};font-weight:250;font-size:16px;color:{{{{t.ink}}}};background:transparent;border:1px solid {{{{t.line}}}};border-radius:4px;min-height:44px;padding:0 12px;outline-color:{{{{t.a1}}}}"></label>
  <div style="flex:1;min-height:0;overflow:hidden">{listhtml}</div>
  <div style="display:flex;flex-direction:column;gap:8px">
   <div style="font-family:{{{{t.label}}}};font-weight:300;font-size:11px;letter-spacing:.06em;color:{{{{t.dim}}}};text-transform:uppercase">parameters · scroll for more →</div>
   <div style="display:flex;gap:22px;overflow-x:auto;padding-bottom:6px">{knob(0,"growth",30,30)}{knob(1,"strike rate",30,30)}{knob(2,"corner",30,30)}{knob(3,"root glow",30,30)}{knob(4,"palette",30,30)}</div>
  </div>
 </div>
</div>
<div style="position:absolute;left:24px;bottom:22px">{bpm(56)}</div>
</div>'''
extra="const r4=arc(140,30);v.k4=r4;v.kc4=t.a5;v.kv4='140';v.selLower=v.selName.toLowerCase();for(let i=0;i<10;i++){v['b'+i]=i===sel?t.a1:t.ink}"
html=(HEAD%"Browser workbench").replace(".pad{transition",".tab{display:block;padding:10px 14px;border:1px solid transparent;border-bottom:0;border-radius:4px 4px 0 0;transition:border-color .2s}.tab:hover{border-color:#ffffff}\n.pad{transition")+body+"\n</x-dc>\n"+logic(extra=extra).replace("%%W%%",str(W)).replace("%%H%%",str(H)).replace("%%R%%","30").replace("%R%","30")
open("project/WebWorkbenchV2.dc.html","w").write(html); print(len(html))
