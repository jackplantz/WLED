exec(open("workbench_v3.py").read().split("TABS=")[0])
JURA="'Jura',sans-serif"
FONTS=FONTS.replace("&amp;display=swap","&amp;family=Jura:wght@300..500&amp;family=Saira:wdth,wght@50..125,100..400&amp;family=Tomorrow:wght@100&amp;display=swap")
SAIRA="'Saira',sans-serif"
TOMORROW="'Tomorrow',sans-serif"
W,H=1440,900; CUBEW=980; COLW=380; SQB=182; TILE=(COLW-16)//2
TABS=["Perform","Effects","Test","Layout","Presets"]
tabs="".join(f'<a href="#" class="tab" style="font-family:{GM};font-weight:200;font-size:12px;line-height:12px;letter-spacing:.1em;text-transform:uppercase;color:#ffffff;text-decoration:none">{x}</a>' for i,x in enumerate(TABS))
S='fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"'
ICON={
 "Wire ID":f'<path d="M2 4H14M2 8H14M2 12H14" {S}/>',
 "Wire Pulse":f'<path d="M1 8H5L7 4L9 12L11 8H15" {S}/>',
 "Edge Walk":f'<path d="M3 5L8 2L13 5V11L8 14L3 11Z" {S} stroke-opacity=".45"/><path d="M8 2L13 5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
 "Axis Sweep":f'<path d="M8 9V2M8 9L2 13M8 9L14 13" {S}/>',
 "Plane Sweep":f'<path d="M2 11L6 7H14L10 11Z" {S}/><path d="M8 5V1M6.5 2.5L8 1L9.5 2.5" {S}/>',
 "Root Lightning":f'<path d="M9 1L5 8H8L6 15M8 8L12 11M6.5 11L3 13" {S}/>',
 "Corner Pulse":f'<path d="M2 14V9M2 14H7" {S}/><path d="M2 9A5 5 0 0 1 7 14M2 5A9 9 0 0 1 11 14M2 1A13 13 0 0 1 15 14" {S}/>',
 "Interference":f'<circle cx="5.5" cy="8" r="2.5" {S}/><circle cx="5.5" cy="8" r="5" {S} stroke-opacity=".5"/><circle cx="10.5" cy="8" r="2.5" {S}/><circle cx="10.5" cy="8" r="5" {S} stroke-opacity=".5"/>',
 "Noise Field":f'<path d="M1 5C3 3 5 7 8 5S13 3 15 5M1 9C3 7 5 11 8 9S13 7 15 9M1 13C3 11 5 15 8 13S13 11 15 13" {S}/>',
 "BPM Strobe":f'<path d="M8 1V4M8 12V15M1 8H4M12 8H15M3 3L5 5M11 11L13 13M13 3L11 5M5 11L3 13" {S}/><circle cx="8" cy="8" r="2" {S}/>',
}
ICOL={'Root Lightning':'#FFF200','Plane Sweep':'#9B5CFF','Interference':'#2FD36B','Noise Field':'#EC008C','Corner Pulse':'#00AEEF','BPM Strobe':'#FF3B30','Wire ID':'#2FD36B','Wire Pulse':'#FFF200','Edge Walk':'#EC008C','Axis Sweep':'#00AEEF'}
def dom(n):
  cs=[c for st in EC[n].values() for c in st]
  rgb=[sum(int(c[k:k+2],16) for c in cs)/len(cs) for k in (1,3,5)]
  m=max(rgb) or 1
  return '#%02X%02X%02X'%tuple(int(v*255/m) for v in rgb)
