from architecture import *

YXC=(1710.,420.,0.)
SILVER='c5c3b8';GRAY='a7a498'; GRANITE='b1aaa1';FLINT='837e74';CHAR='494f50'; GRAY2='a2a6a6'; TRIM='e5ded1'
def mechanic():
    with loc(-99,0,0,pi/2,'07 Mechanical Hall'):
        box(0,0,7.21,81.23,18.21,14.42,'aba492')
        box(0,0,.64,81.7,18.56,1.28,'807765',BRICK)
        for z in (1.26,5.28,9.12,13.68,14.52):
            box(0,0,z,81.76,18.77,.34 if z!=14.52 else .46,SILVER)
        crenels(0,0,14.77,81.44,18.42,1.21,GRAY,.41)
        for i in range(4):
            with loc(a=pi/2*i):
                w,d=(81.23,18.21) if i%2==0 else (18.21,81.23)
                n=23 if i%2==0 else 5
                y=-d/2
                for x in each((w-1.21)/n,n):
                    if i in (0,2) and abs(x)<8:continue
                    window(x,y,1.14,1.97,3.41,True,'cfc0a2',GL,1,2,.27)
                    for z in (5.68,9.65):
                        window(x,y,z,1.74,2.73,False,'c9bca2',GL,1,1,.236)
                        for u in (-1,1):
                            box(x+u*1.05,y-.22,z+1.35,.29,.34,2.85,tone('b8a57d',1.1))
                            box(x+u*1.05,y-.27,z+2.72,.418,.48,.39,IVORY)
                for x in (-w*.5+.41,w*.5-.41):
                    box(x,y-.164,7.1,.81,.54,14.2,GRAY)
                    box(x,y-.2,14.51,.98,.7,.53,SILVER)
        box(0,-.84,8.91,15.83,24.32,17.82,'b0aa9d')
        box(0,-.84,1.11,16.04,24.62,2.22,'938b7d')
        for z in (5.17,5.71,9.65,14.35,16.92,17.65):
            box(0,-.84,z,16.58,25.07,.25 if z<14 else .46,'ccbea5')
        crenels(0,-.84,17.89,16.18,24.87,1.27,'beb7a7',.48)
        for s in (-1,1):
            for y in (-12.77,11.04):
                x=7.57*s
                for z,w,col in ((1.16,1.87,'a59986'),(2.43,1.53,'cec2ac'),(9.86,1.11,'b7b1a5'),(17.43,1.33,'c6b598'),(18.43,1.45,'c8bda8')):
                    box(x,y,z,w,w,14.43 if z==9.86 else 2.32 if z==1.16 else .43,col)
                for t in (-.43,.43):box(x+t,y,19.48,.34,.98,2.07,'c1b9a7')
        window(0,-13.06,.26,3.63,4.23,True,'cbbb98','252425',1,0,.54)
        for x in (-1.57,1.57):
            box(x,-13.57,1.6,.44,.13,3,'594133',WOOD)
        for x in (-2.23,2.23):
            box(x,-13.39,1.38,.35,.81,2.76,IVORY)
            box(x,-13.46,2.72,.52,.86,.29,PALE)
        arc(0,-13.48,2.68,2.23,.42,.72,'cebb94',n=32,ry=1.92)
        for x in (-5.38,5.38):
            disc(x,-13.32,3.05,.867,BONE,STONE,.34)
            disc(x,-13.56,3.05,.562,'495453',RAIL,.26)
            ring(x,-13.72,3.05,.537,.099,.12,COP,BRASS,36,False)
            for a in each(tau/8,8):
                box(x+.32*sin(a),-13.738,3.05+.32*cos(a),.108,.08,.56,PALE,basis=rot(a,1))
        box(0,-13.32,5.36,5.63,.28,1.139,'a69c88')
        text3d('机械馆',0,-13.52,5.389,.789,'fff2ce',1.31,.079,True,STONE)
        for x in (-2.87,2.87):box(x,-13.66,4.32,.94,.08,.52,'264c65',RAIL)
        stair(0,-14.56,.06,5.65,3,.115,.35,rails=False)
        for n,z in ((5,6.37),(3,10.82)):
            for x in each(2.487,n):
                window(x,-13.049,z,1.56,2.59,False,'d7c8a9',GL,1,1,.355)
            for x in each(2.487,n+1):
                box(x,-13.41,z+1.06,.56,.62,3.52,'b4a587')
                for v in (z-.18,z+2.53):box(x,-13.43,v,.76,.76,.36,'dac9a3')
            for v in (z-.38,z+2.79):box(0,-13.41,v,2.487*n+.68,.72,.29,'d3c099')
        for s in (-1,1):
            with loc(a=pi/2*s):
                for z in (6.44,10.83):
                    for x in each(2.68,5,-.93*s):window(x,-7.996,z,1.57,2.56,False,IVORY,GL)
        with loc(0,-5.9,0,0):
            box(0,0,20.41,10.98,10.98,6.66,'aaa79f')
            for i in range(4):
                with loc(a=i*pi/2):
                    for x in (-4.95,4.95):
                        box(x,-5.26,20.83,.96,.99,6.3,'c1bbae')
                        for off in (-.32,.32):box(x+off,-5.41,24.12,.27,.67,1.62,GRAY)
                    box(0,-5.68,18.53,8.72,.54,.41,SILVER)
                    arc(0,-5.64,20.682,2.335,.256,.52,'c8c5b8',n=30)
                    for x in (-2.34,2.34):box(x,-5.67,19.52,.314,.49,2.51,SILVER)
                    clock_face(0,-5.64,20.83,1.67,False,5,23)
            box(0,0,23.7,11.49,11.49,.48,SILVER)
            crenels(0,0,23.92,11.12,11.12,1.23,GRAY,.46)
        for s in (-1,1):campus_block(s*55,8,18,39,3,4,pi/2,1,True,'Classroom')
