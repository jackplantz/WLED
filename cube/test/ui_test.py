# AI-generated UI test for cube/cube.htm (Claude). Run from the repo root after `python3 cube/build_www.py` with `python3 cube/test/mockwled.py cube 8765 &`.
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":1440,"height":900})
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://127.0.0.1:8765/cube.htm?ctl=1");pg.wait_for_timeout(3000)
    print("info:",pg.inner_text("#info"),"| 3d:",pg.evaluate("!!window.THREE"))
    pg.click('[data-fx="9"]');pg.wait_for_timeout(300)
    k=pg.locator('.knob').nth(1);bb=k.bounding_box()
    pg.mouse.move(bb['x']+30,bb['y']+30);pg.mouse.down();pg.mouse.move(bb['x']+30,bb['y']-10,steps=5);pg.mouse.up();pg.wait_for_timeout(200)
    print("knob after drag:",k.get_attribute('aria-valuenow'))
    pg.click('#opts .opt >> nth=0');pg.wait_for_timeout(200)
    for _ in range(4): pg.click('#bpmBox');pg.wait_for_timeout(500)
    print("bpm:",pg.inner_text('#bpmVal'))
    # tap edges across the stage
    st=pg.locator('#stage').bounding_box();hit=None
    for fx in range(20,80,3):
        pg.mouse.click(st['x']+st['width']*fx/100,st['y']+st['height']*0.45);pg.wait_for_timeout(50)
        t=pg.inner_text('#hint')
        if t.lower().startswith('edge'):hit=t;break
    print("tap:",hit)
    pg.click('[data-tab="test"]');pg.click('[data-test="wires"]');pg.wait_for_timeout(800);pg.screenshot(path="/tmp/m_wires.png")
    pg.click('[data-test="walk"]');pg.wait_for_timeout(300);print("walk:",pg.inner_text('#testInfo'))
    pg.click('#tEnd');pg.wait_for_timeout(300)
    pg.click('[data-tab="test"]');pg.click('#wEditBtn');pg.click('.adv summary');pg.fill('#order','213456');pg.click('[data-tab="layout"]');pg.click('#laySend');pg.wait_for_timeout(300);print("layout:",pg.inner_text('#layMsg'))
    pg.click('[data-tab="presets"]');pg.wait_for_timeout(300);print("presets:",pg.locator('#psList button').count())
    pg.click('#psList button >> nth=0')
    pg.click('[data-tab="effects"]');pg.wait_for_timeout(300);print("pal options:",pg.locator('#pal option').count());pg.screenshot(path="/tmp/m_effects.png")
    pg.fill('#srch','noise');pg.wait_for_timeout(300);print("visible tiles:",pg.evaluate("[...document.querySelectorAll('.tile')].filter(t=>t.offsetParent).length"))
    print("errors:",errs)
    m=b.new_page(viewport={"width":390,"height":844});m.goto("http://127.0.0.1:8765/cube.htm?ctl=1");m.wait_for_timeout(2500)
    m.screenshot(path="/tmp/m_phone.png",full_page=True);print("phone width:",m.evaluate("document.documentElement.scrollWidth"))
    b.close()
posts=[l.strip() for l in open("posts.log")]
print(len(posts),"posts")
for l in posts: print(" ",l[:150])
