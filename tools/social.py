from reference import *
from PIL import ImageDraw
out=root/'refs'
def video_candidates():
    url='https://search.bilibili.com/all?keyword=太原理工大学航拍'
    items={}
    for q in ('太原理工大学航拍','太原理工大学迎西校区','太原理工大学明向校区'):
        res=readurl('https://search.bilibili.com/all?keyword='+q)
        soup=BeautifulSoup(res.content.decode('utf8','ignore'),'html.parser')
        for e in soup.select('.bili-video-card'):
            t=e.select_one('h3')
            a=e.select_one('a[href*="/video/"]')
            pic=e.find('img')
            if t and a and pic:
                url=urljoin('https://www.bilibili.com',a['href'].split('?')[0])
                src=pic.get('data-src') or pic.get('src')
                if not src:continue
                if url not in items:
                    items[url]=(t.get_text(strip=True),urljoin(url,src.split('@')[0]))
    result=[]
    for link,(title,src) in items.items():
        if '太理' not in title and '太原理工' not in title:continue
        if any(w in title for w in ['高考','考研','解说','报考','宿舍内','成绩']):continue
        try:
            if len(result)>28:break
            data=readurl(src).content
            im=Image.open(io.BytesIO(data)).convert('RGB')
            im.thumbnail((1120,800))
            im.save(out/('frame-%02d.jpg'%len(result)),quality=93)
            result.append(dict(title=title,src=src,link=link))
        except (requests.RequestException,OSError):continue
    print(len(items),len(result))
    print([x['title'] for x in result])
    if not result:return
    (out/'bilibili.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    sheet=Image.new('RGB',(1200,ceil(len(result)/4)*189))
    for i in range(len(result)):
        im=Image.open(out/('frame-%02d.jpg'%i))
        im.thumbnail((299,167))
        sheet.paste(im,(i%4*300,i//4*189))
        ImageDraw.Draw(sheet).text((i%4*300+10,i//4*189+168),str(i))
    sheet.save(out/'bvids.jpg',quality=88)
from math import ceil
if __name__=='__main__':video_candidates()
