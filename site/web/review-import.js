// No network requests or preloaded materials. A file is written only on form submission.
const $=id=>document.getElementById('ri-'+id)
const dialog=document.getElementById('review')
const extensions='pdf doc docx ppt pptx xls xlsx csv tsv txt md json png jpg jpeg webp gif heic heif'.split(' ')
const picker=$('input')
const form=$('form')
picker.accept=extensions.map(ext=>'.'+ext).join(',')
let files=[],records=[],dbPromise,busy=false,loadId=0

function size(n){
  if(n<1024)return n+' B'
  if(n<1048576)return (n/1024).toFixed(1)+' KB'
  return (n/1048576).toFixed(1)+' MB'
}
function node(tag,text,cls){
  const el=document.createElement(tag)
  if(text!==undefined)el.textContent=text
  if(cls)el.className=cls
  return el
}
function action(text,label,fn){
  const b=node('button',text)
  b.type='button';b.setAttribute('aria-label',label);b.onclick=fn
  return b
}
function message(text='',error=false){
  $('status').hidden=$('error').hidden=true
  if(!text)return
  const el=$(error?'error':'status')
  el.textContent=text;el.hidden=false
  if(error)el.scrollIntoView({block:'nearest'})
}
function openStore(){
  if(dbPromise)return dbPromise
  dbPromise=new Promise((resolve,reject)=>{
    const request=indexedDB.open('tyut-study-files',1)
    request.onupgradeneeded=()=>{
      const db=request.result
      db.createObjectStore('details',{keyPath:'id'})
      db.createObjectStore('blobs')
    }
    request.onerror=()=>reject(request.error)
    request.onblocked=()=>reject(Error('blocked'))
    request.onsuccess=()=>{
      const db=request.result
      db.onversionchange=()=>{db.close();dbPromise=null}
      resolve(db)
    }
  }).catch(e=>{dbPromise=null;throw e})
  return dbPromise
}
// Metadata and files commit together. Listing the library never reads file contents.
async function transact(mode,work){
  const db=await openStore()
  return new Promise((resolve,reject)=>{
    const tx=db.transaction(['details','blobs'],mode)
    let result
    tx.oncomplete=()=>resolve(result?.result)
    tx.onabort=()=>reject(tx.error||Error('aborted'))
    try{result=work(tx.objectStore('details'),tx.objectStore('blobs'))}
    catch(e){tx.abort();reject(e)}
  })
}
function failure(e){
  dbPromise=null
  if(e?.name==='QuotaExceededError')return '浏览器空间不足。请保留原文件，释放空间后重试。'
  if(e?.name==='ConstraintError')return '同一分类下已有同名资料，请检查本机资料，或更改文件名后再试。'
  return '无法使用浏览器存储。请保留原文件，并在普通浏览窗口中允许本站保存数据后重试。'
}
function identity(meta){
  return JSON.stringify([meta.grade,meta.major,meta.course,meta.term,meta.name])
}
function showSelected(){
  $('queue').hidden=files.length===0
  $('summary').textContent='已选 '+files.length+' 个文件 · '+size(files.reduce((n,f)=>n+f.size,0))
  $('save').disabled=!files.length||busy
  $('files').replaceChildren()
  files.forEach((file,i)=>{
    const li=node('li')
    const remove=action('移除','移除 '+file.name,()=>{
      if(busy)return
      files.splice(i,1);message();showSelected()
      const controls=$('files').querySelectorAll('button')
      const next=controls[Math.min(i,controls.length-1)]||$('drop')
      next.focus()
    })
    li.append(node('span',file.name),node('small',size(file.size)),remove)
    $('files').append(li)
  })
}
function selectFiles(list){
  if(busy||form.hidden)return
  const skipped=[]
  for(const f of list){
    const ext=f.name.split('.').pop().toLowerCase()
    if(!f.name.includes('.')||!extensions.includes(ext))skipped.push(f.name+'（不支持此格式）')
    else if(!f.size)skipped.push(f.name+'（空文件）')
    else if(files.some(item=>item.name===f.name))skipped.push(f.name+'（文件重名）')
    else files.push(f)
  }
  showSelected()
  if(skipped.length)message('已跳过 '+skipped.length+' 个文件。'+skipped.slice(0,3).join('、')+'。可继续选择其他文件。',true)
  else{
    message()
    if(files.length)$('summary').scrollIntoView({block:'nearest'})
  }
}
function view(local){
  loadId++;message()
  $('list-tab').setAttribute('aria-pressed',String(local))
  $('add-tab').setAttribute('aria-pressed',String(!local))
  form.hidden=local;$('library').hidden=!local
  $('save').hidden=local;$('cancel').textContent=local?'关闭':'取消'
  $('body').scrollTop=0
}
async function retrieve(r){
  try{
    const file=await transact('readonly',(_,blobs)=>blobs.get(r.id))
    if(!file){message('找不到本机副本，请重新导入。',true);return}
    const link=node('a')
    link.href=URL.createObjectURL(file);link.download=r.name
    document.body.append(link);link.click();link.remove()
    setTimeout(()=>URL.revokeObjectURL(link.href),30000)
  }catch(e){message(failure(e),true)}
}
function confirmRemove(div,r){
  const ask=node('div',undefined,'ri-confirm')
  const cancel=action('取消','取消移除',()=>{renderList();$('query').focus()})
  const remove=action('确认移除','确认移除 '+r.name,async()=>{
    remove.disabled=cancel.disabled=true
    try{
      await transact('readwrite',(details,blobs)=>{details.delete(r.id);blobs.delete(r.id)})
      await listFiles('已移除本机副本，原文件不受影响。')
    }catch(e){remove.disabled=cancel.disabled=false;message(failure(e),true)}
  })
  ask.append(node('span','移除「'+r.name+'」的本机副本？'),cancel,remove)
  div.replaceWith(ask);cancel.focus()
}
function renderList(){
  const q=$('query').value.trim().toLowerCase()
  const list=records.filter(r=>[r.name,r.grade,r.major,r.course,r.term].join(' ').toLowerCase().includes(q))
  const root=$('stored')
  root.replaceChildren()
  $('count').textContent=records.length?' '+records.length:''
  $('find').hidden=!records.length
  if(!list.length){
    const empty=node('div',undefined,'ri-empty')
    empty.append(node('b',q?'没有匹配的文件':'还没有导入资料'),node('p',q?'试试课程名称、专业或年级。':'导入后可以在这里查找和下载本机副本。'))
    empty.append(action(q?'清空搜索':'去选择文件',q?'清空搜索':'去选择文件',()=>{
      if(q){$('query').value='';renderList();$('query').focus()}
      else{view(false);$('grade').focus()}
    }))
    root.append(empty);return
  }
  for(const r of list){
    const item=node('div',undefined,'ri-result')
    const info=node('div')
    info.append(node('strong',r.name),node('p',[r.course,r.grade,r.major||'通用',r.term,size(r.size)].filter(Boolean).join(' · ')))
    item.append(info,action('下载','下载 '+r.name,()=>retrieve(r)),action('移除','移除本机资料 '+r.name,()=>confirmRemove(item,r)))
    root.append(item)
  }
}
async function listFiles(success=''){
  view(true);$('query').value='';$('find').hidden=true
  const id=loadId
  $('stored').replaceChildren(node('p','正在读取本机资料…','ri-empty'))
  try{
    const rows=await transact('readonly',details=>details.getAll())
    if(id!==loadId)return
    records=rows.sort((a,b)=>b.added-a.added);renderList()
    if(success){message(success);$('status').scrollIntoView({block:'nearest'})}
  }catch(e){
    if(id!==loadId)return
    $('stored').replaceChildren(action('重新读取','重新读取',()=>listFiles()))
    message(failure(e),true)
  }
}
function lock(value){
  busy=value
  for(const el of dialog.querySelectorAll('input,select,button'))el.disabled=value
  $('save').disabled=value||!files.length
  $('save').textContent=value?'保存中…':'确认导入'
  form.setAttribute('aria-busy',String(value))
}
form.onsubmit=async e=>{
  e.preventDefault()
  if(busy||!files.length)return
  const meta={
    grade:$('grade').value==='custom'?$('custom').value.trim():$('grade').value,
    major:$('major').value.trim(),course:$('course').value.trim(),term:$('term').value.trim()
  }
  if(!meta.grade||!meta.course){
    message(!meta.grade?'请填写年级。':'请填写课程名称。',true)
    $(!meta.grade?'custom':'course').focus();return
  }
  lock(true);message('正在保存到本机…')
  const snapshot=files.slice()
  try{
    await transact('readwrite',(details,blobs)=>{
      for(const f of snapshot){
        const rec={...meta,name:f.name,size:f.size,added:Date.now()}
        rec.id=identity(rec)
        details.add(rec);blobs.add(f,rec.id)
      }
    })
    files=[];showSelected();form.reset();customGrade()
    await listFiles('已将 '+snapshot.length+' 个文件保存到此浏览器。')
  }catch(e){message(failure(e)+' 本批文件均未导入。',true)}
  finally{lock(false)}
}
function customGrade(){
  const custom=$('grade').value==='custom'
  $('custom-row').hidden=!custom
  $('custom').required=custom
}
$('grade').onchange=()=>{customGrade();if(!$('custom-row').hidden)$('custom').focus()}
$('drop').onclick=()=>picker.click()
picker.onchange=()=>{selectFiles([...picker.files]);picker.value=''}
$('clear').onclick=()=>{files=[];showSelected();message();$('drop').focus()}
$('add-tab').onclick=()=>view(false)
$('list-tab').onclick=()=>listFiles()
$('query').oninput=renderList
for(const type of ['dragenter','dragover','dragleave','drop'])dialog.addEventListener(type,e=>{
  e.preventDefault()
  const active=type==='dragenter'||type==='dragover'
  $('drop').classList.toggle('ri-over',active)
  if(type==='drop'&&e.dataTransfer.files.length)selectFiles(e.dataTransfer.files)
})
dialog.addEventListener('cancel',e=>{if(busy)e.preventDefault()})
dialog.addEventListener('click',e=>{
  if(busy&&e.target===dialog)e.stopImmediatePropagation()
},true)
dialog.addEventListener('close',()=>{
  loadId++
  if(!busy){files=[];records=[];form.reset();showSelected();customGrade();$('stored').replaceChildren()}
  if(!document.getElementById('stage').classList.contains('walking'))document.getElementById('review-open').focus()
})
export function showImport(){
  if(busy)return
  view(false);customGrade();showSelected()
  $('grade').focus({preventScroll:true})
}
