"""Mingxiang field survey, DJI 0218. Relative geometry from pedestrian views.
All dimensions are modelling estimates. Local +X east, +Y north, +Z up.
"""
from lakeside import *

REDWOOD='932932'
VERMILION='aa3339'
PINE='255244'
LAPIS='284e76'
OCHRE='e2ad63'
GRANITE='b7b6b1'
GRAYBRICK='585a58'
PLATE='737674'
JADEWHITE='e4e2db'
MORTAR='9e9d94'

def surround(w,z,h,colour,y=0,th=.04,depth=.07):
    for k in (-1,1):
        box(0,y,z+k*(h-th)/2,w,depth,th,colour,WOOD)
        box(k*(w-th)/2,y,z,th,depth,h,colour,WOOD)

def lattice(w,z,h=.44):
    # 0218 14:40. Open key-fret transom between two painted beams.
    surround(w,z,h,REDWOOD,th=.055,depth=.094)
    n=max(1,round(w/.94))
    p=(w-.09)/n
    for x in each(p,n):
        for sign in (-1,1):
            box(x+sign*p*.32,0,z,.032,.047,h-.09,PINE,WOOD)
            box(x+sign*p*.16,0,z+sign*h*.154,p*.31,.045,.033,PINE,WOOD)
            box(x-sign*p*.411,0,z-sign*h*.154,p*.176,.045,.033,PINE,WOOD)
        box(x,0,z,.034,.05,h*.38,PINE,WOOD)

def painted(w,z,h=.45):
    # Inlaid rectangular panels and symmetric coloured ends, also visible from below.
    box(0,0,z,w,.22,h,REDWOOD,WOOD)
    for sign in (-1,1):
        with loc(0,.124*sign,0,0 if sign<0 else pi):
            box(0,0,z,w-.06,.045,h-.075,LAPIS,WOOD)
            surround(w-.08,z,h-.094,OCHRE,-.024,.023,.029)
            box(0,-.027,z,.53*w,.042,h-.112,'f0c68c',WOOD)
            for d in (-1,1):
                box(w*.265*d,-.051,z,.069,.037,h-.126,'365e81',WOOD)
                box(w*.366*d,-.046,z,h*.44,.042,h*.44,PINE,WOOD,basis=rot(pi/4,1))
                disc(w*.366*d,-.073,z,h*.138,OCHRE,WOOD,.044,10)
                disc(w*.366*d,-.104,z,h*.073,'c55441',WOOD,.019,8)
                for y in (-1,1):
                    box(d*w*.365,-.056,z+y*h*.28,.15*w,.019,.019,'a3c3bd',WOOD)

def wooden_bench(w):
    box(0,0,.493,w,.47,.105,REDWOOD,WOOD)
    box(0,.253,.981,w,.103,.086,VERMILION,WOOD)
    for x in each((w-.24)/max(2,round(w/.26)),max(2,round(w/.26))+1):
        beam((x,.121,.515),(x,.25,.97),.061,.056,VERMILION,WOOD)
    for x in each((w-.28)/2,3):
        box(x,.04,.246,.117,.183,.492,REDWOOD,WOOD)
        box(x,.04,.061,.19,.245,.122,GRANITE)

def stone_table():
    with loc(name='石桌石凳'):
        box(0,0,.757,.95,.95,.113,'c5c4ba')
        for z,w,h in ((.08,.67,.16),(.351,.345,.421),(.598,.487,.129),(.672,.726,.078)):
            box(0,0,z,w,w,h,GRANITE)
        for i in range(4):
            with loc(a=i*pi/2):
                for z,w,h in ((.036,.356,.072),(.219,.294,.303),(.393,.402,.077)):
                    box(0,.913,z,w,w,h,'c9c7bf')

