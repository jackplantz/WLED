#!/usr/bin/env python3
"""Draw the nine story diagrams for Chasing the Ghost (dg/lore-*.svg). Line style for the black pages."""
import math
W_ = '#E8E8EC'; D = '#8E8E93'; C = '#00AEEF'; M = '#EC008C'; Y = '#E6C800'; P = '#9B5CFF'; G = '#2FD36B'; R = '#FF3B30'; O = '#FF7A1A'


class S:
    def __init__(s, w, h):
        s.w, s.h, s.o = w, h, []

    def add(s, x): s.o.append(x); return s

    def line(s, x1, y1, x2, y2, c=W_, w=1.4, dash=None, cap='round'):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        return s.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="{cap}"{d}/>')

    def path(s, d, c=W_, w=1.4, fill='none', dash=None, op=1):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        return s.add(f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"{da}/>')

    def rect(s, x, y, w, h, c=W_, sw=1.4, fill='none', r=0, dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        return s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" stroke="{c}" stroke-width="{sw}" fill="{fill}"{da}/>')

    def circ(s, x, y, r, c=W_, sw=1.4, fill='none'):
        return s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" stroke="{c}" stroke-width="{sw}" fill="{fill}"/>')

    def dot(s, x, y, r=2.2, c=W_):
        return s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}"/>')

    def t(s, x, y, txt, sz=8.5, c=D, a='start', f='mono', op=1):
        fam = "GeistMono,'Geist Mono',monospace" if f == 'mono' else ("Jura,sans-serif" if f == 'jura' else "'IM Fell',serif")
        ls = '.12em' if f == 'mono' else '.06em'
        st = ' font-style="italic"' if f == 'fell' else ''
        txt = txt.replace('&', '&amp;').replace('<', '&lt;')
        return s.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{sz}" font-weight="300" letter-spacing="{ls}" fill="{c}" text-anchor="{a}" opacity="{op}"{st}>{txt}</text>')

    def arrow(s, x1, y1, x2, y2, c=W_, w=1.3, dash=None, head=6):
        s.line(x1, y1, x2, y2, c, w, dash)
        a = math.atan2(y2 - y1, x2 - x1)
        for da in (2.6, -2.6):
            s.line(x2, y2, x2 + head * math.cos(a + da), y2 + head * math.sin(a + da), c, w)
        return s

    def cube(s, x, y, a, d=None, c=W_, w=1.4, back=True, fill='none'):
        """oblique cube, front face top-left at (x,y), side a, depth d (up-right)."""
        d = a * 0.45 if d is None else d
        dx, dy = d, -d * 0.75
        if back:
            s.path(f'M{x+dx},{y+dy} h{a} v{a} h{-a} z', c, w * 0.8, op=0.45)
        s.path(f'M{x},{y} h{a} v{a} h{-a} z', c, w, fill)
        for px, py in ((x, y), (x + a, y), (x + a, y + a), (x, y + a)):
            if back or (px, py) != (x, y + a):
                s.line(px, py, px + dx, py + dy, c, w * (0.8 if (px, py) == (x, y + a) else 1))
        if not back:
            s.path(f'M{x+dx},{y+dy} h{a} v{a}', c, w)
        return s

    def stick(s, x, y, c=W_, sc=1.0, arms='down'):
        h = 14 * sc
        s.circ(x, y, 6 * sc, c, 1.4)
        s.line(x, y + 6 * sc, x, y + 6 * sc + h, c)
        s.line(x, y + 6 * sc + h, x - 7 * sc, y + 6 * sc + h + 15 * sc, c)
        s.line(x, y + 6 * sc + h, x + 7 * sc, y + 6 * sc + h + 15 * sc, c)
        ay = y + 6 * sc + 5 * sc
        if arms == 'down':
            s.line(x, ay, x - 9 * sc, ay + 11 * sc, c); s.line(x, ay, x + 9 * sc, ay + 11 * sc, c)
        elif arms == 'up':
            s.line(x, ay, x - 9 * sc, ay - 10 * sc, c); s.line(x, ay, x + 9 * sc, ay - 10 * sc, c)
        elif arms == 'pat':
            s.line(x, ay, x + 10 * sc, ay + 4 * sc, c); s.path(f'M{x},{ay} q-12,2 -6,{-9*sc}', c)
        elif arms == 'work':
            s.line(x, ay, x + 12 * sc, ay + 3 * sc, c); s.line(x, ay, x - 9 * sc, ay + 11 * sc, c)
        return s

    def ghost(s, x, y, sc=1.0, op=1):
        g = f'<g transform="translate({x},{y}) scale({sc})" opacity="{op}"><path d="M-8 14C-10 4 -9 -8 -9 -12a8.5 8.5 0 0 1 17 0c0 8 -1 15 1 21 1.2 4 -2 7 -4.5 8.5-3 1.6-7.5 2.5-12.5-3.5z" fill="{Y}"/><circle cx="-3.4" cy="-12" r="1.7" fill="#000"/><circle cx="2.6" cy="-12" r="1.7" fill="#000"/></g>'
        return s.add(g)

    def bubble(s, x, y, w, h, txt, c=W_, tail=(0, 14), sz=8, think=False):
        s.rect(x, y, w, h, c, 1.1, 'none', 8)
        tx, ty = tail
        if think:
            s.circ(x + w / 2 + tx * 0.5, y + h + ty * 0.45, 2.6, c, 1.1); s.circ(x + w / 2 + tx, y + h + ty, 1.6, c, 1.1)
        else:
            s.path(f'M{x+w/2-5},{y+h} L{x+w/2+tx},{y+h+ty} L{x+w/2+5},{y+h}', c, 1.1, '#000')
        for i, ln in enumerate(txt.split('\n')):
            s.t(x + w / 2, y + 13 + i * 11, ln, sz, W_, 'middle')
        return s

    def fig(s, n, title):
        s.t(0, 11, f'FIG. {n}', 8, D)
        s.t(42 if n < 10 else 50, 11, title.upper(), 8, W_)
        return s

    def save(s, name):
        body = '\n'.join(s.o)
        open(f'/home/claude/manual/dg/{name}.svg', 'w').write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}">\n{body}\n</svg>')


