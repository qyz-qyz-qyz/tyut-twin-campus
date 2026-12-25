"""DJI 0216 01:16. Curved sports hall with a pleated metal entrance facade."""
from architecture import *
SILVER='c1c8cb'
ALU='9aa5ac'
GLAZE='488198'
DARK='46555f'

def arena():
    with loc(a=pi/2,name='金属折板与玻璃幕墙'):
        # Wall along an ellipse, with the principal entrance facing local -Y.
        w=62.1
        d=47.4
        def p(a,z,ofs=0):return ((w+ofs)*sin(a),-(d+ofs)*cos(a),z)
        def panel(a,b,z,h,c,m=RAIL,depth=.26,out=0):
            beam(p(a,z+h/2,out),p(b,z+h/2,out),depth,h,c,m)
        for i in range(-66,66):
            a=i*pi/66
            b=(i+1)*pi/66
            angle=(a+b)*.5
            under=abs(angle)<=10*pi/66
            entry=abs(angle)<=.798
            fringe=1.029<abs(angle)<1.578 or abs(angle)>2.37
            high=29.0
            glass=entry or fringe
            panel(a,b,.01,high-.01,'485960' if glass else SILVER,GLASS if glass else RAIL,.4,-.51)
            if glass:
                cut=18.97 if entry else 15.8
                panel(a,b,.141,cut,GLAZE,GLASS,.152,-.185)
                for k in range(2):
                    r=a+(b-a)*k*.5
                    bar(p(r,0),p(r,cut),.069,DARK,RAIL,6)
                for j in range(12):
                    panel(a,b,j*cut/11,.089,DARK,RAIL,.159,.025)
                if not entry:panel(a,b,cut,high-cut,SILVER)
                if under:
                    panel(a,b,0,4.17,'374951',GLASS,.178,.23)
            else:
                for z in each(1.81,16,14.516):panel(a,b,z,.025,'8d9a9e',RAIL,.034,-.279)
            panel(a,b,28.836,.224,'9ca5a6',RAIL,.481)
        for i in range(-10,10):
            a=i*.081
            b=a+.081
            k=1-abs(i+.5)/10
            h=26.32+5.24*sin(k*pi/2)
            lo=p(a,3.964,.162)
            hi=p(a,h,1.091)
            crest=p(a+.041,h+.661,2.229)
            end=p(b,28.98,.226)
            wedge=Surface()
            wedge.tri(lo,crest,hi)
            wedge.tri(lo,p(a+.018,3.964,.149),crest)
            wedge.quad(p(a+.014,18.92,.146),p(b,18.92,.146),end,crest)
            wedge.tri(hi,crest,p(a,28.88,-.301))
            wedge.tri(crest,end,p(a,28.88,-.301))
            put(wedge.build(('sawtooth',i)),0,0,0,1,1,1,'ccd2d4' if i%3 else 'bac5ca',RAIL)
            beam(lo,crest,.124,.137,SILVER,RAIL)
            beam(hi,crest,.121,.117,'e4e6e3',RAIL)
            for t in range(1,16):
                v=np.array(lo)+(np.array(crest)-lo)*t/16
                q=np.array(lo)+(np.array(hi)-lo)*t/16
                beam(q,v,.023,.023,'969fa3',RAIL)
            if i%2==0:box(*p(a,2.086,2.391),.47,.51,4.17,'cfd3d1')
            panel(a,b,3.699,.61,'a1abaf',RAIL,5.23,2.191)
        put(tube(112),0,0,28.864,w-.414,d-.41,.296,'c2cacc',RAIL)
        put(sphere(64),0,0,28.868,w-.925,d-.913,2.743,'cbd2d5',RAIL)
        for k in each(3.2,31):
            dd=46.512*sqrt(1-(k/61.29)**2)
            with loc(k,0,28.91,pi/2):
                arc(0,0,0,dd,.142,.151,'9aabb4',RAIL,n=28,ry=2.755*dd/46.512)
        with loc(name='入口平台与台阶'):
            box(0,-52.242,3.784,34,5.076,.508,'a5adb1')
            for x in each(5.48,7):box(x,-53.943,1.884,.457,.634,3.763,'979e9e')
            for side in (-1,1):
                box(side*4.323,-49.85,6.232,.81,.907,4.389,'bdc5c6',RAIL)
                with loc(side*28.397,-52.121,.04,-side*pi/2):
                    stair(0,0,0,4.172,24,.166,.491,'a8b0b2')
            box(0,-49.832,8.664,9.477,1.155,1.321,'bac1c1',RAIL)
            for x in each(1.22,6):
                box(x,-49.834,5.722,1.145,.146,3.359,'416b7b',GLASS)
                box(x-.614,-49.986,5.722,.076,.147,3.359,'9aa69f',RAIL)
            for side in (-1,1):
                for u in range(19):box(side*(4.842+u*.646),-54.573,4.512,.031,.056,1.046,ALU,RAIL)
                box(side*10.667,-54.573,5.077,11.978,.076,.068,ALU,RAIL)