def hex_roof(radius,z,rise,flare,opening=0):
    """Six concave roof planes with raised hips, tile caps, exposed rafters and bells."""
    def p(u,t,off=0):
        r=radius*(1-t)+opening*t
        return (u*r*.5,-r*sqrt(3)/2,rise*t**1.72+flare*abs(u)**3.6*(1-t)**2.6+off)
    key=('hex_eave',radius,rise,flare,opening)
    if key not in MESH:
        surface=Surface()
        for j in range(20):
            a=j*.1-1
            b=a+.1
            for k in range(12):
                l=k/12
                r=(k+1)/12
                if not opening and k==11:
                    surface.tri(p(a,l),p(b,l),p(b,r))
                    surface.tri(p(b,l,-.134),p(a,l,-.134),p(a,r,-.134))
                else:
                    surface.quad(p(a,l),p(b,l),p(b,r),p(a,r))
                    surface.quad(p(b,l,-.134),p(a,l,-.134),p(a,r,-.134),p(b,r,-.134))
            surface.quad(p(a,0,-.134),p(b,0,-.134),p(b,0),p(a,0))
        surface.build(key)
    with loc(0,0,z,name='六角攒尖顶' if not opening else '下层挑檐'):
        for side in range(6):
            with loc(a=side*tau/6):
                put(key,0,0,0,1,1,1,'535861',ROOF)
                for i in range(12):
                    bar(p(-1,i/12,.06),p(-1,(i+1)/12,.06),.096,'72797d',ROOF,8)
                for j in range(20):
                    for dz,th,c in ((-.136,.068,PINE),(-.239,.033,VERMILION)):
                        bar(p(.1*j-1,0,dz),p(.1*j-.9,0,dz),th,c,WOOD,6)
                count=round(radius/.202)
                for u in each(2/count,count):
                    for j in range(6):
                        bar(p(u,j/6,.011),p(u,(j+1)/6,.011),.045,'707479',ROOF,6)
                    a,b,c=p(u,0)
                    disc(a,b,c-.029,.064,'777b79',ROOF,.082,9)
                    for j in range(3):
                        bar(p(u,j/8,-.195),p(u,(j+1)/8,-.195),.065,PINE,WOOD,7)
                    disc(a,b-.019,c-.189,.048,'e3d2ac',WOOD,.068,8)
                a,b,c=p(-1,0)
                bar((a,b,c),(a*1.066,b*1.066,c+.343),.124,TILE,ROOF,9,.24)
                for t in (.06,.131,.198):
                    x,y,q=p(-1,t,.168)
                    ball(x,y,q,.085,.069,.152,'6b7071',ROOF,n=7)
                cyl(a,b,c-.382,.021,.337,COP,BRASS,7)
                cyl(a,b,c-.614,.122,.184,'947643',BRASS,10,.39)
                ball(a,b,c-.778,.05,.05,.086,DGT,BRASS,n=7)
        if not opening:
            for dz,r,h,t in ((.054,.35,.192,.83),(.205,.265,.15,.61),(.386,.152,.24,1.25),(.663,.161,.343,.09)):
                cyl(0,0,rise+dz,r,h,'697070',ROOF,n=16,top=t)
            ball(0,0,rise+.5,.205,.205,.235,'86887e',ROOF,n=14)

def hex_pavilion(double=False):
    # 0218 07:40 east single eave, 12:16-13:16 west double eaves.
    r=3.05 if double else 2.82
    with loc(name='石台基'):
        for z,rad,th,c in ((.074,r+1.22,.226,'999d9b'),(.265,r+.99,.164,GRANITE),(.412,r+.82,.143,'c5c6bf'),(.536,r+.68,.112,JADEWHITE)):
            cyl(0,0,z,rad,th,c,STONE,n=6)
        for i in range(6):
            with loc(a=i*pi/3):
                if i not in (0,3):
                    box(0,-(r+.648)*.866,.699,r+.663,.077,.242,'cbc5bc')
                else:box(0,-(r+.645)*.866,.604,r+.68,.184,.055,'ddd5c4')
    with loc(0,0,.594,name='红柱与彩绘'):
        for i in range(6):
            with loc(a=i*pi/3):
                x,y=-r/2,-r*sqrt(3)/2
                for z,rad,h in ((.054,.314,.108),(.139,.266,.075),(.225,.227,.11)):
                    cyl(x,y,z,rad,h,GRANITE,n=16)
                cyl(x,y,2.299,.188,4.074,REDWOOD,WOOD,20,.91)
                with loc(0,y,0):
                    if i not in (0,3):wooden_bench(r-.12)
                    lattice(r-.19,3.108,.516)
                    painted(r,3.626,.514)
                    box(0,0,3.997,r+.25,.29,.182,PINE,WOOD)
                    dougong(x,0,4.059,.835,True)
                    dougong(0,0,4.059,.7)
                    for sign in (-1,1):
                        beam((sign*(r/2-.151),0,2.771),(sign*(r/2-.562),0,3.027),.092,.14,REDWOOD,WOOD)
                    beam((x,0,4.548),(0,-y,5.05),.169,.241,REDWOOD,WOOD)
                for step in range(3):
                    size=r-.685-.49*step
                    box(0,-size*.866,4.405+.177*step,size,.219,.137,(REDWOOD,PINE,LAPIS)[step],WOOD)
        cyl(0,0,5.117,1.097,.195,REDWOOD,WOOD,6)
        for j in range(3):
            cyl(0,0,4.977-j*.051,.728-.192*j,.073,(PINE,OCHRE,LAPIS)[j],WOOD,12)
        if double:
            for i in range(6):
                with loc(a=i*pi/3):
                    cyl(-.905,-1.568,5.615,.128,2.12,VERMILION,WOOD,12)
                    box(0,-1.568,5.691,1.84,.128,1.357,REDWOOD,WOOD)
                    with loc(0,-1.568,0):
                        painted(1.79,6.081,.37)
                        dougong(-.905,0,6.323,.637,True)
                        dougong(0,0,6.323,.58)
            hex_roof(4.63,4.848,1.008,.782,1.76)
            hex_roof(3.84,6.907,2.67,.824)
        else:hex_roof(4.351,4.847,3.158,.864)

