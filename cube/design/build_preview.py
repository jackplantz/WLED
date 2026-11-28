import json, zlib, base64, csv
idx=json.load(open("../sim/frames.bin.json"))
raw=open("../sim/frames.bin","rb").read()
geo=[[int(r["x"]),int(r["y"]),int(r["z"]),int(r["edge"]),int(r["wire"])] for r in csv.DictReader(open("../sim/frames.bin.geo.csv"))]
z=base64.b64encode(zlib.compress(raw,9)).decode()
print("raw",len(raw),"b64z",len(z))
notes={
 "Cube Test: Wire ID":"Each wire lit solid in its model colour. Intensity sets brightness.",
 "Cube Test: Wire ID Pulse":"Each wire in its model colour. A bright pulse runs in data direction; the first LED of every edge is white.",
 "Cube Test: Edge Walker":"Lights one edge at a time, dim at its lower-numbered corner and bright at the higher one. Slider picks the edge or auto-cycles.",
 "Cube Test: Axis Sweep":"Red plane rises floor to ceiling, green moves left to right as the crowd sees it, blue moves from the crowd face to the back.",
 "Cube: Plane Sweep":"A glowing plane passes through the cube with a trail. Direction: rise, right, back, diagonal or tumbling.",
 "Cube: Plane Sweep (tumbling, two planes)":"Same effect with the tumbling direction, bounce and two planes moving in opposite directions.",
 "Cube: Root Lightning":"Strikes grow out of a corner along the edges, branches arrive late or not at all, the network flashes, then fades into a breathing root glow.",
 "Cube: Corner Pulse":"On every beat a spherical shell expands from a corner through the cube. Speed slider is BPM, or the tapped BPM from the control page.",
 "Cube: Interference":"Two or three wave sources drift inside the cube; their waves add into moving bands.",
 "Cube: Noise Field":"Slow 3D noise flowing upward through the cube.",
 "Cube: BPM Strobe":"Each beat flashes one group of edges: verticals, top, bottom, front, back, left, right, all.",
}
tpl=open("preview.tpl.html").read()
out=tpl.replace("%%DATA%%",z).replace("%%IDX%%",json.dumps(idx)).replace("%%GEO%%",json.dumps(geo)).replace("%%NOTES%%",json.dumps(notes))
open("cube-effects-preview.html","w").write(out); print(len(out))
