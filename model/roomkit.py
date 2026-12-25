"""Shared editable schematic interiors. All dimensions are provisional, in metres."""
from pathlib import Path
import json
from math import pi, sin, cos
ROOT=Path(__file__).resolve().parents[1]
CREAM='ebebe3'
PANEL='b7d2d3'
STEEL='455966'
METAL='8e9ca1'
BLACK='233346'
WOOD='c99a63'
PALE='dec097'
OAK='986039'
MINT='297971'
WHITE='f9f6e9'
BLUE='205b9d'
FLOOR='e0d8c8'
class Room:
    def __init__(self,kind,extents,start,height=3.65):
        self.kind=kind
        self.bounds=extents
        self.start=start
        self.height=height
        self.solids=[]
        self.blocks=[]
        self.text=[]
        self.actions=[]
        self.decks=[]
        self.views={}
        self.section='建筑'
        self.level=0
    def box(self,c,x,y,z,w,d,h,rx=0,ry=0,rz=0,kind='box'):
        self.solids.append([self.section,kind,c,*[round(v,4) for v in (x,y,z,w,d,h,rx,ry,rz)]])
    def rod(self,c,x,y,z,r,h,rx=0,ry=0):
        self.box(c,x,y,z,2*r,2*r,h,rx,ry,0,'rod')
    def block(self,x,y,w,d,tall=False):
        self.blocks.append([self.level,x,y,w,d,int(tall)])
    def label(self,text,x,y,z,w,h,ink=BLACK,paper=CREAM,angle=0,size=.61):
        self.text.append([text,x,y,z,w,h,ink,paper,angle,size])
    def action(self,mode,x,y,r,title,*dest):
        self.actions.append([self.level,mode,x,y,r,title,*dest])
    def floor(self,x,y,z,w,d,material=FLOOR):
        self.box(material,x,y,z-.079,w,d,.158,kind='floor')
    def wall(self,x,y,w,d,z=0,H=None):
        h=H or self.height
        self.box(CREAM,x,y,z+h*.5,w,d,h)
        self.box(PANEL,x,y,z+.57,w+.012,d+.012,1.14)
        self.box(STEEL,x,y,z+.066,w+.029,d+.029,.125)
        self.box(METAL,x,y,z+1.16,w+.029,d+.029,.04)
        self.block(x,y,w,d,True)
    def glazing(self,x,y,z,width,h,turn=False):
        def beam(u,t,d,v,c,th=.075):
            if turn:self.box(c,x,y+u,z+t,th,d,v)
            else:self.box(c,x+u,y,z+t,d,th,v)
        beam(0,h/2,width,h,'cde7ef',.038)
        self.solids[-1][1]='window'
        for t in [0,h*.69,h]:beam(0,t,width+.06,.065,STEEL)
        n=max(2,round(width/1.1))
        for i in range(n+1):beam(-width*.5+i*width/n,h/2,.052,h,STEEL)
        beam(0,-.064,width+.14,.089,WHITE,.34)
    def windows(self,x,mid,z,length,n,height=None):
        h=height or self.height
        p=length/n
        for i in range(n):
            y=mid-length*.5+(i+.5)*p
            self.box(CREAM,x,y,z+h*.5,.2,p,h)
            self.glazing(x+(.112 if x<0 else -.112),y,z+.84,p-.47,h-1.44,True)
            self.box(STEEL,x,y,z+.08,.25,p,.157)
    def lights(self,x,y,z,w=1.32,d=.315):
        self.box(METAL,x,y,z+.046,w+.055,d+.062,.072)
        self.box('fffbdb',x,y,z,w,d,.035,kind='lamp')
    def pot(self,x,y,z,s=1):
        self.rod('9d5440',x,y,z+.195*s,.213*s,.39*s)
        self.rod('533c2f',x,y,z+.395*s,.202*s,.03*s)
        for i in range(11):
            a=i*2.39996
            self.box(['568760','2a6957','78a055'][i%3],x+.135*s*sin(a),y-.135*s*cos(a),z+(.67+.12*sin(i))*s,.112*s,.058*s,.653*s,.33+(i%3)*.18,0,a,'oval')
        self.block(x,y,.4*s,.4*s)
    def door(self,x,y,z,width,title,open=True):
        b=self.box
        for s in [-1,1]:b(OAK,x+s*width*.5,y,z+1.173,.105,.198,2.346)
        b(OAK,x,y,z+2.324,width+.116,.198,.135)
        if open:
            b(WOOD,x-width*.5+.09,y+width*.456,z+1.138,.062,width*.91,2.238)
            self.block(x-width*.5+.09,y+width*.456,.062,width*.91,True)
            b('e6bd61',x-width*.5+.158,y+width*.77,z+1.044,.085,.17,.051)
        else:
            b(WOOD,x,y,z+1.14,width,.146,2.28)
            for s in [-1,1]:
                b('7d9dad',x+s*width*.234,y,z+1.585,width*.36,.161,.71)
                b(STEEL,x+s*.112,y,z+1.023,.065,.217,.281)
        self.label(title,x,y-.135,z+2.616,1.71,.379,WHITE,'175988')
    def desk(self,x,y,z,style=0):
        b=self.box
        b(PALE,x,y,z+.762,1.23,.53,.057)
        b(WOOD,x,y+.222,z+.58,1.19,.039,.315)
        b('af8755',x,y,z+.618,1.151,.38,.032)
        for s in [-1,1]:
            u=x+s*.48
            b(STEEL,u,y,z+.371,.043,.067,.74)
            b(STEEL,u,y,z+.037,.048,.489,.06)
            v=x+s*.302
            b(OAK,v,y-.471,z+.45,.48,.349,.055)
            b(WOOD,v,y-.651,z+.669,.49,.045,.246,-.098)
            for t in [-1,1]:
                b(STEEL,v+t*.18,y-.5,z+.233,.031,.038,.46)
                b(STEEL,v+t*.18,y-.634,z+.565,.027,.025,.314)
        if style%4==0:
            b('498490',x-.317,y,z+.811,.193,.254,.031,rz=.144)
            b(WHITE,x-.317,y,z+.828,.179,.241,.009,rz=.144)
        if style%6==0:
            self.rod('648288',x+.39,y+.054,z+.894,.043,.211)
            self.rod(BLACK,x+.39,y+.054,z+1.005,.046,.032)
        self.block(x,y-.28,1.21,1.04)
    def dais(self,mid,z,face):
        b=self.box
        b(OAK,mid,face-1.22,z+.546,1.381,.693,1.084)
        b(WOOD,mid,face-1.22,z+1.098,1.491,.783,.075)
        b(BLACK,mid+.331,face-1.186,z+1.251,.549,.073,.312,.116)
        b(STEEL,mid+.331,face-1.218,z+1.177,.067,.07,.156)
        self.rod(BLACK,mid-.478,face-1.228,z+1.287,.012,.324,-.33)
        self.block(mid,face-1.22,1.49,.789)

