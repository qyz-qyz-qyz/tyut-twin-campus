"""Centres on the rectified East Gate guide. See tools/check_user_anchors.py."""
TEMPLE=(742.64,415.25)
CLOCK=(743.77,826.51)
def local(p):
    return round((p[0]-610)*1.045,4),round((690-p[1])*1.045,4)
def view(anchor,offset,aim,lens):
    x,y=local(anchor)
    dx,dy,z=offset
    return (round(x+dx,4),round(y+dy,4),z),(x,y,aim),lens
