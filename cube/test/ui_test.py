from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg=b.new_page(viewport={"width":1280,"height":860})
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://127.0.0.1:8765/cube.htm");pg.wait_for_timeout(1500)
    print("status:",pg.inner_text("#status"))
    pg.click('[data-test="wires"]');pg.wait_for_timeout(600)
    pg.screenshot(path="/tmp/ui_wires.png")
    pg.click('[data-test="starts"]');pg.wait_for_timeout(300)
    pg.click('[data-test="edge"]');pg.wait_for_timeout(200)
    # tap near the middle of an edge: find via page projection
    pt=pg.evaluate("""()=>{const r=document.getElementById('fig').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}""")
    # click around to hit an edge: scan a grid until selection text changes
    hit=None
    for fx in range(10,90,4):
        x=pt[0]+pt[2]*fx/100; y=pt[1]+pt[3]*0.5
        pg.mouse.click(x,y); pg.wait_for_timeout(60)
        t=pg.inner_text("#sel")
        if t.startswith("Edge"): hit=t;break
    print("tap:",hit, "| info:",pg.inner_text("#testInfo"))
    pg.screenshot(path="/tmp/ui_edge.png")
    pg.click('[data-tab="fx"]');pg.wait_for_timeout(200)
    print("fx buttons:",pg.locator("#fxList button").count(), pg.inner_text("#fxList")[:200].replace("\n"," | "))
    pg.click('#fxList button >> nth=4');pg.wait_for_timeout(200)
    print("labels:",pg.inner_text("#lsx").split("\n")[0],"/",pg.inner_text("#lix").split("\n")[0],"/",pg.inner_text("#lc1").split("\n")[0],"/",pg.inner_text("#lo1"))
    for _ in range(5): pg.click("#tap"); pg.wait_for_timeout(470)
    print("bpm:",pg.inner_text("#bpmInfo"))
    pg.screenshot(path="/tmp/ui_fx.png")
    pg.click('[data-tab="layout"]');pg.fill("#order","213456");pg.click("#laySend");pg.wait_for_timeout(300)
    print("layout:",pg.inner_text("#layMsg"))
    pg.click('[data-tab="test"]');pg.click("#tEnd");pg.wait_for_timeout(400)
    m=b.new_page(viewport={"width":390,"height":844});m.goto("http://127.0.0.1:8765/cube.htm");m.wait_for_timeout(1200)
    m.screenshot(path="/tmp/ui_phone.png");print("phone overflow:",m.evaluate("document.documentElement.scrollWidth"))
    print("errors:",errs)
    b.close()
posts=[l.strip() for l in open("posts.log")]
print(len(posts),"posts")
for l in posts:
    print(" ",l[:170])
