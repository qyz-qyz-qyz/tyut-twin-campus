from sitekit import *
from mx_routes import finish_routes
from mx_anchors import TEMPLE,CLOCK
from field_details import field_hall, hex_pavilion, mingxiang_tower, field_bridge, garden_lamp

from sports_details import arena as theater
def southcourt(s):
    # The paired 11-floor blocks stand inside the bridge, with lower courtyard wings.
    for d in (-1,1):
        x=610+107*d
        b=s.build
        b('南区双楼',x,1026,73,18,11,0,roof='flat',key='twins' if d<0 else '',bay=4.31)
        b('南区围合裙楼',x,1075,73,19,4,0,entrance=False)
        b('南区围合裙楼',x+d*49,1050,61,19,4,0,90,entrance=False)
        b('南区回廊',x-d*34,1050,28,8,2,6,90,entrance=False)
        s.rect(x,1051,104,88,'d3c8b4')
        s.rect(x,1050,35,15,'8aae63',GRASS,.06,False,'grass')
        s.walk([(x,1017),(x,996)],7)
        for y in (1017,1088):
            s.row(x-32,y,x+32,y,8,7.4)
        s.grove(610+193*d,1038,43,92,14)
    ring0=Point(*s.xy(610,1054))
    with loc(*s.xy(610,1054),0,name='场地/南广场环岛'):
        r=32.
        cyl(0,0,.065,46,.038,'dedcce',PAVING,100)
        cyl(0,0,.095,39,.045,DARK,ROAD,100)
        ring(0,0,.126,r,.135,.022,'f6c967',STRIPE,n=94)
        cyl(0,0,.14,24.44,.166,'e0dac8',STONE,100)
        cyl(0,0,.21,22.81,.21,'7ea652',GRASS,100)
        ring(0,0,.47,18.75,1.46,.67,'49794a',HEDGE,n=80)
        cyl(0,0,.42,9.59,.56,'b7afa5',PAVING,70)
        for j in range(3):cyl(0,0,.77+j*.25,6.42-j*.93,.34,'bdaca0',PAVING,70)
        for a in each(pi/6,12):ball(15*cos(a),15*sin(a),1.34,1.25,1.25,1.42,'82954e',HEDGE,9)
        for x in (-2.9,0,2.9):
            h=20 if x==0 else 17.5
            cyl(x,0,h*.5,.151,h,'bfc5bf',RAIL,n=10,top=.59)
        flag=Surface()
        for j in range(11):
            def p(i,z):
                t=i/11
                return (t*4.23,.44*sin(7*t),z-.52*t+.14*sin(5*t))
            flag.quad(p(j,16.75),p(j+1,16.75),p(j+1,19.61),p(j,19.61))
        put(flag.build('red-banner'),0,0,0,1,1,1,'cb3429',SILK)
    s.forbid.append(ring0.buffer(39))
    s.areas(ring0.buffer(39).difference(ring0.buffer(24)),'road')
    s.areas(ring0.buffer(24),'grass')
    s.pin('circle',610,1054,18)
    s.rect(610,876,105,232,'ded4c2',PAVING,.047)
    with loc(*s.xy(610,879),.054,name='场地/主轴铺装'):
        for x in (-43.5,-35.4,35.4,43.5):
            rect(x,0,1.35,235,.011,'bbb6a9',PAVING)
        for i in range(12):
            rect(0,-104.5+19*i,71,.735,.012,'b99e85',PAVING)
            if i%2==1:rect(0,-103.2+19*i,71,.277,.013,'baa58e',PAVING)
        for x in (-25.,-13.,13.,25.):rect(x,0,.23,209,.013,'b79f87',PAVING)
        for y in each(38,5):
            for s1 in (-1,1):
                box(s1*41.,y,.22,8.35,29.3,.44,'baaa95',CONC)
                box(s1*41.,y,.73,7.83,28.77,.59,'86ac5e',HEDGE)
                for t in (-1,1):
                    bench(s1*34,y+6*t,pi/2*s1)
                streetlamp(s1*31.11,y-12.25,.08,1.27,True,'white')
    for i in range(22):
        for sign in (-1,1):
            s.plant(610+sign*38.8,785+i*8.91,8.7+.78*sin(i),0)
            s.plant(610+sign*47.7,785+i*8.91,10.9+1.38*cos(i),1)
    s.rect(610,746,135,67,'d3c8ba',PAVING,.048)
    for sign in (-1,1):
        for y in (725,752):
            s.rect(610+sign*42,y,29,14,'91b15e',GRASS,.067,False,'grass')
            for x in (30,38,46,54):s.plant(610+x*sign,y,7.92)
    s.pin('axis',610,873,2)
