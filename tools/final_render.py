from batch import *
from datetime import datetime
import time
from PIL import Image
def jobs():
    for code in sys.argv[1:] or ['mx','yx']:
        shots={'mx':'湖畔总览 眀向庙 门楼北面 西岸重檐亭 东岸六角亭 湖西游廊 滨水步道 湖心对岸 湖东石桥 图书馆南广场 图书馆北立面 体育馆 图书馆 南门 大同坊 明向大讲堂 钟楼 全景 中轴 进强桥 明向湖 正投影 行思楼 西区宿舍 东门大道 图书馆环路 西门环岛 东田径场',
               'yx':'清泽园总览 机械馆 图书馆 百年学坛 全景 体育场 南门 正投影'}[code]
        batch(code,shots,'clay',3840,28)
        batch(code,shots,'paint',3840,48)
        run([sys.executable,'-X','utf8','-u','model/web_export.py',code],check=True,cwd=root)
        run([sys.executable,'-X','utf8','-u','model/navigation.py',code],check=True,cwd=root)
    print('Cycles render complete',datetime.now(),flush=True)
if __name__=='__main__':jobs()
