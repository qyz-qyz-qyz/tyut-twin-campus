"""Browser acceptance for the local twin, including offline/partial state tests."""
from check_views import *
from io import BytesIO
from PIL import ImageChops
from datetime import datetime
import traceback
sizes=[(1440,900),(1920,1080),(1280,720),(768,1024),(390,844),(360,740)]
def passed(message):
    return {'status':'pass','evidence':message}
def image(page):
    page.wait_for_timeout(640)
    a=Image.open(BytesIO(page.screenshot(timeout=40000))).convert('RGB')
    w,h=a.size
    return a.crop((int(w*.29),int(h*.32),int(w*.72),int(h*.65))).resize((320,183))
def delta(one,two):return round(ImageStat.Stat(ImageChops.difference(one,two).convert('L')).mean[0],3)
def visible(page,id):return page.locator(id).is_visible()
def check(page):
    return page.evaluate("""()=>{
      const all=s=>Array.from(document.querySelectorAll(s))
      const rect=e=>e.getBoundingClientRect()
      const overlap=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>2 && Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>2
      const errors=[]
      const tools=all('.top-left,#mode-panel,#tools,#map-mini,#views,.map-pin:not([hidden]),.brand,#tabs,.actions')
        .filter(x=>x.getClientRects().length)
      for(let i=0;i<tools.length;i++){
        const t=tools[i],a=rect(t)
        if(a.x<-1||a.y<-1||a.right>innerWidth+1||a.bottom>innerHeight+1)errors.push('bounds '+(t.id||t.innerText))
        for(const e of tools.slice(0,i))if(overlap(a,rect(e)))errors.push('overlap '+[t.id||t.innerText,e.id||e.innerText].join('/'))
      }
      const broken=all('img').filter(x=>x.src&&x.loading!=='lazy'&&x.complete&&!x.naturalWidth)
      const unlabeled=all('button').filter(e=>!e.title&&!e.textContent.trim()&&!e.getAttribute('aria-label'))
      return {errors,broken:broken.map(e=>e.src),unlabeled:unlabeled.map(e=>e.id),overflow:document.body.scrollWidth>innerWidth,
              pins:all('.map-pin:not([hidden])').map(e=>e.innerText),canvas:[scene.width,scene.height],visible:parseFloat(getComputedStyle(scene).opacity)}
    }""")
def shot(page,label):
    p=OUT/(label+'.png')
    page.wait_for_timeout(570);page.screenshot(path=p)
    return p
