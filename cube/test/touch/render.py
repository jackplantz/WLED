#!/usr/bin/env python3
# Renders a touch_run out.bin as a PNG contact sheet: one panel per dump, 12 rows (edges 0..11) x LEDs along the edge.
# Usage: render.py out.bin out.png
import struct, sys
from PIL import Image
d = open(sys.argv[1], 'rb').read()
n = struct.unpack_from('<I', d, 0)[0]; geo = [(d[4 + 2 * i], d[5 + 2 * i]) for i in range(n)]
o = 4 + 2 * n; frames = []
while o < len(d):
    t = struct.unpack_from('<I', d, o)[0]; frames.append((t, d[o + 4:o + 4 + 3 * n])); o += 4 + 3 * n
S = 8; W = 56 * S; H = 12 * (S + 1)
cols = 3; rows = (len(frames) + cols - 1) // cols
img = Image.new('RGB', (cols * (W + 8), rows * (H + 8)), (30, 30, 30))
for fi, (t, px) in enumerate(frames):
    ox, oy = (fi % cols) * (W + 8), (fi // cols) * (H + 8)
    for i in range(n):
        e, tt = geo[i]
        if e >= 12: continue
        x = int(tt / 255 * 42 + 0.5) * S + 4
        c = tuple(px[3 * i:3 * i + 3])
        for dx in range(S - 1):
            for dy in range(S):
                img.putpixel((ox + x + dx, oy + e * (S + 1) + dy), c)
img.save(sys.argv[2]); print(sys.argv[2], [t for t, _ in frames])
