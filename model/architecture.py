"""Architectural elements, normal of the main elevation is -Y."""
from geo import *
from lettering import text3d

def window(x,y,z,w,h,arch=False,trim=BONE,glass=GL,mullions=1,bars=1,deep=.21,lintel=True):
    r=w/2
    base=h-r if arch else h
    box(x,y-deep*.24,z+base/2,w,deep*.52,base,glass,GLASS)
    if arch:
        disc(x,y-deep*.23,z+base,r,glass,GLASS,deep*.48,32)
        arc(x,y-deep*.58,z+base,r+.07,.21,deep+0.1,trim,n=24)
        arc(x,y-deep*.62,z+base,r-.055,.085,deep*.3,IRON,RAIL,n=22)
        for j in range(1,6):
            a=j*pi/6
            bar((x+r*.25*cos(a),y-deep*.66,z+base+r*.25*sin(a)),(x+r*cos(a),y-deep*.66,z+base+r*sin(a)),.034,trim,RAIL,5)
        arc(x,y-deep*.66,z+base,r*.25,.056,.07,trim,n=16)
    for s in (-1,1):box(x+s*(r+.055),y-deep*.55,z+base/2,.15,deep+.09,base+.18,trim)
    box(x,y-deep*.83,z-.04,w+.56,deep+.31,.18,trim)
    if lintel and not arch:box(x,y-deep*.56,z+base+.045,w+.33,deep+.15,.17,trim)
    for k in each(w/(mullions+1),mullions,x):
        box(k,y-deep*.61,z+base/2,.059,.064,base,'897e71',RAIL)
    for k in each(base/(bars+1),bars,z+base/2):
        box(x,y-deep*.62,k,w,.072,.068,'928575',RAIL)
    if arch:box(x,y-deep*.66,z+base,w,.073,.089,trim,RAIL)
def cornice(x,y,z,w,d,c=IVORY):
    for h,sz,k in ((-.36,.10,1.05),(-.21,.20,.78),(.01,.24,.57),(.22,.2,1.05),(.39,.14,.8)):
        box(x,y,z+h,w+2*h,d+2*h,sz,tone(c,k))
def stair(x,y,z,w,n,riser=.16,run=.445,c='c9bcaa',rails=True):
    for i in range(n):
        slab(x,y+(i+.5)*run,w,run+.003,z,(i+1)*riser,c,CONC)
    if rails:
        for s in (-1,1):
            a=x+s*(w/2+.4)
            for f,r,color in ((0,.74,BONE),(.46,.11,PALE)):
                beam((a,y,z+.1+f),(a,y+run*n,z+.1+f+n*riser),.85,r,color)
            for t in (0,1):box(a,y+run*n*t,z+.35+t*n*riser,.95,.98,1.0,c)
def balustrade(x,y,z,w,pitch=3.1,pale='e4dccc',level=1,name=False):
    count=max(1,round(w/pitch));sp=w/count
    box(x,y,z+.12,w,.46,.24,pale)
    for i in range(count+1):
        u=x-w/2+i*sp
        box(u,y,z+.63,.245,.30,1.22*level,pale)
        box(u,y,z+1.25,.31,.35,.115,PALE)
        ball(u,y,z+1.37,.134,.134,.148,pale,n=8)
        if i<count:
            box(u+sp*.5,y,z+.97,sp,.195,.14,pale)
            box(u+sp*.5,y,z+.51,sp-.22,.13,.58,tone(pale,.91))
            for j in range(1,5):box(u+j*sp/5,y,z+.78,.08,.16,.39,pale)
def streetlamp(x,y,z=0,scale=1,cluster=False,style='bronze'):
    with loc(x,y,z,basis=np.eye(3)*scale):
        c='4e4940' if style=='bronze' else 'c4beb6'
        cyl(0,0,.2,.3,.4,BASALT,n=8,top=.84)
        cyl(0,0,.9,.16,1.25,c,RAIL,8,.77)
        cyl(0,0,3.04,.101,3.65,c,RAIL,8,.63)
        for h in (.49,1.42,1.62,4.51,4.77):
            cyl(0,0,h,.18 if h<2 else .14,.09,'b58b51',BRASS,10)
        def globe(x,y,h,r):
            cyl(x,y,h-.1,r*.57,.21,c,RAIL,n=10,top=1.28)
            ball(x,y,h+r*.78,r,r,r,'ffe8b1',LAMP,12)
        globe(0,0,4.98,.31)
        if cluster:
            for j in range(5):
                x,y=.69*cos(j*tau/5),.69*sin(j*tau/5)
                bar((0,0,4.08),(x,y,4.46),.06,c,RAIL)
                bar((0,0,4.39),(x,y,4.46),.047,c,RAIL)
                globe(x,y,4.6,.238)

