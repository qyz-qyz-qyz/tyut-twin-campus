"""TYUT library reading floors. Outlines traced from the official 馆藏布局 diagrams.
All dimensions are estimates in local metres. No interior measurements are implied.
The input frame is a rectified crop of the public orientation maps, north up.
"""
from pathlib import Path
from math import sin,cos,pi,hypot,atan2,ceil
import sys,json,gzip
from roomkit import Room,ROOT,WHITE,CREAM,OAK,WOOD,PALE,METAL,STEEL,BLACK
sys.path.insert(0,str(ROOT.parent/'TYUT-Grand'/'.work'/'lib'))
from shapely.geometry import Polygon,box,Point,LineString
from shapely.ops import unary_union
from shapely.affinity import affine_transform
from shapely.geometry.polygon import orient

def arc(r,y,x1,x2):
    return [(x,y-(r*r-(x-302)**2)**.5) for x in [x1+i*(x2-x1)/20 for i in range(21)]]
def footprint(site,n):
    """Coordinates for MX refer to the 605 px crop and YX to the 830 px sheet."""
    if site=='mx':
        if n>=5: return box(67,54,547,426)
        l=[(302,220),(203,220),(89,107),(21,175),(109,263)]
        if n==1:l.extend([(136,263),(136,350)])
        else:l.append((109,350))
        l.extend([(95,350),(95,454),(198,454),(198,434 if n>1 else 454)])
        main=Polygon(l+[(604-x,y) for x,y in l[::-1]])
        fan=Polygon(arc(294,313,166,438)+arc(201,313,397,207))
        if n==1:return unary_union([main,fan])
        bridge=Polygon(arc(240,314,115,489)+arc(224,314,485,119))
        # Two bridges terminate in the diagonal wings. Keep the central void.
        left=bridge.intersection(box(120,68,213,186))
        right=affine_transform(left,[-1,0,0,1,604,0])
        return unary_union([main,fan,left,right]).buffer(0)
    parts=[box(91,624,718,760 if n==1 else 790),box(297,320,512,642),
           box(91,581,148,625),box(661,581,718,625)]
    if n<4:parts.append(box(91,194,718,320))
    return unary_union(parts)

def ring(p):
    return [[round(x,3),round(y,3)] for x,y in list(p.coords)[:-1]]

