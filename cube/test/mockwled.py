import json, sys, re, os
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
HASCUBE = sys.argv[1]=="cube" if len(sys.argv)>1 else True
src=open("usermods/cube_fx/cube_fx.cpp").read()
cube_meta=re.findall(r'PROGMEM = "(Cube[^"]*)"',src)
effects=["Solid","Blink"]+[m.split("@")[0] for m in cube_meta]+["Cube Script %d"%k for k in range(1,9)] if HASCUBE else ["Solid","Blink","Rainbow"]
fxdata=["","" ]+cube_meta+[""]*8 if HASCUBE else ["","",""]
state={"on":True,"bri":120,"seg":[{"id":0,"start":0,"stop":516,"fx":1,"sx":100,"ix":50},{"id":1,"start":516,"stop":1032,"fx":1,"frz":True}]}   # segment 1 starts frozen: the page must unfreeze it on connect
if HASCUBE: state["cube"]={"v":1,"ledsPerWire":172,"ledsPerEdge":43,"cornerGap":0,"up":4,"front":2,"order":"123456","reversed":"000000","bpm":0,"ok":True}
LOG=open("posts.log","w")
DLOG=open("posts_dev.log","w")   # the same posts tagged with the device (control lock test)
FILES={}  # files uploaded via POST /upload (palettes, show.json)
# control lock (firmware Dec 5): the "device" is the Host header here (localhost:8765 vs 127.0.0.1:8765 = two devices)
CTL={"ip":"","cid":""}; PIN="1234"; LOCK=os.environ.get("MOCK_LOCK","1")=="1"
def cpal_count():   # palette files uploaded here, plus the preinstalled library in cube/www/upload with MOCK_PREINSTALL=1
    names={k for k in FILES if k.startswith("/palette")}
    if os.environ.get("MOCK_PREINSTALL")=="1": names|={"/"+f for f in os.listdir("cube/www/upload") if f.startswith("palette")}
    return len(names)
def ctl_state(): return {"on":LOCK,"cid":CTL["cid"],"ip":CTL["ip"],"pin":True,"ref":0}
def gate(dev,body):
    if not LOCK: return True
    cl=(body.get("cube") or {}).get("claim") if isinstance(body,dict) else None
    if cl is not None:
        if cl.get("release"):
            if dev==CTL["ip"]: CTL.update(ip="",cid="")
        elif not CTL["ip"] or dev==CTL["ip"] or str(cl.get("pin",""))==PIN: CTL.update(ip=dev,cid=str(cl.get("cid","")))
    return not CTL["ip"] or dev==CTL["ip"]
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
        if p=="/json": return self._j({"state":dict(state,cube=dict(state.get("cube",{}),ctl=ctl_state())) if HASCUBE else state,"info":{"ver":"16.0.0","name":"Cube","release":"Dig-Octa-32-8L","leds":{"count":1032},"cpalcount":cpal_count(),"cpalmax":129},"effects":effects,"palettes":["Default","Party"]})
        if p=="/json/state": return self._j(dict(state,cube=dict(state.get("cube",{}),ctl=ctl_state())) if HASCUBE else state)
        if p.startswith("/edit?func=list"):
            return self._j([{"name":k.lstrip("/"),"type":"file","size":len(v)} for k,v in FILES.items()])
        if p.startswith("/edit?func=delete"):
            import urllib.parse as up; q=up.parse_qs(p.split("?",1)[1]); FILES.pop(q.get("path",[""])[0],None); return self._j({"ok":True})
        if p=="/json/info":
            def slot(path):
                b=FILES.get(path)
                if not b: return {"file":False,"ok":False,"name":"","err":"not loaded","pc":0,"us":0}
                return {"file":True,"ok":b[:4]==b"CVM1","name":b[8:32].split(b"\0")[0].decode(errors="replace"),"err":"ok","pc":0,"us":4200}
            return self._j({"ver":"16.0.0","release":"Dig-Octa-32-8L","leds":{"count":1032},"cpalcount":cpal_count(),"cpalmax":129,"fs":{"u":300,"t":983},"cubevm":{"v":1,"slots":[slot("/script%d.cvm"%(i+1)) for i in range(8)]+[slot("/touch.cvm")]}})
        if p=="/json/fxdata": return self._j(fxdata)
        if p=="/json/palettes": return self._j(["Default","Party","Ocean"])
        if p=="/presets.json": return self._j({"0":{},"1":{"n":"Roots"},"2":{"n":"Chill"}})
        self.send_response(404); self.end_headers()
    def do_OPTIONS(self):
        self.send_response(200); self.send_header("Access-Control-Allow-Origin","*"); self.send_header("Access-Control-Allow-Headers","*"); self.end_headers()
    def do_POST(self):
        n=int(self.headers.get("Content-Length",0)); raw=self.rfile.read(n)
        dev=self.headers.get("Host","")
        if self.path=="/upload" and not gate(dev,{}):
            self.send_response(403); self.send_header("Access-Control-Allow-Origin","*"); self.end_headers(); return
        if self.path=="/upload":
            m=re.search(rb'filename="([^"]+)"\r\n(?:[^\r\n]*\r\n)*\r\n(.*?)\r\n--',raw,re.S)
            if m: FILES[m.group(1).decode()]=m.group(2); LOG.write("UPLOAD "+m.group(1).decode()+" "+m.group(2)[:120].decode(errors="replace")+"\n"); LOG.flush()
            self.send_response(200); self.send_header("Access-Control-Allow-Origin","*"); self.end_headers(); self.wfile.write(b"File Uploaded!"); return
        body=raw.decode()
        try: bj=json.loads(body)
        except Exception: bj={}
        if HASCUBE and not gate(dev,bj):
            DLOG.write("DENIED "+dev+" "+body+"\n"); DLOG.flush()
            self.send_response(403); self.send_header("Access-Control-Allow-Origin","*"); self.end_headers(); return
        LOG.write(body+"\n"); LOG.flush(); DLOG.write(dev+" "+body+"\n"); DLOG.flush()
        if isinstance(bj,dict) and bj.get("v"): return self._j(dict(state,cube=dict(state.get("cube",{}),ctl=ctl_state())))
        self._j({"success":True})
ThreadingHTTPServer(("127.0.0.1",int(sys.argv[2]) if len(sys.argv)>2 else 8765),H).serve_forever()