def school():
    r=Room('school',[-10,-3.6,10,10.9],[.39,-2.58,0])
    b=r.box
    for f in range(2):
        z=f*3.93
        r.level=f
        r.section=f'{f+1}F 走廊'
        r.floor(-1.5,3.65,z,17,14.5)
        if not f:r.floor(8.5,3.65,z,3,14.5)
        else:
            r.floor(8.5,-1.8,z,3,3.6)
            r.floor(8.5,8.99,z,3,3.82)
        b(WHITE,-1.5,3.65,z+3.725,17,14.5,.15)
        if f:b(WHITE,8.5,3.65,z+3.725,3,14.5,.15)
        r.wall(0,10.9,20,.203,z)
        r.wall(0,-3.6,20,.2,z)
        r.windows(-10,3.65,z,14.5,5)
        r.windows(10,3.65,z,14.5,5)
        for x in [-7.47,-3.47,2.46,6.09]:
            r.glazing(x,-3.478,z+.92,3.12,2.09)
        r.door(-1.38,-3.46,z,1.78,'出 口',False)
        r.label('1F' if not f else '2F',-1.38,-3.31,z+2.641,1.18,.428,WHITE,'104478',pi)
        r.wall(-1.5,5.45,.142,10.9,z)
        if f:
            r.wall(7,3.56,.142,7.12,z)
            r.wall(7,10.124,.142,1.552,z)
            b(CREAM,7,8.232,z+3.065,.142,2.25,1.17)
        else:r.wall(7,5.45,.142,10.9,z)
        for x in [-7,-3,1,5,8.49]:r.lights(x,-1.75,z+3.55)
        r.pot(-9.15,-.67,z)
        for k,mid in enumerate([-5.75,2.75]):
            dx=mid+(1 if not k else -1)*2.545
            a=mid-4.25;d=mid+4.25
            r.wall((a+dx-.83)*.5,0,dx-.83-a,.15,z)
            r.wall((dx+.83+d)*.5,0,d-dx-.83,.15,z)
            b(CREAM,dx,0,z+2.999,1.677,.157,1.296)
            room=f'{f+1}0{k+1}'
            r.door(dx,0,z,1.66,room+'  教室')
            if k and not f:
                for y in [2.04,5.51,8.966]:
                    r.glazing(6.882,y,z+.978,2.687,1.98,True)
            for x in [mid-2.11,mid+1.97]:
                if abs(x-dx)<1.78:continue
                r.glazing(x,-.12,z+1.273,3.24,1.24)
            r.section=f'{room} 教室'
            for x in [mid-2.85,mid,mid+2.85]:
                for y in [1.44,4.22,7.03,9.736]:r.lights(x,y,z+3.514)
            for j in range(5):
                for i,t in enumerate([-2.68,-1.4,1.4,2.68]):r.desk(mid+t,2.88+j*1.27,z,i+j*3+f+k)
            b(WOOD,mid,9.609,z+.082,7.66,2.12,.164)
            r.decks.append([f,mid,9.609,7.66,2.12,.164])
            r.dais(mid+.82,z+.164,10.72)
            b(METAL,mid,10.671,z+1.991,6.88,.157,1.681)
            b('1f4b42',mid,10.552,z+1.99,6.763,.099,1.56)
            b(STEEL,mid,10.513,z+1.159,6.96,.271,.049)
            b('efcc86',mid-2.11,10.459,z+1.196,.207,.094,.039)
            for t in [-1,1]:
                b(METAL,mid+t*1.59,10.481,z+1.991,.027,.06,1.55)
                b(BLACK,mid+t*3.65,10.647,z+2.57,.319,.187,.519)
            r.label('求实创新  ·  追求卓越',mid,10.482,z+3.163,4.71,.481,'ab342d',CREAM)
            r.label('y = A sin(ωt + φ)',mid,10.494,z+2.168,2.772,.53,'eff7dd','1f4b42')
            r.label(room,mid-2.31,10.484,z+2.38,.704,.35,'dde4b0','1f4b42')
            r.pot(mid-3.54,10.153,z+.164,.86)
            r.action('board',mid,8.605,1.91,'翻看板书',mid,10.49,z+2)
            r.action('sit',mid,1.422,1.493,'坐下听课',mid-1.107,2.427,z+.01,0)
        r.section=f'{f+1}F 楼梯间'
        if f==0:
            r.action('exit',-1.38,-3.22,.609,'回到室外')
            r.action('floor',8.5,-1.05,1.872,'前往二层',8.5,8.434,pi,1)
        else:
            r.action('floor',8.5,8.431,1.55,'回到一层',8.5,-1.28,-pi/2,0)
        r.label('楼 梯   '+('↑  2F' if not f else '↓  1F'),8.52,.19,z+2.781,2.22,.463,WHITE,'105675')
        if f==0:
            for j in range(23):
                h=(j+1)*3.93/23
                b('d9c8ad',8.51,.155+j*.308,h-.094,2.841,.318,.188)
                b(STEEL,8.51,.019+j*.308,h+.006,2.845,.037,.013)
                if j%2==0:
                    for x in [7.197,9.785]:
                        r.rod(STEEL,x,.151+j*.308,h+.439,.022,.885)
            for x in [7.197,9.785]:b(OAK,x,3.562,2.915,.089,7.974,.083,.506)
    r.level=1
    r.wall(8.525,0,2.92,.116,3.93,.89)
    r.views={'教室':([2.66,.87,1.79],[2.75,8.68,1.29],21),'走廊':([-9.185,-2.112,1.603],[4.21,-1.14,1.5],25)}
    return r

