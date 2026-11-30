#!/usr/bin/env python3
# Builds cube/scripts/touch_{lightning,sparkle,wave}.cvs from the readable sources below (via cvsgen.py), then assembles
# them to .cvm with cube/tools/cvmasm.py.   Usage (from repo root):  python3 cube/test/touch/build_touch.py
# Knob note: in a touch layer the 4 touch knobs k0..k3 arrive as VM inputs k1..k4 (f.k[0..3]); the sources say $k1..$k4.
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from cvsgen import compile_src
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

# ---- shared pieces -------------------------------------------------------------------------------------------------
# Global layout: 24..27 knob-derived parameters; 32..35 list of the (max 4) active slots to draw, 36 count, 37..40 A and
# 41..44 B of each list entry (edge touch: its corners; corner touch: A = B = corner; face touch: A = bit of the face axis,
# B = side).  Lightning also keeps mask[j] in 0..11, lastAge+1 in 12..23, a budget counter in 28, scratch in 32..51
# (overlaps the list: the list is rebuilt after the scratch is dead), hamming table in 52..59, "table ready" in 60.
def ab_calc(sfx):
    return """
if kind == 3 goto ab3%(s)s
if kind == 2 goto ab2%(s)s
A = (id>=3)+(id>=5)+(id>=7)+(id>=8)+(id>=10)+(id>=11)
t = 41633 + (id<6)*99763
B = A + mod(floor(t / pow(8, mod(id,6))), 8)
goto abend%(s)s
ab2%(s)s:
A = id
B = id
goto abend%(s)s
ab3%(s)s:
A = 4 / pow(2, floor(id/2))
B = mod(id, 2)
abend%(s)s:
""" % {'s': sfx}

def list_build(ready):
    return """
cnt = 0
j = 0
lloop:
ifnot j < 12 goto lend
ifnot T(j).active goto lnext
""" + ("ifnot G[12+j] goto lnext\n" if ready else "") + """
kind = T(j).kind
id = T(j).id
""" + ab_calc('L') + """
slot = cnt
if cnt < 4 goto lput
i = 0
best = -1
w = 0
wloop:
ifnot i < 4 goto wdone
t = T(G[32+i]).age
if t <= best goto wnext
best = t
w = i
wnext:
i = i + 1
goto wloop
wdone:
if T(j).age >= best goto lnext
slot = w
goto lset
lput:
cnt = cnt + 1
lset:
G[32+slot] = j
G[37+slot] = A
G[41+slot] = B
lnext:
j = j + 1
goto lloop
lend:
G[36] = cnt
"""

# Pixel: D = graph distance (edge units) from the touch origin to this LED. Needs locals j kind D A B pos x y s t.
PIX_D = """
kind = T(j).kind
if kind == 3 goto pface
pos = T(j).pos * (kind == 1)
D = min(gdist(A) + pos, gdist(B) + 1 - pos)
if kind != 1 goto pdend
if $edge != T(j).id goto pdend
D = min(D, abs($u - pos))
goto pdend
pface:
s = mod(floor($ca / A), 2)
t = mod(floor($cb / A), 2)
if s != t goto pperp
D = (1 - (s == B)) * (1 + min($u, 1 - $u))
goto pdend
pperp:
D = $u + (1 - (s == B)) * (1 - 2*$u)
pdend:
"""
PIX_HEAD = """
cnt = G[36]
m = 0
loop:
ifnot m < cnt goto done
j = G[32+m]
"""
PIX_LOCALS = "local m cnt j r g b kind D A B pos x y s t p2"

