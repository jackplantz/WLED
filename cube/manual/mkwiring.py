#!/usr/bin/env python3
"""Draw dg/wiring.svg: the cube's 6 data wires, offset beside each edge so every route reads clearly."""
import math
LAB = {1: (0, 0, 0), 2: (0, 1, 0), 3: (1, 1, 0), 4: (1, 0, 0), 5: (0, 0, 1), 6: (0, 1, 1), 7: (1, 1, 1), 8: (1, 0, 1)}
WIRES = [  # name, colour, route (corner labels), label colour name
    ('W1', '#111111', [1, 2, 3, 4, 8], 'white'),
    ('W2', '#A8683A', [1, 5, 8, 7, 6], 'brown'),
    ('W3', '#E6B800', [1, 2, 6, 7, 3], 'yellow'),
    ('W4', '#9B5CFF', [1, 4, 3, 7, 8], 'purple'),
    ('W5', '#2FD36B', [1, 4, 8, 5, 6], 'green'),
    ('W6', '#FF7A1A', [1, 5, 6, 2, 3], 'orange'),
]
W, H, DX, DY = 250, 250, 120, 86
OX, OY = 62, 372

def P(c):
    x, y, z = LAB[c]
    return (OX + x * W + y * DX, OY - z * H - y * DY)

OFF, SW = 7.0, 4.6
# which wires use each edge -> offset slot
edges = {}
for i, (_, _, r, _) in enumerate(WIRES):
    for a, b in zip(r, r[1:]):
        edges.setdefault(frozenset((a, b)), []).append(i)

def seg(i, a, b):
    """offset segment of wire i along edge a->b (offset side fixed per edge, not per direction)"""
    lo, hi = sorted((a, b))
    (x1, y1), (x2, y2) = P(lo), P(hi)
    dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
    k = sorted(edges[frozenset((a, b))]).index(i)
    s = OFF if k == 0 else -OFF
    p1 = (x1 + nx * s, y1 + ny * s); p2 = (x2 + nx * s, y2 + ny * s)
    return (p1, p2) if a == lo else (p2, p1)

def inter(s1, s2):
    (x1, y1), (x2, y2) = s1; (x3, y3), (x4, y4) = s2
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-6: return s1[1]
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

out = []
VW, VH = 520, 470
out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="{VW}" height="{VH}">')
out.append('<style>.n{font-family:Jura,sans-serif;font-weight:300}.t{font-family:GeistMono,"Geist Mono",monospace;font-weight:300;letter-spacing:.1em}</style>')
# wireframe (behind)
for e in [(1, 2), (2, 3), (3, 4), (4, 1), (5, 6), (6, 7), (7, 8), (8, 5), (1, 5), (2, 6), (3, 7), (4, 8)]:
    (x1, y1), (x2, y2) = P(e[0]), P(e[1])
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#D8D8DC" stroke-width="1.2"/>')
# wires
ends = []
for i, (n, col, r, _) in enumerate(WIRES):
    segs = [seg(i, a, b) for a, b in zip(r, r[1:])]
    for k,((x1, y1), (x2, y2)) in enumerate(segs):
        L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L; T = 13
        out.append(f'<line x1="{x1 + ux*T:.1f}" y1="{y1 + uy*T:.1f}" x2="{x2 - ux*T:.1f}" y2="{y2 - uy*T:.1f}" stroke="{col}" stroke-width="{SW}" stroke-linecap="round"/>')
    (x1, y1), (x2, y2) = segs[-1]; L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L
    ends.append((x2 - ux * 24, y2 - uy * 24, col))
# corner balls + numbers
for c in LAB:
    x, y = P(c)
    out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="#111"/>')
    out.append(f'<text class="n" x="{x:.1f}" y="{y + 6.4:.1f}" font-size="18" fill="#fff" text-anchor="middle">{c}</text>')
for ex, ey, col in ends:
    out.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="4.2" fill="#fff" stroke="{col}" stroke-width="2.4"/>')
x, y = P(1)
out.append(f'<text class="t" x="{x:.1f}" y="{y + 36:.1f}" font-size="9" fill="#111" text-anchor="middle">CONTROLLER</text>')
# legend
out.append(f'<text class="t" x="{VW - 4}" y="16" font-size="11" fill="#8E8E93" text-anchor="end">o = END OF WIRE</text>')
for i, (n, col, r, cname) in enumerate(WIRES):
    lx = 330 + (i % 2) * 96; ly = 400 + (i // 2) * 22
    lx = 14 + (i % 3) * 170; ly = 432 + (i // 3) * 22
    out.append(f'<line x1="{lx}" y1="{ly - 4}" x2="{lx + 26}" y2="{ly - 4}" stroke="{col}" stroke-width="{SW}" stroke-linecap="round"/>')
    out.append(f'<text class="t" x="{lx + 36}" y="{ly}" font-size="12" fill="#111">{n}</text>')
    out.append(f'<text class="t" x="{lx + 68}" y="{ly}" font-size="12" fill="#8E8E93">{"-".join(map(str, r))}</text>')
out.append('</svg>')
open('/home/claude/manual/dg/wiring.svg', 'w').write('\n'.join(out))
print('ok')
