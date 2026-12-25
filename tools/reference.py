from pathlib import Path
import sys
from urllib.parse import urljoin
import requests, re, json
from PIL import Image
import io
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'TYUT-Grand'/'.work'/'lib'))
from bs4 import BeautifulSoup
def readurl(url):
    return requests.get(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36'},timeout=12)
def fetch_refs():
    out=root/'refs'
    for src,url in [('dcxy','https://dcxy.tyut.edu.cn/info/1821/3591.htm'),('wx','https://mp.weixin.qq.com/s/cn-ZkJzLO0CnpCj9Te-HiA'),('bili','https://search.bilibili.com/all?keyword=航拍太理'),('dy','https://www.douyin.com/shipin/7618780556679776319')]:
        try:
            r=readurl(url)
            soup=BeautifulSoup(r.content,'html.parser')
            print(src,r.status_code, len(r.content),soup.title.get_text(strip=True) if soup.title else '-',flush=True)
            if src=='dcxy':
                for a in soup.find_all('a',href=True):
                    if 'jpg' not in a.get_text(): continue
                    link=urljoin(url,a['href'])
                    res=readurl(link)
                    if res.content[:2]==b'\xff\xd8':
                        pic=Image.open(io.BytesIO(res.content))
                        print(a.get_text(),pic.size,link)
                        (out/a.get_text()).write_bytes(res.content)
                    else: print('skipped',res.status_code,link)
            elif src=='wx':
                main=soup.find(id='js_content')
                if not main:continue
                assets=[(el.get('data-src') or el.get('src')) for el in main.find_all('img')]
                (out/'wx.json').write_text(json.dumps({'origin':url,'imgs':assets,'words':main.get_text(strip=True)},ensure_ascii=False),encoding='utf8')
                print(len(assets),main.get_text(strip=True)[:450])
                for i,uri in enumerate(assets[:36]):
                    if uri and 'mmbiz.qpic.cn/' in uri:
                        try:
                            pic=Image.open(io.BytesIO(readurl(uri).content))
                            if pic.width>=440 and pic.height>230:
                                pic.thumbnail((1200,1200))
                                pic.convert('RGB').save(out/f'wx{i:02}.jpg',quality=91)
                        except (requests.RequestException,OSError):continue
            elif src=='bili':
                print([(a.get_text(strip=True),a['href']) for a in soup.find_all('a',href=True) if '太理' in a.get_text()][:10])
            else:
                print([i.get('content','')[:240] for i in soup.find_all('meta',content=True) if 'image' in i.get('property','')])
        except requests.RequestException as e:print(str(e)[:140])
if __name__=='__main__':fetch_refs()
