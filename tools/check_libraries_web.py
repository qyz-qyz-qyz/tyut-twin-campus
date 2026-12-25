"""Exercise the official-plan-based two-campus library views without touching the foreground browser."""
from pathlib import Path
import sys,json,threading
from urllib.parse import quote
from http.server import ThreadingHTTPServer
sys.path.insert(0,str(Path('.').resolve()))
from serve import Assets
from playwright.sync_api import sync_playwright
out=Path('output/导览校核')
issues=[]
server=ThreadingHTTPServer(('127.0.0.1',0),Assets)
threading.Thread(target=server.serve_forever,daemon=True).start()
def exercise(p,code,name,levels):
    page=p.chromium.launch(headless=True,channel='chrome',args=['--enable-unsafe-swiftshader','--disable-gpu-sandbox']).new_page(viewport={'width':1440,'height':960},device_scale_factor=1)
    page.on('pageerror',lambda e:issues.append(name+': '+str(e)))
    page.on('console',lambda m:issues.append(name+': '+m.text[:180]) if m.type=='error' else None)
    original=page.route
    def inspect(route):
        response=route.fetch()
        route.fulfill(response=response,body=response.text()+'\nwindow.inspectCampus=()=>engine;')
    page.route('**/app.js',inspect)
    url=f'http://127.0.0.1:{server.server_port}/web/?campus={code}&room='+('library' if code=='mx' else 'oldlib')
    page.goto(url,wait_until='domcontentloaded',timeout=180000)
    page.wait_for_selector('#stage.inside',timeout=180000)
    page.wait_for_function("()=>window.inspectCampus()?.walk.room?.library",timeout=30000)
    page.wait_for_timeout(800)
    def state():return page.evaluate("()=>{const w=inspectCampus().walk;return {floor:w.room.q.number,title:w.room.q.plate,loc:w.pos,room:w.room.title,blocks:w.room.q.blocks.length,actions:w.room.q.actions.length,errors:[]}}")
    q=state()
    assert q['floor']==(2 if code=='mx' else 1),q
    page.screenshot(path=out/(name+'-inside.png'))
    page.locator('#floor-switch').click()
    page.wait_for_selector('#library-guide[open]')
    assert page.locator('#library-floors .library-floor').count()==levels
    page.screenshot(path=out/(name+'-guide.png'))
    for n in ([1,3,6] if code=='mx' else [2,4]):
        page.locator('#library-floors .library-floor').nth(n-1).click()
        page.wait_for_function(f"()=>inspectCampus().walk.room?.q.number==={n}",timeout=45000)
        page.wait_for_timeout(340)
        st=state()
        assert st['floor']==n and not issues,(st,issues)
        page.screenshot(path=out/(name+f'-{n}f.png'))
    for _ in range(35):
        page.keyboard.down('w');page.wait_for_timeout(36)
    page.keyboard.up('w');page.wait_for_timeout(240)
    page.wait_for_timeout(300)
    st=state()
    assert st['floor']==(6 if code=='mx' else 4),st
    page.keyboard.press('Escape')
    page.wait_for_timeout(150)
    assert not page.locator('#library-guide').get_attribute('open'), 'dialog did not close'
    print(name,json.dumps(q,ensure_ascii=False),flush=True)
    return page.context.browser
with sync_playwright() as p:
    b=exercise(p,'mx','mx-library',6); b.close()
    b=exercise(p,'yx','yx-library',4); b.close()
server.shutdown();server.server_close()
if issues:raise SystemExit(json.dumps(issues,ensure_ascii=False))

