import json, sys, re, os
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
HASCUBE = sys.argv[1]=="cube" if len(sys.argv)>1 else True
src=open("usermods/cube_fx/cube_fx.cpp").read()
cube_meta=re.findall(r'PROGMEM = "(Cube[^"]*)"',src)
effects=["Solid","Blink"]+[m.split("@")[0] for m in cube_meta] if HASCUBE else ["Solid","Blink","Rainbow"]
fxdata=["","" ]+cube_meta if HASCUBE else ["","",""]
state={"on":True,"bri":120,"seg":[{"id":0,"start":0,"stop":516,"fx":1,"sx":100,"ix":50},{"id":1,"start":516,"stop":1032,"fx":1}]}
if HASCUBE: state["cube"]={"v":1,"ledsPerWire":172,"ledsPerEdge":43,"cornerGap":0,"up":4,"front":2,"order":"123456","reversed":"000000","bpm":0,"ok":True}
LOG=open("posts.log","w")
FILES={}  # files uploaded via POST /upload (palettes, show.json)
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _j(self,obj):
        b=json.dumps(obj).encode(); self.send_response(200); self.send_header("Content-Type","application/json"); self.send_header("Access-Control-Allow-Origin","*"); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        p=self.path
        if p.split("?")[0] in FILES:
            b=FILES[p.split("?")[0]]; self.send_response(200); self.send_header("Content-Type","application/json"); self.send_header("Access-Control-Allow-Origin","*"); self.end_headers(); self.wfile.write(b); return
        fp="cube/www/upload"+p.split("?")[0]
        ct={".htm":"text/html",".js":"application/javascript",".woff":"font/woff"}
        for path,enc in ((fp,None),(fp+".gz","gzip")):
            if p!="/" and os.path.isfile(path):
                b=open(path,"rb").read(); self.send_response(200)
                self.send_header("Content-Type",next((v for k,v in ct.items() if fp.endswith(k)),"application/octet-stream"))
                if enc: self.send_header("Content-Encoding",enc)
                self.end_headers(); self.wfile.write(b); return
        if p=="/json": return self._j({"state":state,"info":{"ver":"16.0.0","name":"Cube","release":"Dig-Octa-32-8L","leds":{"count":1032},"cpalcount":sum(1 for k in FILES if k.startswith("/palette")),"cpalmax":129},"effects":effects,"palettes":["Default","Party"]})
        if p=="/json/state": return self._j(state)
        if p=="/json/info": return self._j({"ver":"16.0.0","release":"Dig-Octa-32-8L","leds":{"count":1032},"cpalcount":sum(1 for k in FILES if k.startswith("/palette")),"cpalmax":129})
        if p=="/json/fxdata": return self._j(fxdata)
        if p=="/json/palettes": return self._j(["Default","Party","Ocean"])
        if p=="/presets.json": return self._j({"0":{},"1":{"n":"Roots"},"2":{"n":"Chill"}})
        self.send_response(404); self.end_headers()
    def do_OPTIONS(self):
        self.send_response(200); self.send_header("Access-Control-Allow-Origin","*"); self.send_header("Access-Control-Allow-Headers","*"); self.end_headers()
    def do_POST(self):
        n=int(self.headers.get("Content-Length",0)); raw=self.rfile.read(n)
        if self.path=="/upload":
            m=re.search(rb'filename="([^"]+)"\r\n(?:[^\r\n]*\r\n)*\r\n(.*?)\r\n--',raw,re.S)
            if m: FILES[m.group(1).decode()]=m.group(2); LOG.write("UPLOAD "+m.group(1).decode()+" "+m.group(2).decode()[:120]+"\n"); LOG.flush()
            self.send_response(200); self.send_header("Access-Control-Allow-Origin","*"); self.end_headers(); self.wfile.write(b"File Uploaded!"); return
        body=raw.decode()
        LOG.write(body+"\n"); LOG.flush(); self._j({"success":True})
ThreadingHTTPServer(("127.0.0.1",int(sys.argv[2]) if len(sys.argv)>2 else 8765),H).serve_forever()
