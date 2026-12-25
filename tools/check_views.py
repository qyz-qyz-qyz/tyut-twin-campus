"""Local browser smoke test. Capture the online canvas separately from the fallback photo."""
from pathlib import Path
import json,sys,os,time
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat
ROOT=Path(__file__).resolve().parents[1]
import os
OUT=Path(os.environ.get('TYUT_TEST_OUT',ROOT/'output'/'playwright'))
URL=os.environ.get('TYUT_URL','http://127.0.0.1:8765/web/')
OUT.mkdir(exist_ok=True,parents=True)
def pic(page,name):
    page.wait_for_timeout(460)
    page.screenshot(path=OUT/(name+'.png'),timeout=45000)
    with Image.open(OUT/(name+'.png')) as img:
        thumb=img.copy()
        thumb.thumbnail((1320,850))
        thumb.convert('RGB').save(OUT/(name+'.jpg'),quality=92)
        print(name,img.size,'stdev',ImageStat.Stat(img.convert('L')).stddev[0])

def browser(p,soft=False):
    args=['--disable-background-timer-throttling','--enable-unsafe-swiftshader','--disable-backgrounding-occluded-windows']
    if soft:args+=['--use-angle=swiftshader']
    return p.chromium.launch(headless=True,args=args)

def openp(b,w,h):
    page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1,has_touch=w<900,is_mobile=w<700)
    page.set_default_timeout(45000)
    page.on('pageerror',lambda e:print('ERROR',str(e),e.stack))
    page.on('console',lambda m:print(m.type,m.text[:520]) if m.type in ('warning','error') else None)
    page.on('response',lambda r:print('RESOURCE',r.status,r.url) if r.status>=400 else None)
    return page

def loaded(page):
    page.wait_for_selector('#stage.live, #stage.offline',state='attached',timeout=75000)
    print(page.locator('#stage').get_attribute('class'),page.locator('#scene-name').inner_text(),page.locator('.map-pin:visible').all_text_contents(),page.evaluate("() => Array.from(document.images).filter(x=>x.src && !x.naturalWidth&&x.loading!=='lazy').map(x=>x.src)"))
if __name__=='__main__':
    with sync_playwright() as p:
        b=browser(p,'--soft' in sys.argv)
        page=openp(b,1440,900)
        page.goto(URL,wait_until='domcontentloaded')
        loaded(page)
        pic(page,'mx-desktop')
        page.locator('#compare-button').click()
        pic(page,'mx-comparison')
        page.keyboard.press('Escape')
        page.locator('#field-button').click()
        pic(page,'mx-field')
        page.keyboard.press('Escape')
        page.locator('#campus-tab-yx').click()
        page.wait_for_selector('#loading',state='hidden')
        loaded(page)
        pic(page,'yx-desktop')
        page.close()
        page=openp(b,390,844)
        page.goto(URL,wait_until='domcontentloaded')
        loaded(page)
        pic(page,'mx-phone')
        b.close()