def gallery(length,bays,width=3.55,tables=False):
    """Open red-post promenade, including the gentle reverse curve at its gables."""
    with loc(name='红柱廊'):
        pitch=length/bays
        box(0,0,-.079,length+.52,width+.94,.16,'b4b4af',PAVING)
        for j in range(bays+1):
            x=-length/2+j*pitch
            for sign in (-1,1):
                y=sign*width/2
                cyl(x,y,.076,.254,.152,'cacac2',n=16)
                cyl(x,y,.175,.219,.118,'aaa9a1',n=16)
                cyl(x,y,1.94,.159,3.52,REDWOOD,WOOD,18,.943)
                with loc(x,y,0,a=pi if sign>0 else 0):
                    for z in (2.865,3.38):cyl(0,0,z,.162,.066,PINE,WOOD,n=18)
                    dougong(0,0,3.437,.645)
            with loc(x,0,0,pi/2):
                painted(width+.21,3.62,.417)
                if j in (0,bays):lattice(width,3.105,.542)
                for sign in (-1,1):
                    beam((sign*(width/2+.63),0,3.835),(0,0,4.98),.18,.19,REDWOOD,WOOD)
                box(0,0,4.276,.157,.161,1.17,PINE,WOOD)
        for j in range(bays):
            for sign in (-1,1):
                with loc((j+.5)*pitch-length/2,sign*width/2,0,pi if sign<0 else 0):
                    if j not in (0,bays-1) or tables:wooden_bench(pitch-.134)
                    lattice(pitch-.115,2.924,.499)
                    painted(pitch,3.401,.424)
                    box(0,0,3.767,pitch,.312,.156,PINE,WOOD)
        for y in (0,-width*.28,width*.28):
            box(0,y,4.82-abs(y)*.41,length+.81,.191,.236,REDWOOD,WOOD)
        if tables:
            for x in each(length/3,2):
                with loc(x,0):stone_table()
        half=length/2+.738
        d=width/2+.86
        def point(x,t,sign,dz=0):
            return x,sign*t*d,5.14-1.33*t+.228*t**4+.188*(abs(x)/half)**19+dz
        n=max(8,round(2*half/.224))
        key=('gallery',length,bays,width)
        surf=Surface()
        for sign in (-1,1):
            for j in range(n):
                a=(j/n*2-1)*half
                b=((j+1)/n*2-1)*half
                for i in range(4):
                    u,v=i/4,(i+1)/4
                    q=[point(a,u,sign),point(b,u,sign),point(b,v,sign),point(a,v,sign)]
                    if sign<0:q=q[::-1]
                    surf.quad(*q)
                    surf.quad(*[(x,y,z-.111) for x,y,z in reversed(q)])
                    bar(point(a,u,sign),point(a,v,sign),.064,'78797a',ROOF,6)
                    if i>=2:bar(point(a,u,sign,-.155),point(a,v,sign,-.155),.066,PINE,WOOD,7)
                bar(point(a,1,sign,-.08),point(b,1,sign,-.08),.108,'555a59',ROOF,6)
                disc(*point(a,1.015,sign,.02),.081,'6e7376',ROOF,.079,9)
                disc(*point(a,1.023,sign,-.158),.05,'f1e3cd',WOOD,.042,9)
                if sign==1:bar(point(a,0,1,.061),point(b,0,1,.061),.124,TILE,ROOF,8)
            for x in (-half,half):
                for i in range(6):
                    beam(point(x,i/6,sign,-.111),point(x,(i+1)/6,sign,-.111),.179,.273,REDWOOD,WOOD)
                    bar(point(x,i/6,sign,.027),point(x,(i+1)/6,sign,.027),.091,TILE,ROOF,9)
                cyl(*point(x,0,1,.225),.089,.343,'697276',ROOF,8,.38)
        put(surf.build(key),0,0,0,1,1,1,TILE,ROOF)