def run(b):
    report={'contract':'双校区三维导览、实拍资料与同机位白模对照，见 docs/设计与验收.md','targetViewports':[],'renderedEvidence':[],
            'date':datetime.now().isoformat(timespec='seconds'),'contentStates':{'permission':{'status':'not-applicable','reason':'本地只读查看，无账户授权或定位请求。'}},'interactions':{},'errors':[]}
    def record():
        (OUT/'acceptance.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    def verify(ok,why):
        if not ok:report['errors'].append(why);print('FAIL',why,flush=True)
    try:
        for w,h in sizes:
            key=f'{w}x{h}';report['targetViewports'].append(key)
            page=openp(b,w,h)
            page.emulate_media(reduced_motion='reduce')
            page.on('pageerror',lambda exc:verify(False,key+' '+str(exc)))
            t0=time.perf_counter()
            if w==1440:
                page.route('**/mx.bin.gz',lambda route:(time.sleep(.45),route.continue_())[-1])
            page.goto(URL,wait_until='domcontentloaded')
            if w==1440:
                page.wait_for_selector('#loading',state='visible')
                shot(page,'during-load')
                report['contentStates']['loading']=passed('受控延迟模型包，during-load.png 记录本机渲染预览和进度状态。')
            loaded(page)
            t=round(time.perf_counter()-t0,2)
            info=check(page)
            verify(not info['errors'] and not info['broken'] and not info['overflow'] and not info['unlabeled'],key+' '+str(info))
            verify(info['visible']==1 and visible(page,'#stage.live'),key+' no live render')
            home=shot(page,key)
            a=image(page);std=round(ImageStat.Stat(a.convert('L')).stddev[0],2)
            verify(std>9,key+' blank canvas')
            if w in (390,360):
                session=page.context.new_cdp_session(page)
                x,y=w*.5,h*.52
                for typ,dx in [('touchStart',0),('touchMove',77),('touchEnd',77)]:
                    session.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':x+dx,'y':y}] if typ!='touchEnd' else []})
                session.detach()
            else:
                page.mouse.move(w*.45,h*.45);page.mouse.down();page.mouse.move(w*.58,h*.48,steps=3);page.mouse.up()
            c=image(page);d=delta(a,c)
            verify(d>3,key+' orbit not moving '+str(d))
            print('PIXELS',key,t,std,d,flush=True)
            report['renderedEvidence'].append({'viewport':key,'artifact':home.name,'observation':f'主画面亮度标准差 {std}，拖动前后中心像素平均差 {d}，{len(info["pins"])} 个可见标签。','seconds_to_live':t,'layout':info})
            record()
            page.locator('#home').click()
            if w==1440:
                def click(key):page.locator(key).click()
                def checkMode(key,expected=True):
                    verify(page.locator(key).get_attribute('aria-pressed')==str(expected).lower(),key+' state')
                click('#clay');checkMode('#clay');gray=image(page);shot(page,'clay-scene')
                colorfulness=round(ImageStat.Stat(gray.convert('HSV').getchannel('S')).mean[0],2)
                report['interactions']['clayMeanSaturation']=colorfulness
                verify(colorfulness<25,'white clay includes color: '+str(colorfulness))
                report['interactions']['clayDelta']=delta(a,gray);verify(delta(a,gray)>8,'no clay change')
                click('#material');click('#pin-button');checkMode('#pin-button',False)
                verify(not visible(page,'#marker-layer'),'label toggle')
                click('#pin-button');click('#layers')
                for k in ['water','ground','trees','build']:
                    selector='[data-layer="'+k+'"]'
                    click(selector);checkMode(selector,False)
                    if k=='build':
                        noBuild=image(page);report['interactions']['hideBuildings']=delta(a,noBuild);verify(delta(a,noBuild)>5,'buildings visible after hide')
                    click(selector);checkMode(selector)
                page.locator('#day-slider').focus();page.keyboard.press('End')
                verify(page.locator('#day-value').inner_text()=='23:59','time slider')
                night=image(page);report['interactions']['nightDelta']=delta(a,night)
                verify(delta(a,night)>10,'night too bright');shot(page,'night')
                page.locator('#day-slider').evaluate("el=>{el.value=930;el.dispatchEvent(new Event('input'))}")
                click('#layers')
                click('#zoom-in');zoom=image(page);verify(delta(a,zoom)>3,'zoom in')
                click('#zoom-out');click('#north');verify(delta(a,image(page))>5,'north')
                for view,key in [('正投影','mx-top'),('全景','mx-all')]:
                    click('[data-view="'+view+'"]')
                    shot(page,key)
                    verify(delta(a,image(page))>4,key+' unchanged')
                click('#home');verify(delta(a,image(page))<2.5,'perspective reset')
                click('#explore')
                verify(page.locator('#tag-list button').count()>=27,'places')
                page.locator('#search').fill('不存在的地点')
                verify(visible(page,'.empty'),'empty')
                shot(page,'empty');report['contentStates']['empty']=passed('empty.png 记录搜索零匹配和清除按钮。')
                page.locator('#search').fill('明向楼');page.locator('#search').press('Enter')
                verify(visible(page,'#detail') and page.locator('#detail-name').inner_text()=='眀向庙','enter detail')
                shot(page,'mingxiang-gate')
                click('#detail-field')
                verify(visible(page,'#field-dialog') and '0218' in page.locator('#field-time').inner_text(),'field detail')
                click('#enlarge');shot(page,'field-detail');click('#enlarge')
                click('#field-locate');verify('view=' in page.url,'field camera')
                click('#compare-button');page.locator('#splitter').focus();page.keyboard.press('ArrowRight')
                verify(page.locator('#splitter').input_value()=='41','split keyboard')
                page.locator('#comparison-list button').filter(has_text='西岸重檐亭').click();click('#comparison-locate')
                verify('重檐亭' in page.locator('#scene-name').inner_text(),'compare locate')
                click('#home');click('#map-mini');shot(page,'plan')
                verify(visible(page,'#minimap-expanded'),'map')
                m=page.locator('#minimap-expanded').bounding_box()
                page.mouse.click(m['x']+m['width']*.49,m['y']+m['height']*.49)
                verify(not visible(page,'#map-panel'),'map locate')
                click('#campus-tab-yx');page.wait_for_selector('#loading',state='hidden')
                loaded(page);shot(page,'yingxi-1440')
                verify('yx' in page.url and '迎西' in page.locator('#search').get_attribute('placeholder'),'campus switch')
                for view,key in [('正投影','yx-top'),('全景','yx-all')]:
                    click('[data-view="'+view+'"]')
                    shot(page,key)
                    verify(ImageStat.Stat(image(page).convert('L')).stddev[0]>8,key+' blank')
                click('[data-view="机械馆"]');shot(page,'machine')
                click('#help-button');verify(visible(page,'#guide'),'sources');page.keyboard.press('Escape')
                click('#campus-tab-mx');page.wait_for_selector('#loading',state='hidden')
                verify(visible(page,'#stage.live'),'reload first campus')
                report['interactions']['campuses']=['mx','yx','mx']
                report['accessibility']=passed('用旧名搜索可定位眀向庙，分屏滑块可用方向键，Escape 关闭资料窗。六个视口检查按钮名称，启用减弱动态。')
            if w in (768,390,360):
                page.locator('#field-button').click();shot(page,key+'-field');page.keyboard.press('Escape')
                page.locator('#compare-button').click();shot(page,key+'-split');page.keyboard.press('Escape')
                page.locator('#layers').click();shot(page,key+'-layers')
                page.locator('[data-close="settings"]').click()
                page.locator('#search').fill('游廊');page.locator('#tag-list button').first.click()
                verify(visible(page,'#detail'),'mobile search')
                shot(page,key+'-gallery')
            page.close()
        for tag in ['error','partial']:
            page=openp(b,1280,720)
            if tag=='error':
                page.add_init_script("const original=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(n,...args){return n.startsWith('webgl')?null:original.call(this,n,...args)}")
            else:
                page.route('**/field/mx-0218-0604.jpg',lambda r:r.abort())
            page.goto(URL,wait_until='domcontentloaded');loaded(page)
            if tag=='error':
                verify(visible(page,'#fallback'),'fallback');shot(page,'fallback')
                page.locator('#map-button').click();verify(visible(page,'#map-panel'),'fallback map')
                report['contentStates']['error']=passed('禁用 WebGL 时 fallback.png 保留渲染预览与重试入口，展开地图可用。')
            else:
                page.locator('#field-button').click();page.wait_for_selector('#field-photo',state='hidden')
                verify(visible(page,'#field-title') and visible(page,'#field-locate'),'missing photo text')
                shot(page,'missing-field')
                page.locator('#field-grid button').first.click()
                page.wait_for_selector('#field-photo',state='visible')
                report['contentStates']['partial']=passed('拦截单张湖岸实拍后文字与机位仍可用，另一张照片可载入。')
            page.close()
        if not report['errors']:
            report['responsive']=passed('六个视口均无页面横向溢出、主要控件越界或地标标签相互覆盖，手机触控和桌面拖动均引起中心画面变化。')
            report['contentStates']['success']=passed('双校区切换，日照、图层、白模、地图、实拍与渲染机位验证通过。')
    except Exception as exc:
        report['errors'].append(str(exc));traceback.print_exc()
    finally:
        record()
    print('ISSUES',report['errors'],flush=True)
    return len(report['errors'])
if __name__=='__main__':
    with sync_playwright() as p:
        b=browser(p)
        errors=run(b);b.close()
        sys.exit(int(bool(errors)))
