export const FACTS={
mx:{gate:['主校门','校名墙与迎宾中轴','学校校园导览 · 位置以现场为准'],bridge:['进强桥','连接校园水系两岸的桥梁','名称参照学校公开报道'],library:['明向图书馆','高塔、拱窗与弧形阅览翼','37,079 m²，在用馆舍 · 校方图书馆资料'],arch:['大同坊','三门洞木构门楼','官网列为明向校区校园景观'],hall:['明向大讲堂','红色立柱、坡屋顶与宽挑檐','依据校方公开校园影像重建'],clock:['钟楼','独立塔体、竖向窗带与四面钟盘','平面坐标为公开图面估读，待现场校正'],circle:['南门环岛','环形绿地和步行空间','总图与公开影像参照'],lake:['明向湖','弧形湖岸、木构亭与林下步道','官网公开的明向校区景观'],east:['明向东门','校园东侧入口','门头外形为示意建模'],westtrack:['西侧田径场','田径运动场','位置参照校园地图'],easttrack:['东侧田径场','田径运动场','位置参照校园地图'],twins:['南区双楼','南区两栋教学与生活组团建筑','楼宇体量和位置参考公开总图，仍待现场校核'],arts:['西北艺术组团','西北教学与生活建筑组团','组团边界按公开校区规划概化，需实地核对'],arena:['南部体育场馆','大跨度弧顶场馆','根据公开的屋顶轮廓建模']},
yx:{ygate:['迎西南门','主校名墙和门前广场','学校公开校园影像'],office:['办公楼','门厅、入口和左右翼楼','门前广场为简化示意'],machine:['机械馆','立面钟楼与规整窗列','学校官网校园风光照片'],electric:['电机馆','校园科研楼组团','位置参考迎西校区总图'],oldlib:['迎西图书馆','扇形拱窗与两侧阅览翼','10,220 m²，在用馆舍 · 校方图书馆资料'],forum:['清泽园百年学坛','环形水池与中心石构','艺术雕塑作简化重建，待现场复核'],qingze:['清泽园','围合式校园花园与步道','校方公开导览中的校园地标'],statue:['孔子像','迎西图书馆前铜像','形体为简化模型'],gym:['迎西体育馆','大跨度体育场馆','屋面轮廓参照公开照片'],square:['中心广场','靠近思贤楼的环形小型场地','平面与构筑物细节采用近似建模，位置待现场校核'],yfield:['田径场','弯道跑道与中间球场','参照学校公开校园图'],basketball:['室外篮球场','成组球场','球场边界为近似绘制'],hydro:['水利馆','南部教学科研组团','名称和位置参照校方导览'],sixian:['思贤楼','校园教学组团','位置为校区地图估读'],dorm:['清泽苑','学生生活组团','建筑外观采用参数化示意模型']}};
export const SOURCES={campus:'https://www.tyut.edu.cn/xxgk1/xydl.htm',library:'https://lib.tyut.edu.cn/bggk.htm',history:'https://www.tyut.edu.cn/xxgk1/xxjj.htm',maps:'https://dcxy.tyut.edu.cn/info/1821/3591.htm',video:'https://www.bilibili.com/video/BV1be4y1z7xu/',clock:'https://www.tyut.edu.cn/info/2093/22616.htm'};

export const names={gate:'南门',bridge:'进强桥',library:'明向图书馆',arch:'大同坊',hall:'明向大讲堂',clock:'钟楼',circle:'南门广场',axis:'南北中轴',lake:'明向湖',east:'东门',westtrack:'西田径场',easttrack:'东田径场',westdorm:'西区宿舍组团',eastdorm:'东区宿舍组团',arena:'体育馆',tennis:'网球场',garden:'湖东园林',auditorium:'明向会堂',twins:'行政楼',arts:'建筑与艺术学院',west:'西门',ygate:'迎西南门',office:'办公楼',machine:'机械馆',electric:'电机馆',oldlib:'迎西图书馆',forum:'百年学坛',square:'中心广场',qingze:'清泽园',statue:'孔子像',gym:'迎西体育馆',yfield:'田径场',ysmall:'运动场',basketball:'篮球场',yifu:'逸夫楼',siyuan:'思远餐厅',canteen:'清泽餐厅',dorm:'清泽苑',boxue:'博学馆',struct:'结构试验室',clinic:'校医院',science:'科学楼',chemistry:'化工楼',hydro:'水利馆',material:'材料馆',sixian:'思贤楼',siyun:'思韵楼',intl:'国际交流楼',zhilin:'智林餐厅',ywest:'西门'};