# ---- SPARKLE -------------------------------------------------------------------------------------------------------
SPARKLE = """
@name Sparkle
@touch
@color #FFE066
@icon M4 1V7
@icon M1 4H7
@icon M12 7V14
@icon M9 10.5H15
@icon M12 1V3
@icon M11 2H13
@knobs spread, density, twinkle, fade
@desc Twinkling sparks around the tap, thinning with distance and time.
frame:
local j kind id A B t cnt slot i best w
G[24] = 0.6 + 3.4*$k1
G[25] = 0.1 + 0.8*$k2
G[26] = 3 + 17*$k3
G[27] = 1 / (0.1 + 0.9*$k4)
""" + list_build(False) + """
pixel:
""" + PIX_LOCALS + """
""" + PIX_HEAD + """
A = G[37+m]
B = G[41+m]
""" + PIX_D + """
if D >= 0.3 goto nocore
x = sat(1 - D/0.3) * sat(1 - T(j).age*4) * 0.7      // soft core flash at the tap point
r = r + T(j).r * x
g = g + T(j).g * x
b = b + T(j).b * x
nocore:
if D >= G[24] goto next
x = sat(T(j).life * G[27])                           // fade factor
y = sat(1 - D / G[24])
y = G[25] * y * sqrt(y) * x                           // probability that a LED is lit in this cycle
s = hash($idx + T(j).seed*977 + 0.5) * 8             // per LED phase
t = T(j).age * G[26] + s
s = floor(t)
if hash($idx*0.7311 + s*13.37 + T(j).seed*100 + 7.7) >= y goto next
t = t - s
y = (1 - t) * (1 - t) * (0.4 + 0.6*x)                 // spark brightness
s = y*y*y*0.4                                         // white-hot peak
r = r + T(j).r*y + s
g = g + T(j).g*y + s
b = b + T(j).b*y + s
next:
m = m + 1
goto loop
done:
out(r, g, b)
"""

# ---- WAVE ----------------------------------------------------------------------------------------------------------
WAVE = """
@name Wave
@touch
@color #00E6C8
@icon M1 8C3 2 5 2 7 8C9 14 11 14 13 8L15 8
@knobs laps, speed, width, decay
@desc A pulse expands from the tap and laps the cube, dimmer each time.
const LAP 3.2
frame:
local j kind id A B t cnt slot i best w
G[24] = 2.5 + 7.5*$k2
G[25] = 1 + floor($k1 * 5.999)
G[26] = 0.15 + 1.1*$k3
G[27] = 0.95 - 0.7*$k4
""" + list_build(False) + """
pixel:
""" + PIX_LOCALS + """
""" + PIX_HEAD + """
A = G[37+m]
B = G[41+m]
""" + PIX_D + """
x = T(j).age * G[24] - D + 0.12                      // distance behind the front of pulse 0, plus the soft lead
if x < 0 goto next
y = floor(x / LAP)                                    // which lap this LED is in
if y >= G[25] goto next
x = x - y*LAP - 0.12
s = (x < 0) * sat(1 + x/0.12) + (x >= 0) * sat(1 - x/G[26])
s = s * s * pow(G[27], y) * sat(T(j).life * 4)
t = s*s*s*s*0.3
r = r + T(j).r*s + t
g = g + T(j).g*s + t
b = b + T(j).b*s + t
next:
m = m + 1
goto loop
done:
out(r, g, b)
"""