def shore(s,lakepoints):
    s.pond(lakepoints,h=-.19)
    s.pin('lake',579,548,1.5)
    s.major('arch',datong,610,583,36,20,16,0,563,1.04)
    s.major('hall',field_hall,610,509,139,34,23)
    s.pin('gallery',563,519,6.5)
    s.pin('promenade',623,525,1.3)
    s.major('eastpav',hex_pavilion,684,571,11,11,9.6)
    s.major('westpav',lambda: hex_pavilion(True),502,551,12,12,11.2)
    s.major('stonebridge',field_bridge,704,555,20,4,3.5,rot0=76)
    # Gate on the western side of the athletics grounds. Both facades stay accessible.
    tx,ty=TEMPLE
    s.major('mxgate',mingxiang_tower,tx,ty,15,13,11.2)
    for a,b,r in (((89.3,115.71),(77.25,124.37),5.1),((86.24,127.71),(98.14,141.27),5.8),
                  ((-105.68,128.64),(-112.81,145.25),4.6),((105,124),(97,149),3.8)):
        s.forbid.append(LineString([a,b]).buffer(r))
    s.rect(tx,ty,23,39,'b9b0a4',PAVING,.031)
    s.walk([(tx,380),(tx,ty),(tx,457),(729,477)],6)
    s.walk([(720,ty+15),(tx,ty+15),(757,ty+15)],4)
    s.walk([(721,ty-15),(tx,ty-15),(756,ty-15)],4)
    s.forbid.append(s.square(tx,ty,24,60))
    s.walk([(729,523),(751,523),(764,520)],5)
    s.walk([(685,572),(686,582),(684,598)],3.24,True)
    s.walk([(502,552),(504,561),(516,571),(537,577),(542,589)],3.18,True)
    s.walk([(502,551),(512,540),(535,526),(542,523)],3.2,True)
    s.walk([(692,573),(704,562),(701,546),(702,536),(718,530)],3.63,True)
    for x,y in [(498,546),(506,563),(679,578),(693,562),(736,539)]:
        with loc(*s.xy(x,y),.038,name='场地/湖畔方灯'):garden_lamp(0,0,0)
    s.walk([(610,613),(610,596),(610,587)],19,c='e8dbbf')
    s.rect(610,484,160,25,'e5d9c3',PAVING,.044)
    s.walk([(529,501),(540,485),(683,485),(706,508)],10)
    s.walk([(520,652),(535,618),(570,603),(610,598),(657,603),(698,620),(722,652)],7,True)
    s.walk([(466,604),(485,588),(500,559),(531,535),(541,489)],3.75,True)
    s.walk([(679,491),(693,526),(727,551),(719,579),(700,609),(717,635)],3.75,True)
    s.walk([(521,612),(541,606),(561,589),(601,593)],3.56,True)
    s.walk([(620,593),(651,588),(685,599),(712,588),(733,570)],3.41,True)
    s.walk([(534,488),(502,507),(498,533),(471,549)],4,True)
    s.walk([(687,488),(712,514),(718,530),(741,541)],5,True)
    s.walk([(516,558),(499,548),(489,520),(465,507)],3,True)
    for sign in (-1,1):
        for i in range(6):
            x=610+sign*(22.7+i*10.67)
            y=596+i*i*.67
            with loc(*s.xy(x,y),.051,sign*.32,name='场地/湖畔灯椅'):
                bench(0,0,pi)
                local_streetlamp(2.1,0)
            s.plant(x,y+4,6.9+i*.6,2 if i%3==0 else 0)
    with loc(*s.xy(610,551),-.16,name='场地/喷水与莲叶'):
        for side in (-1,1):
            x=side*43.33
            for j in range(16):
                a=j*tau/16
                def pt(t):
                    return (x+3.18*sin(a)*t,3.18*cos(a)*t,.03+7.21*(1-t)*t)
                for i in range(7):bar(pt(i/7),pt((i+1)/7),.042,'dcedf2',FOIL,n=4)
            for j in range(72):
                u=rng.uniform(23,61)*side
                v=rng.uniform(-8.5,-4.1)-.24*(61-abs(u))
                r=rng.uniform(.21,.5)
                cyl(u,v,.04+rng.uniform(0,.05),r,.062,rng.choice(['7c9232','829d4a','4e884b']),LEAF,n=9)
                if not j%11:ball(u,v,.18,.13,.129,.17,'ffc6cf',PAINT,n=8)
    shape=s.shape(lakepoints,True)
    with loc(name='场地/叠石'):
        for i in range(370):
            p=shape.exterior.interpolate(i/370,normalized=True)
            if abs(p.x)<20 or (p.y>158 and abs(p.x)<67):continue
            size=rng.uniform(.21,1.37)
            ball(p.x+rng.uniform(-.48,.48),p.y+rng.uniform(-.48,.48),.15,size,.81*size,.7*size,rng.choice(['89847f','96958f','afa699','7e8073']),CONC,7)
    s.grove(491,553,86,88,58,8,2)
    s.grove(708,566,53,145,43,7.7,2)
    s.grove(610,602,205,47,62,7.4)
    s.grove(611,570,241,62,99,3,4)