def oldlibrary():
    with loc(0,126,0,0,'09 Yingxi library'):
        box(0,0,10.16,88,19,20.32,GRAY2)
        box(0,0,1.12,88.4,19.49,2.24,'83807a',BRICK)
        for z in (4.26,15.86,20.28):
            box(0,0,z,88.71,19.72,.36,TRIM)
        for s in (-1,1):
            for x in each(3.47,7,23.7*s):
                for j in range(4):
                    window(x,-9.54,5.13+j*3.76,2.47,2.16 if j<3 else 2.91,j==3,TRIM,GL,1,1)
            for x in each(10.92,3,23.65*s):box(x,-9.75,12.05,.32,.62,15.96,TRIM)
            box(s*39.82,-.4,10.48,9,21.5,20.96,'a7a59e')
            cornice(s*39.82,-.4,20.76,9.9,22.2,TRIM)
            for z in (4.7,8.55,12.48):
                window(39.82*s,-11.21,z,4.7,2.36,False,TRIM,GL,2,1)
            window(39.82*s,-11.21,16.12,4.7,3.89,True,TRIM,GL,2,0)
            with loc(39.82*s,-.4,0,s*pi/2):
                for x in each(3.86,5):
                    for j in range(4):window(x,-4.57,5.02+j*3.83,2.51,2.35,j==3,TRIM,GL)
        box(0,-5,11.54,23.6,18.72,23.08,'adada9')
        cornice(0,-5,23.14,24.89,20.23,TRIM)
        # high semi-circular window and fanlights
        r=9.2; spring=13.22
        window(0,-14.43,5.16,r*2,17.26,True,'dad9d1','4e7589',0,0,.38)
        for x in each(r/4,9):
            box(x,-14.86,9.22,.11,.18,8.05,TRIM)
        for x in (-r,-3.21,3.21,r):
            box(x,-14.93,9.21,.37,.42,8.05,TRIM)
        for h in each(2.03,3,9.2):box(0,-14.975,h,18.44,.16,.117,TRIM)
        for k,w in ((3.16,.216),(6.77,.14),(9.31,.517)):
            arc(0,-14.94,spring,k,w,.53 if w>.5 else .175,TRIM,n=48)
        box(0,-15.04,spring,19.2,.34,.319,TRIM)
        for k in range(1,12):
            a=pi*k/12
            bar((3.17*cos(a),-15.,spring+3.17*sin(a)),(9.19*cos(a),-15.,spring+9.19*sin(a)),.091,TRIM,n=5)
        for x in (-10.045,10.045):
            box(x,-14.84,7.06,1.31,1.61,13.84,'949494')
            box(x,-14.95,13.21,1.95,1.94,.63,TRIM)
        for u in each(6.18,3):
            box(u,-14.66,2.8,5.54,.93,4.15,'282e31',GLASS)
            for k in each(1.09,6,u):box(k,-15.22,2.87,.12,.17,3.84,SILVER)
            box(u,-15.22,3.77,5.53,.22,.17,SILVER)
        box(0,-15.66,5.27,19.69,4.32,1.49,'a6a69f')
        box(0,-15.66,6.08,20.12,4.53,.22,TRIM)
        text3d('图书馆',0,-17.95,5.32,1.03,'ecbf57',3.5,.106,True)
        stair(0,-23.21,.041,22,8,.148,.642,rails=False)
        box(0,-16.23,.62,22.21,3.88,1.19,GRANITE)
        campus_block(0,25,21,38,5,3,0,1,True,'Stacks')
        campus_block(0,49.17,88,14,5,3,0,1,True,'Stacks')
