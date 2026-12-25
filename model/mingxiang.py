from architecture import *
from emblem import pavement
import library_details
from lettering import letter

def south_gate():
    with loc(name="01 South gate"):
        rect(0,-24,192,91,.048,'d0c2a9',PAVING)
        slab(0,-4.7,25,2.9,.05,.16,'6e6762')
        slab(0,-4.7,24.6,2.35,.21,.21,'a39888')
        box(0,-4.7,1.77,24,1.96,2.72,'e8d9be',CONC)
        text3d('太原理工大学',0,-5.731,1.73,1.93,'8a2216',1.61,.116,True,PAINT)
        for s in (-1,1):
            for j in (0,1):box(s*(11.6-j*.32),-5.704,.65,.08,.04,.32,COP,BRASS)
        pavement()
        for k,ch in enumerate("TAIYUAN UNIVERSITY OF TECHNOLOGY"):
            if ch!=' ':put(letter(ch,'cinzel'),(k-15.5)*.541,-5.729,.692,.393,.052,.423,'956143',BRASS)
        for x in (-12.23,12.23):box(x,-4.716,1.78,.43,2.09,2.76,'bfa686',STONE)
        box(0,-4.697,3.186,25.03,2.14,.133,'b4a18d')
        for s in (-1,1):
            for u in range(4):
                box(s*(13.81+6.3*u),-29.11,.056,.108,45.58,.011,'9f9282',CONC)
            for v in range(8):
                box(s*25.84,-6.45-6.3*v,.057,24.1,.118,.011,'9f9282',CONC)
        for i in (-1,1):
            box(0,-22+11.56*i,.057,27.71,.11,.013,'968a78',CONC)
        for s in (-1,1):
            for x,w,h,y in ((17.6,5.7,11.8,1),(51,5.2,8.6,0)):
                box(x*s,y,h/2,w,6,h,IVORY)
                box(x*s,y,.82,w+.3,6.33,1.64,'827164',BRICK)
                for z in (1.77,h-1,h):box(x*s,y,z,w+.44,6.44,.32,BONE)
                for z in each(.533,round((h-2.1)/.533),.5*h+.71):
                    box(s*x,y,z,w+.021,6.028,.029,'8f8272',CONC)
                for sign in (-1,1):
                    box(x*s+sign*2.33,y-3.064,h*.49,.251,.162,h*.94,'dbcaaf')
                window(x*s,y-3.072,h-4.15,1.98,2.35,False,PALE,'2e4049',2,2)
                box(x*s,y-3.29,h-4.41,3.05,.62,.24,PALE)
                box(x*s,y-3.18,h-.28,w-.14,.19,.075,PALE)
            box(23.2*s,-.13,2.61,10.7,7.3,5.22,'d7c4aa')
            for x in each(1.72,3,23.2*s):
                window(x,-3.79,1.35,1.28,2.38,False,PALE,'394348',0,0,.29)
            box(23.2*s,-.13,.82,11,7.55,1.61,'877362',BRICK)
            for u in each(1.5,10,24.8*s):
                box(u,-4.9,5.47,.38,3.17,.84,'5e483b',WOOD)
            box(24.7*s,-.77,5.39,17.7,11,.38,'6b4733',WOOD)
            ridge(24.7*s,-.77,5.72,18.6,11.49,1.87,'9c4834')
            box(39.8*s,1.4,2.03,19.82,1.91,4.06,BONE)
            for x in each(4.8,5,39.7*s):
                box(x,.24,2.3,.59,1.27,4.57,IVORY)
                box(x,.24,4.65,.88,1.41,.18,PALE)
            box(39.8*s,1.4,4.32,19.85,2.23,.32,IVORY)
            for x in each(1.3,15,40*s):
                ball(x,-.81,.61,.86,.86,.62,rng.choice(['4e6934','757d30','395732']),HEDGE)
            box(s*95,0,.56,38,.64,1.12,BONE)
            for x in each(3.8,10,95*s):
                box(x,0,1.64,.64,.74,3.28,IVORY)
                for o in each(.3,12,x+1.91):box(o,0,1.93,.072,.072,2.11,IRON,RAIL)
            for z in (1.19,2.71):box(s*95,0,z,38,.14,.11,IRON,RAIL)
            for t in (8,26):streetlamp(12.35*s,t,.07,1.42,True,'white')
            for i in range(5):
                x=s*(14.04+.875*i)
                cyl(x,-4,.61,.107,1,'55504c',RAIL,n=10)
                cyl(x,-4,1.,.114,.125,GOLD,BRASS,n=10)
