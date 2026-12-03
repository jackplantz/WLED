#!/usr/bin/env python3
"""Assemble the CUBE³ ENGINE manual: sections + diagrams + links -> manual.html (self-contained) -> manual.pdf"""
import base64, glob, json, os, re, sys, html
D = os.path.dirname(os.path.abspath(__file__))
UP = '/home/claude/wled/cube/www/upload/'
def b64(p, mime): return f"data:{mime};base64," + base64.b64encode(open(p, 'rb').read()).decode()

secs = sorted(glob.glob(os.path.join(D, 'sec', '*.html')))
body = ''.join(open(f).read() for f in secs)

# renumber section numbers in order (cover has none)
n = [2]
def renum(m):
    s = f'<span class="sn">{n[0]:02d}</span>'; n[0] += 1; return s
body = re.sub(r'<span class="sn">\d+</span>', renum, body)

# contents
toc = []
for m in re.finditer(r'<section class="sec[^"]*" id="s-([a-z-]+)">\s*(?:<div class="welcome-top">)?.*?(?:<span class="sn[^"]*">(\d+|<svg.*?</svg>)</span><h1>(.*?)</h1>|<p class="big">(.*?)</p>)', body, re.S):
    num = m.group(2) or '01'; title = m.group(3) or m.group(4)
    toc.append(f'<div><span class="n">{num}</span><span class="t">{title}</span></div>')
body = body.replace('<!--TOC-->', ''.join(toc))

# diagrams
def dg(m):
    name = m.group(2); p = os.path.join(D, 'dg', name + '.svg')
    if not os.path.exists(p): return m.group(0)
    svg = open(p).read(); svg = re.sub(r'<\?xml[^>]*>', '', svg)
    return m.group(1) + svg
body = re.sub(r'(<figure class="[^"]*dg[^"]*" data-dg="([a-z-]+)">)', dg, body)

# links
L = json.load(open(os.path.join(D, 'links.json'))) if os.path.exists(os.path.join(D, 'links.json')) else {}
def links(m):
    items = L.get(m.group(1), [])
    if not items: return ''
    return '<ul>' + ''.join(f'<li><a href="{html.escape(x["url"])}">{html.escape(x["title"])}</a><span>{html.escape(x.get("note",""))}</span></li>' for x in items) + '</ul>'
body = re.sub(r'<!--LINKS:([a-z-]+)-->', links, body)
body = re.sub(r'<div class="links"><h3>further</h3></div>', '', body)

# images inline
def img(m):
    p = os.path.join(D, m.group(1))
    return f'src="{b64(p, "image/jpeg" if p.endswith(".jpg") else "image/png")}"' if os.path.exists(p) else m.group(0)
body = re.sub(r'src="(img/[^"]+)"', img, body)

fonts = (f"@font-face{{font-family:Jura;src:url({b64(UP+'jura.woff','font/woff')}) format('woff');font-weight:100 400}}"
         f"@font-face{{font-family:Tomorrow;src:url({b64(UP+'tmrw.woff','font/woff')}) format('woff');font-weight:100 400}}"
         f"@font-face{{font-family:GeistMono;src:url({b64(UP+'gmono.woff','font/woff')}) format('woff');font-weight:100 400}}"
         f"@font-face{{font-family:'IM Fell';src:url({b64(os.path.join(D,'fonts/IMFeENit28P.ttf'),'font/ttf')}) format('truetype')}}"
         f"@font-face{{font-family:'DM Sans';src:url({b64('/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf','font/ttf')}) format('truetype');font-weight:100 1000}}")
css = open(os.path.join(D, 'manual.css')).read()
page = f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CUBE³ ENGINE · Manual</title><style>{fonts}{css}</style></head><body>{body}</body></html>'
open(os.path.join(D, 'CUBE_3Engine_Manual.html'), 'w').write(page)
print('html', len(page)//1024, 'KB')

if '--pdf' in sys.argv:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.goto('file://' + os.path.join(D, 'CUBE_3Engine_Manual.html')); pg.wait_for_timeout(1500)
        pg.pdf(path=os.path.join(D, 'CUBE_3Engine_Manual.pdf'), prefer_css_page_size=True, print_background=True)
        b.close()
    print('pdf ok')