DOMS=[dom(f[0]) for f in FX]
def icon(n): return f'<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" style="flex:none">{ICON[n]}</svg>'
chev_open='<svg width="10" height="10" aria-hidden="true"><path d="M1 3 L5 7 L9 3" fill="none" stroke="currentColor" stroke-width="1"/></svg>'
chev_closed='<svg width="10" height="10" aria-hidden="true"><path d="M3 1 L7 5 L3 9" fill="none" stroke="currentColor" stroke-width="1"/></svg>'
def knob3(k,label,R=22):
  return f'''<div style="display:flex;flex-direction:column;align-items:center;gap:4px;min-width:0">
<svg width="{2*R+8}" height="{2*R+8}" aria-hidden="true"><path d="{{{{k{k}.track}}}}" fill="none" stroke="{{{{t.line}}}}" stroke-width="1" stroke-linecap="round"/><path d="{{{{k{k}.val}}}}" fill="none" stroke="{{{{kc{k}}}}}" stroke-width="1.2" stroke-linecap="round"/><line x1="{{{{k{k}.cx}}}}" y1="{{{{k{k}.cy}}}}" x2="{{{{k{k}.kx}}}}" y2="{{{{k{k}.ky}}}}" stroke="{{{{kc{k}}}}}" stroke-width="1" stroke-linecap="round"/></svg>
<div style="font-family:{JURA};font-weight:300;font-size:34px;line-height:30px;height:30px;color:{{{{kc{k}}}}}">{{{{kv{k}}}}}</div>
<div style="font-family:{GM};font-weight:200;font-size:10px;line-height:8px;height:8px;letter-spacing:.1em;color:{{{{t.dim}}}};text-transform:uppercase">{label}</div></div>'''

def thumbL(name,w,h,s,uid):
  ec=EC[name]; ox,oy=w/2,h*0.52; out=[f'<svg viewBox="0 0 {w} {h}" aria-hidden="true" style="display:block;width:100%;height:auto"><defs>']
  for e,(a,b) in enumerate(EDGES):
    A=P(cw(a),s,ox,oy);B=P(cw(b),s,ox,oy)
    out.append(f'<linearGradient id="t{uid}{e}" gradientUnits="userSpaceOnUse" x1="{A[0]:.0f}" y1="{A[1]:.0f}" x2="{B[0]:.0f}" y2="{B[1]:.0f}"><stop offset="0" stop-color="{ec[e][0]}"/><stop offset="1" stop-color="{ec[e][2]}"/></linearGradient>')
  out.append('</defs>')
  for e,(a,b) in enumerate(EDGES):
    A=P(cw(a),s,ox,oy);B=P(cw(b),s,ox,oy)
    out.append(f'<line x1="{A[0]:.0f}" y1="{A[1]:.0f}" x2="{B[0]:.0f}" y2="{B[1]:.0f}" stroke="#1d1d20" stroke-width="2"/><line x1="{A[0]:.0f}" y1="{A[1]:.0f}" x2="{B[0]:.0f}" y2="{B[1]:.0f}" stroke="url(#t{uid}{e})" stroke-width="2" stroke-linecap="round"/>')
  out.append('</svg>'); return "".join(out)
FOLDERS=[("roots",[5],True),("space",[4,7,8],True),("beat",[6,9],True),("tests",[0,1,2,3],False)]
fold=[]
for fi,(name,ids,open_) in enumerate(FOLDERS):
  topline="0" if fi==0 else "1px solid #ffffff"
  fold.append(f'''<button aria-expanded="{str(open_).lower()}" style="display:flex;align-items:center;justify-content:flex-end;gap:10px;min-height:36px;width:100%;border-top:{topline};padding-top:2px;color:{{{{t.dim}}}};font-family:{GM};font-weight:200;font-size:11px;letter-spacing:.1em;text-transform:uppercase">{chev_open if open_ else chev_closed}<span>{name}</span><span style="font-family:{JURA};font-weight:300;font-size:13px;letter-spacing:0;color:{{{{t.a{ {"roots":1,"space":3,"beat":2,"tests":6}[name] }}}}}">{len(ids):02d}</span></button>''')
  if open_:
    its=[]
    for idx,i in enumerate(ids):
      n=FX[i][0]
      gc="grid-column:2;" if (len(ids)%2==1 and idx==len(ids)-1) else ""
      its.append(f'''<button class="tile" aria-pressed="{{{{ap{i}}}}}" onClick="{{{{p{i}}}}}" aria-label="{n}" style="{gc}width:100%;aspect-ratio:1/1;transition:border-color .2s;box-sizing:border-box;border:1px solid {{{{o{i}}}}};border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:6px;color:{{{{b{i}}}}};min-width:0">
<span style="display:flex;align-items:flex-start;gap:7px;min-width:0;padding-bottom:7px;border-bottom:1px solid {{{{o{i}}}}}"><span class="vh" style="font-family:{TOMORROW};font-weight:100;font-size:15px;line-height:16px;color:{ICOL[n]};white-space:nowrap;overflow:hidden;min-width:0">{n}</span><span style="display:flex;color:{ICOL[n]};margin-left:auto;flex:none">{icon(n)}</span></span>
{thumbL(n,SQB,SQB-30,40,f"w4{i}")}</button>''')
    fold.append(f'<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:6px 0 12px">'+"".join(its)+'</div>')
