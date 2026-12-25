"""South and north reading-room elevations from 0216 06:04 and 0218 10:28."""
from architecture import *
BASE='695a53'
SILL='ded3c3'
FRAME='493f37'
CLEAR='396378'
LIGHT='e5d9c5'

def segment_head(w,h,rise,cap,d,c):
    key=('shallowarch',w,h,rise,cap,d)
    if key not in MESH:
        surf=Surface()
        def pt(i,y,top=False):
            x=2*i/20-1
            return x*w/2,y,cap if top else h+rise*(1-x*x)
        for i in range(20):
            surf.quad(pt(i,0),pt(i+1,0),pt(i+1,0,True),pt(i,0,True))
            surf.quad(pt(i,d,True),pt(i+1,d,True),pt(i+1,d),pt(i,d))
            surf.quad(pt(i,d),pt(i+1,d),pt(i+1,0),pt(i,0))
            surf.quad(pt(i,0,True),pt(i+1,0,True),pt(i+1,d,True),pt(i,d,True))
        surf.build(key)
    put(key,0,0,0,1,1,1,c,STONE)
    for j in range(12):
        def p(i):
            x=i/6-1
            return x*w/2,-.039,h+rise*(1-x*x)+.101
        beam(p(j),p(j+1),.214,.225,tone(c,1.06))

def glazed(x,y,z,w,h,n,m):
    box(x,y,z+h/2,w,.18,h,CLEAR,GLASS)
    for u in each(w/n,n+1,x):
        box(u,y-.152,z+h/2,.081,.156,h,FRAME,RAIL)
    for u in each(h/m,m+1,z+h/2):
        box(x,y-.151,u,w,.148,.084,FRAME,RAIL)

def front():
    with loc(0,-28.39,4.104,name='南面七开间门廊'):
        pitch=6.88
        box(0,2.42,-.11,51,5.55,.251,'b3a494',PAVING)
        for x in each(pitch,8):
            for h,w,d,b,c in ((4.24,1.817,2.18,8.48,LIGHT),(.244,2.074,2.4,.488,'9b8871'),
                                (7.013,1.974,2.372,.283,IVORY),(8.233,2.043,2.434,.46,PALE)):
                box(x,1.023,h,w,d,b,c)
        for x in each(pitch,7):
            with loc(x,0):
                segment_head(pitch-1.8,6.69,.617,8.291,2.069,IVORY)
                glazed(0,5.183,.263,5.43,7.492,6,5)
                box(0,4.833,3.65,5.588,.672,.446,'ad9b8b')
                for u in each(1.231,4):
                    box(u,4.992,1.844,.091,.16,3.535,'b9aba0',RAIL)
                    box(u+.106,4.824,1.49,.049,.095,.683,BRASS_COLOUR,RAIL)
                for u in each(1.307,3):
                    box(u,-.154,9.708,1.124,.266,.768,'575456',GLASS)
                    for v in each(.218,4,9.708):box(u,-.323,v,1.157,.118,.048,IVORY)
        box(0,2.556,10.03,50.77,5.241,3.793,'d5c7b6')
        for z,h,w in ((8.287,.51,51.3),(8.933,.225,51.17),(10.542,.17,51.166),(11.163,.38,51.646),(11.89,.41,52.479)):
            box(0,2.287,z,w,5.339,h,IVORY)
        for x in each(2.456,21):box(x,-.233,11.572,.347,.562,.582,'d5c6ac')
        box(0,1.7,12.476,52.617,6.312,.653,'d0c3ad')
        for u in (-23.91,23.91):
            for z in each(.4,8,5.003):box(u,-.135,z,1.923,.123,.038,'af9f91')

BRASS_COLOUR='b7a78d'

def north():
    with loc(name='北面弧形阅览室'):
        for u in range(-5,6):
            a=u*.1095
            with loc(76*sin(a),-15.5+76*cos(a),0,pi-a):
                box(0,9.04,13.082,8.51,18.08,14.634,'d6c9b8')
                box(0,10.632,2.912,8.51,15.13,5.809,BASE)
                box(0,1.073,.637,8.56,4.401,1.275,'877f76',CONC)
                if abs(u)<=2:
                    with loc(0,-.71,0):
                        for x in (-3.818,3.818):
                            box(x,1.816,3.634,.839,3.636,4.711,BASE)
                            for z in each(.544,8,3.683):
                                box(x,1.879,z,.952,3.954,.066,'807068')
                        segment_head(6.816,4.728,.697,6.29,3.861,BASE)
                        for x in (-2.881,2.881):
                            box(x,3.65,3.027,.585,.331,3.468,'534940')
                        glazed(0,3.651,1.3,4.787,3.423,5,2)
                else:
                    box(0,.944,3.722,8.52,3.262,5.03,BASE)
                    for x in (-1.32,1.32):glazed(x,-.779,1.61,1.671,3.351,2,3)
                box(0,-.228,6.127,8.462,1.121,.658,BASE)
                for z in (6.49,14.351,14.704,19.379,20.362):
                    box(0,0,z,8.524,.696,.246,SILL)
                if u==0:
                    window(0,-.184,6.517,4.361,10.937,True,IVORY,CLEAR,5,7,.428)
                    for r in (2.603,2.96):
                        arc(0,-.347,15.27,r,.296,.641,SILL)
                        for side in (-1,1):box(side*r,-.347,10.88,.296,.641,8.78,SILL)
                    glazed(0,-.09,17.899,5.794,1.958,4,2)
                else:
                    if abs(u)<=3:
                        glazed(0,-.071,6.419,5.162,6.729,5,6)
                        box(0,-.194,8.514,5.35,.192,1.021,'d8c7ac')
                        with loc(0,-.267,0):segment_head(5.298,12.166,.833,14.217,.378,SILL)
                    else:glazed(0,-.1,6.525,3.557,7.278,4,6)
                    for sign in (-1,1):
                        window(sign*1.281,-.012,15.103,1.931,3.483,False,IVORY,CLEAR,1,2,.334)
                        box(sign*3.841,-.142,12.991,.692,.627,12.967,SILL)
                        box(sign*2.852,-.134,9.992,.176,.335,6.994,IVORY)
                    box(0,-.188,19.083,5.237,.297,.301,FRAME)
                for x in each(1.211,7):
                    box(x,-.458,20.042,.218,2.244,.567,FRAME)
                box(0,-.363,20.563,8.827,2.363,.691,'674638')
                box(0,4.35,21.801,8.98,12.46,.49,'954932',ROOF,basis=rot(.218,0))
                box(0,13.51,21.761,8.451,10.57,.5,'954932',ROOF,basis=rot(-.228,0))
                box(0,9.9,23.155,8.7,.75,.58,'914331',ROOF)
        box(0,31.833,18.276,49.42,26.47,4.147,'bfb5a4')
        box(0,31.833,20.459,49.67,26.69,.218,'bdb8ad',CONC)


