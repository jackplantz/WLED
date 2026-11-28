exec(open("boards_v2.py").read().split("# ---------- iPad A")[0])
LEVELS=[("NONSTANDARD SOUND CUBE","150","idle · setup screen"),("NONSTANDARD CUBE","125","default header"),("NONSTD CUBE","100","narrow window · iPad portrait"),("NS CUBE","75","perform mode"),("NS³","50","scrolled or panels open · like DS+R")]
CAND=[("Anybody","'Anybody',sans-serif","font-stretch:150%;font-weight:200","variable width 50–150 and weight · can physically condense · recommended"),
      ("Lexend Zetta","'Lexend Zetta',sans-serif","font-weight:200","extra wide geometric · weight 100–900"),
      ("Tomorrow","'Tomorrow',sans-serif","font-weight:200","squared rounds, closest to the DS+R letter shapes · weights 100–300")]
C=["#00AEEF","#EC008C","#FFF200","#FFFFFF","#9B5CFF","#2FD36B","#FF3B30"]
CN=["cyan","magenta","yellow","key","purple","green","red"]
cand="".join(f'''<div style="border-top:1px solid #26262a;padding:14px 0;display:flex;flex-direction:column;gap:6px">
<div style="font-family:{f};{st};font-size:34px;line-height:1.05;color:#fff;white-space:nowrap">NONSTANDARD CUBE</div>
<div style="font-family:'Geist Mono',monospace;font-weight:300;font-size:12px;letter-spacing:.06em;color:#a0a0a6;text-transform:uppercase">{n} · {d}</div></div>''' for n,f,st,d in CAND)
ladder="".join(f'''<div style="display:grid;grid-template-columns:44px minmax(0,1fr);align-items:baseline;column-gap:10px;row-gap:4px;border-top:1px solid #26262a;padding:9px 0">
<span style="font-family:'Martian Mono',monospace;font-weight:200;font-size:14px;color:{C[i]};font-variant-numeric:slashed-zero">L{i}</span>
<span style="font-family:'Anybody',sans-serif;font-stretch:{w}%;font-weight:200;font-size:26px;line-height:1;color:#fff;white-space:nowrap">{t}</span>
<span></span><span style="font-family:'Geist Mono',monospace;font-weight:300;font-size:11px;letter-spacing:.06em;color:#a0a0a6;text-transform:uppercase">wdth {w} · {r}</span></div>''' for i,(t,w,r) in enumerate(LEVELS))
lines="".join(f'''<div style="display:flex;flex-direction:column;gap:6px;min-width:0"><svg width="100%" height="34" aria-hidden="true"><line x1="0" y1="17" x2="100%" y2="17" stroke="{c}" stroke-width="1.2"/><circle cx="12" cy="17" r="7" fill="none" stroke="{c}" stroke-width="1.2"/></svg>
<span style="font-family:'Geist Mono',monospace;font-weight:300;font-size:11px;letter-spacing:.06em;color:{c};text-transform:uppercase">{n}</span></div>''' for c,n in zip(C,CN))
btns="".join(f'<button onClick="{{{{l{i}}}}}" style="border:1px solid {{{{lb{i}}}}};border-radius:4px;min-height:44px;padding:0 12px;font-family:\'Martian Mono\',monospace;font-weight:250;font-size:13px;color:#fff">L{i}</button>' for i in range(5))
W,H=1440,940
body=f'''<div style="width:{W}px;height:{H}px;background:#000;color:#fff;box-sizing:border-box;display:grid;grid-template-columns:64px minmax(0,1fr);overflow:hidden">
<div style="border-right:1px solid #26262a;display:flex;align-items:flex-end;justify-content:center;padding:28px 0">
 <div style="writing-mode:vertical-rl;transform:rotate(180deg);font-family:'Anybody',sans-serif;font-stretch:{{{{w}}}}%;font-weight:200;font-size:24px;letter-spacing:.04em;white-space:nowrap;transition:font-stretch .5s ease">{{{{title}}}}</div></div>
<div style="padding:40px 48px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;min-width:0">
 <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
  <div style="font-family:'Space Mono',monospace;font-size:13px;color:#a0a0a6">02 · title system</div>
  <h1 style="margin:0;font-family:'Anybody',sans-serif;font-stretch:{{{{w}}}}%;font-weight:200;font-size:34px;line-height:1.1;white-space:nowrap;transition:font-stretch .5s ease">{{{{title}}}}</h1>
  <div style="display:flex;gap:8px;flex-wrap:wrap">{btns}</div>
  <p style="margin:0;font-family:'Space Mono',monospace;font-size:12px;line-height:1.6;color:#a0a0a6;max-width:56ch">tap a level: the letters squeeze on the width axis first, then the words swap. the sidebar title works like the ds+r name, which shortens to ds+r once you scroll.</p>
  <div style="font-family:'Space Mono',monospace;font-size:13px;color:#a0a0a6;margin-top:10px">02a · condensing levels</div>
  <div>{ladder}</div>
 </div>
 <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
  <div style="font-family:'Space Mono',monospace;font-size:13px;color:#a0a0a6">02b · title font candidates (ds+r uses its own custom face)</div>
  <div>{cand}</div>
  <div style="font-family:'Space Mono',monospace;font-size:13px;color:#a0a0a6;margin-top:8px">02c · type roles, all light</div>
  <div style="display:flex;flex-direction:column;gap:10px;border-top:1px solid #26262a;padding-top:14px">
   <div style="font-family:'Space Mono',monospace;font-size:18px">02 · effects <span style="font-size:11px;color:#a0a0a6">subheads · space mono (regular is its lightest)</span></div>
   <div style="font-family:'Martian Mono',monospace;font-weight:250;font-size:26px">root lightning <span style="font-family:'Geist Mono',monospace;font-size:11px;color:#a0a0a6;letter-spacing:.06em">EFFECT NAMES · MARTIAN MONO 250</span></div>
   <div style="font-family:'Geist Mono',monospace;font-weight:300;font-size:13px;letter-spacing:.08em">GROWTH · STRIKE RATE · CORNER · ROOT GLOW</div>
   <div style="display:flex;align-items:baseline;gap:14px"><span style="font-family:'Martian Mono',monospace;font-weight:150;font-size:60px;line-height:1;font-variant-numeric:tabular-nums slashed-zero">128</span><span style="font-family:'Martian Mono',monospace;font-weight:150;font-size:34px;color:#a0a0a6;font-variant-numeric:slashed-zero">100 · 030 · 000</span></div>
  </div>
  <div style="font-family:'Space Mono',monospace;font-size:13px;color:#a0a0a6;margin-top:8px">02d · cmyk+ is for text and lines only, never fills</div>
  <div style="display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:10px">{lines}</div>
 </div>
</div></div>'''
logicjs='''<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1440,"height":940}}'>
const LV=%s;
class Component extends DCLogic {
 renderVals(){const i=(this.state&&this.state.lv!=null)?this.state.lv:1;const v={title:LV[i][0],w:LV[i][1]};
  for(let k=0;k<5;k++){v['l'+k]=()=>this.setState({lv:k});v['lb'+k]=k===i?'#00AEEF':'#26262a'}return v}}
</script>
</body>
</html>''' % json.dumps([[t,w] for t,w,r in LEVELS])
html=(HEAD%"Title system")+body+"\n</x-dc>\n"+logicjs
open("project/TitleV2.dc.html","w").write(html); print(len(html))
