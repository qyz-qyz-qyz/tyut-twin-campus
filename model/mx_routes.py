"""Mingxiang plan tracing, local to the rectified campus sign supplied 2026-12-19.
The centre lines, kerbs, markings, minimap and navigation all use the same geometry.
"""
from sitekit import *
from mx_anchors import CLOCK
from shapely import MultiLineString
from shapely.ops import substring

def rounded(coords,radius):
    if len(coords)<3:return LineString(coords)
    pts=[coords[0]]
    for before,p,after in zip(coords,coords[1:],coords[2:]):
        a,b,c=[np.array(q,float) for q in (before,p,after)]
        u,v=a-b,c-b
        d=min(radius,np.linalg.norm(u)*.47,np.linalg.norm(v)*.47)
        p0=b+unit(u)*d
        p2=b+unit(v)*d
        pts.extend(tuple(p0*(1-t)**2+2*b*t*(1-t)+p2*t*t) for t in np.linspace(0,1,10))
    return LineString([*pts,coords[-1]]).simplify(.022)

def layout(s):
    def route(width,*pts,rad=16):
        ln=rounded(s.coords(pts),rad)
        s.roads.append((ln,width))
    def walk(width,*pts,rad=10):
        ln=rounded(s.coords(pts),rad)
        geo=ln.buffer(width*.5,quad_segs=8)
        s.paths.append(ln)
        s.walks.append(geo)
    # Grid reference: western gateway, square roundabout, diagonal connector, library loop.
    route(10.8,(99,766),(154,766),(273,766),(362,766),(535,766),(550,766))
    route(8.2,(272,530),(272,766),(272,899),(256,938),(256,1079),(269,1108),rad=22)
    route(9.1,(364,896),(364,766),(364,618),(372,598),(396,578),(461,524),(478,504),(478,402),(493,380),(582,380),(738,380),(871,380),(881,392),(881,568),rad=22)
    route(9.1,(364,846),(365,876),(378,891),(421,903),(437,979),(450,997),(482,1008),(743,1008),(885,1008),(980,1008),(998,991),(1005,710),(1005,379),(987,376),(881,376),rad=17)
    route(10.8,(334,502),(412,571),(466,619),(536,689))
    route(8.8,(533,685),(538,714),(538,766),(538,1008),rad=14)
    route(7.8,(673,691),(673,1008))
    route(8.6,(536,688),(537,645),(570,617),(597,609),(625,609),(654,619),(683,646),(692,686),(739,691),rad=28)
    route(8.1,(364,619),(405,619),(430,599))
    route(6.8,(274,531),(310,526),(334,502),(357,479),(382,398),(396,322),(419,290),(478,286),(738,286),(1003,286),(1003,377),rad=18)
    route(7.5,(402,381),(479,381))
    route(6.2,(470,510),(489,511),(517,503),(541,483),(611,481))
    route(7.6,(603,289),(603,382),(603,481))
    route(7.5,(857,289),(857,379))
    # West gate service road, the two gymnasia, and the wooded open field.
    route(7.8,(273,531),(179,554),(161,579),(161,766),(161,786))
    route(7.8,(108,766),(109,918),(116,1079),(126,1104),(262,1106),(370,1105),(493,1105),(582,1105),(593,1095),rad=18)
    route(7.6,(258,1070),(274,1095),(297,1106))
    route(7.6,(263,901),(286,896),(365,896))
    route(7.9,(112,981),(260,981))
    route(6.8,(253,1105),(241,1120),(148,1115),(112,1103))
    # West creek crossing and the architecture school.
    route(7.2,(335,503),(254,425),(212,387),(186,366),(159,357))
    route(6.7,(255,425),(287,347),(302,302),(288,284),(123,285),(103,306),(103,459),(121,480),(207,456),(255,425))
    # Two playing grounds, the east gate boulevard and its parallel cycle paths.
    # The two annotated points are on the east side of the central avenue.
    # Leave the gate walk free, then feed the clock plaza from north and south.
    route(11.2,(736,289),(736,367),(721,397),(721,436),(734,461),(728,494),
          (725,526),(730,568),(734,691),(735,763),(736,790),CLOCK,
          (737,867),(739,1008),rad=17)
    route(8.4,(729,570),(881,570),(1005,570))
    route(8.4,(879,569),(875,597),(870,652),(875,683),(885,728),(891,779),(891,983),(879,1008),rad=21)
    route(8.1,(736,789),(890,789),(1001,789))
    route(13.4,(675,691),(736,691))
    route(24.4,(736,691),(793,691),(879,691),(1004,691),(1037,691))
    for y in (677,705):walk(4.6,(748,y),(864,y),(882,y),(1009,y))
    walk(5,(1003,580),(1017,580),(1017,680),(1017,786),(1016,1005))
    # South precinct. Cross streets outside, rather than through, the enclosed courts.
    route(8.4,(452,1000),(434,1016),(434,1088),(452,1105))
    route(8.4,(554,1008),(554,1098),(561,1105))
    route(8.4,(663,1008),(663,1096),(658,1105))
    route(8.4,(634,1094),(652,1106),(753,1106),(809,1118),(869,1131),(925,1123),(985,1106),(1001,1093),(998,994),rad=17)
    route(11,(610,1107),(610,1091))
    route(12,(610,1017),(610,1008))
    route(7.2,(1001,1093),(940,1102),(906,1102),(890,1086),(890,1006))
    route(7.5,(780,1009),(780,1107))
    for x in [552,668]:
        walk(5,(x,763),(x,993))
    # Wenjin Street and the north residential grids.
    route(24,(92,246),(1037,246))
    route(7.5,(118,198),(263,198),(377,198))
    route(6.5,(107,136),(108,26),(119,14),(388,14),(417,27),(416,91))
    route(6.5,(153,17),(153,147),(172,166),(335,166),(358,145),(368,109))
    route(6.1,(156,111),(301,111),(299,92),(299,55),(298,16))
    route(6.4,(153,58),(301,58))
    route(6.4,(232,59),(232,110))
    route(6.5,(259,167),(259,197),(259,246))
    route(8.4,(521,194),(747,194),(852,194),(995,194),(1011,176),(1011,49),(998,24),(959,24))
    route(8.4,(751,26),(751,194),(751,246),(736,289))
    route(7.6,(646,22),(646,195))
    route(7.4,(851,21),(851,107),(967,107),(1008,107))
    route(7.4,(646,108),(851,108))
    walk(4.5,(352,81),(401,89),(440,118),(499,162),(523,194))
    route(19,(104,1319),(1033,1319))
    route(7.4,(129,1212),(405,1212),(487,1212),(539,1212),(545,1240),(545,1280),(147,1280),(129,1262),(129,1212))
    route(7.4,(677,1238),(682,1210),(911,1211),(1001,1211),(1000,1264),(984,1279),(677,1279),(677,1238))
    walk(5.7,(545,1268),(578,1268),(610,1279),(642,1268),(677,1268))
    walk(9,(610,1279),(610,1319))
    for x in (177,244,351,416,502,719,776,885,940):
        walk(3.1,(x,1215),(x,1278))
    for a,b in (((354,1140),(354,1211)),((520,1184),(520,1211))):
        walk(3.3,a,b)
    for y in (592,634,675,719,751):
        walk(3.3,(162,y),(272,y))
    for y in (600,640,675,715,751,808,844,881):
        walk(3.3,(273,y),(364,y))
    for y in (600,660,703,759,850,909,965):
        walk(4.1,(892,y),(1003,y))
    walk(3.7,(763,836),(886,836))
    for y in (880,923,966):
        walk(3.7,(736,y),(886,y))
    for y in (589,664,744,773):
        walk(3.9,(734,y),(875,y))
    for x in (306,328,686,719,777,811,849,925,962):
        walk(2.7,(x,1014),(x,1090))
    walk(4.3,(721,464),(691,481),(663,485),(607,481))
    walk(4.3,(724,504),(749,514),(751,532),(750,567),(737,581))
    walk(5.1,(894,382),(902,446),(901,563))
    walk(4.2,(101,736),(147,735),(162,675))
    walk(3.8,(472,466),(450,505),(406,534),(361,533))
    walk(4.2,(711,849),(721,846),(725,840))
    walk(4.8,(775,309),(772,365),(803,373))
    walk(4,(784,707),(788,772),(796,840))
    walk(4,(102,377),(151,373),(199,369),(224,340),(257,311))
    walk(5,(437,756),(437,713),(473,702),(523,702))
    # The planted island on East Gate Avenue is distinct from the clock plaza.
    islands=[(364,766,5.48,12.85),(536,691,3.9,10.42),(736,691,12.25,22.55),(*CLOCK,14.71,22.55)]
    return islands