class LibraryFloor(Room):
    def __init__(self,site,n,title,start,heading=0):
        self.site=site
        self.number=n
        self.title=title
        self.source='https://lib.tyut.edu.cn/gzbj/'+('mxxq' if site=='mx' else 'yxxq')+'.htm'
        s,cx,cy=(.169,302,300) if site=='mx' and n<5 else (.098,307,240) if site=='mx' else (.106,404.5,475)
        self.scale=s
        self.origin=(cx,cy)
        shape=affine_transform(footprint(site,n),[s,0,0,-s,-cx*s,cy*s]).simplify(.032)
        assert shape.is_valid
        self.shape=shape
        super().__init__('reading' if site=='mx' else 'reading-yx',[round(v,4) for v in shape.bounds],[*self.pt(*start),heading],4.54 if site=='mx' else 4.05)
        self.section=f'{n}F 公共区'
        self.accent='155d63' if site=='mx' else '793d38'
        self.patches=[]
        self.zones=[]
        self.plate=('明向馆' if site=='mx' else '迎西馆')+str(n)+'F'
        self.polygons=[]
        self.placed=[]
        pieces=list(shape.geoms) if hasattr(shape,'geoms') else [shape]
        for part in pieces:
            poly=orient(part,sign=1)
            rings=[ring(poly.exterior)]+[ring(r) for r in poly.interiors]
            self.polygons.append(rings)
            for points in rings:
                for a,b in zip(points,points[1:]+points[:1]):
                    self.envelope(a,b)
        self.lighting()
    def pt(self,x,y):
        a,b=self.origin
        return round((x-a)*self.scale,3),round((b-y)*self.scale,3)
    def zone(self,x,y,title,kind='read',yaw=0):
        u,v=self.pt(x,y)
        self.zones.append(dict(name=title,kind=kind,x=u,y=v,yaw=yaw))
    def envelope(self,a,b):
        ax,ay=a;bx,by=b
        ang=atan2(by-ay,bx-ax)
        L=hypot(bx-ax,by-ay)
        if L<.03:return
        count=max(1,round(L/3.65));pitch=L/count;h=self.height
        def part(c,u,inset,z,w,d,t,kind='box'):
            self.box(c,ax+u*cos(ang)-inset*sin(ang),ay+u*sin(ang)+inset*cos(ang),z,w,d,t,rz=ang,kind=kind)
        part(CREAM,L/2,0,.416,L+.012,.22,.832)
        part('776858',L/2,.113,.077,L,.045,.154)
        part('ece5d6',L/2,0,h-.35,L+.014,.222,.70)
        part('bca987',L/2,.118,h-.703,L,.048,.119)
        part('d5b98b',L/2,.07,.849,L,.4,.074)
        if L<.77:
            part(CREAM,L/2,0,h/2,L,.20,h);return
        for j in range(count):
            u=pitch*(j+.5)
            part('d1e5ec',u,-.052,(h+.15)/2,pitch-.196,.049,h-1.49,'window')
            part('526475',u,.039,h-1.35,pitch,.082,.044)
            for i in (-1,0,1):
                part('516678',u+i*pitch*.296,.016,(h+.12)/2,.047,.124,h-1.44)
            part('eadfc9',u-pitch*.5,0,h/2,.269,.423,h)
            part('95765b',u-pitch*.5,.209,1.063,.201,.053,2.12)
            part('c5a572',u-pitch*.5,.211,2.157,.235,.059,.089)
            part('505f65',u+pitch*.5-.049,0,h/2,.128,.163,h)
    def lighting(self):
        left,bot,right,top=self.shape.bounds;h=self.height
        for i in range(int(left)+2,int(right),5):
            for j in range(int(bot)+2,int(top),5):
                if not self.shape.contains(box(i-1.33,j-.42,i+1.33,j+.42)): continue
                for y in [j-.24,j+.24]:
                    self.box('504f46',i,y,h-.166,2.576,.134,.095)
                    self.box('fff5d6',i,y,h-.225,2.494,.092,.032,kind='lamp')
                for x in [i-.91,i+.91]:
                    self.rod('55595c',x,j,h-.065,.012,.171)
                    self.box('6c716c',x,j,h-.136,.08,.6,.043)
        for j in range(int(bot)+1,int(top),4):
            line=self.shape.buffer(-.15).intersection(LineString([(left,j),(right,j)]))
            for seg in getattr(line,'geoms',[line]):
                if seg.is_empty or seg.length<.3:continue
                a,b,c,d=seg.bounds
                self.box('d5c9b8',(a+c)/2,j,h-.053,c-a,.178,.107)
    def space(self,x,y,w,d,pad=.31):
        q=box(x-w/2-pad,y-d/2-pad,x+w/2+pad,y+d/2+pad)
        if not self.shape.contains(q) or any(a.intersects(q) for a in self.placed):return False
        self.placed.append(box(x-w/2,y-d/2,x+w/2,y+d/2))
        return True
    def desk_at(self,a,b,sign=0):
        x,y=self.pt(a,b)
        if not self.space(x,y,2.92,2.33):return
        c=self.accent;s=self.box
        self.block(x,y,2.7,2.16)
        s('8b644a',x,y,.724,2.738,1.014,.047)
        s('dbb484',x,y,.769,2.77,1.054,.054)
        s('c09567',x,y,.973,2.689,.042,.372)
        for k in [-1,1]:
            s('816347',x+k*1.196,y,.36,.071,1.01,.716)
            s('4c5f63',x+k*1.196,y,.033,.11,1.026,.06)
            self.rod('977654',x+k*.673,y,1.242,.024,.406)
            s(c,x+k*.673,y,1.412,.826,.353,.14)
            s('ffefc0',x+k*.673,y,1.334,.794,.322,.022,kind='lamp')
            for t in [-1,1]:
                u,v=x+k*.661,y+t*.84
                s(c,u,v,.447,.512,.51,.104)
                s('79553c',u,v+t*.211,.778,.536,.066,.427,rx=-t*.114)
                s(c,u,v+t*.18,.778,.491,.089,.349,rx=-t*.114)
                for side in [-1,1]:
                    for f in [-1,1]:
                        s('6e503c',u+side*.205,v+f*.185,.22,.045,.053,.42)
                s('f5e9c4',u+.004,v-t*.556,.813,.391,.281,.024,rz=.035*k)
                s('d4c6a6',u,v-t*.556,.829,.008,.272,.008)
                if k+t==0:s('395264',u+.341,v-t*.541,.806,.016,.189,.014,rz=-.371)
        if sign:
            self.action('sit',x,y+sign*1.622,.897,'坐下自习',x+.661,y+sign*.84,0,pi if sign>0 else 0)
    def shelf_at(self,a,b,idx=0,depth=1):
        x,y=self.pt(a,b)
        if not self.space(x,y,3.55,.64,.36):return
        s=self.box
        self.block(x,y,3.61,.63,True)
        for v in (-1,0,1):s('765337',x+v*1.77,y,1.146,.083,.613,2.293)
        s('d5b681',x,y,1.144,3.554,.061,2.24)
        s('945d32',x,y,.07,3.615,.64,.142)
        s('9a724d',x,y,2.291,3.652,.702,.081)
        palette=['427a78','965548','c3955a','647c68','6c533d','a86748','374e5e','ad9279','b6bda7','426d76','ceba91']
        for k in range(6):
            z=.153+.354*k
            s('bf935c',x,y,z,3.613,.617,.045)
            for t in range(2):
                start=x-1.718+t*1.76
                for i in range(11):
                    seed=i*13+k*17+t*8+idx*37
                    h=.216+.011*(seed%9)
                    u=start+.073+i*.153
                    if (seed%19)==0:continue
                    s(palette[seed%len(palette)],u,y,z+.024+h/2,.139,.554,h)
                    if (seed%4)==0:s('e5ce96',u,y,z+.095,.123,.561,.022)
        if idx%3==0:self.action('book',x,y-.937,1.22,'浏览校园档案',(idx//3)%3)
    def desk_row(self,xs,ys):
        for j,b in enumerate(ys):
            for i,a in enumerate(xs):self.desk_at(a,b,-1 if (i+j)%2==0 else 1)
    def shelves(self,xs,ys):
        for j,y in enumerate(ys):
            for i,x in enumerate(xs):self.shelf_at(x,y,i+len(xs)*j)
    def counter(self,a,b,title,w=5.25):
        x,y=self.pt(a,b)
        if not self.space(x,y,w,1.1):raise ValueError(['counter',a,b])
        s=self.box
        self.block(x,y,w,1.093)
        s('a7794a',x,y,.533,w,1.018,1.066)
        s('ead6b8',x,y,1.088,w+.147,1.141,.077)
        s('785534',x,y,.095,w+.01,1.047,.169)
        for i in range(int(w/.105)):
            s('c89259',x-w*.49+i*.105,y-.527,.563,.044,.048,.823)
        self.label(title,x,y-.57,.644,min(w*.68,3.3),.49,'fff6dc',self.accent)
        self.label(title,x,y-.022,2.991,min(w*.79,3.994),.58,'fff6dc',self.accent)
        for side in [-1,1]:
            u=x+side*w*.323
            self.rod('465159',u,y,1.333,.031,.422)
            s('343d40',u,y,1.488,.613,.066,.368)
            s('c5a66c',u,y-.035,1.495,.193,.01,.048)
            self.rod('565853',u,y,3.912 if self.site=='mx' else 3.664,.015,self.height-3.274)
        self.action('book',x,y-1.48,1.67,'浏览校园档案',0)
    def portal(self,a,b,face,title,exit=False):
        x,y=self.pt(a,b);col=self.accent;h=self.height
        angle=pi if face<0 else 0
        for t in [-1,1]:
            self.box('59646b',x+t*1.896,y,1.552,.127,.27,3.104)
            self.box('65757b',x+t*.956,y,1.273,1.826,.115,2.538)
            self.box('adc2bf',x+t*.956,y,1.466,1.728,.123,1.787)
            self.box('bc9e6b',x+t*.233,y-face*.128,1.216,.038,.064,.867)
            self.box('f4efe2',x+t*.947,y-face*.069,1.351,1.714,.024,.095)
        self.box(col,x,y,2.857,3.823,.302,.637)
        self.label(title,x,y-face*.169,2.854,3.302,.486,'fff8df',col,angle)
        self.block(x,y,3.828,.29,True)
        if exit:self.action('exit',x,y-face*1.1,1.169,'返回室外')
    def lift(self,a,b,title='楼层导览',width=2.7):
        x,y=self.pt(a,b);h=self.height
        if not self.space(x,y,width,1.39,.12):raise ValueError(['lift',a,b])
        self.block(x,y,width,1.39,True)
        self.box('cfbea9',x,y,h/2,width,1.39,h)
        self.box('6a7174',x,y-.72,1.297,1.837,.106,2.59)
        for t in [-1,1]:
            self.box('aeaba0',x+t*.403,y-.786,1.246,.788,.065,2.458)
            self.box('dbd3c3',x+t*.811,y-.82,1.24,.026,.081,2.478)
        self.label(str(self.number)+'F   '+title,x,y-.752,2.866,width-.154,.446,'fefefe',self.accent)
        self.box('465054',x+.998,y-.724,1.306,.179,.084,.427)
        self.box('e0af66',x+.998,y-.779,1.331,.083,.038,.082,kind='lamp')
        self.action('levels',x,y-1.81,1.53,'选择楼层')
    def signpost(self,a,b,caption,w=3.7,angle=0):
        x,y=self.pt(a,b)
        self.box(self.accent,x,y,3.048,w,.132,.518,rz=angle)
        h=self.height
        for t in [-1,1]: self.rod('594934',x+t*.357*w*cos(angle),y+t*.357*w*sin(angle),(h+3.301)/2,.014,h-3.301)
        for k in [-1,1]:
            self.label(caption,x-k*.075*sin(angle),y+k*.075*cos(angle),3.045,w-.04,.472,'fffcf1',self.accent,angle+(pi if k==1 else 0))
    def pillar(self,x,y):
        u,v=self.pt(x,y)
        if not self.space(u,v,.53,.53,.28):return
        self.box('e2d6bb',u,v,self.height/2,.519,.519,self.height)
        self.box('a4805f',u,v,.756,.545,.545,1.512)
        self.box('af9266',u,v,1.512,.572,.572,.05)
        self.block(u,v,.565,.565,True)
    def finish(self,eye,target,lens=23):
        self.views={self.plate:([*self.pt(*eye),1.68],[*self.pt(*target),1.45],lens)}
        del self.placed,self.shape
        return self

def mx(n):
    title=['北门与过刊书库','大厅与弧形阅览区','研修间与专业阅览区','清泽文库与综合阅览区','工具书与外文阅览区','艺术阅览与特藏区'][n-1]
    if n<5:
        q=LibraryFloor('mx',n,title,(302,238) if n==1 else (302,420),pi if n==1 else 0)
        if n==1:
            q.portal(302,222,1,'北门   ·   出口',True)
            q.counter(232,294,'过期报纸库',4.84)
            q.lift(223,365);q.lift(389,365)
            q.shelves([160,188,216,244,272],[363,378,393,408])
            q.desk_row([215,238,261],[326,344])
            q.zone(302,239,'北门','door',pi)
            q.zone(231,308,'过期报纸库','stack')
            q.zone(201,423,'密集书库','stack')
            q.zone(303,96,'报告厅','hall')
            q.portal(302,109,-1,'报告厅入口',True)
            q.signpost(302,67,'报 告 厅',4.2)
            q.desk_row([273,300,327],[39,59,79])
            q.signpost(149,231,'办公区');q.signpost(451,231,'办公区')
            q.desk_row([111,136,466,491],[190,216,241])
            q.lift(219,239);q.lift(385,239)
            
            return q.finish((302,242),(236,342))
        if n==2:q.portal(302,431,-1,'南侧大厅   ·   出口',True)
        for a in [218,386]:
            q.lift(a,234);q.lift(a,359)
        q.zone(302,415,'大厅' if n==2 else '南厅','door')
        q.zone(218,250,'换层','lift')
        q.zone(386,374,'换层','lift')
        north,west,east,mid,extra=[
            ('有声阅读区','文学理论与中国文学','外国文学','展览区','报刊区'),
            ('研修间','哲学与教育','工业技术','国学书斋','化工与水利'),
            ('清泽文库','语言与历史地理','自动化与计算机','数理与交通','生物与农业')][n-2]
        q.zone(302,94,north);q.zone(150,319,west);q.zone(456,319,east)
        q.zone(302,342,mid,'stack' if n>2 else 'hall')
        if n==2:
            q.counter(302,368,'读者服务中心',9.9)
            q.zone(302,382,'读者服务中心','service')
            q.zone(230,338,extra)
            q.shelves([234,257,347,370],[299,313])
            q.desk_row([233,257,347,371],[329])
            for a in [285,319]:
                x,y=q.pt(a,314);q.box('c6a576',x,y,1.03,2.15,.52,2.06)
                q.block(x,y,2.15,.52,True)
                q.box('f8edce',x,y-.268,1.193,1.91,.049,1.49)
                q.label('校 园 记 忆',x,y-.31,1.49,1.57,.286,'204357','f8edce')
            q.signpost(302,334,'展 览 区',3.1)
        else:
            q.zone(504,155,extra)
            q.shelves([230,255,280,324,349,374],[285,300,315])
            q.desk_row([245,269,335,359],[333])
            q.signpost(302,354,mid)
            q.desk_row([132,158,446,472],[410,432])
        q.desk_row([272,300,328],[46,68])
        q.signpost(302,85,north)
        for i in range(-5,6):
            a=i*.051
            x,y=q.pt(302+205*sin(a),313-205*cos(a))
            q.box('845432',x,y,1.04,1.784,.46,2.08,rz=-a)
            for j in range(5):
                q.box('c59762',x,y, .19+j*.409,1.79,.57,.048,rz=-a)
                for k in range(-5,6):
                    u=k*.15; h=.26+.014*((k+j+i)%6)
                    q.box(['515f5a','ae775a','d5ae6b','7d4331','446780'][(i+j-k)%5],x+u*cos(a),y-u*sin(a),.22+.409*j+h*.5,.137,.451,h,rz=-a)
            q.block(x,y,1.82,.87,True)
        for rate,text in [(1,west),(-1,east)]:
            f=lambda a:302+rate*(a-302)
            q.signpost(f(152),311,text,4.505)
            q.shelves([f(a) for a in (123,148,173)],[238,254,270,286])
            q.shelves([f(a) for a in (121,146,171)],[344,360,376])
            q.desk_row([f(a) for a in (84,111,138)],[176,199,221])
            if n==2:q.desk_row([f(132),f(163)],[405,428])
        for a in [197,260,344,407]:
            for b in [265,346,390]:q.pillar(a,b)
        for a,b in [(200,407),(404,407),(188,295),(416,295)]:
            x,y=q.pt(a,b)
            if q.space(x,y,.68,.68):q.pot(x,y,0,1.62)
        if n==2:return q.finish((286,411),(310,355),22)
        if n==3:return q.finish((302,96),(291,45),21)
        return q.finish((155,333),(133,238),21)
    q=LibraryFloor('mx',n,title,(307,243),0 if n==5 else pi)
    for a in (118,496):
        q.lift(a,99);q.lift(a,350)
    q.zone(119,122,'换层','lift')
    q.zone(306,248,'中央走廊','hall')
    q.zone(308,391,'经济阅览区' if n==5 else '艺术阅览区')
    q.zone(480,298,'外文阅览区' if n==5 else '特藏室')
    q.signpost(307,276,'经济类图书阅览区' if n==5 else '艺术类图书阅览区',5.76)
    q.signpost(490,281,'外文图书' if n==5 else '特藏室')
    q.desk_row([242,278,337,371],[302,344,383])
    q.shelves([465,510],[179,203,227,251])
    if n==5:
        q.zone(303,205,'工具书阅览区','stack')
        q.zone(142,292,'纺织阅览区')
        q.signpost(307,219,'工具书阅览区')
        q.shelves([234,274,340,380],[86,115,145,175])
        q.desk_row([107,158],[192,235,277])
        return q.finish((307,239),(233,106))
    q.signpost(147,360,'休 闲 区');q.signpost(447,360,'休 闲 区')
    q.desk_row([174,440],[392])
    return q.finish((308,250),(276,375),22)

def yx(n):
    title=['校史展览与期刊阅览','自习区与图书借还','科技与文学阅览','历史、社科与艺术阅览'][n-1]
    q=LibraryFloor('yx',n,title,(405,721 if n==1 else 748))
    if n==1:q.portal(405,757,-1,'前门   ·   出口',True)
    for x in [269,540]:q.lift(x,637,'楼 梯',2.46)
    left,mid,right,stack=[
        ('校史展览区','有声阅读区','校史展览区','期刊阅览区'),
        ('自习区','借还书服务台','自习区','书库'),
        ('科技图书阅览区','文学图书阅览区','文学图书阅览区','书库'),
        ('历史地理与传记','报纸艺术阅览区','社科图书阅览区','过刊书库')][n-1]
    q.zone(405,722 if n==1 else 747,'前厅','door')
    q.zone(269,661,'楼梯','lift');q.zone(540,661,'楼梯','lift')
    q.zone(191,697,left);q.zone(616,697,right)
    q.zone(405,585,mid,'service' if n==2 else 'read')
    q.zone(405,471,stack,'stack')
    q.signpost(405,609,mid,4.02)
    q.signpost(193,688,left,4.402);q.signpost(616,688,right,4.402)
    q.signpost(405,497,stack,3.815)
    for a in [351,458]:
        q.wall(*q.pt(a,501),8.183,.19)
        q.glazing(*q.pt(a,503),.94,6.82,2.14)
    if n==1:
        q.counter(465,538,'期刊服务',3.726)
        for a in [121,165,210,599,644,688]:
            x,y=q.pt(a,640); q.box('855f47',x,y,1.296,3.39,.43,2.592)
            q.block(x,y,3.407,.43,True)
            q.box('f0dfbd',x,y-.232,1.323,3.123,.071,2.176)
            q.label('太原理工大学   ·   校史',x,y-.28,1.921,2.87,.38,'75462e','efe1c4')
            for j in range(6):q.box('a98f6e',x,y-.282,1.4-j*.108,2.42-j*.067,.014,.024)
        q.desk_row([337,471],[587,638,688])
        q.desk_row([336,369,439,472],[363,411,455])
    else:
        if n==2:q.counter(466,533,'借还书服务台',5.28)
        else:q.counter(327,604,'咨询台',3.549)
        q.shelves([326,367,442,483],[357,381,405,429,453])
        q.desk_row([135,174,214,320,360,449,489,595,635,675],[664,708,754])
        if n>2:q.desk_row([364,445],[539,580])
    if n<4:
        for x in [213,597]:
            q.wall(*q.pt(x,320),20.486,.2)
            q.signpost(x,270,'创客空间' if n==1 and x>406 else '资源建设部' if n==1 else '信息咨询区' if n==2 and x<406 else '图书馆办公区' if n==2 else '文献传递' if x<406 else '学术报告厅',4.01)
        q.zone(415,295,['创客空间','后楼通道','古籍阅览室'][n-1],'hall')
        q.desk_row([138,194,263,327,482,546,609,664],[231,281])
        if n==1:q.portal(405,197,1,'后门   ·   出口',True)
    for a in [305,504]:
        for b in [347,479,619,715]:q.pillar(a,b)
    if n==1:return q.finish((406,719),(394,486),24)
    if n==2:return q.finish((400,585),(455,512),24)
    if n==3:return q.finish((403,473),(370,349),22)
    return q.finish((405,750),(185,667),24)

def floors():
    return [mx(i) for i in range(1,7)]+[yx(i) for i in range(1,5)]

def write():
    data=floors()
    out=ROOT/'generated'/'libraries'
    out.mkdir(exist_ok=True)
    info={'mx':[],'yx':[]}
    for q in data:
        name=f'{q.site}-{q.number}.json.gz'
        raw=json.dumps(vars(q),separators=(',',':'),ensure_ascii=False).encode('utf8')
        (out/name).write_bytes(gzip.compress(raw,compresslevel=7,mtime=0))
        summary={k:getattr(q,k) for k in ['site','kind','number','plate','title','source','start','bounds','zones','polygons']}
        summary.update(file=name,blocks=[[round(x,3),round(y,3),w,d,h] for _,x,y,w,d,h in q.blocks],actions=[r[1:4] for r in q.actions])
        info[q.site].append(summary)
        print(q.plate,len(q.solids),len(q.blocks),len(q.actions),len(q.polygons),len(q.polygons[0]),len(raw),flush=True)
    (out/'index.json').write_text(json.dumps(info,ensure_ascii=False,separators=(',',':')),'utf8')
if __name__=='__main__':write()