Object.assign(names,{xingsi:'行思楼',xingyi:'行逸楼',xingmian:'行勉楼',xingyuan:'行远楼',xingzhi:'行知楼',pool:'游泳馆',borui:'博睿楼',tech:'科技楼',archives:'档案馆与校史馆',activity:'学生活动中心',jingya:'静雅轩',xingdorm:'西区宿舍',northdorm:'明泽苑北区',mxgate:'眀向庙',gallery:'湖西游廊',promenade:'滨水步道',stonebridge:'湖东石桥',eastpav:'东岸六角亭',westpav:'西岸重檐亭'})
Object.assign(FACTS.mx,{
  twins:['行政楼','南部教学区西侧，隔中轴与科技楼相望。','位置依据东门导览牌，楼体高度待实测。'],
  tech:['科技楼','南门环岛东侧，位于中轴东侧。','体量参考东门导览牌，外立面尚待巡拍。'],
  arts:['建筑与艺术学院','黑河西北岸的教学组团。','楼体外观为近似模型。'],
  clock:['钟楼','四面钟盘与竖向玻璃窗带。','按标注图位于明向会堂以南、档案馆与校史馆以北。广场形状和尺寸为估计。'],
  xingsi:['行思楼','西门大道北侧，斜翼沿通往图书馆的道路展开。','四段楼体按东门导览牌调整，尺度待实测。'],
  xingdorm:['西区宿舍','西门大道南侧，临近西门环岛。','按东门导览牌核对排布，已合并重复体块。'],
  east:['东门','分向车道之间设绿化带，两侧的人行道与教学区相连。','0220 巡拍 08:40 可见绿化、虚线和路缘。门柱与开口尺寸为估算。'],
  easttrack:['东田径场','多色座席、红色顶棚与草地足球场。','0220 巡拍 03:52 到 06:52，场地尺寸按标准跑道估算。'],
  west:['西门','西门大道沿宿舍和教学楼向东延伸。','位置按东门导览牌估读，环岛细部待实拍。'],
  auditorium:['明向会堂','位于图书馆东南侧。','以校内导览牌标示位置为准，立面为概化重建。'],
  library:['明向图书馆','南广场七开间门廊，北侧为弧形阅览室。','0216 与 0218 两段巡拍分别核对南北立面。馆舍资料见校图书馆。'],
  eastpav:['东岸六角亭','单檐攒尖顶、彩绘斗拱和梁下挂落。','0218 巡拍 07:40 起可见檐下结构。亭位和高度为估算。'],
  westpav:['西岸重檐亭','两层挑檐、六根红柱和环绕坐凳。','0218 巡拍 12:16 至 13:16，屋面比例按外观估读。'],
  mxgate:['眀向庙','小南庄遗存。门洞上方的三开间楼阁下有两盏红灯笼。','0218 巡拍 03:40 至 04:16，匾额描自实拍轮廓。按标注图位于西田径场西侧，朝向待现场核对。'],
  gallery:['湖西游廊','格栅、靠背长凳和廊下石桌。','0218 巡拍 14:28 至 15:59，廊段长度和转角为近似值。'],
  promenade:['滨水步道','青砖驳岸、两层石栏板与临水台阶。','0218 巡拍 18:16 至 19:52，高差待实测。'],
  stonebridge:['湖东石桥','拱形桥身，两端有石阶与石雕栏杆。','0218 巡拍 07:04，桥位与跨距为估算。'],
  hall:['明向大讲堂','中部重檐主殿与单檐小厅、游廊相接。','校方工程资料与 0218 巡拍 10:04、18:40 交叉核对。'],
  arena:['体育馆','银灰弧形外墙与折板玻璃幕墙。','0216 巡拍 01:16 记录了入口立面。未拍到的屋面按外轮廓概化。'],
  arch:['大同坊','三间四柱，石座上承红柱和彩绘额枋。','0218 巡拍 09:28 至 10:16，可见两面匾额与台阶。']
})
export const sites={
  mx:{name:'明向校区',address:'晋中市榆次区大学街 209 号',first:'湖畔总览',
    order:'library lake hall arch mxgate xingsi xingdorm east west clock westpav eastpav gallery promenade stonebridge arena gate bridge',
    shots:{'湖畔总览':'lake','东门大道':'east','行思楼':'xingsi','西区宿舍':'xingdorm','西门环岛':'west','图书馆环路':'library','眀向庙':'mxgate','图书馆南广场':'library','东田径场':'easttrack','西岸重檐亭':'westpav','湖西游廊':'gallery','大同坊':'arch','明向大讲堂':'hall','钟楼':'clock','南门':'gate','体育馆':'arena','东岸六角亭':'eastpav','滨水步道':'promenade','图书馆北立面':'library','图书馆':'library','湖东石桥':'stonebridge','门楼北面':'mxgate','湖心对岸':'hall','明向湖':'lake','中轴':'axis','进强桥':'bridge','全景':'','正投影':''}},
  yx:{name:'迎西校区',address:'太原市万柏林区迎泽西大街 79 号',first:'清泽园总览',
    order:'machine oldlib forum qingze office electric gym yfield ygate statue',
    shots:{'清泽园总览':'qingze','机械馆':'machine','图书馆':'oldlib','百年学坛':'forum','体育场':'yfield','南门':'ygate','全景':'','正投影':''}}
}
export const fallbackCams={
  '清泽园总览':[[191,-315,226],[-22,50,5],44],
  '机械馆':[[-32,-16,11.4],[-99,-1,11],35],
  '图书馆':[[-7,53,10.2],[-2,124,11.91],27],
  '百年学坛':[[16,-28,7.6],[-2,-6,4.9],38],
  '南门':[[38,-293,36],[0,-171,5.6],33],
  '体育场':[[-10,88,112],[-136,248,8],35],
  '全景':[[350,-820,936],[-35,164,0],35,1130],
  '正投影':[[-44,162,1550],[-44,162,0],40,1570]
}
export const citations=[
  ['学校校园导览',SOURCES.campus,'双校区平面图、立体图与校园风光'],
  ['图书馆概况',SOURCES.library,'明向与迎西馆舍资料'],
  ['明向大讲堂建设资料','https://jijianchu.tyut.edu.cn/info/1010/1855.htm','会议室、游廊和单檐及重檐六角亭'],
  ['建筑设计研究院回访','https://tutd.tyut.edu.cn/info/1391/3391.htm','明向湖岸与大讲堂'],
  ['小南庄地方记录','https://www.meipian.cn/3ae5h0oh','地方公开记录'],
  ['校园公开视频',SOURCES.video,'哔哩哔哩视频，供空间关系参考'],
  ['学校校园风光','https://www.tyut.edu.cn/xxgk1/xydl/xyfg.htm','机械馆、图书馆、大同坊与明向湖'],
  ['太理后勤保障处','https://houqin.tyut.edu.cn/info/1018/4295.htm','小白龙实车照片、明向招手即停服务'],
  ['学校安全保卫部','https://bwc.tyut.edu.cn/info/1023/1540.htm','明向校内通行车“小白龙”称呼的由来']
]
export function citation(id){
 return citations[['library','oldlib'].includes(id)?1:['eastpav','westpav','gallery','hall'].includes(id)?2:['lake','promenade'].includes(id)?3:id==='mxgate'?4:['machine','arch','clock'].includes(id)?6:0]
}
