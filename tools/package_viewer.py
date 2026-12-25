"""Build and test a self-contained set of local site resources, excluding the source footage."""
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.request import urlopen,Request
from urllib.parse import quote
from importlib.util import spec_from_file_location,module_from_spec
import json,hashlib
from check_views import browser,openp,loaded,ROOT,OUT,sync_playwright
import os
OUTPUT=Path(os.environ.get('TYUT_ARCHIVES',ROOT/'output'))/'太原理工大学双校区·离线浏览版.zip'
def build():
    names=['打开校园.cmd','tools/serve.py','assets/type/mashanzheng.ttf','assets/type/mashanzheng-OFL.txt',
           'web/index.html','web/app.js','web/app.css','web/catalog.js','web/renderer.js','web/plan.js',
           'web/roam.css','web/student.js','web/walk.js','web/atmosphere.js',
           'web/ride.js','web/senses.js','web/chase.js','web/traffic.js','web/routes.js',
           'web/shuttle.js','web/shuttle_trip.js',
           'web/interior.js','web/rooms.json','web/views/rooms.json',
           'web/vendor/three.module.js','web/vendor/three.core.js','web/vendor/lucide.min.js',
           'web/field/manifest.json','web/views/seal.png']
    for code,prefix in [('mx','明向'),('yx','迎西')]:
        names.extend(['generated/'+code+ext for ext in ['.bin.gz','.json','-ao.webp','-nav.bin.gz']])
        index='web/views/'+code+'.json'
        names.append(index)
        for view in json.loads((ROOT/index).read_text('utf8')):
            names.extend('web/views/'+view[k] for k in ('thumb','color','clay'))
            names.extend('渲染/'+prefix+'·'+view['label']+suffix+'.png' for suffix in ('','·白模'))
    rooms=json.loads((ROOT/'web/views/rooms.json').read_text('utf8'))
    assert len(rooms)==5
    for view in rooms:
        names.extend('web/views/'+view[k] for k in ('thumb','color','clay'))
        names.extend('渲染/室内示意/'+view['label']+suffix+'.png' for suffix in ('','·白模'))
    names.extend(['web/libraries.js','generated/libraries/index.json','web/views/libraries.json'])
    floors=json.loads((ROOT/'generated/libraries/index.json').read_text('utf8'))
    library_views=json.loads((ROOT/'web/views/libraries.json').read_text('utf8'))
    assert len(library_views)==10
    for code,levels in [('mx',6),('yx',4)]:
        assert len(floors[code])==levels
        for floor in floors[code]:
            names.append('generated/libraries/'+floor['file'])
            view=next(v for v in library_views if v['site']==code and v['level']==floor['number'])
            assert view['label']==floor['plate']
            names.extend('web/views/'+view[k] for k in ('thumb','color','clay'))
            names.extend('渲染/室内示意/'+view['label']+suffix+'.png' for suffix in ('','·白模'))
    names.append('web/views/cars.json')
    cars=json.loads((ROOT/'web/views/cars.json').read_text('utf8'))
    assert len(cars)==3
    for view in cars:
        names.extend('web/views/'+view[k] for k in ('thumb','color','clay'))
        names.extend('渲染/小白龙/'+view['label']+suffix+'.png' for suffix in ('','·白模'))
    frames=json.loads((ROOT/'web/field/manifest.json').read_text('utf8'))
    names.extend('web/field/'+p['file'] for p in frames['assets'])
    with ZipFile(OUTPUT,'w') as z:
        for name in sorted(set(names)):
            p=ROOT/name
            z.write(p,name,compress_type=ZIP_DEFLATED if p.suffix in ('.js','.json','.ttf','.html','.css') else ZIP_STORED)
        z.writestr('使用说明.txt',(ROOT/'docs/漫游说明.txt').read_text('utf8')+
          '\n\n更新说明\n明向馆开放六层、迎西馆开放四层。搜索图书馆，点进入即可从楼层导览切换楼层、点选分区。'
          '渲染对照包含每层同机位的白模和材质，可查看 4K 原图。\n平面轮廓与分区参考学校馆藏布局，家具及高度为示意。'
          '地标与道路按图估算，乘车线路与气象为模拟，不能用作施工、实时出行或紧急疏散依据。\n')
    return names
