"""Campus drafting tools. Plans use image pixels, with Y pointing down the page."""
from export import *
from geo import *
from architecture import *
from shapely import Polygon, Point, LineString, box as sbox
from shapely.affinity import rotate as turn
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from scipy.interpolate import splprep, splev
import mapbox_earcut
from collections import Counter

# Extra material IDs for the browser and Blender palette.
HOUR, MINUTE, FACADE, CROWN, GROUND, INDICATOR, WATERFALL, NET = range(33,41)
PX='d8d3c8'
SAND='e4ddcf'
LIME='a6bd73'
GR='92b566'
DARK='6b777b'
BUSH='567e4e'
PLASTER='f4ecde'
RUST='c77155'
ROOFS=('b65441','b86a50','ba614f','ae4e42','a85140','c76d57')
def poly(key,geom,z,c,m):
    if geom.is_empty:return
    if not hasattr(geom,'exterior'):
        for g in geom.geoms:
            poly(key,g,z,c,m)
        return
    geom=orient(geom)
    loops=[np.array(r.coords[:-1]) for r in [geom.exterior,*geom.interiors]]
    p=np.concatenate(loops)
    ends=np.cumsum([len(q) for q in loops]).astype('u4')
    tris=mapbox_earcut.triangulate_float64(p,ends)
    if len(tris)==0:return
    verts=np.zeros((len(p),8),'f4')
    verts[:,:2]=p
    verts[:,5]=1
    k=('footprint',key,len(MESH))
    register(k,verts,tris)
    put(k,0,0,z,1,1,1,c,m)
def edging(coords,z0,z1,c,m):
    mesh=Surface()
    for (x,y),(u,v) in zip(coords,coords[1:]):
        if abs(u-x)+abs(v-y)<.001: continue
        mesh.quad((x,y,z0),(u,v,z0),(u,v,z1),(x,y,z1))
    if mesh.i:
        key=('edge',len(MESH))
        put(mesh.build(key),0,0,0,1,1,1,c,m)
def curve(pts,closed=False,step=4):
    if len(pts)<3:return pts
    p=pts+[pts[0]] if closed else pts
    dist=LineString(p).length
    tck,_=splprep(np.array(p).T,s=0,per=closed,k=min(3,len(p)-1))
    return list(zip(*splev(np.linspace(0,1,max(12,round(dist/step))),tck)))
def dashed(line,w=0.15,dash=3.4,gap=4.2,c='f7f2df',z=.066):
    for i in np.arange(2.,line.length-1,dash+gap):
        x,y=line.interpolate(i).coords[0]
        a,b=line.interpolate(min(i+dash,line.length)).coords[0]
        rect((x+a)/2,(y+b)/2,hypot(b-y,a-x),w,z,c,STRIPE,atan2(b-y,a-x))
def hedge_line(line,h=1.24,w=1.95):
    pts=list(line.coords)
    for (x,y),(u,v) in zip(pts,pts[1:]):
        box((x+u)/2,(y+v)/2,h*.5,hypot(u-x,v-y)+.04,w,h,'689455',HEDGE,atan2(v-y,u-x))
def local_streetlamp(x,y,h=5.3):
    cyl(x,y,h*.5,.095,h,'4a5055',RAIL,7,.65)
    cyl(x,y,.42,.19,.84,'384144',RAIL,7,.74)
    cyl(x,y,h,.29,.14,'416062',RAIL,9,1.35)
    ball(x,y,h+.27,.289,.289,.342,'ffecd0',LAMP,n=7)
def bench(x,y,a):
    with loc(x,y,0,a):
        for p in range(4): box(0,-.23+p*.15,.51,2.35,.115,.098,'ab6941',WOOD)
        for z in (.73,.94):box(0,.28,z,2.35,.075,.16,'ad7044',WOOD)
        for s in (-.94,.94):
            box(s,0,.26,.11,.51,.51,'4b5351',RAIL)
            box(s,.27,.7,.087,.09,.61,'4b5351',RAIL)
