import json, csv, math, datetime
SIM="/home/claude/cubefx/sim/"
idx=json.load(open(SIM+"frames.bin.json")); N=idx["leds"]; data=open(SIM+"frames.bin","rb").read()
geo=[r for r in csv.DictReader(open(SIM+"frames.bin.geo.csv"))]
offs=[];o=0
for c in idx["clips"]: offs.append(o); o+=c["frames"]
EDGES=[];
for a in range(8):
  for bit in (4,2,1):
    if not a&bit: EDGES.append((a,a|bit))
def frame(ci,f): b=(offs[ci]+f)*N*3; return data[b:b+N*3]
def best(ci):
  fr=idx["clips"][ci]["frames"]; bestf=0;bs=-1
  for f in range(10,fr):
    s=sum(frame(ci,f)); 
    if s>bs: bs=s;bestf=f
  return frame(ci,bestf)
def edgecols(fb):
  # per edge: 3 gradient stops (avg colour in thirds along t)
  acc={e:[[0,0,0,0] for _ in range(3)] for e in range(12)}
  for i,r in enumerate(geo):
    e=int(r["edge"]); 
    if e>11: continue
    k=min(2,int(int(r["t"])/86)); a=acc[e][k]
    a[0]+=fb[3*i];a[1]+=fb[3*i+1];a[2]+=fb[3*i+2];a[3]+=1
  out={}
  for e in range(12):
    out[e]=[]
    for a in acc[e]:
      n=max(1,a[3]); r,g,b=(min(255,int(1.25*a[j]/n)) for j in range(3)); out[e].append("#%02x%02x%02x"%(r,g,b))
  return out
# world corner positions with default layout: up +Z, front +Y -> x=-cx, y=-cy(depth), z=cz
def cw(k): cx,cy,cz=((k>>2)&1)*2-1,((k>>1)&1)*2-1,(k&1)*2-1; return (-cx,-cy,cz)
def P(p,s,ox,oy): x,y,z=p; return (ox+s*(x+0.42*y), oy-s*(z+0.30*y))
def cube_svg(ec,w,h,s,uid,halo=True,stroke=None):
  ox,oy=w/2-0.42*s*0.2,h*0.5
  parts=[f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="LED cube preview" style="display:block">','<defs>']
  segs=[]
  for e,(a,b) in enumerate(EDGES):
    A=P(cw(a),s,ox,oy);B=P(cw(b),s,ox,oy); depth=cw(a)[1]+cw(b)[1]
    st=ec[e]
    parts.append(f'<linearGradient id="g{uid}{e}" gradientUnits="userSpaceOnUse" x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}"><stop offset="0.1" stop-color="{st[0]}"/><stop offset="0.5" stop-color="{st[1]}"/><stop offset="0.9" stop-color="{st[2]}"/></linearGradient>')
    segs.append((depth,A,B,e))
  bottom=[e for e,(a,b) in enumerate(EDGES) if cw(a)[2]<0 and cw(b)[2]<0]
  def avg(cols):
    rs=[int(c[1:3],16) for c in cols];gs=[int(c[3:5],16) for c in cols];bs=[int(c[5:7],16) for c in cols]; n=len(cols)
    return "#%02x%02x%02x"%(min(255,int(sum(rs)/n*1.6)),min(255,int(sum(gs)/n*1.6)),min(255,int(sum(bs)/n*1.6)))
  spill=avg([c for e in bottom for c in ec[e]])
  parts.append(f'<radialGradient id="h{uid}"><stop offset="0.62" stop-color="#fff" stop-opacity="0"/><stop offset="0.8" stop-color="#fff" stop-opacity="0.55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
  parts.append(f'<radialGradient id="s{uid}"><stop offset="0" stop-color="{spill}" stop-opacity="0.55"/><stop offset="1" stop-color="{spill}" stop-opacity="0"/></radialGradient>')
  parts.append(f'<filter id="f{uid}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{max(1.2,s*0.018):.1f}"/></filter></defs>')
  if halo:
    gc=P((0,0,-1),s,ox,oy); gy=gc[1]+s*0.16
    parts.append(f'<ellipse cx="{gc[0]:.1f}" cy="{gy+4:.1f}" rx="{s*1.55:.1f}" ry="{s*0.42:.1f}" fill="url(#s{uid})"/>')
    parts.append(f'<ellipse cx="{gc[0]:.1f}" cy="{gy:.1f}" rx="{s*2.0:.1f}" ry="{s*0.56:.1f}" fill="url(#h{uid})" opacity="0.9"/>')
  segs.sort(key=lambda t:-t[0])
  sw=max(1.2,s*0.028)
  for depth,A,B,e in segs:
    parts.append(f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="url(#g{uid}{e})" stroke-width="{sw*2.6:.1f}" stroke-linecap="round" opacity="0.45" filter="url(#f{uid})"/>')
    parts.append(f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="url(#g{uid}{e})" stroke-width="{sw:.1f}" stroke-linecap="round"/>')
  for k in range(8):
    q=P(cw(k),s,ox,oy); parts.append(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{max(1,sw*0.55):.1f}" fill="#fff" opacity="0.8"/>')
  parts.append('</svg>'); return "".join(parts)
FX=[("Wire ID",0,"test"),("Wire Pulse",1,"test"),("Edge Walk",2,"test"),("Axis Sweep",3,"test"),
    ("Plane Sweep",4,"show"),("Root Lightning",6,"show"),("Corner Pulse",7,"show"),("Interference",8,"show"),("Noise Field",9,"show"),("BPM Strobe",10,"show")]
EC={name:edgecols(best(ci)) for name,ci,_ in FX}
json.dump(EC,open("edgecols.json","w"))
print("ok")