def campus_block(x,y,w,d,levels,scheme=0,a=0,detail=1,flat=False,nm='Teaching'):
    colors=[('d1af80','9f563a','734328'),('bf7454','9f4933','7a4130'),('d7d1bf','904637','999184'),('c0c5c5','8c4635','817669'),('a99e8d','654139','766953'),('c18261','983d2b','8f553e')]
    c,r,sk=colors[scheme%len(colors)]
    step=3.62
    h=levels*step+.7
    with loc(x,y,0,a,nm):
        slab(0,0,w,d,0,h,c,BRICK if scheme in (1,5) else STONE)
        slab(0,0,w+.32,d+.32,0,3.99,'ab9982' if scheme<2 else sk,STONE)
        box(0,0,4.03,w+.65,d+.65,.36,'d8c9ae')
        box(0,0,h-.85,w+.27,d+.27,.19,'e4dccc')
        box(0,0,h,w+.72,d+.72,.42,'c7bda9')
        if not flat:ridge(0,0,h+.36,w+1.6,d+1.6,min(w,d)*.14,r)
        else:
            slab(0,0,w,d,h+.218,.2,'8b8b84',CONC)
            slab(0,d*.2,min(9,w*.5),d*.4,h+.35,2.2,'bab7ad')
            for j in each(2.1,3):box(j,-d*.25,h+1.04,1.5,1.5,1.18,'949087',RAIL)
        for j in range(4):
            length=(w,d)[j%2]
            ns=max(1,round(length/3.95))
            spacing=(length-1.86)/ns
            with loc(a=j*pi/2):
                ys=-(d,w)[j%2]/2
                if detail==0:
                    face(0,ys-.17,h*.5,length-1.5,h-1.4,GL,WINDOW)
                    continue
                for i,u in enumerate(each(spacing,ns)):
                    for level in range(levels):
                        q=z=level*step+1.53
                        isfront=(j in (0,2) and abs(u)<5.4 and length>25)
                        ww=spacing*(.695 if isfront else .585)
                        if isfront and level==0:
                            box(u,ys-.24,1.85,ww+.54,.28,3.5,GL,GLASS)
                            continue
                        depth=.235 if level==0 else .094
                        box(u,ys-depth,q+1.025,ww,.1,2.05,GL if rng.random()>.24 else BLUE,GLASS)
                        if detail>=2:
                            box(u,ys-depth-.11,q-.05,ww+.33,.36,.144,PALE)
                            box(u,ys-depth-.08,q+1.025,.088,.07,2.035,'95887d',RAIL)
                            box(u,ys-depth-.07,q+1.49,ww,.08,.072,'8c7d6d',RAIL)
                        if isfront:box(u-ww/2-.3,ys-.19,z+.71,.5,.52,step,'e3d2b7')
                for s in (-1,1):
                    box(s*(length/2-.3),ys-.09,h*.5,.63,.42,h,tone(c,1.13))
                if j in (0,2) and length>25:
                    box(0,ys-1.,4.38,12,2.33,.46,'e2d1b0')
                    for u in (-5.42,5.42):box(u,ys-1.78,2.22,.57,.65,4.43,BONE)
                    stair(0,ys-4.24,0,12,4,.15,.43,rails=False)
def clock_face(x,y,z,r,white=True,hour=5,minute=15):
    rim='56493b'; col='373b3b' if white else 'f2debb'
    disc(x,y,z,r*1.12,rim,RAIL,.14)
    disc(x,y-.09,z,r,'ffefc8' if white else '343e45',LAMP if white else PAINT,.08)
    for k in (1.,.94,.746):
        ring(x,y-.153,z,r*k,r*.022,.05,COP,BRASS,n=64,flat=False)
    for k in range(60):
        a=k*pi/30
        l=.17 if k%5==0 else .065
        u=x+r*(.92-l/2)*sin(a);v=z+r*(.92-l/2)*cos(a)
        box(u,y-.184,v,(.053 if k%5==0 else .018)*r,.032,l*r,col,PAINT,basis=rot(a,1))
    for k in range(1,13):
        a=k*pi/6
        text3d(str(k),x+.66*r*sin(a),y-.181,z+.66*r*cos(a),r*.158,col,.58,.026,False,PAINT)
    # Centered local axes let the viewer rotate both hands about each dial.
    for m,l,b in ((33,.489,.071),(34,.78,.048)):
        box(x,y-.231,z,r*b,.065,(l+.12)*r,col,m)
    disc(x,y-.32,z,r*.078,COP,BRASS,.08,n=20)
def crenels(x,y,z,w,d,sp,c=IVORY,h=.47):
    for i in range(4):
        with loc(x,y,z,i*pi/2):
            width,dep=(w,d) if i%2==0 else (d,w)
            count=max(2,round(width/sp))
            for k in each(width/count,count):
                box(k,-dep*.5,h*.5,.52*width/count,.37,h,c)
                box(k,-dep*.5,h,.59*width/count,.49,.095,tone(c,1.05))