def pole(v,dx,dy):
    x,y=v
    bar((x,y,.09),(x,y,4.05),.084,'38655c',RAIL,7)
    bar((x,y,3.5),(x+dx,y+dy,3.5),.07,'38655c',RAIL,6)
    box(x+dx,y+dy,3.71,1.82,.091,1.09,'f1ede1',PAINT)
    ring(x+dx,y+dy+dy*.29,3.1,.258,.048,.046,'dc592b',PAINT,n=12)
def courts(x,y,nx,ny,a=0,tennis=False):
    with loc(x,y,.075,a):
        w=16.1;d=30.5
        rect(0,0,nx*w+2.3,ny*d+2.3,.017,'58a59b',TURF)
        for xc in each(w,nx):
            for yc in each(d,ny):
                with loc(xc,yc,0):
                    W=10.97 if tennis else 14.2
                    D=23.77 if tennis else 27.64
                    rect(0,0,W,D,.039,'5894b5' if tennis else 'cb7963',TURF)
                    rect(0,0,W,.082,.065,'fff0d5',STRIPE)
                    for s in (-1,1):
                        rect(s*W/2,0,.08,D,.065,PALE,STRIPE)
                        rect(0,s*D/2,W,.08,.065,PALE,STRIPE)
                        if tennis:
                            rect(4.115*s,0,.08,D,.065,PALE,STRIPE)
                            rect(0,s*6.4,8.23,.08,.065,PALE,STRIPE)
                        else:
                            rect(0,s*(D/2-2.9),4.95,5.8,.051,'548f95',TURF)
                            ring(0,s*(D/2-5.8),.059,1.8,.084,.018,PALE,STRIPE,n=24)
                            arc(0,s*(D/2-1.45),.061,6.35,.084,.018,PALE,STRIPE,pi,pi if s==1 else 0,28,True)
                            pole((0,s*(D/2+.78)),0,-1.84*s)
                    if tennis:
                        rect(0,0,.08,12.8,.065,PALE,STRIPE)
                        box(0,0,.53,11.5,.024,.91,'506469',NET)
                        box(0,0,.998,11.5,.049,.067,PALE)
                    else:ring(0,0,.064,1.73,.084,.018,PALE,STRIPE,n=24)
        for s in (-1,1):
            for b in each(8.12,nx*2+1):
                cyl(b,s*(ny*d*.5+.98),2.03,.083,4.06,'4b6c6c',RAIL,6)
            for z in (.61,3.98):box(0,s*(ny*d*.5+.98),z,w*nx+.87,.076,.076,'4b6c6c',RAIL)