def shared(kind):
    r=Room(kind,[-10,-10,10,10],[0,-8.89,0],4.46)
    b=r.box
    r.floor(0,0,0,20,20,'d9d3bf')
    b('ede8df',0,0,4.524,20,20,.128)
    r.wall(0,10,20,.196)
    r.wall(0,-10,20,.196)
    r.windows(-10,0,0,20,6)
    r.windows(10,0,0,20,6)
    r.door(0,-9.844,0,2.9,'出口',False)
    r.label('安 全 出 口',0,-9.72,2.617,1.511,.329,WHITE,'1d7a66',pi)
    r.action('exit',0,-9.59,.58,'回到室外')
    for x in [-7.5,-2.5,2.5,7.5]:
        for y in [-8.2,-5,-1.8,1.4,4.6,7.8]:
            r.lights(x,y,4.216,2.033,.34)
            for s in [-1,1]:r.rod(METAL,x+s*.81,y,4.344,.013,.265)
    for side in [-1,1]:
        r.pot(side*9.185,-9.222,0,1.26)
        for y in [-6.67,2.87]:
            x=side*5.713
            b('dfdcd3',x,y,2.232,.516,.539,4.464)
            b(WOOD,x,y,.696,.57,.58,1.398)
            r.block(x,y,.58,.59,True)
            r.pot(x,y-.846,0)
    return r