# 1 · field guide to dimensions --------------------------------------------------
s = S(640, 250).fig(1, 'Field guide to dimensions')
y0 = 95
s.dot(40, y0, 3.5); s.t(40, y0 + 62, '0D', 8.5, D, 'middle'); s.t(40, y0 + 74, 'a point', 7.5, D, 'middle')
s.line(85, y0, 145, y0); s.dot(85, y0); s.dot(145, y0); s.t(115, y0 + 62, '1D', 8.5, D, 'middle'); s.t(115, y0 + 74, 'a line', 7.5, D, 'middle')
s.rect(180, y0 - 30, 60, 60); s.t(210, y0 + 62, '2D', 8.5, D, 'middle'); s.t(210, y0 + 74, 'a square', 7.5, D, 'middle')
s.cube(280, y0 - 26, 52, 26); s.t(320, y0 + 62, '3D', 8.5, D, 'middle'); s.t(320, y0 + 74, 'a cube (6 squares)', 7.5, D, 'middle')
# tesseract: outer + inner cube, corners joined; one cell highlighted
ox, oy, A = 400, y0 - 40, 78; ix, iy, a = ox + 22, oy + 18, 38
s.cube(ox, oy, A, 34, W_, 1.2); s.cube(ix, iy, a, 17, C, 1.2)
for (px, py), (qx, qy) in [((ox, oy), (ix, iy)), ((ox + A, oy), (ix + a, iy)), ((ox + A, oy + A), (ix + a, iy + a)), ((ox, oy + A), (ix, iy + a))]:
    s.line(px, py, qx, qy, D, 1, '2 3')
s.path(f'M{ox},{oy} h{A} L{ix+a},{iy} h{-a} z', Y, 1.6, Y + '33')
s.t(470, y0 + 62, '4D', 8.5, D, 'middle'); s.t(470, y0 + 74, 'a tesseract (8 cubes)', 7.5, D, 'middle')
s.arrow(545, y0 - 66, ox + A * 0.55, oy + 3, Y)
s.t(632, y0 - 74, 'SNAPPED OFF HERE.', 8, Y, 'end'); s.t(632, y0 - 63, 'that is why it glows', 7.5, D, 'end')
# the worried flat square
s.rect(560, 150, 30, 30, W_, 1.3); s.dot(570, 162, 1.6); s.dot(581, 162, 1.6); s.path('M569,172 q6,-4 12,0', W_, 1.1)
s.bubble(530, 196, 100, 30, 'six squares,\nall touching??', W_, (-10, -14))
s.t(575, 243, 'a 2D being, worried', 7, D, 'middle')
s.save('lore-dims')

