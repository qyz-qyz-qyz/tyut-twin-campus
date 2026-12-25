from architecture import *

CINNABAR='b33523'; JADE='21665f'; FOREST='1c4945'; BLUEGREEN='1a3e52'; TILE='4b5662'; DGT='d8a351';RUBY='802819'
def tiled_roof(x,y,z,w,d,h,flourish=.9,ridge_ratio=.75,finials=True,lines=True):
    """Swept hips; t runs from eave to ridge. Tile caps sit directly on the roof surface."""
    half=(w*.5,d*.5)
    ridge=w*.5*ridge_ratio
    key=('tile',w,d,h,flourish,ridge_ratio)
    def v(i,u,t):
        f=(i%2==0)
        a,b=half if f else half[::-1]
        span=(a+(ridge-a)*t) if f else (a*(1-t))
        cross=b*(1-t) if f else b+(ridge-b)*t
        pos=(span*u,-cross) if f else (cross,span*u)
        side=1 if i<2 else -1
        return (side*pos[0],side*pos[1], h*t**1.65+flourish*(abs(u)**4*(1.-t)**2+t**8*(abs(u)**8 if f else 1)*.24))
    if key not in MESH:
        mesh=Surface()
        for i in range(4):
            n=38 if i%2==0 else 18
            for j in range(n):
                u0=2*j/n-1;u1=2*(j+1)/n-1
                for k in range(9):
                    a,b,c,e=v(i,u0,k/9),v(i,u1,k/9),v(i,u1,(k+1)/9),v(i,u0,(k+1)/9)
                    if i%2 and k==8:mesh.tri(a,b,c)
                    else:mesh.quad(a,b,c,e)
                a=v(i,u0,0);b=v(i,u1,0)
                mesh.quad((a[0],a[1],a[2]-.19),(b[0],b[1],b[2]-.19),b,a)
                mesh.tri((b[0],b[1],b[2]-.19),(a[0],a[1],a[2]-.19),(0,0,-.45))
        mesh.build(key)
    with loc(x,y,z):
        put(key,0,0,0,1,1,1,TILE,ROOF)
        for i in range(4):
            def trace(u,r,c0,n=9):
                for j in range(n):
                    bar(v(i,u,j/n),v(i,u,(j+1)/n),r,c0,ROOF,6)
            trace(-1,.159,'646d71')
            if lines:
                n=max(5,round((w if i%2==0 else d)/.26))
                for j in range(n):
                    u=2*(j+.5)/n-1
                    trace(u,.057,'69747b',5)
                    p=v(i,u,0)
                    ball(*p,.072,.073,.082,'53626a',ROOF,n=6)
            n=28
            for j in range(n):
                a=v(i,2*j/n-1,0);b=v(i,2*(j+1)/n-1,0)
                for r,c0,th in ((.19,FOREST,.087),(.28,DGT,.034)):
                    bar((a[0],a[1],a[2]-r),(b[0],b[1],b[2]-r),th,c0,WOOD,6)
            a,b,c=v(i,-1,0)
            if finials:
                for j in range(5):
                    p=v(i,-1,.026+j*.045)
                    cyl(*np.add(p,[0,0,.19]),.119,.35,'797976',n=7,top=.5)
                    ball(*np.add(p,[.015,0,.41]),.081,.13,.106,'828483',n=6)
                bar((a,b,c-.27),(a,b,c-.62),.026,COP,BRASS,6)
                cyl(a,b,c-.79,.146,.29,COP,BRASS,8,.43)
                ball(a,b,c-.98,.063,.062,.1,GOLD,BRASS,n=6)
                bar((a,b,c),(a*1.028,b*1.028,c+.49),.128,'667179',ROOF,8,.21)
        for j in range(20):
            bar(v(0,j/10-1,1),v(0,(j+1)/10-1,1),.174,'676d72',ROOF,n=9)
        for s in (-1,1):
            a,b,c=v(0,s,1)
            bar((a,b,c),(a+.18*s,0,c+.63),.21,TILE,ROOF,7,.62)
            bar((a+.18*s,0,c+.63),(a+.44*s,0,c+.84),.14,TILE,ROOF,7,.12)
def dougong(x,y,z,size=1,ornate=False):
    with loc(x,y,z,basis=np.eye(3)*size):
        for j in range(3):
            r=.24+j*.178
            box(0,0,j*.218,r*3.1,r*.81,.17,[JADE,CHERRY,FOREST][j],WOOD)
            box(0,0,j*.218,r*.79,r*3.27,.149,[FOREST,BLUEGREEN,JADE][j],WOOD)
            for s in (-1,1):
                box(r*1.37*s,0,.081+j*.22,.23,.33,.17,BLUEGREEN,WOOD)
                box(0,r*1.45*s,.081+j*.22,.24,.245,.18,JADE,WOOD)
                box(0,r*1.594*s,.096+j*.22,.132,.051,.105,DGT,BRASS)
                if ornate:
                    for k in (-1,1):
                        box(.68*r*s,1.23*r*k,j*.21,.19,.32,.174,CHERRY,WOOD)
                        ball(r*s*.66,r*k*1.46,j*.21,.09,.068,.064,DGT,BRASS,n=6)
        box(0,0,.664,1.98,.27,.14,FOREST,WOOD)
