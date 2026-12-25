import {sites,names,FACTS,fallbackCams,citations,citation} from './catalog.js'
import {plan,placePins,radar} from './plan.js'
import {CampusAudio,capture} from './senses.js'
import {Interior,doors,entrance,getRooms} from './interior.js'
import {libraryIndex,libraryFloor,drawLibraryPlan,isLibrary} from './libraries.js'
const audio=new CampusAudio()
const $=id=>document.getElementById(id)
const $$=s=>[...document.querySelectorAll(s)]
const show=(id,on=true)=>$(id).hidden=!on
const txt=(id,value)=>$(id).textContent=value
const attr=(el,key,value)=>el.setAttribute('aria-'+key,String(value))
const pressed=(id,value)=>attr($(id),'pressed',value)
const icon=k=>'<i data-lucide="'+k+'"></i>'
const icons=()=>window.lucide?.createIcons()
const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const json=async url=>{const r=await fetch(url);if(!r.ok)throw Error(url);return r.json()}
const narrow=()=>innerWidth<=700
const motion=()=>matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth'
const btn=(root,content,click,cls='')=>{
  const b=document.createElement('button');b.type='button';b.className=cls;b.innerHTML=content;b.onclick=click;$(root).append(b);return b
}
const num=n=>String(n).padStart(2,'0')
function toast(msg){
  txt('toast',msg);show('toast');clearTimeout(toast.timer);toast.timer=setTimeout(()=>show('toast',false),2300)
}
function local(path){return './views/'+path}
function picture(el,url){
  const fallback=el.parentElement.querySelector(':scope > .unavailable')
  if(fallback)fallback.hidden=true
  el.onerror=()=>{el.hidden=true;if(fallback)fallback.hidden=false};el.onload=()=>{el.hidden=false;if(fallback)fallback.hidden=true}
  if(url){el.src=url;el.hidden=false}else{el.hidden=true;el.removeAttribute('src')}
}
const qs=new URLSearchParams(location.search)
let code='',site=null,views=[],order=[],shot='',active='',engine=null,loading=false,pins=[],index=0,offline=false
let field={assets:[]},currentField=null,currentPair=null,pickMap=null,mode='color',showLabels=true,lastMini=0
let switchId=0,weather='clear',walkPending=false
let roomViews=[],carViews=[],libraryViews=[]
const climates=[['clear','sun','晴'],['cloudy','cloudy','多云'],['rain','cloud-rain','雨'],['snow','snowflake','雪'],['fog','cloud-fog','雾']]
const aliases={mxgate:'眀向庙 明向庙 明向楼 眀向楼 小南庄 门楼北面',east:'东门大道 东门主入口',xingdorm:'西区宿舍 明泽苑',xingmian:'行勉楼 行勉',circle:'南门环岛',clock:'钟塔'}
const walking=()=>!!engine?.walk.active
function url(){
  const url=new URL(location.href)
  url.searchParams.delete('start');url.searchParams.delete('room');url.searchParams.delete('floor')
  url.searchParams.set('campus',code)
  if(shot===sites[code].first)url.searchParams.delete('view');else url.searchParams.set('view',shot)
  if(walking()){
    url.searchParams.set('start',engine.walk.trip.active?(engine.walk.trip.bus.train?'shuttle':'minibus'):engine.walk.ride.active?'ride':'walk')
    if(engine.walk.room)url.searchParams.set('room',engine.walk.room.k)
    if(engine.walk.room?.library)url.searchParams.set('floor',engine.walk.room.q.number)
  }
  history.replaceState(null,'',url)
}
const pan={zoom:1,x:0,y:0}
function map(){
  if(!site)return
  if(walking())radar($('radar-canvas'),engine.walk)
  else plan($('minimap'),site,order,active,engine?.orbit,false)
  if($('map-panel').open){
    show('route-key',!!engine?.walk.trip.bus)
    const init=engine?.walk.room?.initial
    const position=init?{x:init.pos[0],y:init.pos[1],a:-init.yaw-Math.PI/2}:engine?.orbit
    pickMap=plan($('minimap-expanded'),site,order,active,position,true,walking(),pan,engine?.walk.trip.bus?.route)
    $('plan-in').disabled=pan.zoom>=7
    $('plan-out').disabled=pan.zoom<=1
  }
}
function cam(label){
  const rec=site.cameras[label]
  if(!rec)return site.cameras[sites[code].first]
  return rec
}
function markers(){
  if(!engine||!site||engine.code!==code||offline)return
  $('north').querySelector('i').style.setProperty('--angle',(Math.PI/2+engine.orbit.a)+'rad')
  if(!showLabels||walking())return
  const stage=$('stage').getBoundingClientRect()
  const blocked=['search-block','mode-panel','tools','settings','map-mini','views','detail']
  const boxes=blocked.map(id=>{
    const {x,y,width,height}=$(id).getBoundingClientRect()
    return {x,y:y-stage.y,width,height}
  })
  placePins(pins,active,engine,boxes)
  $('north').querySelector('i').style.setProperty('--angle',(Math.PI/2+engine.orbit.a)+'rad')
}
function changed(e){
  if(e.code!==code)return
  markers()
  if(walking())walkState()
  if(performance.now()-lastMini>160||(!e.drag.size&&!e.anim&&!walking())){map();lastMini=performance.now()}
}
function label(k){return names[k]||FACTS[code]?.[k]?.[0]||k}
function viewFor(k){
  if(code==='mx'&&k==='lake'&&site?.cameras['明向湖'])return '明向湖'
  if(code==='mx'&&k==='library'&&site?.cameras['图书馆南广场'])return '图书馆南广场'
  return Object.keys(sites[code].shots).find(s=>sites[code].shots[s]===k&&site.cameras[s])
}
function frames(k){return code==='mx'?field.assets.filter(a=>a.place===k):[]}
function detail(k){
  const key=label(k),info=FACTS[code][k]||[key,'楼群与道路布局参考校方校园导览。','建筑体量为概化模型，具体位置待现场复核。']
  const ref=citation(k),v=views.find(r=>r.label===viewFor(k)),list=frames(k)
  txt('detail-name',key);txt('detail-subtitle',sites[code].name+' · '+(list.length?'实拍核对':'公开资料'))
  txt('detail-label',info[1]);txt('detail-fact',info[2])
  const src=v?local(v.color):list.length?'./field/'+list[0].file:''
  picture($('detail-photo'),src)
  $('detail-photo').alt=key+(v?'渲染图':'现场照片')
  $('citation-link').href=ref[1];$('citation-link').title=ref[0]
  show('detail-field',list.length);show('detail-render',!!v?.clay)
  $('detail-field').onclick=()=>openField(list.find(a=>a.camera===shot)||list[0])
  $('detail-render').onclick=()=>openCompare(v.label)
  show('enter-room',!!doors[code][k]&&!offline)
  $('enter-room').onclick=async()=>{await enterWalk();if(walking())openRoom(k)}
  show('detail');$('detail').scrollTop=0
}
function hideSearch(){
  show('search-results',false);attr($('explore'),'expanded',false);markers()
}
function search(filter=''){
  const q=filter.trim().toLowerCase()
  const matches=order.filter(k=>[label(k),k,FACTS[code][k]?.[0]||'',aliases[k]||'',viewFor(k)||''].join(' ').toLowerCase().includes(q))
  const busMatch=!offline&&q&&['小白龙','校车','小白龙火车头款','摆渡车','圆头款','校园车'].some(t=>t.includes(q))
  txt('campus-title',q?'搜索结果':sites[code].name)
  txt('detail-count',busMatch?'校园交通':matches.length+' 处地标')
  $('tag-list').replaceChildren()
  if(busMatch){
    for(const [model,train] of [['火车头款',true],['圆头款',false]]){
      if(q.includes('圆头')&&train||q.includes('火车')&&!train)continue
      const b=btn('tag-list',icon(train?'tram-front':'bus-front')+'<b>小白龙 · '+model+'</b><small>乘车点</small>',()=>goShuttle(train),'search-result')
      b.dataset.bus=train?'train':'round'
    }
  }
  if(!matches.length&&!busMatch)$('tag-list').innerHTML='<p class="empty">没有匹配的地标</p>'
  for(const k of matches){
    const b=btn('tag-list',icon('map-pin')+'<b>'+esc(label(k))+'</b><small>'+(doors[code][k]?'可进入':frames(k).length?'含实拍':viewFor(k)?'含渲染':'方位')+'</small>',()=>goto(k),'search-result')
    b.dataset.place=k
  }
  show('detail',false);settingsState(false)
  show('search-close',!!filter);show('search-results');attr($('explore'),'expanded',true)
  $('tag-list').scrollTop=0;icons();markers()
}
function clear(){
  $('search').value='';show('search-close',false);hideSearch()
  settingsState(false);show('detail',false)
}
function highlight(){
  const chips=$$('.preset-chip')
  const selected=chips.find(a=>a.dataset.view===shot)
  for(const b of chips)attr(b,'pressed',selected===b)
  txt('scene-name',active?label(active):shot)
  txt('shot-n',selected?num(chips.indexOf(selected)+1)+' / '+num(chips.length):'')
  if(selected){
    const rail=$('preset-list')
    const x=selected.offsetLeft-rail.offsetLeft
    if(x<rail.scrollLeft||x+selected.offsetWidth>rail.scrollLeft+rail.clientWidth)
      rail.scrollTo({left:x-(rail.clientWidth-selected.offsetWidth)/2,behavior:motion()})
  }
}
function choose(name,fast=false){
  if(!site)return
  if(walking())leaveWalk()
  clear()
  active=''
  if(['明向楼','眀向楼','明向庙'].includes(name))name='眀向庙'
  shot=site.cameras[name]?name:sites[code].first
  const preview=views.find(r=>r.label===shot)||views[0]
  if(preview)picture($('poster'),local(preview[mode]||preview.color))
  if(engine?.code===code&&!offline)engine.fly(cam(shot),fast)
  highlight();url();markers();map()
}
function goto(k,view=''){
  if(!site?.places[k])return
  if(walking()){
    if(engine.walk.place(k)){
      active=k;clear();syncWalk();$('scene').focus({preventScroll:true});return
    }
    toast('附近没有可用的落脚点');return
  }
  const prev=view||viewFor(k)
  if(prev)choose(prev)
  else{
    clear()
    const [x,y,h]=site.places[k]
    if(engine&&engine.code===code&&!offline)engine.fly([[x+73,y-96,h+68],[x,y,h*.4],35])
    if(offline){$('map-panel').showModal();map()}
  }
  active=k;highlight();detail(k);markers();map()
}
function createPins(){
  $('marker-layer').replaceChildren()
  pins=order.map(k=>{
    const b=btn('marker-layer','<i></i>'+esc(label(k)),e=>{e.stopPropagation();goto(k)},'map-pin')
    b.dataset.id=k;b.title=label(k);b.hidden=true
    if(['lake','stonebridge','promenade'].includes(k))b.classList.add('water')
    if(/track|field|arena|gym/.test(k))b.classList.add('sport')
    b.pinWidth=label(k).length*14+40
    return b
  })
}
function pick(x,y){
  if(!engine||offline||loading||!$('search-results').hidden)return
  let nearest,dist=51
  for(const k of order){
    const pt=engine.project(site.places[k])
    if(pt){
      const d=Math.hypot(pt[0]-x,pt[1]-y)
      if(d<dist){nearest=k;dist=d}
    }
  }
  if(nearest)goto(nearest)
  else{show('detail',false);active='';markers();highlight();map()}
}
function rail(){
  $('preset-list').replaceChildren()
  for(const v of views){
    const b=btn('preset-list','<img src="'+esc(local(v.thumb))+'" alt=""><span>'+esc(v.label)+'</span>',()=>choose(v.label),'preset-chip')
    b.dataset.view=v.label;b.title=v.label
  }
  $('preset-list').scrollLeft=0
}
function setOffline(error){
  leaveWalk()
  offline=true
  console.warn('暂用本机渲染与地图',String(error))
  $('stage').classList.remove('live');$('stage').classList.add('offline')
  show('fallback');show('loading',false);show('marker-layer',false)
  loading=false
}
async function campus(next,initial=''){
  const id=++switchId
  if(!sites[next])return
  const resumeWalk=walking()
  if(resumeWalk)leaveWalk()
  loading=true;clear()
  const cfg=sites[next]
  $('stage').classList.remove('live')
  show('marker-layer',false);show('loading')
  txt('load-caption','载入'+cfg.name)
  for(const b of $$('[data-code]'))attr(b,'pressed',b.dataset.code===next)
  picture($('poster'),local(next+'-'+cfg.first+'-color.webp'))
  try{
    const [meta,records]=await Promise.all([json('../generated/'+next+'.json'),json('./views/'+next+'.json')])
    if(id!==switchId)return
    code=next;site=meta
    if(!site.cameras)site.cameras=fallbackCams
    order=[...new Set([...cfg.order.split(' '),...Object.keys(site.places)])].filter(k=>k in site.places)
    const labels=Object.keys(cfg.shots)
    views=records.sort((a,b)=>labels.indexOf(a.label)-labels.indexOf(b.label))
    $('search').placeholder='搜索'+cfg.name
    txt('where',cfg.name);txt('map-title',cfg.name+'平面图')
    txt('info-title',cfg.name);txt('info-address',cfg.address+' · '+order.length+' 处地标')
    txt('info-field',code==='mx'?'路网参照东门导览牌及 2026 年 12 月 18 至 19 日的 DJI Osmo Action 5 Pro 巡拍。原片未记录有效 GPS 点，实拍与模型按地标匹配。':'迎西校区依据公开平面图和校园风光影像重建，尚缺实地巡拍。')
    $('field-button').title=next==='mx'?'实拍档案':'明向实拍档案'
    rail();createPins()
    choose(initial||cfg.first,true)
    if(offline){show('loading',false);loading=false;return}
    const {CampusRenderer}=await import('./renderer.js')
    if(id!==switchId)return
    engine??=new CampusRenderer($('scene'),changed,pick)
    const ok=await engine.load(code,site,cam(shot),s=>{if(id===switchId)txt('load-caption',s)})
    if(!ok||id!==switchId)return
    engine.time(Number($('day-slider').value)/60,weather);engine.mode(mode==='clay')
    $('stage').classList.add('live')
    show('loading',false);show('marker-layer',showLabels)
    loading=false;markers();map()
    if(resumeWalk)await enterWalk()
  }catch(e){
    if(id!==switchId)return
    setOffline(e)
    if(!site)toast('本地资源没有载入，请使用项目启动入口')
  }
}
function modal(id){
  engine?.walk.stopMotion()
  audio.mute()
  const d=$(id)
  if(!d.open)d.showModal()
  return d
}
function selectList(id,idx){
  const root=$(id),all=[...root.children]
  all.forEach((b,i)=>attr(b,'pressed',i===idx))
  all[idx]?.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'})
}
function fieldSelect(rec){
  currentField=rec
  txt('field-title',rec.title);txt('field-note',rec.note)
  txt('field-time','DJI '+rec.clip+'  ·  '+rec.source_timecode)
  picture($('field-photo'),'./field/'+rec.file);$('field-photo').alt=rec.title
  show('field-locate',!!rec.camera)
  selectList('field-grid',field.assets.indexOf(rec))
}
function openField(rec){
  if(!field.assets.length){toast('当前没有可用实拍');return}
  const root=$('field-grid')
  if(!root.children.length){
    txt('field-count','明向校区 · 2026.12.18–19 · '+field.assets.length+' 张')
    for(const a of field.assets){
      btn('field-grid','<img loading="lazy" alt="" src="./field/'+esc(a.file)+'"><span><b>'+esc(a.title)+'</b><small>'+esc(a.clip+' · '+a.source_timecode)+'</small></span>',()=>fieldSelect(a))
    }
  }
  modal('field-dialog')
  fieldSelect(rec||field.assets.find(a=>a.camera===shot)||field.assets.find(a=>a.title==='明向大讲堂')||field.assets[0])
}
function compareSelect(rec){
  currentPair=rec
  txt('comp-label',rec.label)
  picture($('before'),local(rec.clay));picture($('after'),local(rec.color))
  const source='../渲染/'+(rec.vehicle?'小白龙/':rec.kind?'室内示意/':sites[code].name.slice(0,2)+'·')+rec.label
  $('raw-clay').href=source+'·白模.png'
  $('raw-color').href=source+'.png'
  selectList('comparison-list',pairsFor(rec).indexOf(rec))
}
function pairsFor(rec){
  if(rec?.vehicle)return carViews
  if(rec?.library)return libraryViews.filter(v=>v.site===code)
  return rec?.kind?roomViews.filter(v=>v.kind!=='hall'||code==='mx'):views.filter(r=>r.clay)
}
function openCompare(label,room=null){
  const pairs=pairsFor(room)
  if(!pairs.length){toast('暂无同机位白模');return}
  $('comparison-list').replaceChildren()
  for(const pair of pairs)btn('comparison-list','<img alt="" loading="lazy" src="'+esc(local(pair.thumb))+'"><span><b>'+esc(pair.label)+'</b><small>白模 · 材质</small></span>',()=>compareSelect(pair))
  txt('compare-title',room?.vehicle?'小白龙 · 渲染对照':room?.library?(code==='mx'?'明向馆':'迎西馆')+' · 楼层对照':room?'室内示意 · 渲染对照':sites[code].name+' · 渲染对照')
  show('comparison-locate',!offline||!room)
  modal('comparison');compareSelect(pairs.find(r=>r.label===label)||pairs[0])
}
function stepMedia(step){
  if($('field-dialog').open){
    const arr=field.assets
    fieldSelect(arr[(arr.indexOf(currentField)+step+arr.length)%arr.length]);return
  }
  if($('comparison').open&&document.activeElement!==$('splitter')){
    const arr=pairsFor(currentPair)
    compareSelect(arr[(arr.indexOf(currentPair)+step+arr.length)%arr.length])
  }
}
function close(id){
  show(id,false)
  if(id==='detail'){active='';highlight();map()}
  if(id==='settings')settingsState(false)
  markers()
}
function setMode(key){
  mode=key;pressed('material',key==='color');pressed('clay',key==='clay')
  engine?.mode(key==='clay')
}
function settingsState(open){
  show('settings',open)
  for(const key of ['layers','environment'])attr($(key),'expanded',open)
}
function environment(next=weather,minute=Number($('day-slider').value)){
  const changed=next!==weather
  weather=next
  $('day-slider').value=minute
  const stamp=num(Math.floor(minute/60))+':'+num(minute%60)
  $('day-value').value=stamp
  attr($('day-slider'),'valuetext',stamp)
  if(changed){
    $('environment').innerHTML=icon(climates.find(c=>c[0]===weather)[1])+'<span></span>'
    icons()
  }
  $('environment').querySelector('span').textContent=stamp
  for(const b of $$('[data-climate]'))attr(b,'pressed',b.dataset.climate===weather)
  for(const b of $$('[data-minute]'))attr(b,'pressed',Number(b.dataset.minute)===minute)
  engine?.time(minute/60,weather)
}
let entering=false
async function openRoom(k,floor){
  const w=engine.walk,key=doors[code][k],id=switchId
  if(!key||!w.active||w.room||entering)return
  entering=true
  w.stopMotion()
  const before=w.pos
  try{
    const q=isLibrary(k)?await libraryFloor(code,floor):(await getRooms())[key[0]]
    if(switchId!==id||!w.active||w.room||w.pos!==before)return
    const room=new Interior(w,k,q)
    room.enter()
    active=k
    syncWalk();$('scene').focus({preventScroll:true})
  }catch(e){
    console.warn(e)
    w.room?.leave()
    toast('室内模型未能载入')
  }finally{entering=false}
}
function showShuttles(){
  if(offline){compareFleet();return}
  if(loading||walkPending)return
  txt('bus-location',code==='mx'?'明向东门 · 模拟乘车点':'迎西校区 · 借用明向车型')
  modal('bus-stop')
}
function compareFleet(){
  if(!carViews.length){toast('车辆渲染图暂未载入');return}
  openCompare('车队',carViews[0])
}
async function goShuttle(train){
  clear()
  if(!walking())await enterWalk()
  if(!walking())return
  const w=engine.walk
  w.room?.leave();w.ride.toggle(false);w.trip.leave()
  summon(true,train)
}
function summon(station=false,variant=true){
  const w=engine.walk
  if(w.trip.active){w.trip.leave();syncWalk();return}
  const result=w.trip.hail(station,variant)
  if(result==='far'){
    showShuttles()
    return
  }
  if(result==='blocked')toast('请换个路段招手')
  syncWalk();$('scene').focus({preventScroll:true})
}
function contextual(w){
  const trip=w.trip
  if(trip.aboard)return ['off','小白龙 · 下车']
  if(trip.stopped)return ['aboard','乘坐小白龙']
  if(trip.active)return ['off','候车中 · 取消']
  if(w.room)return w.room.nearby()
  return entrance(w)
}
function interact(){
  const w=engine.walk,room=w.room
  const action=contextual(w)
  if(!action)return
  const [type,title,...args]=action
  w.stopMotion()
  if(type==='aboard')w.trip.board()
  if(type==='off')w.trip.leave()
  if(type==='enter'){openRoom(args[0]);return}
  if(type==='exit')room.leave()
  if(type==='floor')room.teleport(...args)
  if(type==='levels'){if(room.library)libraryGuide();else toast('请从楼梯继续前往下一层')}
  if(type==='board')room.changeBoard(...args)
  if(type==='sit')room.sit(args)
  if(type==='stand')room.stand()
  if(type==='ceremony'){room.celebrate(true);audio.tune()}
  if(type==='finish')room.celebrate(false)
  if(type==='book'){
    if(code==='mx')openField(field.assets.filter(a=>a.place==='library')[args[0]])
    else openCompare(['图书馆','机械馆','百年学坛'][args[0]])
  }
  if(type==='meal'){
    room.meal=['刀削面','小米凉糕','过油肉','小米粥','酸梅汤'][args[0]]
    audio.sound(554,.15,.09)
    toast('已取餐 · '+room.meal)
  }
  syncWalk()
  $('scene').focus({preventScroll:true})
}
function walkState(){
  const w=engine.walk,[x,y]=w.pos
  const d=([u,v])=>Math.hypot(u-x,v-y)
  const near=order.reduce((a,k)=>d(site.places[k])<d(site.places[a])?k:a)
  const area=w.room?w.room.title:d(site.places[near])>135?sites[code].name:label(near)
  const action=contextual(w)
  show('interact',!!action)
  if(!w.trip.active&&$('stage').classList.contains('passenger')){
    $('stage').classList.remove('passenger')
    show('ride',!w.room);pressed('hail',false)
  }
  if(action){
    const caption=$('interact').querySelector('span')
    const title=w.room?.meal&&action[0]==='sit'?'品尝'+w.room.meal:action[1]
    if(caption.textContent!==title){caption.textContent=title;attr($('interact'),'label',title)}
  }
  const status=w.room?(w.room.library?'楼层漫游':'室内示意'):w.trip.active?(w.trip.aboard?'小白龙 · '+Math.round(w.velocity*3.6)+' km/h':w.trip.stopped?'小白龙':Math.ceil(w.trip.left)+' m'):w.ride.active?Math.round(w.velocity*3.6)+' km/h':w.run||w.velocity>2.3?'跑步':'步行'
  if($('area-name').textContent!==area)txt('area-name',area)
  if($('travel-mode').textContent!==status)txt('travel-mode',status)
  const ch=w.chase
  show('encounter',ch.active);pressed('chase',ch.active)
  if(ch.active){
    txt('guard-distance','保安 '+Math.round(ch.distance)+' m')
    txt('remaining',ch.ready?'准备 '+Math.ceil(ch.ready):'00:'+num(Math.ceil(ch.remaining)))
  }
  if(ch.result){
    const {won,time,meters}=ch.result
    ch.result=null
    txt('chase-title',won?'挑战成功':'被保安追上了')
    txt('chase-record','坚持了 '+time.toFixed(1)+' 秒，骑行 '+Math.round(meters)+' 米。')
    modal('chase-result')
  }
  if(!document.querySelector('dialog[open]'))audio.update(w)
}
function syncWalk(){
  const on=walking()
  $('stage').classList.toggle('walking',on)
  show('walk-hud',on)
  pressed('walk',on)
  $('walk').title=on?'退出漫游':'进入漫游';attr($('walk'),'label',$('walk').title)
  $('walk').querySelector('span').textContent=on?'退出':'漫游'
  if(!engine)return
  if(site&&code)url()
  if(!on)audio.mute()
  const w=engine.walk,riding=w.ride.active
  pressed('eyes',w.first);pressed('follow',!w.first);pressed('sprint',w.run)
  pressed('ride',riding);pressed('rear',w.ride.rear)
  show('ride',!w.room&&!w.trip.active);show('outside',!!w.room)
  show('hail',!w.room&&!riding);pressed('hail',w.trip.active)
  show('floor-switch',!!w.room?.library)
  $('stage').classList.toggle('passenger',w.trip.active)
  const seated=!!w.room?.seated
  $('stage').classList.toggle('inside',!!w.room)
  $('stage').classList.toggle('seated',seated)
  $('follow').disabled=seated;$('sprint').disabled=seated
  show('jump',!riding&&!seated);show('brake',riding);show('chase',riding&&!!w.chase)
  $('ride').querySelector('span').textContent=riding?'下车':'骑车'
  $('sprint').querySelector('span').textContent=$('sprint').title=riding?'加速':'跑步'
  if(on)walkState()
  markers();map()
}
async function enterWalk(){
  if(!engine||offline||loading||walkPending)return
  clear()
  const id=switchId
  walkPending=true
  $('walk').disabled=true
  const key=active||sites[code].shots[shot]
  try{
    if(!await engine.enterWalk(key,null,shot)){
      if(id===switchId)toast('这个位置无法落脚，请换个地标')
      return
    }
    if(id!==switchId){engine.walk.exit();return}
    syncWalk()
    $('scene').focus({preventScroll:true})
  }catch(e){console.warn(e);toast('无法读取漫游数据')}
  finally{walkPending=false;$('walk').disabled=false}
}
function leaveWalk(){
  if(!walking())return
  engine.walk.exit()
  active=''
  $('stick').querySelector('span').style.transform=''
  syncWalk();highlight()
}
function ride(){
  const w=engine.walk
  if(!w.ride.toggle(!w.ride.active))toast('请到平坦开阔处骑车')
  syncWalk()
  $('scene').focus({preventScroll:true})
}
function snapshot(){
  if(!walking())return
  const info=[sites[code].name,$('area-name').textContent,$('day-value').value]
  if(engine.walk.room)info.push('室内示意')
  try{
    const url=capture(engine)
    $('photo-preview').src=url
    $('save-photo').href=url
    $('save-photo').download=info.join('·').replace(':','-')+'.png'
    txt('photo-info',info.join(' · '))
    audio.sound(2400,.12,.4,true)
    modal('snapshot')
  }catch(e){console.warn(e);toast('当前画面无法保存')}
}
function walkControls(){
  $('walk').onclick=()=>walking()?leaveWalk():enterWalk()
  $('leave').onclick=leaveWalk
  for(const id of ['follow','eyes'])$(id).onclick=()=>{engine.walk.pov(id==='eyes');syncWalk()}
  $('sprint').onclick=()=>{engine.walk.run=!engine.walk.run;engine.walk.wake();syncWalk()}
  $('ride').onclick=ride
  $('hail').onclick=()=>summon()
  $('bus-button').onclick=showShuttles
  $('bus-pairs').onclick=()=>{$('bus-stop').close();compareFleet()}
  for(const key of ['train-stop','round-stop'])$(key).onclick=()=>{
    $('bus-stop').close();goShuttle(key==='train-stop')
  }
  $('interact').onclick=interact
  $('outside').onclick=()=>{engine.walk.room?.leave();syncWalk()}
  $('chase').onclick=()=>{
    const ch=engine.walk.chase
    if(ch.active)ch.end()
    else if(!ch.start())toast('请到开阔的路段开始挑战')
    syncWalk()
    $('scene').focus({preventScroll:true})
  }
  $('cancel-chase').onclick=()=>{
    engine.walk.chase.end()
    syncWalk()
    $('scene').focus({preventScroll:true})
  }
  $('again').onclick=()=>{$('chase-result').close();$('chase').click()}
  $('capture').onclick=snapshot
  $('sound').onclick=async()=>{
    try{
      const on=await audio.toggle()
      pressed('sound',on)
      $('sound').innerHTML=icon(on?'volume-2':'volume-x')
      icons();walkState()
    }catch{toast('当前浏览器不支持声音')}
  }
  $('radar').onclick=()=>$('map-button').click()
  $('jump').onclick=()=>engine.walk.jump()
  $('rear').onclick=()=>{const w=engine.walk;w.ride.rear=!w.ride.rear;w.wake();syncWalk()}
  $('brake').onpointerdown=e=>{
    $('brake').setPointerCapture(e.pointerId)
    engine.walk.keys.add('Space');engine.walk.wake()
  }
  $('brake').onpointerup=$('brake').onpointercancel=$('brake').onlostpointercapture=()=>{
    engine.walk.keys.delete('Space');engine.walk.wake()
  }
  $('brake').onclick=e=>{if(!e.detail)engine.walk.stopMotion()}
  const base=$('stick'),dot=base.querySelector('span')
  let pointer=null
  const move=e=>{
    if(pointer!==e.pointerId||!walking())return
    const r=base.getBoundingClientRect()
    let x=e.clientX-r.x-r.width*.5,y=e.clientY-r.y-r.height*.5
    const q=Math.max(r.width*.33,Math.hypot(x,y))
    x/=q;y/=q
    dot.style.transform='translate('+x*r.width*.314+'px,'+y*r.height*.314+'px)'
    engine.walk.setStick(x,y)
  }
  base.onpointerdown=e=>{if(pointer!==null)return;pointer=e.pointerId;base.setPointerCapture(pointer);move(e)}
  base.onpointermove=move
  base.onpointerup=base.onpointercancel=base.onlostpointercapture=e=>{
    if(pointer!==e.pointerId)return
    pointer=null;dot.style.transform=''
    engine.walk.setStick(0,0)
  }
}
function events(){
  walkControls()
  $('review-open').onclick=async()=>{
    const trigger=$('review-open')
    trigger.disabled=true
    try{
      const {showImport}=await import('./review-import.js?v=1.1')
      modal('review')
      showImport()
    }catch(e){console.warn(e);toast('资料导入窗口载入失败，请稍后重试')}
    finally{trigger.disabled=false}
  }
  for(const b of $$('[data-code]'))b.onclick=()=>{if(b.dataset.code!==code||loading)campus(b.dataset.code)}
  $('material').onclick=()=>setMode('color');$('clay').onclick=()=>setMode('clay')
  $('explore').onclick=()=>$('search-results').hidden?search($('search').value):hideSearch()
  $('search').oninput=e=>search(e.target.value)
  $('search').onfocus=e=>{if(site)search(e.target.value)}
  $('search').onkeydown=e=>{
    if(e.key==='Enter')$('tag-list').querySelector('button')?.click()
    if(e.key==='ArrowDown'){$('tag-list').querySelector('button')?.focus();e.preventDefault()}
  }
  $('search-close').onclick=()=>{$('search').value='';show('search-close',false);hideSearch()}
  $('find').onclick=()=>{if(!site)return;search($('search').value);if($('search').value)$('tag-list').querySelector('button')?.click()}
  $('home').onclick=()=>choose(sites[code].first)
  $('north').onclick=()=>engine?.north()
  $('zoom-in').onclick=()=>engine?.zoom(.774)
  $('zoom-out').onclick=()=>engine?.zoom(1.291)
  $('pin-button').onclick=()=>{
    showLabels=!showLabels;pressed('pin-button',showLabels)
    show('marker-layer',showLabels&&!offline);markers()
  }
  $('layers').onclick=$('environment').onclick=()=>{
    const open=$('settings').hidden
    clear();settingsState(open);markers()
  }
  for(const [k,ic,name] of [['build','building-2','建筑'],['ground','route','道路与场地'],['trees','trees','绿化'],['water','waves','水系']]){
    const b=btn('switches',icon(ic)+name+'<span></span>',()=>{
      if(!engine)return
      engine.layers[k]=!engine.layers[k];attr(b,'pressed',engine.layers[k]);engine.queue(true)
    },'layer-toggle')
    b.dataset.layer=k;attr(b,'pressed',true)
  }
  for(const [kind,symbol,name] of climates){
    const button=btn('weather',icon(symbol)+name,()=>environment(kind))
    button.dataset.climate=kind;button.title=name
  }
  for(const b of $$('[data-minute]'))b.onclick=()=>environment(weather,Number(b.dataset.minute))
  $('reset-weather').onclick=()=>environment('clear',930)
  $('day-slider').oninput=()=>environment()
  environment()
  $('fullscreen').onclick=async()=>{
    try{
      if(document.fullscreenElement)await document.exitFullscreen()
      else await document.documentElement.requestFullscreen()
    }catch{toast('当前窗口不支持全屏')}
  }
  document.addEventListener('fullscreenchange',()=>{
    const full=!!document.fullscreenElement
    $('fullscreen').innerHTML=icon(full?'minimize':'maximize')
    $('fullscreen').title=full?'退出全屏':'全屏';attr($('fullscreen'),'label',$('fullscreen').title);icons()
  })
  $('prev').onclick=()=>$('preset-list').scrollBy({left:-$('preset-list').clientWidth*.86,behavior:motion()})
  $('next').onclick=()=>$('preset-list').scrollBy({left:$('preset-list').clientWidth*.86,behavior:motion()})
  $('fold').onclick=()=>{
    const folded=$('views').classList.toggle('folded');attr($('fold'),'expanded',!folded)
    $('fold').title=folded?'展开视角':'收起视角';attr($('fold'),'label',$('fold').title);engine?.queue(true);markers()
  }
  const board=$('minimap-expanded')
  const fit=()=>{Object.assign(pan,{zoom:1,x:0,y:0});map()}
  const contain=()=>{
    const [x0,y0,x1,y1]=site.bounds
    const w=board.clientWidth,h=board.clientHeight
    const s=Math.min((w-14)/(x1-x0),(h-14)/(y1-y0))*pan.zoom
    const a=Math.max(0,(x1-x0)*s/2-w*.18),b=Math.max(0,(y1-y0)*s/2-h*.18)
    pan.x=Math.max(-a,Math.min(a,pan.x));pan.y=Math.max(-b,Math.min(b,pan.y))
    map()
  }
  const zoom=(factor,x=0,y=0)=>{
    const old=pan.zoom
    pan.zoom=Math.max(1,Math.min(7,old*factor))
    if(pan.zoom===1)return fit()
    pan.x=x-(x-pan.x)*pan.zoom/old;pan.y=y-(y-pan.y)*pan.zoom/old
    contain()
  }
  $('plan-in').onclick=()=>zoom(1.52)
  $('plan-out').onclick=()=>zoom(1/1.52)
  $('plan-fit').onclick=fit
  board.addEventListener('wheel',e=>{
    e.preventDefault()
    zoom(Math.exp(-e.deltaY*.0026),e.offsetX-board.clientWidth/2,e.offsetY-board.clientHeight/2)
  },{passive:false})
  $('map-button').onclick=$('map-mini').onclick=()=>{if(!site)return;clear();modal('map-panel');fit()}
  let moved=false,start=null
  const touches=new Map()
  board.onpointerdown=e=>{
    if(!touches.size){moved=false;start=[e.clientX,e.clientY]}
    touches.set(e.pointerId,[e.clientX,e.clientY]);board.setPointerCapture(e.pointerId)
  }
  board.onpointermove=e=>{
    const a=touches.get(e.pointerId)
    if(!a)return
    if(!moved&&Math.hypot(e.clientX-start[0],e.clientY-start[1])<5)return
    moved=true
    const b=[...touches.values()].find(t=>t!==a)
    if(b){
      const d=Math.hypot(b[0]-a[0],b[1]-a[1]),rect=board.getBoundingClientRect()
      if(d>4)zoom(Math.hypot(e.clientX-b[0],e.clientY-b[1])/d,(a[0]+b[0]-rect.width)/2-rect.left,(a[1]+b[1]-rect.height)/2-rect.top)
    }else if(pan.zoom>1){
      pan.x+=e.clientX-a[0];pan.y+=e.clientY-a[1];contain()
    }
    touches.set(e.pointerId,[e.clientX,e.clientY])
  }
  board.onlostpointercapture=board.onpointercancel=board.onpointerup=e=>touches.delete(e.pointerId)
  board.onclick=e=>{
    if(moved)return
    const hit=pickMap?.(e.offsetX,e.offsetY)
    if(!hit)return
    $('map-panel').close()
    if(typeof hit==='string')goto(hit)
    else if(walking()){
      if(!engine.walk.place('',hit))toast('此处附近没有可用的落脚点')
      else{active='';syncWalk()}
    }
    else if(!offline){const [x,y]=hit;engine?.fly([[x+90,y-140,180],[x,y,0],36])}
  }
  $('field-button').onclick=()=>openField()
  $('floor-switch').onclick=()=>libraryGuide()
  $('library-compare').onclick=()=>{
    $('library-guide').close()
    $('compare-button').click()
  }
  $('compare-button').onclick=()=>{
    if(engine?.walk.room?.library){
      const pair=libraryViews.find(v=>v.site===code&&v.level===engine.walk.room.q.number)
      if(!pair){toast('本层渲染图暂未载入');return}
      openCompare(pair.label,pair);return
    }
    const bus=engine?.walk.trip.bus
    const room=bus?carViews.find(c=>c.label===(bus.train?'火车头款':'圆头款')):roomViews.find(v=>v.kind===engine?.walk.room?.q.kind)
    openCompare(room?.label||shot,room)
  }
  $('enlarge').onclick=()=>{
    const big=$('field-dialog').classList.toggle('enlarged')
    $('enlarge').title=big?'还原实拍':'放大实拍';attr($('enlarge'),'label',$('enlarge').title)
    $('enlarge').innerHTML=icon(big?'minimize':'scan');icons()
  }
  $('field-dialog').onclose=()=>{if($('field-dialog').classList.contains('enlarged'))$('enlarge').click()}
  $('field-locate').onclick=async()=>{
    $('field-dialog').close()
    if(code!=='mx')await campus('mx',currentField.camera)
    choose(currentField.camera)
  }
  $('comparison-locate').onclick=async()=>{
    $('comparison').close()
    if(currentPair.vehicle){await goShuttle(currentPair.label!=='圆头款');return}
    if(!currentPair.kind){choose(currentPair.label);return}
    const w=engine.walk
    if(currentPair.library){
      if(!w.room?.library||currentPair.site!==code)return
      if(w.room.q.number!==currentPair.level&&!await changeLibraryFloor(currentPair.level))return
    }else if(w.room?.q.kind!==currentPair.kind){
      const k=Object.keys(doors[code]).find(k=>doors[code][k][0]===currentPair.kind)
      goto(k)
      await openRoom(k)
    }
    const room=w.room
    if(!room)return
    if(room.seated)room.stand()
    const [[x,y,z],[u,v,h]]=room.q.views[currentPair.label]
    w.first=true
    room.teleport(x,y,Math.atan2(u-x,v-y))
    w.pitch=Math.atan2(h-z,Math.hypot(u-x,v-y))
    syncWalk()
  }
  $('splitter').oninput=e=>$('split').style.setProperty('--cut',e.target.value+'%')
  $('help-button').onclick=()=>modal('guide')
  for(const [name,href,desc] of citations){
    const a=document.createElement('a')
    a.href=href;a.target='_blank';a.rel='noopener noreferrer'
    a.innerHTML=esc(name)+'<small>'+esc(desc)+'</small>'+icon('arrow-up-right');$('ref-list').append(a)
  }
  for(const b of $$('[data-dismiss]'))b.onclick=()=>b.closest('dialog').close()
  for(const b of $$('[data-close]'))b.onclick=()=>close(b.dataset.close)
  for(const d of $$('dialog'))d.addEventListener('click',e=>{
    if(e.target!==d)return
    const r=d.getBoundingClientRect()
    if(e.clientX<r.x||e.clientX>r.right||e.clientY<r.y||e.clientY>r.bottom)d.close()
  })
  for(const d of $$('dialog'))d.addEventListener('close',()=>{
    if(walking()){
      const w=engine.walk
      w.lastStep=0
      if(w.chase.active)w.chase.ready=3
      w.wake();$('scene').focus({preventScroll:true})
    }
  })
  document.addEventListener('pointerdown',e=>{
    if(!e.target.closest('#search-block'))hideSearch()
    if(!e.target.closest('#settings,#layers,#environment'))close('settings')
  })
  document.addEventListener('keydown',e=>{
    if(document.querySelector('dialog[open]')){
      if(['ArrowRight','ArrowLeft'].includes(e.key))stepMedia(e.key==='ArrowRight'?1:-1)
      return
    }
    if(e.key==='Escape'){
      if(walking()&&engine.walk.trip.active&&$('settings').hidden&&$('search-results').hidden){
        engine.walk.trip.leave();syncWalk();return
      }
      if(walking()&&engine.walk.room&&$('settings').hidden&&$('search-results').hidden){
        const r=engine.walk.room
        if(r.seated)r.stand()
        else if(r.ceremony)r.celebrate(false)
        else r.leave()
        syncWalk();return
      }
      if(walking()&&$('settings').hidden&&$('search-results').hidden)leaveWalk()
      clear();active='';highlight();markers();return
    }
    if(e.target.tagName==='INPUT'||e.ctrlKey||e.metaKey||e.altKey||!engine)return
    if(e.key==='/'){e.preventDefault();$('search').focus()}
    if(e.key==='Home')choose(sites[code].first)
    if(e.key==='+'||e.key==='=')engine.zoom(.82)
    if(e.key==='-')engine.zoom(1.22)
    if(e.code==='KeyM'&&!e.repeat){e.preventDefault();if(engine.walk.room?.library)libraryGuide();else $('map-button').click();return}
    if(walking()){
      if(e.code==='KeyV'&&!e.repeat){engine.walk.pov(!engine.walk.first);syncWalk()}
      if(e.code==='KeyE'&&contextual(engine.walk)){e.preventDefault();if(!e.repeat)interact()}
      if(e.code==='KeyF'&&!e.repeat&&!engine.walk.room&&!engine.walk.trip.active)ride()
      if(e.code==='KeyB'&&!e.repeat&&!engine.walk.ride.active&&!engine.walk.room)summon()
      if(e.code==='KeyP'&&!e.repeat)snapshot()
      if(e.code==='KeyC'&&!e.repeat&&engine.walk.ride.active)$('chase').click()
      return
    }
    if(e.key.startsWith('Arrow')){
      e.preventDefault();engine.anim=null
      engine.pan(e.key==='ArrowLeft'?43:e.key==='ArrowRight'?-43:0,e.key==='ArrowUp'?42:e.key==='ArrowDown'?-42:0)
      engine.queue(true)
    }
  })
  $('scene').addEventListener('webglcontextlost',e=>{e.preventDefault();setOffline('WebGL 暂时中断')})
  $('scene').addEventListener('webglcontextrestored',()=>location.reload())
  $('retry').onclick=()=>location.reload()
  addEventListener('resize',()=>{engine?.resize();map();markers()})
  icons()
}
events()
json('./field/manifest.json').then(x=>field=x).catch(()=>{})
json('./views/rooms.json').then(x=>roomViews=x).catch(()=>{})
json('./views/cars.json').then(x=>carViews=x).catch(()=>{})
json('./views/libraries.json').then(x=>libraryViews=x).catch(()=>{})
async function boot(){
  await campus(qs.get('campus')==='yx'?'yx':'mx',qs.get('view')||'')
  if(!engine||offline||loading)return
  const k=qs.get('room'),start=qs.get('start')
  if(k&&Object.hasOwn(doors[code],k)){
    active=k
    await enterWalk()
    if(walking())await openRoom(k,qs.get('floor'))
  }else if(['ride','walk','shuttle','minibus'].includes(start)){
    await enterWalk()
    if(walking()&&start==='ride')ride()
    if(walking()&&['shuttle','minibus'].includes(start))summon(true,start==='shuttle')
  }
}
boot()

