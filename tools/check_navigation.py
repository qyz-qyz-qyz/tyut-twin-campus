"""Check the exact surface the browser consumes, including walk-throughs across water."""
import json,gzip,math,sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
class Ground:
    def __init__(self,code):
        data=gzip.decompress((BASE/'generated'/f'{code}-nav.bin.gz').read_bytes())
        h,raw=data.split(b'\n',1)
        self.__dict__.update(json.loads(h))
        self.floor=memoryview(raw)[:self.width*self.height]
        self.roof=memoryview(raw)[len(self.floor):]
    def sample(self,x,y):
        a=round((x-self.left)/self.cell)
        b=round((self.top-y)/self.cell)
        if not (0<=a<self.width and 0<=b<self.height):return None
        h=self.floor[a+b*self.width]
        if h==255 or h==0:return None
        return (h-11)/50
    def route(self,a,b):
        d=math.dist(a,b)
        n=math.ceil(d/.09)
        hits=[];last=None
        for i in range(n+1):
            p=tuple(u+(v-u)*i/n for u,v in zip(a,b))
            z=self.sample(*p)
            if z is None or (last is not None and abs(last-z)>.39):hits.append([round(x,2) for x in p])
            last=z
        return {'start':a,'end':b,'length':round(d,1),'failures':len(hits),'first':hits[:1],'last':hits[-1:]}
    def chart(self,x,y,w,h,unit=.35):
        for i in range(int(h/unit)+1):
            row=[]
            for j in range(int(w/unit)+1):
                z=self.sample(x-w/2+j*unit,y+h/2-i*unit)
                row.append('#' if z is None else ' ' if z<.05 else '.' if z<.14 else '+' if z<.3 else str(min(9,round(z*3))))
            print(f'{y+h/2-i*unit:7.2f}',''.join(row))
def check():
    scene=json.loads((BASE/'generated/mx.json').read_text('utf8'))
    tx,ty,_=scene['places']['mxgate']
    cx,cy,_=scene['places']['clock']
    sets={'mx':{'眀向庙穿门':[(tx,ty-16),(tx,ty+16)],'钟楼南侧':[(cx,cy-48),(cx,cy-16)],'进强桥':[(3,-546),(3,-420)],
                '东门大道':[(412,6.9),(156,6.9)],'西门大道':[(-521,-77.5),(-278,-77.5)],
                '南北中轴':[(0,-322),(0,-66)],'湖东石桥':[(95.55,130.33),(100.91,151.82)]},
          'yx':{'清泽园':[(0,20),(0,81)],'机械馆前':[(-56,-53),(-56,60)]}}
    results={}
    for code,legs in sets.items():
        m=Ground(code)
        results[code]={}
        for key,pts in legs.items():
            report=[m.route(a,b) for a,b in zip(pts,pts[1:])]
            results[code][key]=report
            print(code,key,report,flush=True)
    (BASE/'output/导览校核/walking-routes.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),'utf8')
    for code,steps in results.items():
        check=json.loads((BASE/'output/导览校核'/f'nav-{code}.json').read_text('utf8'))
        assert all(not values for values in check['audit'].values()),check['audit']
        assert all(x['failures']==0 for pairs in steps.values() for x in pairs),code
if __name__=='__main__':check()
