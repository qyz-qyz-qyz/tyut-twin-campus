from geo import *
from architecture import streetlamp
from PIL import Image,ImageDraw

def leaf_bitmap():
    size=512
    a=Image.new('L',(size,size),0)
    d=ImageDraw.Draw(a)
    rr=random.Random(20)
    def leaf(x,y,angle,l,w):
        poly=[]
        for i in range(13):
            t=2*pi*i/13
            s=(cos(t)+1)*l/2
            k=sin(t)*w*(1.1-.48*s/l)
            poly.append((x+sin(angle)*s+cos(angle)*k,y-cos(angle)*s+sin(angle)*k))
        d.polygon(poly,fill=rr.randint(195,255))
    def shoot(x,y,a,l,w,n):
        xx,yy=x+l*sin(a),y-l*cos(a)
        d.line([x,y,xx,yy],fill=208,width=w)
        leaf(xx,yy,a,rr.uniform(33,76),rr.uniform(11,19))
        for j in range(n):
            f=.16+j*.77/n
            for s in (-1,1):
                b=a+s*rr.uniform(.54,1.32)
                leaf(x+(xx-x)*f,y+(yy-y)*f,b,rr.uniform(32,76),rr.uniform(9,19))
    shoot(260,485,0,355,5,8)
    for s in (-1,1):
        for j in range(5):shoot(255,438-j*68,s*rr.uniform(.48,1.02),rr.uniform(116,179),3,5)
    a.thumbnail((128,128),Image.Resampling.LANCZOS)
    return np.array(a)[::-1].copy()

# Branches and foliage share one instance transform. v < 0 identifies timber in the shader.
def make_tree(kind,version,distant):
    key=('tree',kind,version,distant)
    if key in MESH:return key
    rr=random.Random(8426+kind*1000+version*83)
    surf=Surface()
    def vec(a,len,z):return np.array([cos(a)*len,sin(a)*len,z])
    def branch(p,q,r1,r2,n=5):
        axis=unit(q-p)
        u=unit(np.cross(axis,(1,0,0)));v=np.cross(u,axis)
        pts=np.array([cos(t*tau/n)*u+sin(t*tau/n)*v for t in range(n)])
        for i in range(n):
            a,b=pts[i-1],pts[i]
            surf.quad(p+r1*a,q+r2*a,q+r2*b,p+r1*b,[(.5,-1)]*4,(a+b)*.5)
    def card(p,w,h,a,tilt,N):
        across=np.array([cos(a)*w,sin(a)*w,0.])
        up=np.array([-sin(a)*cos(tilt)*h,cos(a)*cos(tilt)*h,sin(tilt)*h])
        surf.quad(p-across-up,p+across-up,p+across+up,p-across+up,normal=N)
    # Kind 0 broadleaf, 1 columnar, 2 weeping willow, 3 evergreen, 4 shrubs.
    if kind==3:
        branch(np.zeros(3),np.array([.009,0,1]),.021,.003)
        n=10 if distant else 19
        for j in range(n):
            z=.08+.88*j/n
            for s in range(5):
                a=s*tau/5+j*2.26
                h=rr.uniform(.175,.261)*(1-z)+.016
                p=vec(a,h,z-rr.random()*.081)
                if not distant:branch(np.array([0,0,z]),p,.007,.0005,4)
                for k in range(2 if distant else 7):
                    T=rr.uniform(.16,1.1)
                    r=(.117 if distant else .091)*(1.53-z)
                    card(vec(a+rr.uniform(-.39,.39),h*T,z-T*.04),r,r*1.17,a+rr.uniform(1.09,2.15),rr.uniform(.031,.88),unit(vec(a,1,.47)))
    else:
        H=[.9,.93,.82,.85,.74][kind]
        radius=[.36,.152,.389,.3,.42][kind]
        base=.035 if kind==4 else rr.uniform(.21,.34)
        bend=vec(rr.uniform(0,tau),.031,H)
        def trunk(t):return np.array([bend[0]*t/H,bend[1]*(t/H)**2,t])
        for a,b in zip((0,.21,.44,.66),(.21,.44,.66,H)):
            branch(trunk(a),trunk(b),.021*(1-a)+.002,.021*(1-b)+.002,7)
        count=11 if distant else 14
        for j in range(count):
            t=j/count
            z=base+t*(H-base)
            angle=j*2.4+rr.uniform(-.35,.35)
            extent=radius*rr.uniform(.72,1.03)*(1.-t**2)**.53
            start=trunk(z)
            mid=start+vec(angle,extent*.53,(H-base)*.177)
            end=start+vec(angle,extent,(H-base)*(.249-.196*t)+rr.uniform(-.061,.051))
            if not distant:
                branch(start,mid,.012-.007*t,.006,5)
                branch(mid,end,.006,.0025,4)
            for l in range(1 if distant else 3):
                leafend=end if l==0 else mid+vec(angle+(-1 if l==1 else 1)*1.21,.295*extent,rr.uniform(0,.116))
                if not distant and l!=0:branch(mid,leafend,.004,.001,3)
                for q in range(8 if distant else 24):
                    a=rr.uniform(0,tau)
                    offset=vec(a,radius*rr.uniform(.03,.298),rr.uniform(-.092,.099))
                    p=leafend+offset
                    width=rr.uniform(.049,.083)*(.87 if kind==1 else 1)*(1.71 if distant else 1.)
                    norm=unit(offset+.105*(leafend-trunk((base+H)/2))+[0,0,.051])
                    card(p,width*.97,width*1.13,rr.uniform(0,tau),rr.uniform(-.28,1.63),norm)
                if kind==2:
                    for k in range(2 if distant else 5):
                        a=rr.uniform(0,tau)
                        p=leafend+vec(a,rr.uniform(.012,.104),0)
                        h=rr.uniform(.19,.56)
                        for q in range(4):
                            card(p+vec(a,(q+1)*.011,-h*(q+.5)/4),rr.uniform(.026,.057),h/5,a+rr.uniform(0,1),-1.53,unit(vec(a,1,.29)))
    return surf.build(key)