listhtml='<div style="display:flex;flex-direction:column">'+"".join(fold)+'</div>'
HEART='<svg width="30" height="14" viewBox="0 0 30 14" aria-hidden="true" class="beat"><path d="M1 8H9L11 3L14 12L17 1L19 8H29" fill="none" stroke="{{t.a2}}" stroke-width="1" stroke-linejoin="round" stroke-linecap="round"/></svg>'
MIC='<svg width="14" height="18" viewBox="0 0 14 18" aria-hidden="true"><rect x="4" y="1" width="6" height="10" rx="3" fill="none" stroke="{{t.ink}}" stroke-width="1"/><path d="M7 4V8" stroke="#FF3B30" stroke-width="1.6" stroke-linecap="round" class="beat"/><path d="M2 8A5 5 0 0 0 12 8M7 13V17M4.5 17H9.5" fill="none" stroke="{{t.ink}}" stroke-width="1" stroke-linecap="round"/></svg>'
selicons=''.join('<sc-if value="{{is%d}}" hint-placeholder-val="{{ %s }}">' % (i, 'true' if i==5 else 'false') + icon(FX[i][0]).replace('width="16" height="16"','width="28" height="28"')+'</sc-if>' for i in range(10))
body=f'''<div style="width:{W}px;height:{H}px;background:{{{{t.bg}}}};color:{{{{t.ink}}}};position:relative;overflow:hidden">
<div style="display:flex;align-items:baseline;padding:12px 24px 0 24px;min-height:36px;box-sizing:border-box">
 <div style="display:flex;align-items:baseline;gap:26px;flex:none"><span class="vh" aria-label="CUBE" style="font-family:{JURA};font-weight:300;font-size:24px;line-height:24px;width:98px;display:flex;justify-content:space-between;flex:none"><span aria-hidden="true">C</span><span aria-hidden="true">U</span><span aria-hidden="true">B</span><span aria-hidden="true">E</span></span>
  <span style="position:relative;top:-6.7px;font-family:{GM};font-weight:200;font-size:12px;line-height:12px;letter-spacing:.1em;color:{{{{t.dim}}}};text-transform:uppercase">dig-octa · v16.0.0 · 1032 led · <span style="color:{{{{t.a6}}}}">live</span></span></div>
 <nav style="position:relative;top:-6.7px;flex:1;display:flex;justify-content:flex-end;gap:28px;align-items:baseline">{tabs}</nav>
 <label style="position:relative;top:-6.7px;display:block;flex:none;width:{COLW}px;margin-left:40px"><span style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">search effects</span>
  <input type="search" placeholder="search" class="srch" style="width:100%;box-sizing:border-box;font-family:{GM};font-weight:200;font-size:12px;line-height:12px;letter-spacing:.1em;text-transform:uppercase;color:{{{{t.ink}}}};background:transparent;border:0;height:24px;padding:0"></label>
</div>
<div style="display:grid;grid-template-columns:minmax(0,1fr) {COLW}px;column-gap:40px;padding:0 24px 0 8px">
 <div style="position:relative;height:850px">{MAIN_CUBE(CUBEW,850,230,"w4C")}

 </div>
 <div style="min-width:0;display:flex;flex-direction:column">
  <div style="display:flex;align-items:center;gap:12px;border-top:1px solid #ffffff;border-bottom:1px solid #ffffff;padding:12px 0 14px"><span class="vh" style="font-family:{JURA};font-weight:300;font-size:30px;line-height:1.1">{{{{selName}}}}</span><span style="display:flex;color:{{{{dom}}}};margin-left:auto">{selicons}</span></div>
  <div class="noscroll" style="height:764px;overflow-y:auto;overflow-x:hidden">{listhtml}</div></div>
</div>
<div style="position:absolute;left:24px;bottom:22px;display:flex;align-items:flex-end;gap:16px">
 <button onClick="{{{{tap}}}}" aria-label="Tap tempo, 128 BPM" style="width:98px;height:98px;box-sizing:border-box;border:1px solid {{{{t.ink}}}};border-radius:12px;padding:9px 10px;display:flex;flex-direction:column;justify-content:space-between">
  <span style="font-family:{GM};font-weight:200;font-size:10px;letter-spacing:.1em;color:{{{{t.dim}}}}">BPM</span>
  <span class="vh" style="font-family:{JURA};font-weight:300;font-size:44px;line-height:.85;color:{{{{t.ink}}}}">128</span></button>
 <button onClick="{{{{toggle}}}}" aria-label="Switch tempo source between tap and mic" style="position:relative;width:64px;height:64px;box-sizing:border-box;border-radius:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;font-family:{GM};font-weight:200;font-size:10px;line-height:12px;letter-spacing:.1em;text-transform:uppercase;color:{{{{t.dim}}}}">
  <span class="beat" aria-hidden="true" style="position:absolute;inset:0;border:1px solid {{{{ringCol}}}};border-radius:12px"></span><sc-if value="{{{{isTap}}}}" hint-placeholder-val="{{{{ true }}}}"><span style="display:flex;flex-direction:column;align-items:center;gap:6px">{HEART}<span style="margin-right:-.1em;line-height:8px">tap</span></span></sc-if>
  <sc-if value="{{{{isMic}}}}" hint-placeholder-val="{{{{ false }}}}"><span style="display:flex;flex-direction:column;align-items:center;gap:6px">{MIC}<span style="margin-right:-.1em;line-height:8px">mic</span></span></sc-if></button>
</div>
<div style="position:absolute;right:{24+COLW+56}px;bottom:22px;display:flex;flex-direction:row-reverse;gap:22px">{knob3(0,"growth")}{knob3(1,"strike rate")}{knob3(2,"corner")}{knob3(3,"root glow")}{knob3(4,"palette")}</div>
</div>'''
extra="const DOMS="+json.dumps(DOMS)+";"+"const r4=arc(140,22);v.k4=r4;v.kc4=t.a5;v.kv4='140';v.selLower=v.selName.toLowerCase();for(let i=0;i<10;i++){v['b'+i]=i===sel?t.a1:t.ink}const k4v=[96,110,52,120,140];for(let k=0;k<5;k++){v['kv'+k]=String(k4v[k]);v['kb'+k]=k4v[k]>=100;v['ks'+k]=k4v[k]<100}const mic=!!(this.state&&this.state.mic);v.isMic=mic;v.isTap=!mic;v.toggle=()=>this.setState({mic:!mic});v.ringCol=mic?'#FF3B30':t.a2;v.tap=()=>{};v.dom=DOMS[sel];for(let i=0;i<10;i++){v['is'+i]=i===sel;v['o'+i]=i===sel?'#FFFFFF':'#3A3A40';v['ap'+i]=i===sel?'true':'false'}"
head=(HEAD%"Browser workbench v4").replace('<link rel="preconnect" href="https://fonts.googleapis.com">','<link rel="preconnect" href="https://fonts.googleapis.com">\n'+FONTS)
head=head.replace(".pad{transition",".tab{display:block;padding:5px 0;border-bottom:1px solid transparent;transition:border-color .2s}.tab:hover{border-bottom-color:#ffffff}\n.vh:hover{font-weight:300}\n.srch::placeholder{color:#ffffff;opacity:1;text-transform:uppercase;letter-spacing:.1em}.srch:focus{outline:none}.srch:focus-visible{outline:1px solid #ffffff;outline-offset:4px}.tile[aria-pressed=false]:hover{border-color:#8E8E93 !important}.noscroll{scrollbar-width:none}.noscroll::-webkit-scrollbar{display:none}\n.beat{animation:beat .469s ease-out infinite}@keyframes beat{0%{opacity:1}60%{opacity:.25}100%{opacity:.25}}@media(prefers-reduced-motion:reduce){.srch::placeholder{color:#ffffff;opacity:1;text-transform:uppercase;letter-spacing:.1em}.srch:focus{outline:none}.srch:focus-visible{outline:1px solid #ffffff;outline-offset:4px}.tile[aria-pressed=false]:hover{border-color:#8E8E93 !important}.noscroll{scrollbar-width:none}.noscroll::-webkit-scrollbar{display:none}\n.beat{animation:none}}\n.pad{transition")
html=head+body+"\n</x-dc>\n"+logic(extra=extra).replace("%%W%%",str(W)).replace("%%H%%",str(H)).replace("%%R%%","22").replace("%R%","22")
open("project/WebWorkbenchV4.dc.html","w").write(html); print(len(html))
