"""OFL type and extruded lettering; the reference photographs are not textures."""
from geo import *
import mapbox_earcut
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely import Polygon, symmetric_difference_all

fonts=ROOT/'assets'/'type'
def setup():
    import requests
    from landmarks import glyphs as filmtype
    from fontTools import subset
    from fontTools.varLib.instancer import instantiateVariableFont
    from io import BytesIO
    fonts.mkdir(exist_ok=True,parents=True)
    src='https://raw.githubusercontent.com/google/fonts/main/ofl/'
    glyphs=('太原理工大学明向校区迎西图书馆机械门大同坊登崇俊良山河清泽园百年坛孔子圣像求实创新晋中'
          '钟声之间湖畔双城记一程两光穿过时的回响长风起锺楼自强不息厚德载物三晋美好未来永远汾水初见再相逢'
          '南北东西路堂育才教学楼讲思贤厅我们在这里等你春夏秋冬百廿载阳晨望龙青年轨迹从到心智知行至真善'
          '·。 ，、·「」｜〈〉《》' + ''.join(chr(i) for i in range(32,127)))
    glyphs+=filmtype()
    for folder,file,weight in [('mashanzheng','MaShanZheng-Regular.ttf',None),('notoserifsc','NotoSerifSC%5Bwght%5D.ttf',580),('cinzel','Cinzel%5Bwght%5D.ttf',520)]:
        target=fonts/(folder+'.ttf')
        if target.exists():
            with TTFont(target) as existing:
                required=filmtype().replace('〇','') if folder=='mashanzheng' else filmtype()
                if folder=='cinzel' or not set(map(ord,required))-existing.getBestCmap().keys():continue
        def get(file):
            r=requests.get(src+folder+'/'+file,timeout=75)
            r.raise_for_status()
            return r.content
        (fonts/(folder+'-OFL.txt')).write_bytes(get("OFL.txt"))
        cache=ROOT/'.work'/'visual'/file
        cache.parent.mkdir(exist_ok=True,parents=True)
        if not cache.is_file():cache.write_bytes(get(file))
        f=TTFont(BytesIO(cache.read_bytes()))
        sub=subset.Subsetter();sub.populate(text=glyphs);sub.subset(f)
        if weight:instantiateVariableFont(f,{'wght':weight},inplace=True)
        f.save(target)
        print(folder,len(f.getBestCmap()),flush=True)
class Outline(BasePen):
    def __init__(self,gs):
        super().__init__(gs)
        self.loops=[]
    def _moveTo(self,p):self.loops.append([p])
    def _lineTo(self,p):self.loops[-1].append(p)
    def _curveToOne(self,a,b,c):
        A=np.array(self.loops[-1][-1]);B,C,D=map(np.array,(a,b,c))
        for t in (.2,.4,.6,.8,1):self._lineTo(A*(1-t)**3+3*t*(1-t)**2*B+3*t*t*(1-t)*C+t**3*D)
    def _qCurveToOne(self,a,b):
        A=np.array(self.loops[-1][-1]);B,C=map(np.array,(a,b))
        for t in (.25,.5,.75,1):self._lineTo(A*(1-t)**2+2*t*(1-t)*B+t*t*C)
    def _closePath(self):pass
@lru_cache(None)
def loadfont(f):
    tf=TTFont(fonts/(f+'.ttf'))
    return tf.getGlyphSet(),tf.getBestCmap(),tf['head'].unitsPerEm
@lru_cache(None)
def letter(ch,f):
    gs,cm,em=loadfont(f)
    pen=Outline(gs);gs[cm[ord(ch)]].draw(pen)
    loops=[Polygon(np.array(l)/em).buffer(0) for l in pen.loops if len(l)>2]
    geo=symmetric_difference_all(loops).simplify(.0019,preserve_topology=True)
    x1,y1,x2,y2=geo.bounds
    mesh=Surface()
    for poly in ([geo] if geo.geom_type=='Polygon' else geo.geoms):
        chains=[];ends=[]
        for loop in [poly.exterior,*poly.interiors]:
            for pt in list(loop.coords)[:-1]:chains.append((pt[0]-(x1+x2)/2,pt[1]-(y1+y2)/2))
            ends.append(len(chains))
        tri=mapbox_earcut.triangulate_float64(np.array(chains),np.array(ends,'u4'))
        off=len(mesh.v)
        mesh.v.extend((x,-.5,z,0.,-1.,0.,0.,0.) for x,z in chains)
        mesh.i.extend(off+int(i) for i in tri)
        off=0
        for end in ends:
            for i in range(off,end):
                x,z=chains[i]
                a,b=chains[i+1 if i+1<end else off]
                if abs(a-x)+abs(b-z)>.00001:mesh.quad((x,-.5,z),(a,-.5,b),(a,.5,b),(x,.5,z))
            off=end
    return mesh.build(('type',ch,f))
def text3d(s,x,y,z,h,c=GOLD,spacing=1.25,depth=.05,brush=False,m=BRASS):
    for a,ch in zip(each(spacing*h,len(s),x),s):
        if ch!=' ':put(letter(ch,'mashanzheng' if brush else 'notoserifsc'),a,y,z,h,depth,h,c,m)

if __name__=='__main__':setup()