# 2 · story time around the fire -------------------------------------------------
s = S(640, 250).fig(2, 'Story time around the fire')
fx, fy = 320, 205
for i, (c, amp) in enumerate([(R, 26), (O, 20), (Y, 13)]):
    pts = ' '.join(f'{fx-24+k*3:.1f},{fy - amp*abs(math.sin(k*0.55+i)) * (1-abs(k-16)/17):.1f}' for k in range(17))
    s.add(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="1.5" stroke-linejoin="round"/>')
s.line(fx - 30, fy + 4, fx + 30, fy + 10, W_, 2); s.line(fx - 30, fy + 10, fx + 30, fy + 4, W_, 2)
s.t(fx, fy + 28, 'a fire, in some sense', 7.5, D, 'middle')
# big sphere telling
s.circ(140, 150, 42, W_); s.path('M98,150 a42,13 0 0 0 84,0', W_, 1, op=.7); s.path('M140,108 a13,42 0 0 0 0,84', W_, 1, op=.5)
s.t(140, 210, 'SPHERE, n = 11', 8, D, 'middle')
s.bubble(40, 42, 190, 40, '...and the chosen cube\ndanced with the ghost.', W_, (40, 22))
for i, (x, y) in enumerate([(215, 182), (238, 190), (226, 168)]):
    s.circ(x, y, 7, C, 1.2)
s.t(228, 207, 'children (n = 3)', 7, D, 'middle')
# Fourier and Laplace, grizzled
for x, lab, c in ((430, 'ℱ  FOURIER', P), (500, 'ℒ  LAPLACE', M)):
    s.circ(x, 135, 15, c); s.path(f'M{x-11},{144} l4,9 l4,-6 l3,9 l3,-9 l4,6 l4,-9', c, 1.2)
    s.dot(x - 5, 131, 1.6, c); s.dot(x + 5, 131, 1.6, c)
    s.line(x, 163, x, 185, c); s.t(x, 205, lab, 7.5, D, 'middle')
s.t(465, 100, 'listening for metaphor', 7.5, D, 'middle')
# a function on break
s.t(585, 170, 'f(x)', 11, G, 'middle', 'fell'); s.path('M574,182 h22', G, 1.2)
s.rect(600, 160, 11, 13, W_, 1.1); s.path('M611,163 q5,3 0,7', W_, 1.1); s.path('M603,156 q2,-4 0,-7 M607,156 q2,-4 0,-7', D, 1)
s.t(588, 205, 'on a rest cycle', 7, D, 'middle')
for x, y in ((60, 30), (300, 40), (380, 60), (610, 40), (560, 90), (270, 110)):
    s.dot(x, y, 1, D)
s.save('lore-fire')

# 3 · the trio -------------------------------------------------------------------
s = S(640, 280).fig(3, 'Org chart (unofficial)')
V, T, B = (110, 70), (320, 70), (530, 70)
s.stick(*V, C, 1.3); s.path(f'M{V[0]-10},{V[1]-2} a10,10 0 0 1 20,0', C, 2); s.t(V[0] + 22, V[1] - 2, '♪', 13, C, 'start', 'jura')
s.stick(*T, M, 1.3); s.line(T[0] + 12, T[1] + 18, T[0] + 24, T[1] + 4, M, 2)
s.path(f'M{T[0]-58},{T[1]+48} l16,-30 l10,14 l12,-22 l18,38', M, 1.1, op=.7)
s.stick(*B, Y, 1.3); s.rect(B[0] - 8, B[1] - 8, 16, 9, Y, 1.2, Y + '44', 2); s.path(f'M{B[0]+24},{B[1]+50} h34 v-16 h-22 l-8,8 h-4 z', Y, 1.2); s.circ(B[0] + 32, B[1] + 52, 3, Y, 1.2); s.circ(B[0] + 52, B[1] + 52, 3, Y, 1.2)
for (x, y), name, role, c in ((V, 'THE VISIONARY', 'sound · taste · abs', C), (T, 'THE TINKERER', 'wiring · code · mountains', M), (B, 'THE BUILDER', 'tools · space · persistence', Y)):
    s.t(x, y + 72, name, 9, c, 'middle'); s.t(x, y + 84, role, 7.5, D, 'middle')
s.line(150, 92, 280, 92, W_, 1); s.t(215, 86, 'old friends: wind, rock, college', 7, D, 'middle')
pts = []
for k in range(80):
    tt = k / 79
    pts.append(f'{150 + tt*340:.1f},{176 + 10*math.sin(tt*31) + 7*math.sin(tt*13+1):.1f}')
s.add(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{R}" stroke-width="1.1" opacity=".85"/>')
s.t(320, 204, 'complicated, entangled past · do not discuss', 7.5, R, 'middle')
# ruler
s.line(150, 240, 520, 240, W_, 1.2)
for i in range(8):
    x = 150 + i * 52.8; s.line(x, 234, x, 246, W_, 1); s.t(x, 262, f'{i}', 7.5, D, 'middle')
s.t(150 + 6 * 52.8, 228, '6 FT', 8.5, R, 'middle'); s.line(150 + 6 * 52.8 - 16, 224, 150 + 6 * 52.8 + 16, 230, R, 1.6)
s.circ(150 + 7 * 52.8, 240, 13, Y, 1.4); s.t(150 + 7 * 52.8 + 22, 236, '7 FT', 9, Y); s.t(150 + 7 * 52.8 + 22, 248, 'decreed', 7.5, D)
s.save('lore-trio')

# 4 · assembly instructions ------------------------------------------------------
s = S(640, 220).fig(4, 'Assembly · CUBE-01 · no tools required*')
pw = 120
for i in range(5):
    x = i * (pw + 10); s.rect(x, 26, pw, 160, D, 1, 'none', 6)
    s.circ(x + 16, 42, 9, W_, 1.2); s.t(x + 16, 46, str(i + 1), 9, W_, 'middle', 'jura')
x = 0
for k in range(6):
    s.line(x + 22 + k * 15, 70, x + 22 + k * 15, 150, [W_, M, Y, P, G, O][k], 2.2)
s.t(x + 60, 172, '12 × tube', 8, D, 'middle')
x = 130; a = 22
for cx, cy in ((x + 49, 60), (x + 27, 82), (x + 49, 82), (x + 71, 82), (x + 49, 104), (x + 49, 126)):
    s.rect(cx, cy, a, a, C, 1.2)
s.t(x + 60, 172, 'lay flat. 2D for now', 8, D, 'middle')
x = 260; s.circ(x + 60, 110, 18, W_, 1.4); s.circ(x + 60, 110, 9, R, 1.4, R + '55')
for k in range(8):
    an = k * math.pi / 4; s.line(x + 60 + 26 * math.cos(an), 110 + 26 * math.sin(an), x + 60 + 34 * math.cos(an), 110 + 34 * math.sin(an), Y, 1.4)
s.t(x + 60, 172, 'hit the fateful button', 8, D, 'middle')
x = 390; s.stick(x + 60, 72, G, 1.3, 'pat'); s.t(x + 80, 70, '✓', 12, G, 'start', 'jura'); s.t(x + 60, 172, 'pat self on back', 8, D, 'middle')
x = 520
for k, (dx, dy, an) in enumerate([(0, 0, 20), (20, 30, -35), (-14, 46, 60), (26, -10, -10), (6, 64, 12), (-22, 18, -50)]):
    cx, cy = x + 60 + dx, 88 + dy; L = 26
    s.line(cx - L * math.cos(math.radians(an)) / 2, cy - L * math.sin(math.radians(an)) / 2, cx + L * math.cos(math.radians(an)) / 2, cy + L * math.sin(math.radians(an)) / 2, [W_, M, Y, P, G, O][k], 2)
s.t(x + 60, 172, 'take it all apart', 8, D, 'middle')
s.t(0, 208, '*all tools required. results may vary after reassembly (see fig. 5).', 7.5, D)
s.save('lore-ikea')

# 5 · troubleshooting flowchart --------------------------------------------------
s = S(640, 300).fig(5, 'Troubleshooting flowchart')
def box(x, y, w, h, txt, c=W_, sz=8):
    s.rect(x, y, w, h, c, 1.2, 'none', 6)
    for i, ln in enumerate(txt.split('\n')):
        s.t(x + w / 2, y + h / 2 + 3 - (len(txt.split(chr(10))) - 1) * 5 + i * 10, ln, sz, W_, 'middle')
box(10, 40, 110, 34, 'LIGHTS ON')
s.path('M215,32 l52,25 l-52,25 l-52,-25 z', W_, 1.2); s.t(215, 60, 'WORKS?', 8, W_, 'middle'); s.arrow(120, 57, 160, 57)
box(300, 30, 150, 54, '2 paths: fine\n3 paths: stutter\n4 paths: chaos', Y)
s.arrow(268, 57, 298, 57); s.t(283, 47, 'sort of', 7, D, 'middle')
box(285, 120, 180, 64, 'TRY:\nnew board · shorter wires\nmore power · less power', C)
s.arrow(375, 84, 375, 118)
box(300, 214, 150, 34, 'Still it flickered.', R)
s.arrow(375, 184, 375, 212)
s.path('M300,231 h-40 v-78 h38', W_, 1.2); s.arrow(262, 153, 298, 153)
s.t(254, 196, 'every night', 7, D, 'end'); s.t(254, 207, 'for a week', 7, D, 'end')
s.circ(530, 70, 22, W_, 1.2); s.line(530, 70, 530, 54, W_, 1.4); s.line(530, 70, 540, 72, W_, 1.4); s.t(530, 108, '3:12 AM', 8.5, Y, 'middle')
s.arrow(450, 231, 486, 231)
box(488, 140, 140, 30, 'smoke break', G); s.arrow(558, 120, 558, 138)
box(488, 214, 140, 34, 'ALL POWER OUT\n(the whole block)', W_)
s.arrow(558, 170, 558, 212); s.t(632, 196, 'radio crackle?', 6.5, D, 'end')
s.ghost(612, 282, 1.0); s.t(596, 287, 'let it be part of the show', 7.5, Y, 'end')
s.save('lore-flow')

# 6 · physical vs conceptual -----------------------------------------------------
s = S(640, 280).fig(6, 'Two cubes, one cube')
s.cube(60, 70, 96, 46, W_, 1.6)
s.t(60, 196, 'THE PHYSICAL CUBE', 8.5, W_); s.t(60, 208, 'tubes · solder · fits a truck bed', 7.5, D)
s.bubble(20, 22, 112, 26, 'am I... math?', W_, (22, 14), think=True)
px, py, A = 430, 70, 96; d = 46
for i in range(13):
    t_ = i / 12
    for (x1, y1, x2, y2) in ((px, py, px + A, py), (px + A, py, px + A, py + A), (px + A, py + A, px, py + A), (px, py + A, px, py),
                             (px + d, py - d * .75, px + A + d, py - d * .75), (px + A + d, py - d * .75, px + A + d, py + A - d * .75),
                             (px, py, px + d, py - d * .75), (px + A, py, px + A + d, py - d * .75), (px + A, py + A, px + A + d, py + A - d * .75)):
        s.dot(x1 + (x2 - x1) * t_, y1 + (y2 - y1) * t_, 1.5, [C, M, Y, P, G, O][i % 6])
s.t(430, 196, 'THE CONCEPTUAL CUBE', 8.5, W_); s.t(430, 208, '1,032 points · pixel values · axioms', 7.5, D)
s.bubble(520, 14, 112, 26, "what's a truck?", W_, (-26, 18), think=True)
s.arrow(222, 116, 410, 116, D, 1.1, '3 4'); s.arrow(410, 128, 222, 128, D, 1.1, '3 4')
s.t(316, 110, 'inextricably linked', 7.5, D, 'middle'); s.t(316, 144, 'each can only guess', 7.5, D, 'middle')
# the journey trail
s.path('M20,250 C120,230 160,268 260,248 S420,232 520,250 S600,262 630,246', W_, 1.1, dash='1 5')
for x, lab, c in ((90, 'PLANE SWEEP', C), (230, 'FACES', P), (380, 'SYNCHRONY', G), (560, '∛ ?', Y)):
    s.circ(x, 248 if x != 230 else 250, 5, c, 1.4, '#000'); s.t(x, 272, lab, 7.5, c, 'middle')
s.save('lore-realms')

# 7 · family tree of offcuts -----------------------------------------------------
s = S(640, 240).fig(7, 'Family tree of offcuts')
s.cube(40, 70, 110, 52, W_, 1.6); s.t(40, 214, 'THE GREAT CUBE · 7 FT', 8.5, W_)
for k, (x, y, c) in enumerate([(250, 90, M), (275, 130, Y), (245, 165, P), (300, 100, G), (290, 175, O)]):
    s.line(x, y, x + 18, y - 4, c, 2.2)
for x, y in ((265, 108), (283, 152), (310, 140), (258, 140)):
    s.dot(x, y, 2.3, R)
s.ghost(330, 196, 0.6, .55); s.t(355, 205, 'LEDs with a faint memory', 7, D); s.t(355, 215, 'of the ghost', 7, D)
s.arrow(200, 120, 236, 120, D); s.arrow(330, 128, 420, 128, D)
s.t(375, 120, 'same tube', 8, Y, 'middle')
s.add('<g transform="translate(470,112) rotate(-14)">'); s.cube(0, 0, 50, 24, C, 1.5); s.add('</g>')
s.arrow(500, 175, 500, 205, Y, 1.4); s.t(512, 200, 'g', 10, Y, 'start', 'fell')
s.bubble(520, 40, 108, 30, 'down is this way.\nI just know.', W_, (-30, 16))
s.t(632, 230, 'THE SMALL CUBE · sense of up', 8.5, C, 'end')
s.save('lore-offcuts')

# 8 · cube roots -----------------------------------------------------------------
s = S(640, 412).fig(8, 'Cube roots, compared')
x0, x1 = 40, 520
def X(v): return x0 + (v - 1) / 1.2 * (x1 - x0)
s.line(x0, 80, 630, 80, W_, 1.2)
for v in (1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2):
    s.line(X(v), 74, X(v), 86, W_, 1); s.t(X(v), 102, f'{v:.1f}', 7.5, D, 'middle')
s.circ(X(2.0), 80, 6, D, 1.2); s.t(X(2.0), 60, '∛8 = 2', 8.5, D, 'middle'); s.t(X(2.0), 48, 'boring', 7.5, D, 'middle')
s.circ(X(1.817121), 80, 6, O, 1.6)
s.t(X(1.817121) + 3, 60, '∛6 = 1.817120592832139…', 8.5, O, 'end')
s.t(X(1.817121) + 3, 48, 'also acceptable. but cube too small', 7.5, D, 'end')
s.circ(X(1.912931), 80, 6, Y, 1.6, Y)
s.t(X(1.912931) - 4, 128, '∛7 = 1.912931182772389', 9, Y, 'end')
for i, ch in enumerate('1011991168395'):
    s.t(X(1.912931) + 2 + i * 8.5, 128, ch, 9, Y, 'start', 'mono', max(0.08, 1 - i * 0.08))
s.t(X(1.912931) - 4, 142, 'and on forever. preferred.', 7.5, D, 'end')
# trucks: 6, 7, 8 ft (8 px per ft, bed is 7 ft)
def truck(x):
    s.path(f'M{x},212 h150 v-28 h-48 l-12,-16 h-30 v44', W_, 1.3); s.path(f'M{x},212 v-24 h60', W_, 1.3)
    s.circ(x + 30, 216, 9, W_, 1.3); s.circ(x + 125, 216, 9, W_, 1.3)
truck(20); s.line(26, 184, 74, 184, O, 3); s.t(50, 176, '6 FT ✓', 8, O, 'middle')
truck(228); s.line(232, 184, 288, 184, G, 3); s.t(260, 176, '7 FT ✓', 8, G, 'middle')
truck(470); s.line(402, 184, 470, 184, R, 3); s.line(470, 184, 530, 184, R, 3); s.line(402, 184, 402, 192, R, 1.2)
s.t(436, 202, 'tailgate down', 6.5, D, 'middle'); s.t(466, 176, '8 FT: nope', 8, R, 'middle')
# the 6 ft DJ, in a 7 ft cube and in a 6 ft cube (16 px per ft)
FL = 376
s.line(20, FL, 620, FL, D, .8)
def dj(x, arms, lift=0):
    sc = 96 / 41  # stick figure is 41*sc tall: 6 ft
    s.stick(x, FL - 35 * sc - lift, C, sc, arms)
    hy = FL - 35 * sc - lift
    if arms == 'none':
        sy = hy + 11 * sc
        s.path(f'M{x},{sy} L{x-17},{sy-6} L{x-21},{hy-30}', C); s.path(f'M{x},{sy} L{x+17},{sy-6} L{x+21},{hy-30}', C)
    s.path(f'M{x-14},{hy-2} a14,14 0 0 1 28,0', C, 2.4)
    s.rect(x - 17, hy - 3, 5, 9, C, 1, C, 1); s.rect(x + 12, hy - 3, 5, 9, C, 1, C, 1)
# 7 ft cube: fits
cx = 118; A7 = 112
s.cube(cx, FL - A7, A7, 46, G, 2.4)
dj(cx + 52, 'down')
s.line(cx + A7 + 58, FL - A7, cx + A7 + 58, FL, D, .8); s.t(cx + A7 + 64, FL - A7 / 2, '7 FT', 8, G)
s.arrow(cx + 92, FL - 96, cx + 92, FL - A7 + 3, D, .8, head=4); s.t(cx + 98, FL - 100, 'headroom', 6.5, D)
s.t(cx + A7 / 2, FL + 18, '6 FT DJ, 7 FT CUBE ✓', 8, G, 'middle')
# 6 ft cube: does not fit
cx = 400; A6 = 96
s.cube(cx, FL - A6, A6, 40, O, 2.4)
dj(cx + 46, 'none')
hx, hy = cx + 46, FL - A6 - 6
for k, (dx_, dy_) in enumerate(((-26, -10), (22, -14), (-14, -26), (12, -28))):
    s.line(hx + dx_ * .55, hy + dy_ * .55, hx + dx_, hy + dy_, R, 1.4)
s.t(hx + 58, hy - 4, 'bonk', 8, R, 'start', 'jura')
s.line(cx + A6 + 50, FL - A6, cx + A6 + 50, FL, D, .8); s.t(cx + A6 + 56, FL - A6 / 2, '6 FT', 8, O)
s.t(cx + A6 / 2, FL + 18, '6 FT DJ, 6 FT CUBE ✗', 8, R, 'middle'); s.t(cx + A6 / 2, FL + 30, 'tubes and corners eat the headroom', 6.5, D, 'middle')
s.save('lore-roots')

# 9 · where they are now ---------------------------------------------------------
s = S(640, 240).fig(10, 'Where they are now')
for i, (x, w, h) in enumerate([(20, 26, 120), (50, 34, 150), (88, 22, 96), (114, 30, 170), (148, 24, 110)]):
    s.rect(x, 210 - h, w, h, W_, 1.1)
    for k in range(int(h // 16)):
        s.dot(x + w / 2, 214 - h + k * 16, 1.1, [C, Y, M][k % 3])
s.line(10, 210, 630, 210, D, 1)
s.t(95, 228, 'THE CITY OF CUBES', 8.5, W_, 'middle')
s.path('M400,210 l60,-110 l30,46 l42,-82 l70,146', W_, 1.3); s.path('M478,82 l10,18 l-20,0 z', W_, 1, '#000')
s.t(520, 228, 'THE MOUNTAINS', 8.5, W_, 'middle')
s.path('M180,150 C250,90 330,90 392,150', D, 1.1, dash='3 5'); s.arrow(380, 140, 392, 150, D, 1.1)
s.stick(286, 92, M, 0.8); s.t(286, 72, 'the tinkerer, commuting', 7, D, 'middle')
cx = 430
s.stick(cx, 158, C, 0.75); s.stick(cx + 34, 158, M, 0.75); s.stick(cx + 68, 158, Y, 0.75)
s.cube(cx + 92, 168, 30, 14, W_, 1.2); s.cube(cx + 132, 186, 14, 7, C, 1.2)
for k in range(5):
    an = -math.pi / 2 + (k - 2) * 0.5
    s.line(cx + 108 + 20 * math.cos(an), 175 + 20 * math.sin(an), cx + 108 + 26 * math.cos(an), 175 + 26 * math.sin(an), Y, 1.2)
s.t(cx + 150, 150, ';)', 9, Y, 'start', 'jura')
s.t(cx + 150, 136, 'wink', 7, D)
s.save('lore-map')
print('ok')

# 10 · the last track (finale) -------------------------------------------------
import random
random.seed(7)
s = S(640, 436).fig(11, 'The last track rings out')
s.add('<g transform="translate(0,-40)">')
GR1, GR2 = '#6A6A70', '#3E3E44'


def dancer(x, y, c, sc=1.0, arms='up', legs='stand', smile=False, w=1.5, lean=0):
    r = 6.5 * sc; neck = y + r; hip = (x + lean * sc, y + r + 20 * sc)
    s.circ(x, y, r, c, w)
    if smile:
        s.path(f'M{x-3*sc},{y+1.5*sc} q{3*sc},{3*sc} {6*sc},0', c, 1.1)
        s.dot(x - 2.3 * sc, y - 1.8 * sc, 0.9 * sc, c); s.dot(x + 2.3 * sc, y - 1.8 * sc, 0.9 * sc, c)
    s.line(x, neck, hip[0], hip[1], c, w)
    sh = (x + lean * sc * .3, neck + 5 * sc)
    A = {'up': [(-10, -14), (10, -14)], 'v': [(-14, -6), (14, -6)], 'wave': [(-12, -14), (13, 6)],
         'fist': [(-3, -19), (12, 8)], 'hips': [(-9, 8), (9, 8)], 'down': [(-9, 12), (9, 12)], 'point': [(-12, 8), (16, -12)]}[arms]
    for ax, ay in A:
        s.line(sh[0], sh[1], sh[0] + ax * sc, sh[1] + ay * sc, c, w)
    L = {'stand': [(-7, 17), (7, 17)], 'kick': [(-6, 17), (15, 9)], 'step': [(-9, 16), (4, 17)], 'wide': [(-11, 15), (11, 15)]}[legs]
    for lx, ly in L:
        s.line(hip[0], hip[1], hip[0] + lx * sc, hip[1] + ly * sc, c, w)
    return sh


# floor and rug
s.line(0, 420, 640, 420, GR2, 1)
s.path('M196,420 L446,420 L524,366 L274,366 Z', '#6B4430', 1.1, op=.9)
for k in range(1, 6):
    s.line(196 + k * 41.7, 420, 274 + k * 41.7, 366, '#6B4430', .6)

# grey crowd, back rows first (small, dim), then front (bigger)
back = [(24, 246, 'up', 'stand'), (196, 236, 'wave', 'step'), (40, 300, 'v', 'step'), (604, 246, 'v', 'stand'), (632, 300, 'up', 'wide'),
        ]
for x, y, a, l in back:
    dancer(x, y, GR2, 0.85, a, l, w=1.2, lean=random.choice([-2, 0, 2]))
front = [(28, 372, 'up', 'kick'), (80, 388, 'v', 'wide'), (184, 398, 'fist', 'stand'), (468, 398, 'up', 'step'), (528, 384, 'wave', 'kick'),
         (600, 372, 'up', 'step')]
for x, y, a, l in front:
    dancer(x, y, GR1, 1.15, a, l, w=1.4, lean=random.choice([-3, 0, 3]))

# the great cube
fx, fy, A, d = 228, 218, 188, 84
dx, dy = d, -d * 0.72
F = [(fx, fy), (fx + A, fy), (fx + A, fy + A), (fx, fy + A)]
Bk = [(x + dx, y + dy) for x, y in F]
edges = [(Bk[0], Bk[1], P), (Bk[1], Bk[2], C), (Bk[2], Bk[3], G), (Bk[3], Bk[0], O),
         (F[0], Bk[0], M), (F[1], Bk[1], Y), (F[2], Bk[2], P), (F[3], Bk[3], C),
         (F[0], F[1], C), (F[1], F[2], M), (F[2], F[3], Y), (F[3], F[0], G)]
# light thrown up and out from the cube's top corners and the small cube
def beam(x, y, ang, c, L=300, w=12):
    r = math.radians(ang)
    s.add(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x+L*math.cos(r):.1f}" y2="{y+L*math.sin(r):.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" opacity="0.08"/>')
    s.add(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x+L*math.cos(r):.1f}" y2="{y+L*math.sin(r):.1f}" stroke="{c}" stroke-width=".7" opacity="0.5"/>')
for (px, py), angs, cs in ((F[0], (-150, -118), (M, C)), (Bk[0], (-104, -84), (P, O)), (Bk[1], (-58, -30), (Y, C)), (F[1], (-70,), (M,))):
    for an, c in zip(angs, cs):
        beam(px, py, an, c)
beam(566, 258, -110, C, 40, 6); beam(566, 258, -60, C, 40, 6)
def edge(i):
    p, q, c = edges[i]
    back_edge = i < 4 or i == 7
    s.add(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{c}" stroke-width="9" stroke-linecap="round" opacity="0.22"/>')
    s.line(p[0], p[1], q[0], q[1], c, 1.7 if back_edge else 2.4)
for i in (0, 1, 2, 3, 4, 5, 6, 7):
    edge(i)

# DJ table inside the cube (behind the front face)
tx0, tx1, ty = 268, 384, 364
vx, vy = 330, 300
dancer(vx, vy, C, 1.3, 'fist', 'stand', smile=True, w=1.8)
s.path(f'M{vx-9},{vy-3} a9,9 0 0 1 18,0', C, 2.2); s.rect(vx - 11.5, vy - 3, 4, 7, C, 1, C, 1); s.rect(vx + 7.5, vy - 3, 4, 7, C, 1, C, 1)
s.path(f'M{tx0},{ty} h{tx1-tx0} l16,-11 h{-(tx1-tx0)} z', W_, 1.3, '#000')
s.line(tx0 + 8, ty, tx0 + 3, 404, W_, 1.3); s.line(tx1 - 8, ty, tx1 - 3, 404, W_, 1.3)
for cx_ in (tx0 + 28, tx1 - 20):
    s.add(f'<ellipse cx="{cx_}" cy="{ty-5.5}" rx="15" ry="3.8" fill="none" stroke="{W_}" stroke-width="1.1"/>'); s.dot(cx_, ty - 5.5, 1.3, W_)
s.rect(tx0 + 52, ty - 9.5, 24, 6.5, W_, 1, '#000', 1)
for k in range(3):
    s.dot(tx0 + 57 + k * 7, ty - 6.2, 1.2, [R, Y, G][k])
# sound waves and notes
for k in range(3):
    r = 22 + k * 13
    s.path(f'M{vx-18-k*10},{vy+6-r*0.35} q{-8-k*3},{r*0.35} 0,{r*0.7}', C, 1.2, op=.6 - k * .16)
    s.path(f'M{vx+18+k*10},{vy+6-r*0.35} q{8+k*3},{r*0.35} 0,{r*0.7}', C, 1.2, op=.6 - k * .16)
for x, y, ch in ((276, 270, '♪'), (392, 262, '♫'), (310, 244, '♪'), (420, 300, '♪')):
    s.t(x, y, ch, 13, C, 'middle', 'jura', .85)

# front edges over everything inside, then the corner balls
for i in (8, 9, 10, 11):
    edge(i)
for p in F + Bk:
    s.circ(p[0], p[1], 4.6, W_, 1.2, '#000')
# the ghost, perched on the back top corner, watching
s.ghost(Bk[1][0] + 1, Bk[1][1] - 18, 0.7)
s.t(Bk[1][0] + 14, Bk[1][1] - 24, 'still here', 7, Y)

# the tinkerer with the iPad
kx, ky = 112, 282
sh = dancer(kx, ky, M, 1.4, 'down', 'step', smile=True, w=1.8)
s.t(kx, ky - 26, 'THE TINKERER', 8.5, M, 'middle'); s.t(kx, ky - 15, 'app open, obviously', 7, D, 'middle')
s.add(f'<g transform="translate({kx+8},{ky+18}) rotate(-6)">')
s.rect(0, 0, 50, 36, M, 1.6, '#000', 4)
s.rect(3, 3, 44, 30, '#1A1A1E', .6, '#0B0B0D', 2)
s.cube(14, 12, 13, 6, C, .9)
for k in range(4):
    s.circ(8 + k * 11, 28, 2.4, [C, M, Y, G][k], .8)
s.line(4, 7, 13, 7, D, .7)
s.add('</g>')
s.line(sh[0], sh[1], kx + 10, ky + 40, M, 1.8); s.line(sh[0], sh[1], kx + 50, ky + 34, M, 1.8)
s.path(f'M{kx+60},{ky+26} C180,300 200,320 {fx-2},318', M, 1, dash='2 4', op=.85)
s.t(196, 330, 'live', 6.5, M, 'middle')

# the builder dancing with the small cube
bx, by = 566, 288
sh = dancer(bx, by, Y, 1.4, 'up', 'kick', smile=True, w=1.8, lean=3)
s.add(f'<g transform="translate({bx-12},{by-40}) rotate(16)">'); s.cube(0, 0, 24, 11, C, 1.6)
s.add('</g>')
for k in range(5):
    an = -math.pi / 2 + (k - 2) * 0.45
    s.line(bx + 6 + 28 * math.cos(an), by - 32 + 28 * math.sin(an), bx + 6 + 34 * math.cos(an), by - 32 + 34 * math.sin(an), C, 1.3)
s.path(f'M{bx-30},{by+16} q-7,9 0,18 M{bx-38},{by+12} q-9,13 0,26', Y, 1.1, op=.6)
s.t(bx + 26, by - 46, ';)', 9, C, 'start', 'jura')
s.t(bx, by - 82, 'THE BUILDER', 8.5, Y, 'middle'); s.t(bx, by - 71, '+ the small cube', 7, D, 'middle')
s.t(322, 448, 'THE VISIONARY, ON THE DECKS', 8.5, C, 'middle'); s.t(322, 461, 'everyone else: dancing, as intended', 7, D, 'middle')
s.add('</g>')
s.rect(0, 0, 244, 17, '#000', 0, '#000')
s.fig(11, 'The last track rings out')
s.save('lore-finale')
print('finale ok')

# 9 · field guide to wild things (enlightenment) ------------------------------
s = S(640, 300).fig(9, 'Field guide to wild things')
# the open box
bx, by, A = 244, 160, 76
s.cube(bx, by, A, 30, W_, 1.4)
s.path(f'M{bx},{by} l-26,-20', W_, 1.4); s.path(f'M{bx+A},{by} l22,-24', W_, 1.4)
s.path(f'M{bx+30},{by-22} l-6,-26', W_, 1.1, op=.6); s.path(f'M{bx+A+30},{by-22} l18,-14', W_, 1.1, op=.6)
s.t(bx + A / 2, by + A + 18, 'THE BOX', 8, D, 'middle'); s.t(bx + A / 2, by + A + 29, 'not a habitat', 6.5, D, 'middle')
# the ghost, gone
gx, gy = 446, 74
s.path(f'M{bx+A/2+8},{by-6} C{bx+70},{70} {gx-90},{40} {gx-14},{gy+4}', Y, 1.1, dash='2 5')
s.ghost(gx, gy, 1.25)
for k in range(3):
    s.path(f'M{gx-26-k*9},{gy-10+k*7} q-8,4 -16,0', Y, 1.1, op=.75 - k * .2)
s.t(gx + 18, gy - 14, 'running free', 7.5, Y); s.t(gx + 18, gy - 3, 'like wild horses', 7.5, Y)
# specimens
s.line(30, 34, 96, 84, W_, .8, dash='2 4'); s.dot(98, 86, 2.6, Y)
for a in range(0, 360, 45):
    r = math.radians(a); s.line(98 + 4 * math.cos(r), 86 + 4 * math.sin(r), 98 + 8 * math.cos(r), 86 + 8 * math.sin(r), Y, .9)
s.t(112, 90, 'errant photon', 7.5, W_); s.t(112, 101, 'from the edge of space', 6.5, D)
s.line(30, 210, 70, 210, O, 1.4); s.path('M70,210 l4,-6 l4,12 l4,-14 l4,10 l4,-8 l4,6', O, 1.2); s.line(98, 210, 150, 210, O, 1.4)
s.t(30, 228, 'warm noise in wire', 7.5, W_)
s.circ(560, 170, 22, W_, 1.3); s.circ(560, 170, 15, W_, .6)
for x, y in ((552, 164), (566, 160), (561, 178), (549, 175), (570, 173)):
    s.dot(x, y, 1.1, D)
s.t(560, 206, 'dust on the lens', 7.5, W_, 'middle')
s.rect(470, 224, 58, 30, G, 1.2, 'none', 2)
for k in range(5):
    s.dot(480 + k * 10, 232, 1.4, G)
s.path('M488,236 q6,-4 14,0 q6,8 -2,12 q-8,4 -12,-2 q-4,-6 0,-10 z', W_, 1, '#C8C8CC')
s.t(536, 238, 'solder blob,', 7.5, W_); s.t(536, 249, 'bleeding', 7.5, W_)
# a lucky witness
dancer(372, 184, M, 1.1, 'up', 'kick', smile=True, w=1.5)
s.t(372, 246, 'you, lucky', 7.5, M, 'middle')
s.line(0, 280, 640, 280, '#2A2A2E', .8)
s.t(320, 296, 'habitat: everywhere  ·  capture: not possible  ·  recommended response: savor it', 7, D, 'middle')
s.save('lore-wild')
print('wild ok')