def stone_screen(x,y,z,w,pale=JADEWHITE,a=0,pitch=2.46):
    """Panel rail with cut-outs and a carved meander, 0218 18:52."""
    with loc(x,y,z,a,name='石栏板'):
        n=max(1,round(w/pitch))
        step=w/n
        box(0,0,.075,w+.12,.296,.15,pale)
        box(0,0,.385,w,.135,.487,pale)
        box(0,0,.883,w,.197,.102,pale)
        for u in each(step,n+1):
            box(u,0,.539,.179,.21,1.078,pale)
            box(u,0,1.05,.201,.226,.104,pale)
            box(u,0,1.128,.177,.207,.072,pale)
        for u in each(step,n):
            box(u,0,.717,step*.136,.164,.218,pale)
            box(u,0,.788,step*.241,.157,.094,pale)
            for sig in (-1,1):
                box(u+sig*step*.411,0,.74,step*.136,.157,.247,pale)
                box(u+sig*step*.346,0,.799,step*.158,.145,.074,pale)
                center=u+sig*step*.22
                with loc(center,0,.378):
                    span=.205*step
                    for d in (-1,1):
                        surround(2*span,.0,.394,pale,d*.072,.032,.048)
                        p=[(-.76,.117),(.67,.117),(.67,-.094),(-.28,-.094),(-.28,.011),(.16,.011)]
                        for (x0,z0),(x1,z1) in zip(p,p[1:]):
                            box((x0+x1)*span/2,d*.075,(z0+z1)/2,abs(x0-x1)*span+.041,.059,abs(z0-z1)+.04,tone(pale,.951))

def brick_courses(w,h,c,y,z,pitch=.42,step=.137):
    # Mortar lines on an existing solid wall. Stagger horizontal joints by half a brick.
    n=max(1,round(h/step));step=h/n
    with loc(0,y,z,name='砖缝'):
        for j in range(n):
            box(0,0,j*step,w,.012,.012,c,CONC)
            for u in each(pitch,int(w/pitch)-(j%2)):
                box(u,0,j*step+step*.5,.012,.009,step,c,CONC)

def shore_steps(x,y,z,rise,w,n,d=.338,a=0):
    with loc(x,y,z,a,name='上下岸石阶'):
        for j in range(n):
            top=rise*(1-j/n)
            box(0,-(j+.5)*d,top/2,w,d+.005,top,GRANITE)
            box(0,-(j+1)*d,top-.023,w,.064,.052,'c2c3be')
        for sign in (-1,1):
            u=sign*(w-.17)/2
            for high,width,h in ((.21,.226,.314),(.728,.154,.171)):
                beam((u,0,rise+high),(u,-n*d,high),width,h,JADEWHITE)
            for j in range(n+1):
                top=rise*(1-j/n)
                box(u,-j*d,top+.389,.134,.149,.677,JADEWHITE)
                if j in (0,n):
                    box(u,-j*d,top+.47,.2,.2,.94,JADEWHITE)
                    box(u,-j*d,top+.991,.222,.222,.131,JADEWHITE)