def bridge():
    with loc(0,87,0,pi/2,"02 River bridge"):
        box(0,0,-.51,121,27.6,1.12,'bdb4a1')
        rect(0,0,128,19.96,.065,'706f69',ROAD)
        for s in (-1,1):
            rect(0,s*.21,123,.11,.083,'e4b661',STRIPE)
            rect(0,s*9.62,123,.135,.083,'e9e2ce',STRIPE)
            for k in each(9,14):
                rect(k,s*4.82,3.46,.125,.083,'ece3cd',STRIPE)
            box(0,s*11.89,.205,122,3.87,.31,'ddd6c7',PAVING)
            box(0,s*13.65,-.31,123,.54,.22,PALE)
            balustrade(0,s*13.44,.363,121)
            for x in each(22,6):
                streetlamp(x,s*12.78,.36,1.53,True,'white')
            with loc(0,-s*12.3,0,pi if s<0 else 0):
                for x in (-36,0,36):
                    arc(x,0,-6.5,17.97,1.18,2.24,IVORY,CONC,n=48,ry=5.18)
                    for i in range(41):
                        u=(i-20)*.83
                        h=4.76*(1-sqrt(max(.001,1-(u/17.8)**2)))
                        box(x+u,.39,-.966-h*.5,.84,.82,h+.1,BONE)
        for t in (-54,-18,18,54):
            box(t,0,-4,2.98,25.9,5.96,BONE)
            for s in (-1,1):cyl(t,s*12.1,-4,1.47,6.1,'b9b8ac',CONC,n=12)
            box(t,0,-1.66,4.31,27.6,1.48,IVORY)
def lib_windows(w,d,h,count,levels,arch=False,c=IVORY,mains=True):
    for i in range(4):
        with loc(a=i*pi/2):
            a,b=(w,d) if i%2==0 else (d,w)
            n=count if i%2==0 else max(2,round(b and a*count/w))
            ys=-b/2
            for j,x in enumerate(each((a-3)/n,n)):
                if arch and j==n//2 and i in (0,2):
                    window(x,ys,h-13.8,4.85,11.13,True,c,BLUE,3,5,.41)
                    box(x,ys-.27,h-2.,6.5,.45,.38,PALE)
                else:
                    for lv in range(levels):
                        window(x,ys,1.04+lv*4.27,2.45,2.67,lv==2 and arch,c,GL,1,1)
def library():
    with loc(0,468,0,0,'03 Mingxiang library'):
        # projecting wings and tall central mass
        box(0,1,9.0,105,48,18,'d3c2a4')
        box(0,0,1.75,106.2,50,3.5,'8e7966',BRICK)
        box(0,0,16,108,51,.85,IVORY)
        box(0,4,16.4,104,47,.54,PALE)
        library_details.front()
        stair(0,-52,.09,33,23,.177,.83)
        box(0,-27.8,2.055,35,11.95,4.11,'bba891',PAVING)
        for i in range(4):
            for s in (-1,1):
                x=(22.88+i*1.1)*s
                box(x,-45.37+4.95*i,.46+i*.483,10.36,5.26,1.17+i*.965,'93816a')
                box(x,-45.37+4.95*i,1.18+i*.965,10.22,4.85,.93,'79833e',HEDGE)
        for s in (-1,1):
            with loc(39*s,-10,0):
                box(0,0,10,28,37,20,'dccbb2')
                box(0,0,1.68,28.12,37.1,3.35,'8e7964',BRICK)
                for z in (3.4,4.2,14.3,17.95,19.81):box(0,0,z,28.85,37.85,.34,IVORY)
                for x in (-9.36,9.36):
                    window(x,-18.52,4.42,3.26,9.26,False,BONE,BLUE,2,4,.32)
                    window(x,-18.52,15.16,2.74,2.29,False,BONE,BLUE)
                for x in (-5.92,5.92):
                    box(x,-18.71,11.74,.75,1.49,15.16,IVORY)
                window(0,-18.54,4.18,5.44,12.75,True,IVORY,GL,4,5,.5)
                arc(0,-19.12,14.21,3.34,.65,.78,BONE)
                for x in (-3.34,3.34):box(x,-19.1,9.1,.65,.78,10.28,BONE)
                box(0,-18.94,18.02,9.68,1.2,.64,PALE)
                with loc(a=pi/2*s):
                    for k in each(5.32,6):
                        window(k,-14,4.32,2.86,9.6,False,IVORY,GL,1,3)
                        window(k,-14,15.05,2.65,2.5,False,IVORY,GL)
            with loc(s*52.54,14,0,s*pi/2):
                for x in (-5.5,0,5.5):
                    window(x,0,4.74,3.31,8.86,True,BONE,GL,2,3,.22)
            with loc(s*41,27,0,-s*pi/4):
                box(0,0,8.36,24,45,16.72,'d4c1a7')
                lib_windows(24,45,16,5,3,True)
                ridge(0,0,16.78,25.45,46,3.31,RED)
        box(0,0,40.5,50.62,40.44,50.36,'e2d3b8')
        for i in range(4):
            with loc(a=i*pi/2):
                w,d,n=(50.62,40.44,5) if i%2==0 else (40.44,50.62,4)
                y=-d/2
                for x in each(6.09,n):
                    box(x,y-.07,36.72,3.54,.16,38.65,GL,GLASS)
                    for h in each(4.32,9,36.6):
                        box(x,y-.16,h-2.02,3.55,.33,.76,'5c5049',BRASS)
                        box(x,y-.19,h+1.43,3.55,.28,.11,'aaa398',RAIL)
                        for xx in (x-.62,x+.62):box(xx,y-.195,h,.075,.09,3.66,'736d66',RAIL)
                    window(x,y,58.5,3.79,6.58,False,BONE,GL,2,1)
                for x in each(6.09,n+1):
                    box(x,y-.59,41.28,2.45,1.39,48.98,IVORY)
                    box(x,y-1.2,40.1,1.73,.24,44.92,'e4d6bf')
                    for h in (18.07,55.8,57.71,65.26):box(x,y-.71,h,2.69,1.61,.44,PALE)
                for s in (-1,1):
                    u=s*(w*.5-2.51)
                    box(u,y-.59,37.8,6.61,2.01,42.17,'dcceb8')
                    box(u,y-1.63,35.06,1.92,.16,34.98,'364956',GLASS)
                    window(u,y-1.61,54.07,1.81,2.37,False,IVORY,GL,1,1,.22)
                    for h in (17.9,53.01,58.18):
                        box(u,y-.57,h,6.89,2.64,.51,IVORY)
                    for h in each(.89,7,62):
                        box(u,y-.43,h,5.12,1.26,.4,'b3a389')
                box(0,y-1.22,57.44,w+2.25,.61,.57,PALE)
                for u in each(2.07,round(w/2.1)):
                    box(u,y-1.14,65.65,.41,3.18,.75,'a9987b')
        cornice(0,0,66.12,56.82,46.63)
        ridge(0,0,66.74,57.83,47.32,6.68,'ae4b34',cut=17.81)
        for sx in (-1,1):
            for sy in (-1,1):
                bar((sx*28.91,sy*23.66,66.76),(sx*11.1,sy*5.85,73.41),.194,'b7654d',ROOF)
        box(0,33,8,54,34,16,BONE)
        for sx in (-1,1):
            for sy in (-1,1):
                x,y=sx*38.9,sy*12.7
                box(x,y,20.20,27.6,16.45,.56,'aca093',CONC)
                for side in (-1,1):
                    box(x+side*13.68,y,20.72,.29,16.68,.58,BONE)
                    box(x,y+side*8.26,20.72,27.68,.29,.58,BONE)
                for u in each(3.6,4,x):
                    box(u,y,20.97,3.22,3.91,1.1,'9e9b95',RAIL)
                    for dy in (-.91,.91):
                        for dx in (-.8,.8):
                            cyl(u+dx,y+dy,21.61,.664,.21,'665f56',RAIL,16)
                            ring(u+dx,y+dy,21.74,.57,.062,.06,'aea896',RAIL,n=20)
                for sy2 in (-1,1):
                    bar((x-10,y+sy2*3,20.74),(x+10,y+sy2*3,20.74),.15,'857962',RAIL)
            box(sx*47.5,7,23.56,.13,.13,6.2,'666564',RAIL)
        library_details.north()
        with loc(0,69,0,pi):
            stair(0,0,.08,18,16,.179,.478)
