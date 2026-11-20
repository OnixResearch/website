import sys
from playwright.sync_api import sync_playwright
url=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    for name,(w,h,s) in {"desktop":(1440,900,"dark"),"mobile":(390,844,"dark"),"desktop-light":(1440,900,"light"),"mobile-light":(390,844,"light")}.items():
        pg=b.new_page(viewport={"width":w,"height":h},color_scheme=s)
        pg.goto(url,wait_until="networkidle"); pg.wait_for_timeout(600)
        print(name,pg.evaluate("[document.documentElement.scrollWidth,document.documentElement.scrollHeight,getComputedStyle(document.querySelector('h1')).fontFamily.slice(0,20),document.fonts.check('300 20px Oswald')]"))
        pg.screenshot(path=f"/workspace/onixresearch-site/shots/{name}.png",full_page=True)
    b.close()
