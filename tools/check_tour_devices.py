"""Exercise the tour on phones and desktops, verifying the actual rendered scene."""
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from urllib.request import urlopen
from http.server import ThreadingHTTPServer
from threading import Thread
import argparse
import json

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from serve import Assets, ROOT

out = ROOT / 'output' / '导览校核' / 'devices'
out.mkdir(exist_ok=True, parents=True)


def check(browser, base, device, site):
    width, height = {'phone': (390, 844), 'desktop': (1440, 900), 'compact': (360, 740), 'landscape': (844, 390)}[device]
    touch = device != 'desktop'
    key, total, zone = ('library', 6, 4) if site == 'mx' else ('oldlib', 4, 7)
    label = f'{device}-{site}'
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch,
                            has_touch=touch, device_scale_factor=1, reduced_motion='reduce')
    page.set_default_timeout(45000)
    errors = []
    report = dict(viewport=[width, height], campus=site, raw=[], pixels={}, issues=errors)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('response', lambda r: errors.append([r.status, r.url]) if r.status >= 400 else None)
    loc = page.locator

    def press(selector):
        item = loc(selector) if isinstance(selector, str) else selector
        item.tap() if touch else item.click()

    def view(tag):
        page.screenshot(path=out / (label + '-' + tag + '.png'))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), tag

    def pixels(tag):
        # Read only the scene. Remove edge overlays from the measurement.
        box = loc('#scene').bounding_box()
        area = dict(x=box['x'] + box['width'] * .18, y=box['y'] + box['height'] * .26,
                    width=box['width'] * .6, height=box['height'] * .37)
        image = Image.open(BytesIO(page.screenshot(clip=area))).convert('RGB').resize((192, 112))
        a = np.asarray(image, dtype='float32')
        std = float(a.std(axis=(0, 1)).mean())
        report['pixels'][tag] = round(std, 2)
        assert std > 3, (tag, std)
        return a

    try:
        print(label, 'launch', flush=True)
        page.goto(base + '?campus=' + site, wait_until='domcontentloaded', timeout=150000)
        page.wait_for_selector('#stage.live', timeout=150000)
        page.wait_for_selector('#loading', state='hidden', timeout=150000)
        page.wait_for_timeout(750)
        view('start')
        a = pixels('start')
        loc('#search').fill('图书馆')
        press('[data-place="' + key + '"]')
        press('#enter-room')
        page.wait_for_selector('#stage.inside')
        page.wait_for_selector('#floor-switch')
        page.wait_for_timeout(420)
        view('inside')
        b = pixels('inside')
        change = float(np.mean(np.abs(b-a)))
        assert change > 8, change
        report['entrance_change'] = round(change, 2)
        print(label, 'inside', change, flush=True)
        press('#floor-switch')
        guide = loc('#library-guide[open]')
        guide.wait_for()
        assert loc('.library-floor').count() == total
        for level in [total, 3]:
            press(loc('.library-floor').nth(level-1))
            page.wait_for_function("n=>document.querySelector('#library-title').innerText.includes(n+'F')",arg=level)
            assert parse_qs(urlsplit(page.url).query)['floor'] == [str(level)]
            assert guide.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        assert loc('.library-zone').count() >= zone
        assert loc('#library-source').get_attribute('href').startswith('https://lib.tyut.edu.cn/')
        report['destination'] = loc('.library-zone').nth(zone-1).inner_text()
        view('plan')
        press(loc('.library-zone').nth(zone-1))
        guide.wait_for(state='hidden')
        page.wait_for_timeout(450)
        view('arrival')
        c = pixels('arrival')
        report['floor_change'] = round(float(np.mean(np.abs(c-b))), 2)
        assert report['floor_change'] > 5
        press('#floor-switch')
        press('#library-compare')
        page.wait_for_function("()=>['before','after'].every(id=>document.getElementById(id).naturalWidth===2048)")
        assert loc('#comparison-list button').count() == total
        view('compare')
        for name in ('clay', 'color'):
            url = loc('#raw-'+name).evaluate('a => a.href')
            with urlopen(url, timeout=20) as r:
                im = Image.open(BytesIO(r.read()))
                assert im.size == (3840, 2160)
                im.verify()
            report['raw'].append(urlsplit(url).path)
        assert len(set(report['raw'])) == 2
        item = loc('#splitter')
        box = item.bounding_box()
        last = item.input_value()
        if touch:
            page.touchscreen.tap(box['x']+box['width']*.75, box['y']+box['height']*.5)
        else:
            item.press('End')
        assert last != item.input_value(), ('slider', box)
        press(loc('#comparison-list button').first)
        press('#comparison-locate')
        page.wait_for_function("()=>document.querySelector('#area-name').innerText.includes('1F')")
        press('#outside')
        page.wait_for_selector('#stage.inside', state='detached')
        press('#leave')
        page.wait_for_selector('#walk-hud', state='hidden')
        view('outside')
        assert not errors, errors
        report['passed'] = True
        print(label, 'ok', report['destination'], flush=True)
    except Exception as error:
        report['failure'] = str(error)
        page.screenshot(path=out / (label + '-fail.png'))
        print(label, 'FAILED', error, flush=True)
        raise
    finally:
        (out / (label + '.json')).write_text(json.dumps(report, ensure_ascii=False, indent=2), 'utf8')
        page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--device', nargs='+', default=['phone', 'desktop'])
    parser.add_argument('--campus', nargs='+', default=['mx', 'yx'])
    args = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', 0), Assets) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel='chrome', headless=True, args=['--enable-unsafe-swiftshader'])
        try:
            for device in args.device:
                for site in args.campus:
                    check(browser, f'http://127.0.0.1:{server.server_port}/web/', device, site)
        finally:
            browser.close()
            server.shutdown()