def clocktower():
    with loc(287,466,0,pi/2,'06 Clock tower'):
        for i in range(5):box(0,0,.085+i*.17,20.24-.793*i,20.24-.793*i,.17,'c2b199',PAVING)
        box(0,0,4.82,16.54,16.54,8.0,'94694f',BRICK)
        box(0,0,32.34,13.74,13.74,47.24,'e2d4bc')
        for z in (1.45,7.85,8.81):box(0,0,z,17.13,17.13,.5,'b1977d')
        for i in range(4):
            with loc(a=i*pi/2):
                window(0,-8.3,1.01,4.3,5.83,True,BONE,GL,2,3)
                box(0,-6.99,27.43,5.37,.33,36.53,'315475',GLASS)
                for x in (-2.77,2.77):
                    box(x,-7.13,27.51,.32,.44,36.8,BONE)
                for x in (-1.36,1.36):
                    box(x,-7.23,27.42,.135,.22,36.5,'ad8e58',BRASS)
                for z in each(3.62,10,27.45):box(0,-7.212,z,5.3,.155,.092,'59564c',RAIL)
                for x in (-5.52,5.52):
                    box(x,-7.26,26.66,2.34,1.25,35.89,IVORY)
                    box(x,-7.19,44.51,2.74,1.67,3.13,IVORY)
                    box(x,-7.37,46.19,2.81,1.64,.31,PALE)
                    box(x,-7.19,50.83,1.53,1.07,10.41,IVORY)
                    box(x,-7.32,56.31,1.81,1.34,.31,PALE)
                    for u in (-.48,.48):
                        box(x+u,-7.61,57.08,.38,.47,1.39,BONE)
                box(0,-7.17,46.12,10,1.13,.87,IVORY)
                clock_face(0,-7.27,51.07,2.84,True)
                for x in each(.81,9):box(x,-7,47.52,.38,.33,1.07,BONE)
        cornice(0,0,56,14.18,14.18)
        crenels(0,0,56.51,14.12,14.12,1.04,BONE,.55)