def qingze():
    with loc(0,-4,0,0,"08 Centennial forum"):
        cyl(0,0,.081,23.56,.14,'cfc0a9',PAVING,96)
        ring(0,0,.161,21.14,.8,.013,'988979',PAVING,112)
        cyl(0,0,.281,14.16,.39,'bcb2a6',CONC,96)
        cyl(0,0,.49,13.48,.058,'325e65',WATER,n=96)
        ring(0,0,.54,13.76,.61,.34,'c8bfb7',CONC,96)
        for j in range(24):
            a=j*pi/12
            x,y=10.13*sin(a),10.13*cos(a)
            cyl(x,y,.58,.098,.124,COP,BRASS,n=7)
            for k in range(10):
                t=k/10;f=t+.1
                def jet(v):return np.array((x*(1-.38*v),y*(1-.38*v),.61+1.69*4*v*(1-v)))
                bar(jet(t),jet(f),.035,'d7f5ff',FOIL,5)
        for w,h,z in ((5.52,.38,.68),(5.02,.308,.984),(4.61,.219,1.25)):
            cyl(0,0,z,w,h,GRANITE,CONC,n=40)
        box(0,0,2.78,5.1,5.1,3.06,'d7cbbc')
        for i in range(4):
            with loc(a=pi*.5*i):
                for j in range(7):
                    for k in range(6):
                        if (j in (2,3,4) and k in (1,2,3,4)):continue
                        box((k-2.5)*.85,-2.56,1.57+j*.43,.823,.21,.405,tone(IVORY,rng.uniform(.72,.99)))
                text3d("百年学坛",0,-2.63,2.98,.599,'665648',1.29,.094,True,PAINT)
        box(0,0,4.32,5.41,5.41,.236,PALE)
        # Abstract stone ribbons framing the sphere above the inscription.
        for i in range(2):
            with loc(a=i*pi):
                strip=Surface()
                def section(t):
                    x=.47+.32*t+1.14*sin(pi*t)
                    y=.37*sin(t*tau)
                    z=4.38+4.22*t
                    w=.19+.12*(1.-t)+.098*sin(t*pi)
                    return [(x+w*s,y+.42*l,z) for s,l in ((1,-1),(1,1),(-1,1),(-1,-1))]
                for j in range(40):
                    p,q=section(j/40),section((j+1)/40)
                    for k in range(4):strip.quad(p[k-1],p[k],q[k],q[k-1])
                put(strip.build('Centennial ribbons'),0,0,0,1,1,1,PALE,STONE)
        ball(0,0,9.43,1.36,1.36,1.37,IVORY,n=40)
        arc(0,0,1.05,16.2,.72,1.71,GRANITE,CONC,pi,0,64,True)
        for i in range(8):
            a=(i+.5)*pi/8
            with loc(-16.2*cos(a),16.2*sin(a),0,pi*.5-a):
                box(0,0,1.31,6.3,.89,2.31,'aba394')
                for j in each(.67,8):
                    box(j,-.517,1.31,.451,.176,1.36,'c0b5a6',basis=rot(.56*sin(j+.2),1))
                box(0,0,2.49,6.47,1.051,.23,'dbd1c3')
def admin():
    with loc(0,-140,0,0,'10 Administration'):
        campus_block(0,0,106,19,6,3,0,2,True,'Administration')
        box(0,-10.75,10.21,24.3,6.91,20.42,'c5c5ba')
        box(0,-14.27,11.74,19.82,.45,15.54,'405661',GLASS)
        for x in each(1.79,12):
            box(x,-14.56,11.78,.078,.137,15.59,'b4aca1',RAIL)
        for h in each(1.89,9,11.79):box(0,-14.56,h,19.87,.16,.112,'8f9a99',RAIL)
        box(0,-16.47,3.73,23.41,7.79,.89,TRIM)
        for u in each(4.61,5):
            box(u,-14.29,1.86,3.63,.51,3.16,GL,GLASS)
            box(u,-18.77,1.67,.6,.6,3.31,TRIM)
        text3d("太原理工大学",0,-14.43,20.95,1.468,'af2e1d',1.69,.174,True,PAINT)
        stair(0,-22.28,.09,23,5,.13,.39,rails=False)
        for s in (-1,1):
            box(22.12*s,-68,2.37,5.21,6.5,4.75,GRAY2)
            box(22.12*s,-68,4.99,6.61,7.34,.56,SILVER)
            window(22.12*s,-71.32,1.35,3.98,2.32,False,TRIM,GL,2,1,.28)
            box(27.5*s,-69.68,1.14,4.69,2.61,2.24,'815f4b')
            box(27.5*s,-69.68,4.47,3.71,2.49,4.72,'896c56')
            for x in each(4.5,15,63*s):
                box(x,-69.71,1.31,.47,.62,2.64,GRAY)
            box(62*s,-69.71,.58,65,.41,1.13,GRAY)
            box(62*s,-69.71,1.93,65,.2,.11,IRON)
            for x in each(.284,225,62*s):box(x,-69.71,1.56,.042,.042,1.11,IRON)
        box(0,-68.41,1.03,26.8,2.27,1.96,'795949')
        text3d('太原理工大学',0,-69.603,1.17,1.43,PALE,2.13,.115,True)