def dining():
    r=shared('dining')
    b=r.box
    r.section='取餐区'
    for i,title in enumerate(['面  食','风味小吃','家常菜','汤  粥','茶  饮']):
        x=(i-2)*3.886
        c=['166764','b8663a','a04636','d28c40','2d6f82'][i]
        b('98633e',x,7.19,.481,3.842,1.44,.962)
        for k in range(24):b('cea570',x-1.842+.16*k,6.453,.455,.112,.064,.898)
        b(WHITE,x,7.173,.982,3.883,1.568,.095)
        b(WOOD,x,7.151,2.956,3.88,1.331,.984)
        b(c,x,6.448,2.994,3.796,.097,.873)
        r.label(title,x,6.391,3.018,3.166,.706,WHITE,c)
        r.label(f'0{i+1}',x-1.633,6.388,3.015,.396,.474,'f5ddac',c)
        for s in [-1,1]:
            b(STEEL,x+s*1.842,6.8,1.737,.05,.055,1.44)
            b('ccd9da',x+s*.88,9.304,.493,1.699,1.047,.986)
            b(METAL,x+s*.88,9.304,1.028,1.714,1.073,.092)
        for k in range(5):
            u=x+(k-2)*.63
            b(METAL,u,6.977,1.074,.577,.589,.09)
            b(['cd8c3d','6c9346','dfc460','ac5c3e','e2d2a2'][k],u,6.972,1.13,.488,.501,.045)
        b(BLACK,x+1.492,6.517,1.2,.224,.116,.293)
        b('67c6bf',x+1.492,6.445,1.225,.193,.041,.164)
        r.block(x,7.974,3.919,3.16,True)
        r.action('meal',x,5.595,1.87,'取餐',i)
    r.section='用餐区'
    for row in range(5):
        for col,x in enumerate([-7.96,-4.14,-2.174,2.174,4.14,7.96]):
            y=-7.13+row*2.682
            b(PALE,x,y,.754,1.622,.824,.062)
            for s in [-1,1]:
                b(STEEL,x+s*.571,y,.373,.051,.09,.75)
                b(STEEL,x+s*.571,y,.046,.051,1.698,.09)
                b(MINT if row%2 else 'db8439',x,y+s*.749,.447,1.553,.364,.067)
                for t in [-1,1]:b(STEEL,x+t*.572,y+s*.749,.216,.041,.064,.428)
            if (row+col)%3==0:
                b(METAL,x+.256,y,.81,.533,.378,.045)
                for i in [0,1]:
                    r.rod(WHITE,x+.14+i*.222,y,.852,.102,.077)
                    r.rod('cb7b35' if i else 'ede7db',x+.14+i*.222,y,.893,.092,.021)
            r.block(x,y,1.608,1.831)
            if abs(x)<2.5:r.action('sit',x/2,y-.62,1.043,'坐下用餐',x,y-.727,0,0)
    r.views={'食堂':([-.71,-8.934,1.693],[1.17,6.36,1.659],20)}
    return r

