"""Exercise the shipped campus renderer with real keyboard, pointer and touch input."""
from verify_site import *
from urllib.parse import quote
from statistics import median
import math
from collections import defaultdict

def suite(b,mobile=False,smoke=False):
    w,h=(390,844) if mobile else (1440,900)
    page=openp(b,w,h)
    page.set_default_timeout(90000)
    page.emulate_media(reduced_motion='reduce')
    tag='roam-phone' if mobile else 'roam'
    report={'viewport':[w,h],'checks':{},'errors':[]}
    def log():
        (OUT/(tag+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
    def ok(condition,name,record):
        print('PASS' if condition else 'FAIL',name,record,flush=True)
        if not condition:report['errors'].append(name)
        report['checks'][name]=record;log()
    def eventerror(msg):
        if msg.type=='error':report['errors'].append(msg.text[:450]);log()
    page.on('console',eventerror)
    page.on('pageerror',lambda err:report['errors'].append(str(err)))
    # Attach only to this isolated browser test. The published application has no global debug interface.
    def instrument(route):
        raw=route.fetch()
        route.fulfill(response=raw,body=raw.text()+'\nwindow.inspectCampus=()=>engine;')
    page.route('**/app.js',instrument)
    def click(selector):page.locator(selector).click()
    def wait():
        page.wait_for_selector('#stage.live',state='attached',timeout=120000)
        page.wait_for_selector('#loading',state='hidden')
    def state():
        return page.evaluate("""()=>{
          const e=inspectCampus(),a=e.walk;
          return {active:a.active,pos:a.pos||null,speed:a.velocity||0,driver:e.driver(),
                  bearing:a.yaw,first:a.first,time:e.climate.hour,weather:e.climate.kind,
                  triangles:e.renderer.info.render.triangles,calls:e.renderer.info.render.calls,
                  avatar:a.avatar.visible,rendered:e.renderer.info.render.frame,cam:e.camera.position.toArray()}
        }""")
    def waitframe():
        page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))')
    def runkey(key,duration):
        start=state()
        t=time.perf_counter()
        page.keyboard.down(key)
        page.wait_for_timeout(duration)
        page.keyboard.up(key)
        page.wait_for_function("()=>inspectCampus().walk.velocity<.015",timeout=35000)
        stop=state()
        elapsed=time.perf_counter()-t
        return {'meters':round(math.dist(start['pos'],stop['pos']),3),'elapsed':round(elapsed,2),
                'frames':stop['rendered']-start['rendered'],'position':stop['pos']}
    try:
        preset='眀向庙' if mobile else '东门大道'
        page.goto(URL+'?campus=mx&view='+quote(preset),wait_until='domcontentloaded')
        loaded(page)
        wait()
        click('#walk')
        page.wait_for_selector('#walk-hud')
        waitframe()
        initial=state()
        ok(initial['active'] and initial['avatar'] and initial['cam'][2]>1,'third person',initial)
        pic(page,tag+'-day')
        before=image(page)
        if mobile:
            r=page.locator('#stick').bounding_box()
            x,y=r['x']+r['width']/2,r['y']+r['height']/2
            ptr=page.context.new_cdp_session(page)
            for typ,dy in [('touchStart',0),('touchMove',-38)]:
                ptr.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':x,'y':y+dy}]})
            page.wait_for_timeout(1480)
            ptr.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            ptr.detach()
            page.wait_for_function("()=>inspectCampus().walk.velocity<.015")
            stop=state()
            ok(stop['pos'][1]>initial['pos'][1]+.18,'touch displacement',stop['pos'])
        else:
            step=runkey('w',1750)
            ok(step['meters']>.19,'keyboard movement',step)
            click('#sprint')
            step=runkey('w',1750)
            ok(step['meters']>.3,'running',step)
            click('#sprint')
        after=image(page)
        ok(delta(before,after)>.35,'motion pixel delta',delta(before,after))
        page.mouse.move(w*.53,h*.45);page.mouse.down()
        page.mouse.move(w*.74,h*.42,steps=3);page.mouse.up()
        waitframe()
        ok(abs(state()['bearing']-initial['bearing'])>.08,'look',state()['bearing'])
        click('#eyes');waitframe()
        fp=state()
        ok(fp['first'] and not fp['avatar'],'first person',fp)
        pic(page,tag+'-eyes')
        page.keyboard.press('v');waitframe()
        ok(not state()['first'],'V shortcut',state()['first'])
        if smoke:return report
        click('#environment')
        click('[data-minute="735"]')
        climate=[]
        for kind in ['clear','cloudy','fog','rain','snow']:
            click('[data-climate="'+kind+'"]')
            if kind=='rain':click('[data-minute="1275"]')
            if kind=='snow':click('[data-minute="735"]')
            click('[data-close="settings"]')
            waitframe()
            pic(page,tag+'-'+kind)
            current=image(page)
            val=state()
            assert val['weather']==kind
            if climate:ok(delta(current,climate[-1])>1.5,kind+' pixel delta',delta(current,climate[-1]))
            climate.append(current)
            click('#environment')
        for key,timecode in [('Home','00:00'),('End','23:59')]:
            page.locator('#day-slider').focus()
            page.keyboard.press(key)
            val=state()
            ok(page.locator('#day-value').inner_text()==timecode,timecode,val['time'])
        click('#reset-weather');click('[data-close="settings"]')
        click('#map-button')
        r=page.locator('#minimap-expanded').bounding_box()
        ok(r['x']>=0 and r['x']+r['width']<=w+1,'map bounds',r)
        pic(page,tag+'-plan')
        click('#plan-in');click('#plan-in')
        pic(page,tag+'-plan-zoom')
        page.mouse.move(r['x']+r['width']*.54,r['y']+r['height']*.47);page.mouse.down()
        page.mouse.move(r['x']+r['width']*.69,r['y']+r['height']*.56,steps=5);page.mouse.up()
        ok(visible(page,'#map-panel'),'pan keeps map open',True)
        click('#plan-fit')
        page.mouse.click(r['x']+r['width']*.5,r['y']+r['height']*.5)
        waitframe()
        ok(not visible(page,'#map-panel') and math.dist(initial['pos'],state()['pos'])>50,'relocate',state()['pos'])
        for alias in ['明向庙','眀向楼','明向楼','眀向庙','行思楼']:
            page.locator('#search').fill(alias)
            text=page.locator('#tag-list button b').first.inner_text()
            ok(text==('行思楼' if alias=='行思楼' else '眀向庙'),'alias '+alias,text)
            page.locator('#search').press('Enter')
        waitframe()
        pic(page,tag+'-xingsi')
        click('#campus-tab-yx')
        wait();page.wait_for_selector('#walk-hud')
        waitframe()
        ok(state()['active'] and 'yx' in page.url,'change campus while walking',state())
        pic(page,tag+'-yingxi')
        page.keyboard.press('Escape')
        ok(not state()['active'] and not visible(page,'#walk-hud'),'exit',state()['active'])
        click('#campus-tab-mx')
        wait()
        click('[data-view="行思楼"]')
        pic(page,tag+'-xingsi-aerial')
        if not mobile:
            click('[data-view="西区宿舍"]');pic(page,tag+'-dorm-aerial')
            click('[data-view="西门环岛"]');pic(page,tag+'-roundabout')
        log()
    except Exception as e:
        traceback.print_exc()
        report['errors'].append(str(e))
    finally:
        log()
        page.close()
    print('ISSUES',report['errors'],flush=True)
    return report
if __name__=='__main__':
    with sync_playwright() as p:
        b=browser(p)
        results=[suite(b,phone,'--smoke' in sys.argv) for phone in ([True] if '--mobile' in sys.argv else [False] if '--desktop' in sys.argv else [False,True])]
        b.close()
        sys.exit(int(any(r['errors'] for r in results)))