def eastern(s):
    b=s.build
    # Lecture blocks on both sides of the boulevard to the east gate.
    for xx in (813,945):
        for y in (595,646):
            b('东区教学楼',xx,y,76 if xx==813 else 68,21,4 if xx==813 else 5,0 if xx==813 else 1,bay=4.5)
        b('东区连楼',xx+(-29 if xx==945 else 30),620,26,16,3,1,90,entrance=False)
    s.pin('xingmian',813,595,17)
    s.pin('xingyuan',945,595,21)
    b('东区教学楼',813,721,72,20,4,0,key='xingzhi')
    b('东区教学楼',813,763,72,19,4,0)
    b('东区连楼',839,742,20,17,3,0,90,entrance=False)
    b('东区教学楼',951,721,57,18,4,1)
    b('东区教学楼',944,753,67,20,3,1)
    b('东区教学楼',982,748,30,8,4,1,90)
    for i in range(4):
        y=812+55*i
        b('东区公寓',950,y,65,17,6,1,key='eastdorm' if not i else '')
    for y in (821,903):b('东区实验楼',865,y,30,19,6,1,roof='flat')
    for x,y,w,d,n,a in [(798,809,55,19,4,0),(817,851,54,18,4,0),(775,866,81,15,4,90),(817,896,53,19,4,0),(826,973,68,18,4,0),(795,940,49,20,4,0),(829,1029,58,18,4,0),(829,1076,65,18,4,0),(792,1051,28,13,4,90),(869,1057,41,14,4,90)]:
        b('东南教学区',x,y,w,d,n,1 if y<930 else 5,a,entrance=x!=792)
    s.courts(943,1053,4,2,tennis=True,key='tennis')
    s.row(761,673,997,673,7.7,9.5)
    s.row(761,709,997,709,7.7,9.8)
    s.rect(1021,691,27,66)
    s.pin('east',1025,691,6)
    with loc(*s.xy(1025,691),0,pi/2,'场地/东门'):
        for u in (-19,19):
            box(u,0,3.31,7.16,9.7,6.62,'e8d6b7')
            box(u,0,6.56,8.16,11,.52,'baac98')
            window(u,-4.89,1.13,4.28,3.97,True,IVORY,BLUE)
        box(0,0,1.2,6.21,2.3,2.4,'87635b')
        text3d('太原理工大学',0,-1.22,1.24,.84,PALE,.92,.073,True,PAINT)
    # The clock tower follows the red-box centre in the current campus plan.
    s.major('clock',clocktower,*CLOCK,18,18,58,287,466,.99)
    with loc(*s.xy(*CLOCK),0,name='场地/钟楼广场'):
        cyl(0,0,.302,14.08,.061,'e5d7be',PAVING,n=80)
        ring(0,0,.341,13.1,.49,.042,'a48e7b',PAVING,n=80)
    s.forbid.append(s.square(*CLOCK,38,53))
    s.field(808,475,.934,0,'westtrack')
    s.field(950,475,.93,-1,'easttrack')
    for x in (800,926):
        for y in (305,351):
            b('运动区北侧楼群',x,y,73 if x==800 else 105,19,5,0)
        b('运动区北侧楼群',x+27,328,24,16,4,1,90)
    s.pin('borui',926,305,20)