def reading():
    r=shared('reading')
    b=r.box
    r.section='阅览座位'
    for x in [-7.405,-3.131,3.131,7.405]:
        for y in [-6.563,-3.418,-.273]:
            b(PALE,x,y,.771,2.69,.987,.063)
            b(WOOD,x,y,.962,2.579,.048,.353)
            for s in [-1,1]:
                b(OAK,x+s*1.166,y,.367,.094,.978,.734)
                b('1c6858',x,y+s*.835,.468,1.921,.472,.076)
                b('2d7c73',x,y+s*1.05,.723,1.925,.066,.484)
                for t in [-1,1]:
                    b(STEEL,x+t*.727,y+s*.835,.231,.05,.067,.461)
                    b(WHITE,x+t*.607,y+s*.27,.817,.365,.311,.026,rz=.047)
                r.rod('9d8545',x+s*.613,y,1.254,.027,.292)
                b('2a7b67',x+s*.613,y,1.418,.695,.315,.146)
                b('fff5ce',x+s*.613,y,1.341,.612,.27,.022,kind='lamp')
            r.block(x,y,2.697,2.139)
            if abs(x)<4:r.action('sit',x*.476,y-.786,1.11,'坐下自习',x+.633,y-.851,0,0)
    r.section='藏书区'
    for s in [-1,1]:
        for j in range(3):
            for k in range(4):
                x=s*(2.3+k*1.824)
                y=2.124+2.683*j
                for i in [-1,1]:b(OAK,x+i*.89,y,1.195,.067,.547,2.39)
                b(WOOD,x,y+.211,1.195,1.842,.067,2.398)
                for i in range(6):
                    b(WOOD,x,y,.18+.418*i,1.863,.608,.067)
                    if i==5:continue
                    for n in range(12):
                        q=(n*11+17*i+7*j+5*k)%17
                        h=.23+.008*q
                        b(['307376','a45e47','c49c55','547799','6d5140','c46450','35445c'][q%7],x-.768+.139*n,y-.094,.213+.418*i+h*.5,.126,.316,h)
                r.block(x,y,1.825,.61,True)
            r.action('book',s*1.335,2.124+2.683*j-.724,1.191,'翻阅校园档案',j)
    r.label('阅 览 室',0,9.817,2.239,3.418,.872,WHITE,'235e64')
    r.views={'阅览室':([1.072,-9.14,1.676],[-1.71,2.56,1.33],20)}
    return r