def finish_routes(s,lake):
    islands=layout(s)
    strips=[ln.buffer(w/2,quad_segs=7) for ln,w in s.roads]
    keepouts=[]
    island_polys=[]
    for x,y,r,R in islands:
        center=Point(*s.xy(x,y))
        strips.append(center.buffer(R,quad_segs=24))
        keepouts.append(center.buffer(R+1.8))
        island_polys.append(center.buffer(r,quad_segs=24))
        with loc(*s.xy(x,y),0,name='场地/环岛'):
            ring(0,0,.192,r-.26,.526,.279,'dedacf',STONE,n=72)
            if (x,y)!=CLOCK:
                cyl(0,0,.175,r-.39,.279,'79a061',GRASS,64)
                ring(0,0,.589,r-1.055,.827,.65,'487550',HEDGE,n=48)
                for a in each(tau/16,16):ball((r-1.22)*cos(a),(r-1.22)*sin(a),.941,.26,.26,.201,'d5a888',LEAF,n=6)
            else:cyl(0,0,.176,r-.42,.215,'d7cfc0',PAVING,56)
    # Median strips and open crossings from the east gate sequence, 0220 at 08:40.
    medians=[]
    for lo,hi in [(764,786),(797,835),(848,860),(896,918),(929,970),(982,991),(1016,1033)]:
        line=LineString(s.coords([(lo,691),(hi,691)]))
        belt=line.buffer(3.55,quad_segs=10)
        medians.append(belt)
        with loc(name='场地/东门绿化带'):
            poly('median',belt,.173,'88a967',GRASS)
            edging(list(belt.exterior.coords),.064,.181,'ded5c2',STONE)
            for side in (-1,1):
                if lo<1010:
                    for x in np.arange(lo-.8,hi+1,1.55):
                        u,v=s.xy(x,691)
                        box(u,v+side*2.74,.58,1.65,.92,.91,'4d7340',HEDGE)
                        ball(u,v+side*2.74,1.01,.91,.54,.21,'5a8248',HEDGE,n=7)
            if lo<1010:
                for x in np.arange(lo+2,hi,7.65):
                    s.plant(x,691,6.8+.45*sin(x),0)
        s.areas(belt,'grass')
    geo=unary_union(strips).difference(unary_union(island_polys+medians)).intersection(s.boundary)
    houses=unary_union([g for key,g in s.footprints if key not in ('bridge','stonebridge','arch','gate','mxgate','westpav','eastpav')])
    s.waterbank=s.shape(lake,True)
    walk=unary_union(s.walks).difference(houses.buffer(.23)).difference(s.waterbank)
    s.polys=[item for item in s.polys if item[0]!='walk']
    s.areas(walk,'walk')
    s.areas(geo,'road')
    for island in island_polys:s.areas(island,'paving')
    with loc(name='场地/园路与铺装'):
        poly('paths',walk,.061,'d8cfbc',PAVING)
        poly('aprons',unary_union(s.aprons),.029,'d9d4c8',PAVING)
    with loc(name='场地/车道与路缘'):
        foot=geo.buffer(2.3,quad_segs=4).difference(geo).difference(houses).difference(unary_union(medians))
        curb=geo.buffer(.34).difference(geo).difference(houses)
        poly('sidewalk',foot,.079,'d2cebf',PAVING)
        poly('asphalt',geo,.082,'53606a',ROAD)
        poly('granite',curb,.139,'f0eadd',STONE)
        for part in getattr(curb,'geoms',[curb]):
            if hasattr(part,'exterior'):
                edging(list(part.exterior.coords),.027,.139,'bab6af',CONC)
                for hole in part.interiors:edging(list(hole.coords),.027,.139,'cecac0',CONC)
        border=geo.buffer(-.505)
        poly('edge-mark',border.difference(geo.buffer(-.635)),.102,'f5f0dc',STRIPE)
    s.forbid.append(geo.buffer(2.35))
    s.forbid.extend(island_polys)
    s.forbid.append(walk)
    zebra=[]
    for x,y,w,a in [
        (140,766,10,0),(254,766,10,0),(342,766,10,0),(385,766,10,0),(364,745,8.45,90),(364,786,8.45,90),
        (513,766,10,0),(538,787,8,90),(541,735,8,90),(500,1008,8,0),(569,1008,8,0),(633,1008,8,0),
        (694,691,12.8,0),(791,691,23.9,0),(841,691,23.9,0),(889,691,23.9,0),(924,691,23.9,0),(976,691,23.9,0),
        (735,720,10.5,90),(734,656,10.5,90),(734,600,10.5,90),(780,570,8,0),(916,570,8,0),
        (594,610,7,0),(410,619,7.9,0),(478,420,8,90),(631,380,8.2,0),(722,439,10.9,90),(737,870,10.6,90),
        (738,921,10,90),(880,546,7,90),(891,819,7,90),(963,1008,8,0),(171,981,7,0),
        (508,246,23,0),(744,246,23,0)]:
        side=round(w/.837)
        d=2.95 if w<11 else 3.61
        a=radians(a)
        zone=s.square(x,y,d+3,w+2,degrees(a))
        keepouts.append(zone)
        X,Y=s.xy(x,y)
        for shift in each(.837,side):
            u,v=X-shift*sin(a),Y+shift*cos(a)
            z=turn(sbox(u-d/2,v-.207,u+d/2,v+.207),degrees(a))
            zebra.append(z)
    with loc(name='场地/标线与过街带'):
        poly('crosswalk',unary_union(zebra).intersection(geo.buffer(-.56)),.118,'fff9eb',STRIPE)
        lines=[];yellow=[]
        other=[g.buffer(1.35) for g in strips]
        for idx,(ln,width) in enumerate(s.roads):
            if width<7:continue
            mask=unary_union([g for i,g in enumerate(other) if i!=idx and g.intersects(ln)]+[g for g in keepouts if ln.intersects(g)])
            east=width==24.4
            if width>=11 and not east:
                for side in (-1,1):
                    yellow.append(ln.offset_curve(side*.183).buffer(.077,cap_style='flat').difference(mask))
                if width<17:continue
            for side in ((-1,1) if width>=17 else (0,)):
                ll=ln.offset_curve(side*(7.88 if east else width*.248)) if side else ln
                for seq in getattr(ll,'geoms',[ll]):
                    for t in np.arange(1.22,seq.length-2.1,6.07):
                        piece=substring(seq,t,min(t+2.823,seq.length))
                        if not mask.intersects(piece):
                            (lines if side else yellow).append(piece.buffer(.089,cap_style='flat'))
            if width>=8.2 and ln.length>45:
                for side in (-1,1):
                    for lane in getattr((edge:=ln.offset_curve((width*.5+4.15)*side)),'geoms',[edge]):
                        s.rows.append((lane,(8.9,8.5,0)))
        poly('broken',unary_union(lines).intersection(geo),.111,'fff9ec',STRIPE)
        for y in (680,702):
            yellow.append(LineString(s.coords([(760,y),(1035,y)])).buffer(.112))
        poly('centreline',unary_union(yellow).intersection(geo),.113,'f9c350',STRIPE)
        # Straight-ahead arrows and segmented low rubber bumps at the approaches.
        for x,y,a in [(733,636,90),(737,747,-90),(275,732,90),(269,686,-90),(306,768,0),(393,764,180),
                      (817,683,180),(934,683,180),(806,699,0),(952,699,0),(889,658,90),(879,615,-90)]:
            X,Y=s.xy(x,y)
            pts=[(-2.21,-.146),(.61,-.146),(.22,-.64),(.52,-.64),(2.34,0),(.52,.64),(.22,.64),(.61,.146),(-2.21,.146)]
            arrow=turn(Polygon([(u+X,v+Y) for u,v in pts]),a,origin=(X,Y))
            if geo.contains(arrow):poly('arrow',arrow,.126,'fffdf7',STRIPE)
        for x,y,w,a in [(272,646,7.6,90),(364,693,8.5,90),(736,757,10.2,90),(891,842,7.4,90),(974,683,7.65,0),(124,766,9.9,0)]:
            with loc(*s.xy(x,y),.087,radians(a)):
                n=round(w/.43)
                for i,t in enumerate(each(w/n,n)):
                    box(0,t,.033,.34,w/n-.009,.066,'eeb84a' if i%2 else '303437',CONC)
                    for u in (-.104,.104):
                        cyl(u,t,.07,.024,.009,'b9b6aa',RAIL,n=7)
    # Stable no-tree strips for the three pedestrian ways across water.
    s.forbid.extend([s.square(610,1150,30,114),s.square(735,690,28,31),s.square(335,503,65,14,-42)])
    s.street_info=[{'width':w,'line':[[round(x,3),round(y,3)] for x,y in ln.coords]} for ln,w in s.roads]
    return geo