def garden_lamp(x,y,z):
    with loc(x,y,z,name='方灯'):
        cyl(0,0,2.085,.063,4.17,'3d4341',RAIL,n=8)
        cyl(0,0,.266,.127,.531,'42413b',RAIL,n=8,top=.69)
        box(0,-.315,4.096,.093,.827,.09,'42413b',RAIL)
        beam((0,-.014,3.731),(0,-.447,4.096),.042,.041,'42413b',RAIL)
        cyl(0,-.61,3.964,.031,.239,IRON,RAIL,8)
        box(0,-.61,3.524,.413,.413,.516,'fff0c9',LAMP)
        for dx in (-.22,.22):
            for dy in (-.22,.22):box(dx,-.61+dy,3.523,.032,.032,.552,IRON,RAIL)
        for h in (3.246,3.799):box(0,-.61,h,.535,.535,.059,IRON,RAIL)
        ridge(0,-.61,3.83,.602,.602,.119,IRON,m=RAIL)

def field_hall():
    # Kept in the local frame of mx_site.shore. Open lakefront below the upper terrace.
    with loc(name='分层驳岸'):
        box(0,-9.7,-.15,146,18.8,1.09,'989389',CONC)
        box(0,-16.11,.41,146,6.16,.132,'bfbab3',PAVING)
        box(0,-19.13,.32,146,.285,.42,'b2afa9')
        stone_screen(0,-18.957,.508,145.89,'a2aaa9')
        for side in (-1,1):
            stone_screen(72.77*side,-15.69,.5,6.4,'a2aaa9',pi/2)
        for x in each(2.1,69):
            box(x,-16.18,.474,.017,5.78,.008,'85827e',PAVING)
        for y in each(.93,6,-16.32):
            box(0,y,.474,145.7,.017,.008,'969390',PAVING)
        for x in (-67,-50,-35,-15,10,31,56,70):
            garden_lamp(x,-18.238,.475)
        for x in (-60,-54,-42,-35,32,54,62):
            for side in (-1,1):box(x+side*1.13,-13.936,.697,.244,.55,.44,'bdbbb4')
            for y in each(.11,4,-13.936):box(x,y,.889,2.21,.094,.088,'5b4b42',WOOD)
    with loc(name='青砖台基'):
        # Raised halls face south. Separate stairs serve the promenade and smaller hall.
        top=2.393
        box(1.5,1.96,1.06,141,30.48,2.416,GRAYBRICK,BRICK)
        box(1.5,1.96,2.302,141.16,30.56,.182,'c1bbb0',PAVING)
        with loc(1.5,0):
            brick_courses(141,1.754,MORTAR,-13.284,.471,.486,.143)
        for a,b in ((-30.1,38.66),(42.52,51.7),(55.6,69.67)):
            stone_screen((a+b)*.5,-13.087,top,b-a)
        for u in (-66.094,-48.494,-30.894,40.6,53.67):
            shore_steps(u,-13.31,.474,top-.474,3.697,12,.315)
        for u in (-68.77,71.84):
            stone_screen(u,1.9,top,29.96,JADEWHITE,pi/2)
    with loc(0,-.42,top,name='重檐主殿'):
        hall_segment(0,0,50.25,21.84,0,1,True)
        for x in each(50.25/12,12):
            with loc(x,-10.99):
                painted(50.25/12,4.926,.42)
        box(0,-11.294,5.047,5.58,.183,1.246,OCHRE,BRASS)
        box(0,-11.411,5.047,5.394,.148,1.061,'202d38',WOOD)
        text3d('明向大讲堂',0,-11.518,5.047,.764,DGT,1.123,.052,True)
    with loc(0,0,top,name='单檐小厅'):
        hall_segment(47.5,-2.732,35.4,18.19,0,1.)
    with loc(-49.1,-10.37,top,name='湖西游廊'):
        gallery(42.24,12,3.75,True)
    with loc(-49.1,-3.88,top,pi/2,name='折廊'):
        gallery(8.71,3,4.18)
    with loc(-48.75,3.1,top,name='廊后小厅'):
        hall_segment(0,0,28.04,11.57,0,.793)
    with loc(27.506,-3.002,top,pi/2,name='两厅连廊'):
        gallery(16.1,5,3.74)
    with loc(66.932,-2.536,top,pi/2,name='东侧游廊'):
        gallery(16.6,5,3.56)
    with loc(0,17.84,0,pi,name='北入口'):
        shore_steps(0,0,.047,top-.047,21.6,15,.362)
        box(0,.327,top/2,23.3,.989,top,'c3b9a7')