async function changeLibraryFloor(number){
  const old=engine?.walk.room
  if(!old?.library)return
  const initial=old.initial
  try{
    const q=await libraryFloor(code,number)
    if(engine?.walk.room!==old)return
    const room=new Interior(engine.walk,old.k,q)
    room.initial=initial;room.enter();old.dispose()
    syncWalk()
    if($('library-guide').open)libraryGuide(false)
    engine.walk.engine.queue(true)
    return true
  }catch(e){console.error(e);toast('这一层暂时无法载入')}
}

async function showLibraryGuide(open=true){
  const room=engine?.walk.room
  if(!room?.library)return
  const rows=await libraryIndex(code),root=$('library-floors')
  if(engine?.walk.room!==room)return
  const detail=rows.find(r=>r.number===room.q.number)
  txt('library-title',(code==='mx'?'明向':'迎西')+'图书馆 · '+String(room.q.number).padStart(2,'0')+'F')
  txt('library-note',room.q.title+' · 校方楼层图重建，尺寸为估计')
  $('library-source').href=detail.source
  txt('library-status','')
  root.replaceChildren()
  for(const meta of rows){
    const b=btn('library-floors','<span>'+meta.number+'F</span><small>'+esc(meta.title)+'</small>',()=>changeLibraryFloor(meta.number),'library-floor')
    attr(b,'pressed',meta.number===room.q.number);b.disabled=meta.number===room.q.number
  }
  const guide=$('library-guide'),canvas=$('library-plan')
  function visit(u,v,yaw){
    if(engine?.walk.room!==room)return
    const p=room.nearest(u,v,2.1)
    if(!p){txt('library-status','此处无法落脚，请选走道或分区。');return}
    if(room.seated)room.stand()
    room.teleport(p[0],p[1],Number.isFinite(yaw)?yaw:room.w.yaw)
    guide.close()
    syncWalk()
  }
  $('library-zones').replaceChildren()
  for(const [i,zone] of detail.zones.entries()){
    const same=detail.zones.filter(z=>z.name===zone.name)
    const side=same.length<2?'':zone.x<0?' · 西':' · 东'
    const b=btn('library-zones','<span>'+(i+1)+'</span>'+esc(zone.name+side),()=>visit(zone.x,zone.y,zone.yaw),'library-zone')
    b.dataset.kind=zone.kind
  }
  if(open)modal('library-guide')
  const redraw=()=>{
    if(!guide.open||engine?.walk.room!==room)return
    const hit=drawLibraryPlan(canvas,detail,room)
    canvas.onclick=e=>{
      const box=canvas.getBoundingClientRect()
      visit(...hit((e.clientX-box.left)*canvas.width/box.width,(e.clientY-box.top)*canvas.height/box.height))
    }
  }
  guide.onclose=()=>{guide.resizeObserver?.disconnect();canvas.onclick=null}
  guide.resizeObserver?.disconnect()
  guide.resizeObserver=new ResizeObserver(redraw)
  guide.resizeObserver.observe(canvas)
  redraw()
  icons()
}
function libraryGuide(open=true){
  showLibraryGuide(open).catch(e=>{console.error(e);toast('楼层导览暂时无法载入')})
}