# ---- LIGHTNING -----------------------------------------------------------------------------------------------------
# Per touch (computed once when it appears, cached in globals): which of the 12 edges the bolt takes, as a bit mask keyed
# A*3+axis (A = lower corner of the edge, axis 0 = bit 1, 1 = bit 2, 2 = bit 4). Corner distances Dc go in G[32..39], reached
# (1) / expanded (2) flags in G[40..47], downstream flags in G[48..50], main axis in G[51].
SETBIT = """
t = pow(2, key)
msk = msk + t * (1 - mod(floor(msk / t), 2))
"""
ROWS = [sum(bin(x ^ s).count('1') * 4 ** x for x in range(8)) for s in range(8)]
LIGHTNING = """
@name Lightning
@touch
@color #7CC8FF
@icon M9 1L4 9H8L7 15L12 6H8L9 1
@knobs reach, speed, branches, flicker
@desc Bolts race out along the edges and fork at corners, different every tap.
frame:
local j kind id A B pos seed msk p x k q n key t pb
alias cnt x
alias slot k
alias i q
alias best pos
alias w n
G[24] = 0.6 + 4.4*$k1
G[25] = 3 + 12*$k2
G[26] = 0.1 + 0.75*$k3
G[27] = $k4
G[28] = 0
if G[60] goto tdone
""" + "\n".join("G[%d] = %d" % (52 + s, r) for s, r in enumerate(ROWS)) + """
G[60] = 1
tdone:
j = 0
floop:
ifnot j < 12 goto fend
ifnot T(j).active goto fidle
kind = T(j).kind
id = T(j).id
t = G[12+j]
if t == 0 goto fneed
if T(j).age + 1 < t goto fneed
goto fupd
fneed:
if G[28] >= 2 goto fdefer
G[28] = G[28] + 1
""" + ab_calc('C') + """
seed = T(j).seed
pos = T(j).pos * (kind == 1)
msk = 0
x = 0
cloop:
ifnot x < 8 goto cdone
if kind == 3 goto cface
G[32+x] = min(pos + mod(floor(G[52+A] / pow(4, x)), 4), 1 - pos + mod(floor(G[52+B] / pow(4, x)), 4))
G[40+x] = 0
goto cnext
cface:
t = mod(floor(x / A), 2) != B
G[32+x] = t
G[40+x] = 1 - t
cnext:
x = x + 1
goto cloop
cdone:
if kind == 3 goto pstart
G[40+A] = 1
G[40+B] = 1
pstart:
p = 0
ploop:
ifnot p < 4 goto pdone
x = 0
xloop:
ifnot x < 8 goto xdone
if G[40+x] != 1 goto xnext
G[40+x] = 2
k = 0
q = 4
dloop:
ifnot k < 3 goto ddone
n = x + q - 2*q*mod(floor(x/q), 2)
key = min(x, n)*3 + 2 - k
if (G[32+x] == 0 && G[32+n] == 0) || (kind == 1 && x + n == A + B && abs(x - n) == B - A) goto dforced
G[48+k] = G[32+n] >= G[32+x]
goto dnext
dforced:
""" + SETBIT + """
G[48+k] = 0
dnext:
k = k + 1
q = q / 2
goto dloop
ddone:
pb = floor(hash(seed + x*1.37 + 3.1) * 3)
G[51] = -1
k = 0
m2loop:
ifnot k < 3 goto m2done
t = mod(pb + k, 3)
if G[51] >= 0 goto m2next
ifnot G[48+t] goto m2next
G[51] = t
m2next:
k = k + 1
goto m2loop
m2done:
k = 0
q = 4
sloop:
ifnot k < 3 goto sdone
ifnot G[48+k] goto snext
if k == G[51] goto stake
if hash(seed*7.3 + x*3 + k + 0.77) >= G[26] goto snext
stake:
n = x + q - 2*q*mod(floor(x/q), 2)
key = min(x, n)*3 + 2 - k
""" + SETBIT + """
G[40+n] = max(G[40+n], 1)
snext:
k = k + 1
q = q / 2
goto sloop
sdone:
xnext:
x = x + 1
goto xloop
xdone:
p = p + 1
goto ploop
pdone:
G[j] = msk
fupd:
G[12+j] = T(j).age + 1
goto fnext
fdefer:
G[12+j] = 0
goto fnext
fidle:
G[12+j] = 0
fnext:
j = j + 1
goto floop
fend:
""" + list_build(True) + """
pixel:
""" + PIX_LOCALS + """
p2 = pow(2, $ca*3 + ($cb - $ca > 1) + ($cb - $ca > 2))
""" + PIX_HEAD + """
if mod(floor(G[j] / p2), 2) == 0 goto next
A = G[37+m]
B = G[41+m]
""" + PIX_D + """
if D > G[24] goto next
x = T(j).age * G[25]                                  // front position (edges)
x = x + (hash($idx*0.317 + T(j).seed*53 + 0.3) - 0.5) * 0.2   // ragged front
if D > x goto next
y = sat(1 - (x - D) / 0.5)                            // hot head
s = floor(T(j).age * 30)
t = (1 - G[27]*0.85*hash($edge*1.31 + s*0.7 + T(j).seed*31 + 0.5)) * (1 - G[27]*0.4*hash($idx*0.173 + s*1.7 + T(j).seed*17 + 0.25))
t = t * (0.45 + 0.55*y) * T(j).life * sqrt(T(j).life)
s = y * 0.6
r = r + (T(j).r + (1 - T(j).r)*s) * t
g = g + (T(j).g + (1 - T(j).g)*s) * t
b = b + (T(j).b + (1 - T(j).b)*s) * t
next:
m = m + 1
goto loop
done:
out(r, g, b)
"""

def main():
    for name, src in (('touch_sparkle', SPARKLE), ('touch_wave', WAVE), ('touch_lightning', LIGHTNING)):
        cvs = os.path.join(ROOT, 'cube/scripts', name + '.cvs')
        text = '; GENERATED by cube/test/touch/build_touch.py (source: the SPARKLE/WAVE/LIGHTNING strings in it). Edit that, not this file.\n' + compile_src(src)
        open(cvs, 'w').write(text)
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'cube/tools/cvmasm.py'), cvs, cvs[:-4] + '.cvm'], capture_output=True, text=True)
        print(name, r.stdout.strip(), r.stderr.strip())
if __name__ == '__main__': main()
