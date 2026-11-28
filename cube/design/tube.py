# Tube-style cube renderer for design previews: acrylic tubes with two LED strips inside,
# soft glow, and coloured light spilled on the floor from the bottom edges (no drawn ellipse).
exec(open("gen.py").read().split('FX=[')[0])
import math
def tube_svg(ec,w,h,s,uid,floor=True):
  ox,oy=w/2-s*0.1,h*0.44
  out=[f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="LED cube with lit tubes" style="display:block"><defs>']
  out.append(f'<filter id="gl{uid}" filterUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><feGaussianBlur stdDeviation="{s*0.03:.1f}"/></filter>')
  out.append(f'<filter id="fl{uid}" filterUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><feGaussianBlur stdDeviation="{s*0.16:.1f}"/></filter>')
  segs=[]
  for e,(a,b) in enumerate(EDGES):
    A=P(cw(a),s,ox,oy);B=P(cw(b),s,ox,oy)
    st=ec[e]
    out.append(f'<linearGradient id="g{uid}{e}" gradientUnits="userSpaceOnUse" x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}"><stop offset="0" stop-color="{st[0]}"/><stop offset="0.5" stop-color="{st[1]}"/><stop offset="1" stop-color="{st[2]}"/></linearGradient>')
    segs.append(((cw(a)[1]+cw(b)[1]),A,B,e,a,b))
  out.append('</defs>')
  if floor:
    for d,A,B,e,a,b in segs:
      if cw(a)[2]<0 and cw(b)[2]<0:   # bottom edges light the floor
        out.append(f'<line x1="{A[0]:.1f}" y1="{A[1]+s*0.06:.1f}" x2="{B[0]:.1f}" y2="{B[1]+s*0.06:.1f}" stroke="url(#g{uid}{e})" stroke-width="{s*0.55:.1f}" stroke-linecap="round" opacity="0.32" filter="url(#fl{uid})"/>')
      elif cw(a)[2]!=cw(b)[2]:          # vertical edges: small pool at their foot
        foot=A if cw(a)[2]<0 else B
        out.append(f'<circle cx="{foot[0]:.1f}" cy="{foot[1]+s*0.05:.1f}" r="{s*0.22:.1f}" fill="{ec[e][0] if cw(a)[2]<0 else ec[e][2]}" opacity="0.22" filter="url(#fl{uid})"/>')
  segs.sort(key=lambda t:-t[0])
  tw=s*0.085
  for d,A,B,e,a,b in segs:
    dx,dy=B[0]-A[0],B[1]-A[1]; n=math.hypot(dx,dy); px,py=-dy/n,dx/n; o=tw*0.18
    # glow
    out.append(f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="url(#g{uid}{e})" stroke-width="{tw*1.6:.1f}" stroke-linecap="round" opacity="0.38" filter="url(#gl{uid})"/>')
    # acrylic tube body + walls
    out.append(f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="#ffffff" stroke-opacity="0.06" stroke-width="{tw:.1f}" stroke-linecap="round"/>')
    for sgn in (1,-1):
      out.append(f'<line x1="{A[0]+px*tw/2*sgn:.1f}" y1="{A[1]+py*tw/2*sgn:.1f}" x2="{B[0]+px*tw/2*sgn:.1f}" y2="{B[1]+py*tw/2*sgn:.1f}" stroke="#ffffff" stroke-opacity="0.16" stroke-width="0.6"/>')
    # two LED strips inside
    for sgn in (1,-1):
      out.append(f'<line x1="{A[0]+px*o*sgn:.1f}" y1="{A[1]+py*o*sgn:.1f}" x2="{B[0]+px*o*sgn:.1f}" y2="{B[1]+py*o*sgn:.1f}" stroke="url(#g{uid}{e})" stroke-width="{tw*0.22:.1f}" stroke-linecap="round"/>')
  for k in range(8):   # corner connectors
    q=P(cw(k),s,ox,oy); out.append(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{tw*0.62:.1f}" fill="#0b0b0d" stroke="#ffffff" stroke-opacity="0.35" stroke-width="0.8"/>')
  out.append('</svg>'); return "".join(out)
if __name__=="__main__":
  import json
  EC=json.load(open("edgecols.json")); EC={k:{int(e):v for e,v in d.items()} for k,d in EC.items()}
  open("/tmp/tube.svg","w").write(tube_svg(EC["Root Lightning"],700,560,160,"T"))
