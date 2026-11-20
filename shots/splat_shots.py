import time
from playwright.sync_api import sync_playwright
import sys
U=sys.argv[1] if len(sys.argv)>1 else "https://onixresearch.com"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def mk(w,h,scheme='dark',rm='no-preference'):
        return b.new_page(viewport={'width':w,'height':h},color_scheme=scheme,reduced_motion=rm)
    errs=[]
    for (w,h,name,sch,rm) in [(1440,900,'desktop','dark','no-preference'),(1280,800,'desktop-1280','dark','no-preference'),(390,844,'mobile','dark','no-preference'),(1440,900,'desktop-light','light','no-preference'),(390,844,'mobile-light','light','no-preference'),(1440,900,'splat-reduced','dark','reduce')]:
        pg=mk(w,h,sch,rm); pg.on('pageerror',lambda e: errs.append(str(e)))
        pg.goto(U,wait_until='networkidle'); pg.wait_for_timeout(800)
        sh=pg.evaluate('[document.documentElement.scrollHeight,innerHeight,document.documentElement.scrollWidth,innerWidth]')
        print(name,sh,pg.evaluate("document.querySelector('.door').classList.contains('splat-on')"))
        pg.screenshot(path=f'shots/{name}.png')
        if name=='desktop':
            el=pg.query_selector('.door'); 
            for n,t in [(1,0),(2,8000),(3,14000)]:
                pg.wait_for_timeout(t if n==1 else 7000 if n==2 else 6000)
                el.screenshot(path=f'shots/splat-frame-{n}.png')
            # timing
            print('render ms',pg.evaluate("(()=>{const c=document.querySelector('canvas.splat');return c.width+'x'+c.height})()"))
        if name=='desktop-1280': pass
        pg.close()
    print('errs',errs); b.close()