def field_bridge():
    with loc(name='石拱桥与踏步'):
        for sign in (-1,1):
            with loc(a=pi/2*sign):
                shore_steps(0,-6.127,.11,1.476,3.275,10,.371)
        for i in range(30):
            x=(i-14.5)*.409
            h=2.187-.01606*x*x
            box(x,0,h-.197,.417,3.275,.39,'c1c2bf',CONC,basis=rot(.03212*x,1))
        for sign in (-1,1):
            y=sign*1.489
            arc(0,y,-.232,6.765,.379,.356,'c2c5c1',STONE,ry=1.981)
            for i in range(9):
                x=(i-4)*1.528
                h=2.187-.01606*x*x
                box(x,y,h+.486,.18,.21,1.034,JADEWHITE)
                cyl(x,y,h+1.043,.128,.153,JADEWHITE,n=10,top=.748)
                ball(x,y,h+1.192,.113,.113,.15,JADEWHITE,n=10)
                if i==8:continue
                nx=x+1.528
                nh=2.187-.01606*nx*nx
                for dz,d in ((.102,.176),(.554,.387),(.902,.129)):
                    beam((x,y,h+dz),(nx,y,nh+dz),.14,d,JADEWHITE)
                for u in (.2,.5,.8):
                    box(x+u*1.528,y,h+(nh-h)*u+.494,.076,.12,.791,JADEWHITE)

def plaque(sig):
    import json, mapbox_earcut
    key=('type','plaque',sig)
    box(0,0,0,1.175,.094,.652,'b79445',BRASS)
    box(0,-.058,0,1.061,.048,.513,'1c3881',PAINT)
    if key not in MESH:
        shape=Surface()
        data=json.loads((ROOT/'model/field_glyphs.json').read_text('utf8'))
        for loops in data[sig]:
            chain=np.concatenate(loops)
            inds=mapbox_earcut.triangulate_float64(chain,np.cumsum([len(p) for p in loops]).astype('u4'))
            for tri in inds.reshape(-1,3):
                shape.tri(*[(chain[i,0],-.019,chain[i,1]) for i in tri])
            for loop in loops:
                for (x,z),(a,b) in zip(loop,loop[1:]+loop[:1]):
                    shape.quad((x,-.019,z),(x,.0,z),(a,.0,b),(a,-.019,b))
        shape.build(key)
    put(key,0,-.082,0,1.073,1,1.09,'ffdb75',BRASS)

def vault(r,base,cap,d,colour):
    """Open barrel vault and spandrels. Normal of the intrados faces the opening."""
    solid=Surface()
    def p(i,s):
        a=i*pi/48
        return (r*cos(a),s*d/2,base+r*sin(a))
    def top(i,s):
        x,y,z=p(i,s)
        return x,y,cap
    for j in range(48):
        solid.quad(p(j,-1),p(j+1,-1),p(j+1,1),p(j,1))
        solid.quad(top(j,-1),top(j,1),top(j+1,1),top(j+1,-1))
        solid.quad(p(j+1,-1),p(j,-1),top(j,-1),top(j+1,-1))
        solid.quad(p(j,1),p(j+1,1),top(j+1,1),top(j,1))
    put(solid.build(('vault',r,base,cap,d)),0,0,0,1,1,1,colour,BRICK)

def pierced_wall(w):
    # Three offset registers of cruciform voids, not a printed pattern.
    pitch=w/27
    for z in (0,.257,.514):
        n=27 if z!=.257 else 26
        for x in each(pitch,n):
            for sign in (-1,1):
                box(x+sign*pitch*.398,0,z+.128,pitch*.204,.24,.256,'8d8d82',BRICK)
                for s in (-1,1):
                    box(x+sign*pitch*.206,0,z+.128+s*.088,pitch*.192,.24,.079,'96928a',BRICK)
        if n==26:
            for sign in (-1,1):box(sign*(w/2-pitch/4),0,z+.128,pitch/2,.241,.257,GRAYBRICK,BRICK)
    box(0,0,.814,w+.26,.33,.091,PLATE)

def lantern():
    bar((0,0,.54),(0,0,.28),.016,COP,BRASS)
    ball(0,0,0,.346,.346,.283,'c52e26',SILK,n=18)
    for i in range(12):
        with loc(a=i*tau/12):
            arc(0,0,0,.348,.009,.009,'f39447',BRASS,pi,-pi/2,10,False,.285)
    for h in (-.281,.281):
        cyl(0,0,h,.129,.072,'d5a24b',BRASS,16)
    cyl(0,0,-.46,.087,.302,OCHRE,SILK,12,.731)