def datong():
    with loc(0,563,.56,pi,'04 Datong arch'):
        # South face, inscription viewed from the library
        box(0,0,-.72,35.6,19,1.51,'d9c9b6',PAVING)
        for s in (-1,1):
            with loc(s*17.55,0,0,pi/2):balustrade(0,0,.08,18.8)
            balustrade(s*14.55,-9.21,.08,5.9)
            balustrade(s*14.55,9.21,.08,5.9)
            for y in (-10.25,10.25):box(s*11.82,y,-.05,.55,3.1,.67,BONE)
        for k in range(5):
            box(0,-9.37-(k+.5)*.45,-.043-k*.109,23.31,.458,.23,'c9b9ac')
            box(0,9.37+(k+.5)*.45,-.043-k*.109,23.31,.458,.23,'c9b9ac')
        for u in (-9.9,-5,5,9.9):
            h=12.55 if abs(u)<6 else 9.71
            for z,w,depth in ((.2,1.98,.29),(.43,1.77,.17),(1.34,1.52,1.69),(2.28,1.69,.21)):
                box(u,0,z,w,w,depth,PALE)
            for z,r,h2 in ((2.46,.96,.19),(2.61,.79,.17),(2.75,.92,.16),(2.89,.81,.16),(3.06,.71,.24),(3.24,.59,.13)):
                cyl(u,0,z,r,h2,IVORY,n=16)
            for a in each(tau/16,16):
                ball(u+.75*sin(a),.75*cos(a),2.88,.125,.122,.27,PALE,n=6)
            cyl(u,0,(h+3.19)*.5,.469,h-3.19,CINNABAR,WOOD,n=24,top=.87)
            for s in (-1,1):
                disc(u,s*.77,1.35,.595,BONE,STONE,.1,24)
                ring(u,s*.84,1.35,.5,.035,.04,PALE,STONE,28,False)
                for t in each(tau/8,8):
                    box(u+.28*sin(t),s*.852,1.35+.28*cos(t),.15,.05,.27,PALE,basis=rot(t,1))
            for z,r,col in ((3.32,.49,JADE),(3.41,.49,DGT),(3.53,.49,BLUEGREEN),(6.1,.465,COP),(7.88,.472,FOREST),(8.11,.47,DGT),(9.23,.45,BLUEGREEN)):
                cyl(u,0,z,r,.093,col,BRASS if col==DGT else WOOD,n=24)
        for mid,width,z in ((-7.45,5.1,8.32),(7.45,5.1,8.32),(0,10.3,10.45)):
            main=not mid
            box(mid,0,z,width,.53,2.42,RUBY,WOOD)
            for k in (-1,1):
                box(mid,0,z+1.17*k,width+.69,.84,.36,BLUEGREEN,WOOD)
                for e in (-1,1):box(mid,0,z+1.17*k+e*.19,width+.69,.88,.056,DGT,BRASS)
                for x in each(.405,int(width/.406),mid):
                    box(x,k*.46,z+1.172,.238,.11,.238,DGT,BRASS,basis=rot(pi/4,1))
                    box(x,k*.531,z+1.172,.183,.04,.184,JADE,PAINT,basis=rot(pi/4,1))
                    box(x,k*.482,z-1.166,.183,.11,.183,COP,BRASS,basis=rot(pi/4,1))
                for s in (-1,1):
                    if k>0:beam((mid+width*.44*s,0,z-1.93),(mid+width*.282*s,0,z-1.27),.67,.37,FOREST,WOOD)
                    beam((mid+width*.44*s,k*.36,z-1.93),(mid+width*.282*s,k*.36,z-1.27),.041,.072,DGT,BRASS)
                for xx in each(1.38,int(width/1.38),mid):
                    box(xx,k*.29,z,1.3,.095,1.64,FOREST,WOOD)
                    box(xx,k*.36,z,1.13,.09,1.52,RUBY,WOOD)
                    for v in each(pi/4,8):
                        box(xx+.391*sin(v),k*.438,z+.391*cos(v),.126,.09,.37,COP,BRASS,basis=rot(v,1))
                    ring(xx,k*.49,z,.336,.043,.06,DGT,BRASS,n=16,flat=False)
                    disc(xx,k*.504,z,.207,GOLD,BRASS,n=10)
            if main:
                for side,string in ((0,'坊同大'),(pi,'良俊崇登')):
                    with loc(a=side):
                        box(0,-.56,z,4.76,.24,2.13,DGT,BRASS)
                        box(0,-.712,z,4.59,.12,1.93,BLUEGREEN,WOOD)
                        box(0,-.81,z,4.38,.1,1.71,'20242e',WOOD)
                        text3d(string,0,-.91,z,1.12 if side==0 else .969,GOLD,1.13,.084,True)
            for x in each(1.52,9 if main else 4,mid):dougong(x,0,z+1.61,1.13,True)
            box(mid,0,z+2.53,width+2.49,2.07,.31,RUBY,WOOD)
            tiled_roof(mid,0,z+2.88,width+3.44,4.35 if main else 3.68,1.87 if main else 1.48,1.18,ridge_ratio=.73)