def western(s):
    b=s.build
    for i in range(5):
        y=575+39*i
        if i!=3:b('西区公寓',232,y,59,17,6 if i else 11,1,key='westdorm' if i==0 else '')
        else:b('西区公寓',235,y,59,17,7,5)
    for i in range(4):
        b('西区公寓',320,619+i*39,62,18,5+i%2,1)
    b('西区公寓',136,592,51,19,6,1,90)
    b('西区公寓',134,654,34,27,2,0)
    s.courts(132,716,2,2)
    b('学生活动中心',324,563,67,30,3,0,key='activity')
    b('静雅轩',321,593,63,17,3,0,key='jingya')
    for i in range(3):b('西区公寓',318,789+i*39,60,18,6,1)
    # Xing Si: the angled wing is inside the bend, parallel to the tree-lined diagonal.
    b('行思楼',459,658,70,19,4,0,-43,key='xingsi',entrance=False)
    b('行思楼',434,702,40,32,3,0,roof='flat')
    b('行思楼',482,708,36,16,3,0,63,entrance=False)
    b('行思楼',447,740,70,20,4,0)
    s.pin('xingyi',455,792,16)
    for x,y,w,d,n,k,a in [(455,792,72,21,4,0,0),(431,855,65,20,5,1,0),(500,855,54,20,5,1,0),(438,824,35,18,3,0,90),(491,900,53,19,4,0,0),(489,962,47,19,4,0,0),(517,931,34,17,4,0,90)]:
        b('西南教学组团',x,y,w,d,n,k,a)
    for x,y,w,d,n,k,a in [(431,404,57,16,6,1,0),(427,443,60,17,6,1,0),(419,477,61,17,4,0,0),(408,510,33,15,4,0,-44),(545,403,67,19,9,1,0),(516,461,56,20,5,1,90),(564,465,67,18,5,1,0),(560,443,58,18,5,1,0),(454,311,66,20,11,1,0),(461,356,66,20,11,1,0),(550,312,79,22,3,0,0),(580,342,30,21,3,0,90),(670,311,107,21,6,0,0),(639,352,45,21,6,0,0),(696,352,45,21,6,0,0)]:
        
        
        b('西北教学生活区',x,y,w,d,n,k,a,roof='flat' if n>7 else None)
    for x,y,w,d,n,k,a in [(157,303,41,18,9,5,0),(247,303,70,19,9,5,0),(137,366,65,24,4,1,90),(220,366,79,22,5,1,-44),(264,351,43,16,4,1,90),(206,423,58,18,4,1,0),(138,436,44,21,4,1,90)]:
        b('西北艺术组团',x,y,w,d,n,k,a,key='arts' if y==366 and x==220 else None)
    with loc(*s.xy(300,468),-.098,-.77,'场地/西跨桥'):
        box(0,0,-.697,87,12,1.64,'d8c8b5')
        for k in (-1,1):balustrade(0,k*5.58,.209,86)
    s.pin('west',104,766,5)
    # New sports complex in the south-west corner in the more recent views.
    s.major('arena',theater,192,890,102,132,29)
    s.forbid.append(LineString([(-346,-209),(-410,-209)]).buffer(17))
    s.build('游泳馆',190,1039,114,76,3,3,roof='flat',bay=6.8,key='pool')
    with loc(*s.xy(190,1039),0,name='楼群/南部体育场馆'):
        ball(0,0,11.7,59,40,12,'c6d5da',RAIL,n=38)
    s.rect(205,955,158,287,'d4d1c6',PAVING,.016)
    s.rect(339,993,125,157,'87a76d',GRASS,.018,False,'grass')
    s.grove(317,1035,61,83,31)
    s.grove(418,985,39,118,40,10)
