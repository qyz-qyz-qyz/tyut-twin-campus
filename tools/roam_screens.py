"""Review the live campus, the walk camera and environmental controls."""
from check_views import *
from urllib.parse import quote
def capture(w,h,shot,suffix):
    with sync_playwright() as p:
        b=browser(p)
        page=openp(b,w,h)
        page.emulate_media(reduced_motion="reduce")
        page.goto(URL+'?campus=mx&view='+quote(shot),wait_until='domcontentloaded')
        loaded(page)
        pic(page,suffix+'-start')
        if not page.locator('#stage.live').count():return
        page.locator('#walk').click()
        page.wait_for_selector('#walk-hud')
        pic(page,suffix+'-walk')
        page.keyboard.down('w')
        page.wait_for_timeout(1000)
        page.keyboard.up('w')
        pic(page,suffix+'-moved')
        page.locator('#environment').click()
        page.locator('[data-climate=rain]').click()
        page.locator('[data-minute="1275"]').click()
        pic(page,suffix+'-rain')
        page.locator('[data-climate=snow]').click()
        page.locator('[data-minute="735"]').click()
        page.locator('[data-close=settings]').click()
        pic(page,suffix+'-snow')
        page.locator('#eyes').click()
        pic(page,suffix+'-eyes')
        page.locator('#leave').click()
        page.locator('#map-button').click()
        pic(page,suffix+'-map')
        page.close()
        b.close()
if __name__=='__main__':
    capture(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4])