def test(names):
    result={'size':OUTPUT.stat().st_size,'assets':len(names)}
    with OUTPUT.open('rb') as f:result['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
    with TemporaryDirectory(prefix='tyut-view-') as tmp, ZipFile(OUTPUT) as z:
        assert z.testzip() is None
        manifest=json.loads((ROOT/'output/4k-manifest.json').read_text('utf8'))
        assert set(manifest)=={k for k in z.namelist() if k.startswith('渲染/') and k.endswith('.png')}
        for name,record in manifest.items():
            with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==record['sha256'],name
        result['verified_4K']=len(manifest)
        assert not any(name.startswith('实地补拍/') or name.lower().endswith(('.mp4','.mov','.blend','.telemetry.json')) for name in z.namelist())
        z.extractall(tmp)
        spec=spec_from_file_location('offline',Path(tmp)/'tools/serve.py')
        m=module_from_spec(spec);spec.loader.exec_module(m)
        with m.ThreadingHTTPServer(('127.0.0.1',0),m.Assets) as server:
            url=f'http://127.0.0.1:{server.server_port}/'
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                for name in names:
                    if name.endswith(('.cmd','.py','.txt')):continue
                    with urlopen(Request(url+quote(name),method='HEAD'),timeout=6) as r:assert r.status==200,name
                with sync_playwright() as p:
                    b=browser(p)
                    page=openp(b,1440,900)
                    page.set_default_timeout(120000)
                    issues=[]
                    page.on('pageerror',lambda exc:issues.append(str(exc)))
                    page.on('response',lambda resp:issues.append(resp.url) if resp.status>=400 else None)
                    page.emulate_media(reduced_motion='reduce')
                    page.goto(url+'web/',wait_until='domcontentloaded')
                    loaded(page)
                    for site in ['mx','yx']:
                        if site=='yx':
                            page.locator('#campus-tab-yx').click();page.wait_for_selector('#loading',state='hidden')
                        assert page.locator('#stage.live').is_visible()
                        page.locator('[data-view="正投影"]').click()
                        page.wait_for_timeout(980)
                        page.screenshot(path=OUT/('pack-'+site+'.png'))
                        result[site]=page.locator('.preset-chip').count()
                        page.locator('#compare-button').click()
                        assert page.locator('#comparison-list button').count()==result[site]
                        page.keyboard.press('Escape')
                        page.locator('#walk').click()
                        page.wait_for_selector('#walk-hud',state='visible')
                        page.locator('#eyes').click()
                        assert page.locator('#eyes').get_attribute('aria-pressed')=='true'
                        page.locator('#environment').click()
                        page.locator('[data-climate="snow"]').click()
                        page.locator('#reset-weather').click()
                        page.locator('[data-close="settings"]').click()
                        page.locator('#ride').click()
                        assert page.locator('#ride').get_attribute('aria-pressed')=='true'
                        page.locator('#ride').click()
                        page.locator('#explore').click()
                        key='hall' if site=='mx' else 'machine'
                        page.locator('[data-place="'+key+'"]').click()
                        page.locator('#interact').click()
                        page.wait_for_selector('#stage.inside')
                        page.locator('#compare-button').click()
                        result[site+'-interiors']=page.locator('#comparison-list button').count()
                        assert result[site+'-interiors']==(5 if site=='mx' else 4)
                        page.locator('#comparison-locate').click()
                        page.locator('#outside').click()
                        page.locator('#leave').click()
                        result[site+'-walk']=True
                        if site=='mx':
                            page.locator('#bus-button').click()
                            page.wait_for_function("()=>Array.from(document.querySelectorAll('.bus-picker img')).every(i=>i.naturalWidth===384)")
                            page.locator('#train-stop').click()
                        else:
                            page.locator('#search').fill('小白龙')
                            page.locator('[data-bus="train"]').click()
                        page.wait_for_selector('#stage.passenger')
                        page.locator('#compare-button').click()
                        assert page.locator('#comparison-list button').count()==3
                        page.locator('#comparison-locate').click()
                        page.locator('#interact').click()
                        assert '下车' in page.locator('#interact').inner_text()
                        page.locator('#leave').click()
                        result[site+'-shuttle']=True
                        key='library' if site=='mx' else 'oldlib'
                        total=6 if site=='mx' else 4
                        page.locator('#search').fill('图书馆')
                        page.locator(f'[data-place="{key}"]').click()
                        page.locator('#enter-room').click()
                        page.wait_for_selector('#stage.inside')
                        page.locator('#floor-switch').click()
                        page.wait_for_selector('#library-guide[open]')
                        assert page.locator('.library-floor').count()==total
                        page.locator('.library-floor').last.click()
                        page.wait_for_function("n=>document.querySelector('#library-title').innerText.includes(n+'F')",arg=total)
                        page.locator('#library-compare').click()
                        assert page.locator('#comparison-list button').count()==total
                        page.wait_for_function("()=>['before','after'].every(id=>document.getElementById(id).naturalWidth===2048)")
                        page.locator('#comparison-list button').first.click()
                        page.locator('#comparison-locate').click()
                        page.wait_for_function("()=>document.querySelector('#area-name').innerText.includes('1F')")
                        page.locator('#outside').click()
                        page.locator('#leave').click()
                        result[site+'-library']=total
                    page.locator('#field-button').click()
                    result['field']=page.locator('#field-grid button').count()
                    assert result['field']==len(json.loads((Path(tmp)/'web/field/manifest.json').read_text('utf8'))['assets'])>=36
                    b.close()
                    assert not issues,issues
            finally:server.shutdown()
    (OUTPUT.parent/'离线包核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(result)
if __name__=='__main__':test(build())
