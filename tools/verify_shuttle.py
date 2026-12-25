"""Open both Xiaobailong variants, board them and verify that the ride moves."""
from verify_site import *
import math
def check(b,w,h,kind):
    page=openp(b,w,h)
    page.set_default_timeout(125000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
    def inject(route):
        raw=route.fetch()
        route.fulfill(response=raw,body=raw.text()+'\nwindow.inspectCampus=()=>engine;')
    page.route('**/app.js',inject)
    def state():
        return page.evaluate("""()=>{
          const e=inspectCampus(),w=e.walk,t=w.trip
          return {p:w.pos,aboard:t.aboard,wait:t.stopped,kind:t.bus?.model?.name,active:t.active,visible:t.bus?.model?.visible,camera:e.camera.position.toArray(),speed:t.velocity}
        }""")
    key='shuttle-'+str(w)+'-'+kind
    def click(s):page.locator('#'+s).click()
    try:
        page.goto(URL+'?campus=mx&view=东门大道&start='+kind,wait_until='domcontentloaded')
        page.wait_for_selector('#stage.passenger')
        page.wait_for_selector('#interact')
        page.wait_for_function('()=>inspectCampus().walk.trip.bus?.model?.visible')
        print(key,state(),flush=True)
        assert ('火车头' if kind=='shuttle' else '圆头') in state()['kind']
        def gap():
            return page.evaluate("""()=>{
              const w=inspectCampus().walk,car=w.trip.bus
              const other=w.traffic.buses.find(a=>a!==car&&a.route===car.route)
              const n=car.route.length
              const dist=((car.d-other.d)%n+n)%n
              return Math.min(dist,n-dist)
            }""")
        assert gap()>8.89
        pic(page,key)
        click('compare-button')
        page.wait_for_selector('#comparison[open]')
        assert page.locator('#comparison-list button').count()==3
        assert page.locator('#comp-label').inner_text()==('火车头款' if kind=='shuttle' else '圆头款')
        page.wait_for_function("()=>['before','after'].every(id=>document.getElementById(id).naturalWidth===2048)")
        assert '小白龙/' in page.locator('#raw-clay').get_attribute('href')
        pic(page,key+'-compare')
        page.keyboard.press('Escape')
        page.keyboard.press('m')
        page.wait_for_selector('#map-panel[open]')
        assert page.locator('#route-key').is_visible()
        assert page.evaluate("""()=>{
            const c=document.querySelector('#minimap-expanded')
            const p=c.getContext('2d').getImageData(0,0,c.width,c.height).data
            let blue=0
            for(let i=0;i<p.length;i+=4)if(p[i]===49&&p[i+1]===62&&p[i+2]===170)blue++
            return blue
        }""")>12
        pic(page,key+'-map')
        page.keyboard.press('Escape')
        assert gap()>8.89
        before=image(page)
        click('interact')
        initial=state()
        assert initial['aboard']
        page.wait_for_function('()=>inspectCampus().walk.trip.velocity>=2.7')
        page.wait_for_timeout(860)
        moved=state()
        pic(page,key+'-on')
        print('moved',math.dist(moved['p'],initial['p']),delta(before,image(page)),moved,flush=True)
        assert math.dist(moved['p'],initial['p'])>1.2 and delta(before,image(page))>3
        assert gap()>8.89
        click('eyes')
        pic(page,key+'-eyes')
        click('interact')
        page.wait_for_selector('#stage.passenger',state='detached')
        assert not state()['active'] and not state()['aboard']
        click('hail')
        page.wait_for_function('()=>inspectCampus().walk.trip.stopped===true')
        assert state()['wait']
        page.keyboard.press('e')
        assert state()['aboard']
        page.keyboard.press('Escape')
        assert not state()['active']
        click('bus-button')
        page.wait_for_selector('#bus-stop[open]')
        page.wait_for_function("()=>Array.from(document.querySelectorAll('.bus-picker img')).every(i=>i.naturalWidth===384)")
        pic(page,key+'-pick')
        click('bus-pairs')
        assert page.locator('#comp-label').inner_text()=='车队'
        page.keyboard.press('Escape')
        click('bus-button')
        click('round-stop')
        page.wait_for_function("()=>inspectCampus().walk.trip.bus?.model?.visible")
        assert '圆头' in state()['kind']
        assert not errors,errors
        print('PASS',key,flush=True)
    except Exception:
        print(errors,flush=True)
        pic(page,key+'-error')
        raise
    finally:page.close()
if __name__=='__main__':
    with sync_playwright() as p:
        b=browser(p)
        for w,h,k in [(1440,900,'shuttle'),(390,844,'minibus'),(390,844,'shuttle')]:check(b,w,h,k)
        b.close()