def hall():
    r=Room('hall',[-11,-12,11,13],[0,-10.5,0],8.6)
    b=r.box
    r.floor(0,.5,0,22,25,'914345')
    r.wall(0,13,22,.3)
    r.wall(0,-12,22,.22)
    for s in [-1,1]:
        r.wall(11*s,.5,.21,25)
        for j in range(10):
            y=-10.7+j*2.49
            b('b78055' if j%2 else 'ac704e',s*10.891,y,4.33,.128,2.46,8.46)
            b('efd28b',s*10.799,y,4.91,.034,.132,3.59,kind='lamp')
            b('684332',s*10.812,y,1.243,.061,2.476,2.427)
    b('e3ccb1',0,.5,8.683,22,25,.166)
    for j in range(6):
        y=-10.8+4.11*j
        b('9f704b',0,y,8.375,22,.297,.563)
        for x in [-8,-4,0,4,8]:r.lights(x,y,8.065,1.34,.312)
    r.door(0,-11.8,1.836,2.45,'出口',False)
    r.label('安全出口',0,-11.648,4.455,1.826,.387,WHITE,'227855',pi)
    r.section='舞台'
    r.floor(0,10.32,.941,21.94,5.374,WOOD)
    for j in range(5):
        z=.941*(j+1)/5
        y=6.182+j*.33
        b('aa754b',0,y,z*.5,5.18,.33,z)
        b(PALE,0,y-.141,z+.006,5.194,.039,.023)
        r.decks.append([0,0,y,5.18,.33,z])
    r.decks.append([0,0,10.32,21.95,5.374,.941])
    b('955e40',0,7.685,.432,21.88,.108,.861)
    b('183957',0,12.315,4.431,17.862,.216,6.643)
    b('244f79',0,12.108,4.253,15.396,.197,5.586)
    for s in [-1,1]:
        for j in range(13):
            r.rod('8b2432' if j%2 else 'a62c38',s*(8.019+j*.226),11.871,4.66,.172,7.596)
        b('701826',s*9.437,11.451,3.479,3.016,.302,.15)
        b(BLACK,s*8.45,7.986,6.529,.731,.855,2.568)
        for j in range(5):b(STEEL,s*8.45,7.544,5.535+.467*j,.728,.055,.049)
        r.pot(s*7.8,8.429,.941,1.52)
    r.label('太 原 理 工 大 学',0,12.003,5.531,10.791,1.441,WHITE,'244f79')
    r.label('明 向 大 讲 堂',0,12.003,3.731,8.846,1.144,'ecce92','244f79')
    r.label('TAIYUAN UNIVERSITY OF TECHNOLOGY',0,12.003,2.614,8.682,.444,'bed5f1','244f79')
    r.dais(-5.23,.941,10.62)
    r.section='阶梯座席'
    for row in range(13):
        y=4.566-row*1.142
        z=.153*row
        if row:
            r.floor(0,y,z,21.85,1.142,'8a4045')
            r.decks.append([0,0,y,21.96,1.142,z])
            b('6c3b3b',0,y+.569,z-.095,21.858,.044,.18)
        for side in [-1,1]:
            for n in range(11):
                x=(1.338+.723*n)*side
                b('163c65',x,y-.266,z+.668,.637,.114,.923,.115)
                b('3365a6',x,y-.287,z+.907,.639,.157,.421,.122)
                b('2a5694',x,y+.007,z+.471,.597,.557,.15)
                b('c89563',x+side*.314,y+.021,z+.65,.084,.549,.054)
                b(STEEL,x,y,z+.211,.122,.252,.429)
                b(BLACK,x,y,z+.035,.378,.265,.069)
            r.block(4.956*side,y,7.899,.733)
    r.floor(0,-10.854,1.836,21.93,2.291,'8e4040')
    r.decks.append([0,0,-10.854,21.99,2.31,1.836])
    r.action('exit',0,-11.512,.778,'回到室外')
    r.action('ceremony',0,-9.904,2.548,'重温毕业')
    r.action('ceremony',0,8.999,3.862,'重温毕业')
    r.action('sit',0,-2.328,1.419,'就座',1.33,-2.29,.918,0)
    r.views={'讲堂':([-.3,-10.912,3.682],[0,9.78,3.345],22)}
    return r

def rooms():
    return [school(),hall(),dining(),reading()]

if __name__=='__main__':
    data=rooms()
    (ROOT/'web/rooms.json').write_text(json.dumps({r.kind:r.__dict__ for r in data},ensure_ascii=False,separators=(',',':')),'utf8')
    print({r.kind:(len(r.solids),len(r.blocks),len(r.actions)) for r in data})