def hall_segment(x,y,w,d,z,scale=1.,main=False):
    with loc(x,y,z,basis=np.eye(3)*scale):
        box(0,1.24,2.87,w-3.77,d-4.42,5.75,RUBY,WOOD)
        for k in (0,pi/2,pi,pi*1.5):
            with loc(a=k):
                a,b=(w,d) if k in (0,pi) else (d,w)
                n=round(a/4.24)
                for u in each(a/n,n+1):
                    cyl(u,-b/2,.27,.556,.54,PALE,n=16,top=.9)
                    cyl(u,-b/2,2.92,.357,5.42,CINNABAR,WOOD,16,.876)
                    for h,c in ((.63,DGT),(4.78,DGT),(4.93,FOREST)):
                        cyl(u,-b/2,h,.358,.115,c,WOOD,n=16)
                for u in each(a/n,n):
                    if k in (0,pi):
                        v=-b/2+(3.36 if k==0 else .885)
                        box(u,v,2.47,a/n-.61,.19,4.62,'722a22',WOOD)
                        box(u,v-.12,2.99,a/n-1.1,.16,2.84,'482e24',GLASS)
                        for f in each((a/n-1.1)/6,7,u):box(f,v-.25,2.644,.094,.138,3.66,CINNABAR,WOOD)
                        for f in each(.493,7,2.99):box(u,v-.23,f,a/n-.82,.125,.081,CINNABAR,WOOD)
                    for h in (4.94,5.32):
                        box(u,-b/2-.02,h,a/n,.53,.31,FOREST,WOOD)
                        box(u,-b/2-.315,h+.11,a/n,.08,.057,DGT,BRASS)
                    for f in each(a/n/5,5,u):
                        box(f,-b/2-.265,5.14,.315,.145,.32,COP,BRASS,basis=rot(.785,1))
                for u in each(a/(2*n),n*2):dougong(u,-b/2,5.55,1.27)
        box(0,0,6.43,w+2,d+2,.59,JADE,WOOD)
        tiled_roof(0,0,6.96,w+5.68,d+5.68,5.53 if main else 5.14,1.43,.68)
        if main:
            box(0,0,9.71,w-7.7,d-7.7,5.51,RUBY,WOOD)
            for k in range(4):
                with loc(a=k*pi/2):
                    a,b=(w-7.7,d-7.7) if k%2==0 else (d-7.7,w-7.7)
                    for u in each(2.9,round(a/2.9)):
                        cyl(u,-b/2,10.94,.233,3.55,CINNABAR,WOOD)
                        dougong(u,-b/2,11.79,1.57)
                    box(0,-b/2,11.59,a,.5,.52,JADE,WOOD)
                    box(0,-b/2-.28,11.55,a,.072,.064,DGT,BRASS)
            tiled_roof(0,0,13.02,w-.91,d-.91,7.49,1.8,.78)
def great_hall():
    with loc(0,648,0,0,'05 Mingxiang auditorium'):
        box(0,0,.42,154,36,3.46,'c3b7a8',CONC)
        box(0,-17.85,1.91,154.4,.69,.44,'ebe1ce')
        for x in each(4.,39):box(x,-18.13,.38,.46,.44,2.86,'a79c8b')
        balustrade(0,-17.61,2.13,153.9)
        for s in (-1,1):
            with loc(76.75*s,0,0,pi/2):
                balustrade(0,0,2.12,35.4)
            hall_segment(45*s,-.3,36,19.5,2.146,.925)
            hall_segment(66.62*s,2,18,16,2.146,.78)
        hall_segment(0,0,52,23.7,2.146,main=True)
        box(0,-12.28,7.98,5.98,.23,1.43,COP,BRASS)
        box(0,-12.46,7.98,5.77,.162,1.23,'182834',WOOD)
        text3d('明向大讲堂',0,-12.594,7.98,.836,GOLD,1.19,.058,True)