def track(x,y,scale=1.,grandstand=0):
    with loc(x,y,0,basis=np.diag([scale,scale,1.])):
        line=LineString([(0,-42.15),(0,42.15)])
        for i,(r,c,z) in enumerate([(51,'7aaba0',.088),(46.6,'ca6753',.106),(36.5,'6fa363',.115)]):
            poly('stadium',line.buffer(r,quad_segs=32),z,c,TURF)
        for j in range(9):
            radius=36.56+j*1.22
            outline=line.buffer(radius,quad_segs=32).boundary
            poly('lanes',outline.buffer(.085 if j in (0,8) else .051),.127,'fff3d9',STRIPE)
        for s in (-1,1):
            for j in range(8):
                rect(s*(37.2+1.22*j),s*(-40+3.77*j),1.16,.15,.129,PALE,STRIPE)
            rect(s*41.5,s*42,9.95,.21,.129,PALE,STRIPE)
            for h in (-25,0,25):rect(s*41.55,h,9.87,.082,.129,PALE,STRIPE)
        for j in range(14):
            rect(0,(j-6.5)*7.5,66,7.5,.139,'79b868' if j%2==0 else '70ac61',TURF)
        for s in (-1,1):
            rect(s*33,0,.172,105,.166,PALE,STRIPE)
            rect(0,s*52.5,66,.172,.166,PALE,STRIPE)
            for w,d in ((40.4,16.5),(18.35,5.52)):
                for t in (-1,1):
                    rect(t*w/2,s*(52.5-d*.5),.156,d,.164,PALE,STRIPE)
                rect(0,s*(52.5-d),w,.156,.164,PALE,STRIPE)
            for t in (-1,1):
                box(t*3.65,52.58*s,1.36,.14,.14,2.46,PALE,STRIPE)
                bar((t*3.65,52.58*s,2.58),(t*3.65,54.1*s,.18),.056,PALE,STRIPE)
            box(0,52.58*s,2.58,7.4,.14,.14,PALE,STRIPE)
            for k in each(.57,13):bar((k,52.58*s,2.58),(k,54.1*s,.18),.013,'ccd2cf',NET,4)
            cyl(0,s*41.5,.167,.186,.02,PALE,STRIPE,10)
            arc(0,s*41.5,.163,9.15,.18,.019,PALE,STRIPE,1.85,pi/2-.925+(pi if s>0 else 0),28,True)
        rect(0,0,66,.144,.161,PALE,STRIPE)
        ring(0,0,.163,9.15,.17,.02,PALE,STRIPE,n=48)
        if grandstand:
            with loc(61*grandstand,0,.09,pi if grandstand>0 else 0):
                slab(-3,0,14,105,0,6.8,'e3ddcc')
                for j in range(15):
                    h=7.44-j*.452
                    box(-4+j*.96,0,h/2,.97,98,h,'c6c8c7',CONC)
                    for u in each(12,8):
                        box(-4+j*.96,u,h+.215,.55,10.5,.39,(('007ea5','62a133','f1ab3c','b31735','b31735','e3a03d','41a78b','3788af')[int((u+42)/12)] if grandstand<0 else ('619bb0','569ab6','8caec7','e9915e')[((j//4)+int(u/12))%4]),PAINT)
                for u in each(11.9,10):
                    box(-8,u,7.45,.76,.79,14.9,'e6e5da')
                    beam((-9,u,15.03),(6,u,17.4),.32,.61,'e6ebeb',RAIL)
                    bar((-8,u,10.54),(-.1,u,16.34),.091,'adb1b0',RAIL)
                for j in range(12):
                    box(-9.2+j*1.42,0,15.35+.23*j,1.51,108,.39,('982d29' if grandstand<0 else 'dfe9e4' if j%2==0 else 'c4d3d3'),PAINT,basis=rot(-.16,1))
            for s in (-1,1):
                for j in (-56,56):
                    cyl(j,s*63,13,.31,26,'bbc7c6',RAIL,8,.58)
                    box(j,s*63,25.88,5,.6,1.98,'6c818a',RAIL)
                    for t in each(.86,5,j):
                        box(t,s*62.68,25.85,.748,.48,1.65,'fff6dd',LAMP)
def building(w,d,n,kind,roof=None,bay=3.86,entrance=True,seed=0,offset=0):
    """Recessed bays, cornices, pilasters, roof ridges and mechanical enclosures."""
    pal=[
        ('dfbd90','b99a77','f5e3c7','467189'),
        ('b56750','a6866f','ecd6b9','45677b'),
        ('d9dcd7','b0aaa1','fdf7e8','516d80'),
        ('bdc4c3','898d8e','eeede4','466574'),
        ('c2ad91','93826a','e7d5b5','4c6677'),
        ('d69e79','bb8e74','f5dfbf','456474'),
        ('ebdfc4','b3997b','fff0d9','3e6376'),
    ]
    c,base,trim,glass=pal[kind]
    step=3.48 if n>6 else 3.85
    h=step*n+.63+offset
    rr=roof or ('flat' if kind in (2,3,4) else ROOFS[seed%len(ROOFS)])
    slab(0,0,w,d,0,h,c,BRICK if kind in (1,5) else STONE)
    slab(0,0,w+.24,d+.24,0,step+.37,base,STONE)
    for z,b in ((.41,.31),(step+.48,.41),(h-.93,.23),(h,.48)):
        box(0,0,z,w+.64,d+.64,b,trim)
    for side in range(4):
        bw,bd=(w,d) if side%2==0 else (d,w)
        with loc(a=side*pi*.5):
            y=-bd/2
            num=max(1,round((bw-1.2)/bay))
            pitch=(bw-1.21)/num
            for j,u in enumerate(each(pitch,num)):
                door=entrance and side in (0,2) and bw>=27 and abs(u)<4.18
                ww=pitch*(.74 if door else .59 if kind!=1 else .55)
                if kind in (0,6,1) and (j%3==0 or door):
                    box(u-pitch*.5,y-.184,.5*h,.47 if not door else .69,.481,h-.64,trim)
                for l in range(n):
                    z=l*step+step*.57+.42
                    if door and not l:
                        box(u,y-.35,2.07,pitch-.47,.31,3.95,'344c58',GLASS)
                        box(u,y-.537,2.07,.083,.072,3.91,trim,RAIL)
                        continue
                    if kind==6 and l==n-1 and n<7 and side in (0,2):
                        window(u,y,z-1.24,ww,2.58,True,trim,glass,1,1,.2)
                        continue
                    box(u,y-.165,z,ww+.26,.36,step*.59+.27,tone(trim,.91))
                    box(u,y-.346,z,ww,.088,step*.59,glass if (l+3*j+seed)%5 else '658191',GLASS)
                    box(u,y-.419,z,.067,.051,step*.59,'c4c7c1',RAIL)
                    box(u,y-.416,z+.51,ww,.053,.065,'d4d2c4',RAIL)
                    box(u,y-.25,z-step*.295-.045,ww+.49,.68,.143,trim)
                if kind==1 and j%5==1:
                    box(u+pitch*.5,y-.144,h*.5,.29,.38,h-.21,trim)
            for s in (-1,1):
                box((bw*.5-.37)*s,y-.057,h*.5,.815,.53,h-.21,trim)
            if entrance and side in (0,2) and bw>=27:
                box(0,y-1.186,4.29,11.47,3.38,.65,trim)
                box(0,y-1.185,4.639,11.66,3.43,.08,'a6987e',RAIL)
                for u in (-5.03,5.03):box(u,y-2.45,2.18,.63,.66,4.33,trim)
                stair(0,y-4.32,.071,11.54,4,.13,.51,rails=False)
                slab(0,y-1.1,11.56,2.4,.02,.58,base,CONC)
    if rr=='flat':
        box(0,0,h+.32,w,d,.19,'b1b1ab',CONC)
        for s in (-1,1):
            box(0,s*(d*.5-.14),h+.676,w,.22,.71,trim)
            box(s*(w*.5-.14),0,h+.676,.22,d,.71,trim)
        if w>=13 and d>=12:
            box(w*.21,.18*d,h+1.55,6.55,5.12,2.85,'dedbd3')
            box(w*.21,.18*d,h+2.96,6.89,5.36,.33,'aab1b0')
            for i in each(2.52,min(5,int(w/5)), -w*.18):
                box(i,-.24*d,h+1.,1.99,2.3,1.13,'c3c8c6',RAIL)
                cyl(i,-.24*d,h+1.64,.74,.16,'75848a',RAIL,n=12)
        return h+3.2
    rise=min(w,d)*.138
    ridge(0,0,h+.31,w+1.38,d+1.38,rise,rr,cut=min(w,d)*.498)
    for s in (-1,1):
        for t in (-1,1):
            a=min(w,d)*.498
            bar((s*(w*.5+.68),t*(d*.5+.68),h+.31),(s*(w*.5+.68-a),t*(d*.5+.68-a),h+.31+rise),.135,tone(rr,1.15),ROOF,6)
    box(0,0,h+.38+rise,max(.39,w-min(w,d)),max(.39,d-min(w,d)),.25,tone(rr,1.15),ROOF)
    if w>=42 and d>=14:
        for s in (-1,1):
            for t in (-1,1):
                u=s*w*.28
                box(u,t*(d*.5-3.79),h+1.13,2.1,2.97,1.48,trim)
                box(u,t*(d*.5-2.29),h+1.44,1.47,.12,.67,'6a6d6e',RAIL)
                ridge(u,t*(d*.5-3.78),h+1.86,2.61,3.28,.75,rr)
    return h+.4+rise

class Site:
    def __init__(self,code,scale,x0,y0):
        self.code=code
        self.scale=scale
        self.origin=x0,y0
        self.trees=[]
        self.roads=[]
        self.paths=[]
        self.walks=[]
        self.aprons=[]
        self.footprints=[]
        self.forbid=[]
        self.polys=[]
        self.places={}
        self.rng=random.Random(1902 if code=='mx' else 1953)
        self.seq=Counter()
        self.rows=[]
        self.street_info=[]
        self.patches=[]
        self.keys={}
    def xy(self,x,y):
        return (round((x-self.origin[0])*self.scale,4),round((self.origin[1]-y)*self.scale,4))
    def coords(self,pts):return [self.xy(*p) for p in pts]
    def shape(self,pts,smooth=False):
        pp=self.coords(pts)
        return Polygon(curve(pp,True,3) if smooth else pp).buffer(0)
    def square(self,x,y,w,d,a=0):
        x,y=self.xy(x,y)
        hw=w*self.scale*.5;hd=d*self.scale*.5
        return turn(sbox(x-hw,y-hd,x+hw,y+hd),a)
    def ground(self,boundary,watercut=None):
        self.boundary=self.shape(boundary)
        geom=self.boundary
        if watercut is not None:geom=geom.difference(watercut)
        with loc(name='场地/草地与地台'):
            poly('land',geom,0,'a0bb77',GRASS)
            for g in getattr(geom,'geoms',[geom]):
                edging(list(g.exterior.coords),-6.92,0,'c1c1ae',STONE)
                for ringg in g.interiors:edging(list(ringg.coords),-6.92,0,'a69c87',STONE)
            poly('base',self.boundary.buffer(1.8,join_style='round'),-6.91,'d9ddd5',GROUND)
            edging(list(self.boundary.buffer(1.8).exterior.coords),-10.4,-6.9,'e7ebe5',STONE)
        self.areas(geom,'grass')
    def areas(self,geom,k):
        if geom.is_empty:return
        for poly0 in getattr(geom,'geoms',[geom]):
            if hasattr(poly0,'exterior'):
                def arr(r):return [[round(x,2),round(y,2)] for x,y in r.coords]
                self.polys.append([k,arr(poly0.exterior),*[arr(r) for r in poly0.interiors]])
    def site_area(self,geom,c=PX,m=PAVING,z=.045,avoid=True,key='paving'):
        with loc(name='场地/'+key):
            poly(key,geom,z,c,m)
        self.areas(geom,key)
        if avoid:self.forbid.append(geom)
    def rect(self,x,y,w,d,*args,**kwargs):
        self.site_area(self.square(x,y,w,d),*args,**kwargs)
    def pin(self,key,x,y,h):
        self.places[key]=[*self.xy(x,y),h]
    def major(self,key,cb,x,y,w,d,h,srcx=0,srcy=0,k=1,rot0=0):
        X,Y=self.xy(x,y)
        self.pin(key,x,y,h)
        with loc(X,Y,0,a=radians(rot0),name='地标/'+key):
            with loc(-srcx*k,-srcy*k,0,basis=np.diag([k,k,k])):cb()
        outline=self.square(x,y,w,d,rot0)
        self.exclude(outline,key)
    def exclude(self,geom,key='',style='house'):
        self.forbid.append(geom.buffer(1.7))
        self.footprints.append((key,geom))
        self.areas(geom,style)
    def build(self,label,x,y,w,d,n,kind=0,a=0,key='',roof=None,entrance=True,bay=3.86):
        self.seq[label]+=1
        path='楼群/'+label+'/'+label+' %02d'%self.seq[label]
        X,Y=self.xy(x,y)
        W=w*self.scale;D=d*self.scale
        with loc(X,Y,0,radians(a),path):
            h=building(W,D,n,kind,roof,bay,entrance,self.seq[label]+round(x*11+y),.0187*(len(self.footprints)%13))
        geom=self.square(x,y,w,d,a)
        self.exclude(geom,key)
        self.aprons.append(geom.buffer(2.48,join_style='mitre'))
        if key:self.pin(key,x,y,h)
    def road(self,pts,w=10,smooth=False,lined=True,trees=0,walk=False,c=None,off=0):
        pts=self.coords(pts)
        line=LineString(curve(pts) if smooth else pts)
        path=w*.5
        if walk:
            self.paths.append(line)
            zone=line.buffer(path,quad_segs=5)
            self.walks.append(zone)
            self.areas(zone,'walk')
            self.forbid.append(zone)
        else:
            self.roads.append((line,w))
            zone=line.buffer(path+2.65,quad_segs=9)
            self.forbid.append(zone)
            self.areas(line.buffer(path,quad_segs=6),'road')
            with loc(name='场地/校园道路'):
                if lined:
                    if w>=16:
                        for side in (-1,1):
                            ln=line.offset_curve(side*.21)
                            poly('solid',ln.buffer(.065),.096,'f5cd72',STRIPE)
                            dashed(line.offset_curve(side*w*.225),.14,3.14,5.01,z=.097)
                    else:dashed(line,.136,2.65,4.63,'fcf3d7',.096)
                    for side in (-1,1):
                        ln=line.offset_curve(side*(path-.44))
                        poly('border',ln.buffer(.069),.095,'f4f3dd',STRIPE)
        if trees:
            for s in (-1,1):
                for subline in getattr((ln:=line.offset_curve((path+3.98)*s)),'geoms',[ln]):
                    self.rows.append((subline,trees))
    def walk(self,pts,w=4,smooth=False,**kw):self.road(pts,w,smooth,False,walk=True,**kw)
    def roads_done(self):
        with loc(name='场地/步径'):
            poly('walk',unary_union(self.walks),.036,'e3dacc',PAVING)
            poly('apron',unary_union(self.aprons),.022,'d7d8cd',PAVING)
        with loc(name='场地/道路铺装'):
            for rad,z,c,m in ((2.55,.057,'dddcd2',PAVING),(.44,.061,'ecede4',STONE),(0,.07,DARK,ROAD)):
                combined=unary_union([ln.buffer(w*.5+rad,quad_segs=9) for ln,w in self.roads])
                poly('street',combined,z,c,m)
    def zebra(self,x,y,w,ang=0):
        with loc(*self.xy(x,y),.103,radians(ang),'场地/斑马线'):
            for u in each(1.03,round(w/1.03)):
                rect(u,0,.47,3.38,0,'f7f7ea',STRIPE)
    def pond(self,pts,h=-.45,river=False,crossings=None):
        geo=self.shape(pts,True)
        self.forbid.append(geo)
        self.areas(geo,'water')
        with loc(name='场地/水系驳岸'):
            poly('water',geo,h,'4d9fa6',WATER)
            bank=geo.buffer(.72).difference(geo.buffer(-.54))
            edge=geo.exterior
            if crossings is not None:
                bank=bank.difference(crossings)
                edge=edge.difference(crossings)
            for part in getattr(edge,'geoms',[edge]):
                edging(list(part.coords),h-.21,.145,'a89f8b',CONC)
            poly('banks',bank,.151,'e8d9bb',STONE)
            if not river:
                poly('rim',geo.buffer(2.7).difference(geo.buffer(.55)),.015,'7c9f5c',HEDGE)
        return geo
    def field(self,x,y,scale,grandstand,key=None):
        X,Y=self.xy(x,y)
        with loc(name='运动/田径场'):track(X,Y,scale,grandstand)
        self.exclude(LineString([(X,Y-u*scale) for u in (-42.15,42.15)]).buffer(51*scale),'','field')
        if grandstand:
            self.exclude(sbox(X-11*scale+grandstand*61*scale,Y-56*scale,X+11*scale+grandstand*61*scale,Y+56*scale))
        if key:self.pin(key,x,y,1)
    def courts(self,x,y,nx,ny,a=0,tennis=False,key=None):
        X,Y=self.xy(x,y)
        with loc(name='运动/球场'):courts(X,Y,nx,ny,radians(a),tennis)
        self.exclude(self.square(x,y,(nx*16.1+2)/self.scale,(ny*30.5+2)/self.scale,a),'','court')
        if key:self.pin(key,x,y,4)
    def grove(self,x,y,w,d,count,h=9,kind=0):
        self.patches.append((self.square(x,y,w,d),count,h,kind))
    def row(self,x,y,x2,y2,density=9,h=10,kind=0):
        row=LineString(self.coords([(x,y),(x2,y2)]))
        self.rows.append((row,(density,h,kind)))
    def plant(self,x,y,h=9,kind=0):
        self.trees.append([*self.xy(x,y),h,kind])
    def plant_all(self,count):
        from shapely import prepare,contains_xy
        import random
        rng0=self.rng
        allowed=self.boundary.buffer(-3).difference(unary_union(self.forbid).buffer(.77))
        prepare(allowed)
        if self.code=='mx':
            corridors=[sbox(-71,-641,71,-532),sbox(-110,-522,110,-454),sbox(-43,69,43,129),sbox(-32,84,34,167),sbox(-25,-150,25,-45)]
        else:
            corridors=[sbox(-16,19,16,129),sbox(-86,-18,-12,19),sbox(-28,-44,31,10),sbox(-19,-214,19,-149)]
        buffer=unary_union(corridors)
        self.trees=[p for p in self.trees if not buffer.contains(Point(p[0],p[1]))]
        allowed=allowed.difference(buffer)
        prepare(allowed)
        grid=defaultdict(list)
        def try_at(x,y,h,kind=0,margin=.29):
            if not contains_xy(allowed,x,y):return False
            a,b=int(x//6),int(y//6)
            for i in range(a-1,a+2):
                for j in range(b-1,b+2):
                    for x2,y2,h2 in grid[i,j]:
                        if (x-x2)**2+(y-y2)**2<((h+h2)*margin)**2:return False
            grid[a,b].append((x,y,h))
            self.trees.append([round(x,2),round(y,2),round(h,2),kind])
            return True
        with loc(name='场地/行道灯具'):
            for ln,p in self.rows:
                if isinstance(p,tuple):pitch,h,kind=p
                else:pitch,h,kind=p,10.6,0
                for i,t in enumerate(np.arange(3.51,ln.length,pitch)):
                    x,y=ln.interpolate(t).coords[0]
                    if i%5==1 and h>=8 and contains_xy(allowed,x,y):
                        local_streetlamp(x,y)
                    else:try_at(x,y,h*rng0.uniform(.84,1.18),kind,.217)
        self.patches.append((allowed,count,9.1,0))
        for region,n,h,kind in self.patches:
            x1,y1,x2,y2=region.bounds
            attempts=0
            while n and attempts<64000:
                x=rng0.uniform(x1,x2);y=rng0.uniform(y1,y2)
                if try_at(x,y,h*rng0.uniform(.63,1.38),kind,.29):
                    n-=1
                attempts+=1
                if attempts>n*10+2200 and region is not allowed:break
        print(self.code,len(self.trees),'trees',len(self.footprints),'building / sport outlines',flush=True)
    def meta(self):
        return dict(campus=self.code,places=self.places,streets=self.street_info,
                    blocks=[dict(key=key or '',outline=[[round(x,3),round(y,3)] for x,y in geom.exterior.coords]) for key,geom in self.footprints if hasattr(geom,'exterior')],
                    bounds=[round(a,2) for a in self.boundary.bounds],
                    polys=self.polys,trees=self.trees,roads=[[[round(x,2),round(y,2)] for x,y in ln.coords] for ln,w in self.roads],
                    edges=[[[round(x,2),round(y,2)] for x,y in ln.coords] for ln in self.paths])