def mingxiang_tower():
    """0218 03:40, 03:52, 04:04. Exact gate georeferencing is still pending."""
    grey='84847c'
    r=1.628
    with loc(name='拱券与台基'):
        box(0,0,.024,21.4,35,.157,'a29789',PAVING)
        vault(r,1.768,4.89,8.132,grey)
        for sign in (-1,1):
            box(sign*(r+5.51)/2,0,2.45,5.51-r,8.132,4.88,grey,BRICK)
            box(sign*3.577,0,.311,4.015,8.27,.605,'8d8c85')
            for j in range(11):
                box(sign*r,0,.663+j*.114,.012,8.11,.009,'676863',BRICK)
        for i in range(13):
            arc(0,-3.876+.643*i,1.768,r,.024,.017,'636761',BRICK,n=31)
        for a in (0,pi):
            with loc(0,0,0,a,name='匾额与砖作'):
                for sign in (-1,1):
                    with loc(sign*3.577,0):
                        brick_courses(3.842,4.298,'767772',-4.067,.591,.282,.094)
                for j in range(29):
                    arc(0,-4.086,1.768,1.811,.362,.131,'96968c' if j%4 else '8d8f88',BRICK,pi/29-.006,j*pi/29,3)
                for j in range(9):
                    for sign in (-1,1):
                        box(sign*1.806,-4.083,.666+j*.131,.355,.119,.124,'909184',BRICK)
                with loc(0,-4.102,4.173):plaque('0218-220' if a==pi else '0218-244')
                box(0,-4.11,4.87,11.09,.427,.128,GRAYBRICK,BRICK)
                box(0,-4.11,4.967,11.37,.521,.087,'89877e')
                with loc(0,-4.013,5.003):pierced_wall(10.913)
                for u in (-2.76,2.76):
                    for i in range(3):
                        box(u,-4.22-.07*i,4.532+.136*i,.31+.041*i,.387+.029*i,.136,'7f7872')
                    ball(u,-4.54,4.937,.188,.23,.181,PLATE,STONE,10)
        for sign in (-1,1):
            box(sign*5.366,0,5.296,.287,8.16,1.044,grey,BRICK)
            box(sign*5.366,0,5.832,.431,8.244,.094,PLATE)
        box(0,0,4.919,10.717,8.15,.073,GRANITE,PAVING)
    with loc(0,0,4.951,name='三开间楼阁'):
        for x in (-4.061,4.061):
            box(x,0,1.647,.343,5.036,3.295,'98968a',BRICK)
        for sign in (-1,1):
            with loc(a=0 if sign<0 else pi):
                for u in (-3.777,-1.613,1.613,3.777):
                    cyl(u,-2.43,1.438,.143,2.875,REDWOOD,WOOD,16,.871)
                    cyl(u,-2.43,.14,.208,.281,GRANITE,n=12)
                    dougong(u,-2.43,2.869,.76,True)
                with loc(0,-2.43):
                    for x,w in ((-2.695,2.164),(0,3.226),(2.695,2.164)):
                        with loc(x,0):
                            painted(w,2.609,.46)
                            for d in (-1,1):
                                beam((d*(w/2-.079),0,1.997),(d*w*.241,0,2.456),.14,.178,PINE,WOOD)
                            if x:
                                with loc(0,.37,1.901):lantern()
                box(0,-2.492,3.417,8.514,.551,.256,PINE,WOOD)
        box(0,0,3.433,8.163,5.65,.267,'5f3726',WOOD)
        with loc(name='灰瓦檐顶'):
            tiled_roof(0,0,3.732,9.24,6.47,1.724,.513,.762)
            box(0,0,5.726,.471,.421,.491,'836f5c',BRICK)
            ridge(0,0,5.984,.666,.592,.164,TILE)
    with loc(3.241,4.454,.109,pi,name='小南庄村记'):
        box(0,0,.792,2.64,.125,1.327,'272625',STONE)
        box(0,0,.127,2.857,.412,.254,'5a5349',STONE)
        # Fine lettering is intentionally omitted where the inscription is unreadable.
        for j in range(20):
            box(-1.201+.121*j,-.068,.81,.02,.01,1.073,'8a7759',BRASS)