def parkland(s):
    s.rect(671,424,107,89,'a8bd6e',GRASS,.01,False,'grass')
    s.walk([(617,458),(644,446),(687,454),(699,429),(676,416),(649,428),(642,463),(679,475),(729,452)],3.13,True)
    s.walk([(693,382),(713,402),(697,419),(657,417),(644,398),(664,391),(686,402),(676,434)],3.2,True)
    s.walk([(601,492),(650,481),(696,476),(731,443)],6,True)
    s.walk([(686,385),(622,435),(614,452)],3.21,True)
    s.grove(671,428,106,95,83,7.4)
    s.pin('garden',666,433,7)
    for i in range(9):
        x=680+3*i;y=477-i
        s.plant(x,y,3.66+.39*sin(i),4)
    for (x,y,a) in ((638,460,1.6),(692,402,.7),(675,450,-.2),(708,445,1.5)):
        with loc(*s.xy(x,y),.05,a,'场地/公园座椅'):
            bench(0,0,0)
            local_streetlamp(3,0)
    for x,y in ((200,45),(264,45),(328,45),(201,95),(266,95),(200,150),(269,150)):
        s.build('北侧周转住宅',x,y,46,13,6,1,entrance=False)
    s.build('北区服务楼',800,48,76,25,3,0)
    for i,y in enumerate([41,83,133,174]):
        s.build('明泽苑北区',696,y,68,17,6,1,key='northdorm' if not i else '',entrance=False)
    for y in (133,174):s.build('明泽苑北区',802,y,64,18,6,1,entrance=False)
    for y in (43,82):s.build('北侧科研楼',922,y,88,24,4,2)
    s.courts(563,103,3,2,tennis=True)
    s.grove(845,1161,365,118,260,10)
    s.grove(307,1234,345,61,234,9.6)
    s.grove(834,1236,375,65,206,10)
    s.grove(460,1152,227,116,160,9.8,2)
    s.grove(299,502,374,147,150,8.3,2)
    s.grove(586,100,144,122,64,8.47)
def main():
    clear()
    s=Site('mx',1.045,610,690)
    boundary=[(93,7),(1037,7),(1037,1334),(94,1334)]
    lake=[(526,535),(540,527),(554,526),(568,526),(610,526),(653,526),(678,527),(688,542),(702,549),(719,552),(722,559),(707,561),(693,560),(680,563),(663,576),(636,579),(609,577),(577,578),(553,571),(525,568),(513,558)]
    channel=[(99,1101),(227,1124),(338,1136),(462,1118),(605,1118),(759,1119),(871,1143),(979,1122),(1034,1112),(1034,1153),(942,1176),(842,1184),(637,1186),(504,1182),(407,1191),(245,1174),(125,1150),(98,1134)]
    creek=[(568,24),(502,63),(458,161),(416,223),(361,289),(311,416),(293,444),(201,485),(105,527),(99,571),(157,534),(243,507),(323,475),(355,423),(390,303),(455,230),(486,171),(530,82),(610,25)]
    # Straight cuts at the two ends avoid spline overshoot past the campus perimeter.
    s.ground(boundary,unary_union([s.shape(k,True) for k in (lake,channel,creek)]))
    s.pond(channel,-3.47,True,s.square(610,1150,26.4,120))
    s.pond(creek,-1.35,True,unary_union([s.square(300,468,100,13,-44),s.square(425,246,160,27),s.square(467,137,122,6,-36)]))
    s.pin('gate',610,1232,12)
    with loc(*s.xy(610,1232),0,name='地标/gate'):south_gate()
    s.exclude(s.square(610,1236.5,24.1,2.77),'gate')
    for side in (-1,1):
        s.exclude(s.square(610+side*32.8,1232,38.6,7.6),'gate')
        s.exclude(s.square(610+side*91,1232,36,.8),'gate')
    s.forbid.append(s.square(610,1247,190,80))
    s.pin('bridge',610,1150,6)
    with loc(*s.xy(610,1150),0,name='地标/bridge'):
        with loc(0,-87*.977,0,basis=np.diag([.977]*3)):bridge()
    s.areas(s.square(610,1150,25.8,113.2),'paving')
    s.areas(s.square(610,1150,17.98,119.6),'road')
    s.major('library',library,610,690,110,80,73.5,0,468,1.035)
    s.rect(610,688,141,123,'d6c7b1',PAVING,.041)
    s.rect(610,1218,41,27,'bbb8ad',PAVING,.014)
    s.build('明向会堂',702,754,40,76,4,0,-0,'auditorium',bay=4.99)
    s.build('档案馆与校史馆',703,924,41,51,4,0,0,roof='flat',bay=4.48,key='archives')
    s.grove(703,853,45,90,38,8)
    s.walk([(696,794),(684,828),(711,849),(705,891)],3.2,True)
    shore(s,lake)
    southcourt(s)
    eastern(s)
    western(s)
    parkland(s)
    s.pin('tech',717,1026,42)
    s.pin('xingdorm',318,789,22)
    finish_routes(s,lake)
    s.plant_all(1900)
    return s
if __name__=='__main__':
    s=main()
    print(s.places)
