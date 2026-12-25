"""Parametric set builder. Local +X east, +Y north, +Z up. Units in metres."""
from __future__ import annotations
from collections import defaultdict
from contextlib import contextmanager
from pathlib import Path
from functools import lru_cache
from math import *
import numpy as np
import random

ROOT=Path(__file__).resolve().parents[1]
STONE,GLASS,PAVING,GRASS,WATER,ROOF,ROAD,BRICK,LEAF,BRASS,LAMP,WOOD,PAINT,STRIPE,SKIN,NEEDLE,INK,FOIL,WALL,SEA,CONC,RAIL,LEAFCARD,WINDOW,CITY,SILK,TURF,HEDGE,COPPER,BARK,CHALK,ASPHALT,FEATHER=range(33)
IVORY='e4d7bd';SHALE='736a62'; PALE='fff1d5'; BONE='c3b59f'; COP='af8042'; GOLD='ffce70'
BLUE='40647b'; GL='39596b'; CHERRY='973e2a';IRON='3b4045'; BASALT='615959'; RED='a24a35'
rng=random.Random(1902)
MAT={}
MESH={}
INST=defaultdict(list)
NAMES=defaultdict(list)
GROUPS=[]
FRAME=np.eye(4)
UP=(0.,0.,1.)
def unit(a):
    a=np.asarray(a,dtype=float)
    return a/max(1e-10,np.linalg.norm(a))
def rot(a,axis=2):
    i,j=(axis+1)%3,(axis+2)%3
    m=np.eye(3);m[i,i]=m[j,j]=cos(a);m[i,j]=-sin(a);m[j,i]=sin(a)
    return m

@contextmanager
def loc(x=0,y=0,z=0,a=0,name=None,basis=None):
    global FRAME
    save=FRAME
    t=np.eye(4)
    t[:3,:3]=rot(a) if basis is None else basis
    t[:3,3]=(x,y,z)
    FRAME=save@t
    if name:GROUPS.append(name)
    try:yield
    finally:
        if name:GROUPS.pop()
        FRAME=save

@lru_cache(None)
def rgb(c):
    if isinstance(c,str):return tuple(int(c[i:i+2],16)/255. for i in (0,2,4))
    return tuple(c)
def tone(c,k):
    return tuple(round(min(1,v*k),4) for v in rgb(c))
def put(key,x,y,z,sx,sy,sz,c,m=STONE,basis=None):
    a=FRAME[:3,:3]
    R=a if basis is None else a@basis
    p=a@(x,y,z)+FRAME[:3,3]
    d=R*(sx,sy,sz)
    INST[key].append((d[0,0],d[0,1],d[0,2],p[0],d[1,0],d[1,1],d[1,2],p[1],d[2,0],d[2,1],d[2,2],p[2],*rgb(c),m))
    NAMES[key].append('/'.join(GROUPS) or 'Earth')

def register(key,verts,indices):
    MESH[key]=np.array(verts,'f4').reshape(-1,8),np.array(indices,'u4').ravel()
    return key

class Surface:
    def __init__(self):
        self.v=[]; self.i=[]
    def tri(self,a,b,c,uvs=((0,0),(1,0),(1,1))):
        n=unit(np.cross(np.subtract(b,a),np.subtract(c,a)))
        l=len(self.v)
        self.v.extend((*p,*n,*u) for p,u in zip((a,b,c),uvs))
        self.i.extend([l,l+1,l+2])
    def quad(self,a,b,c,d,uvs=((0,0),(1,0),(1,1),(0,1)),normal=None):
        n=normal if normal is not None else unit(np.cross(np.subtract(b,a),np.subtract(d,a)))
        l=len(self.v)
        self.v.extend((*p,*n,*u) for p,u in zip((a,b,c,d),uvs))
        self.i.extend([l,l+1,l+2,l,l+2,l+3])
    def build(self,key):
        return register(key,self.v,self.i)

def primitives():
    cube=Surface()
    for i in range(3):
        for k in (-.5,.5):
            pts=[]
            for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)):
                p=[0,0,0]
                p[i]=k;p[(i+1)%3]=u*(2*k);p[(i+2)%3]=v
                pts.append(p)
            cube.quad(*pts)
    cube.build('box')
    plane=Surface()
    plane.quad((-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0))
    plane.build('plane')
    p=Surface()
    p.quad((-.5,0,-.5),(.5,0,-.5),(.5,0,.5),(-.5,0,.5))
    p.build('face')
primitives()
def box(x,y,z,w,d,h,c=IVORY,m=STONE,a=0,basis=None):
    put('box',x,y,z,w,d,h,c,m,rot(a) if a else basis)
def slab(x,y,w,d,z,h,c=IVORY,m=STONE,a=0):
    box(x,y,z+h*.5,w,d,h,c,m,a)
def rect(x,y,w,d,z,c,m=PAINT,a=0):
    put("plane",x,y,z,w,d,1,c,m,rot(a) if a else None)
def face(x,y,z,w,h,c,m=PAINT):
    put("face",x,y,z,w,1,h,c,m)
@lru_cache(None)
def tube(n=16,top=1):
    v=[];f=[]
    for i in range(n+1):
        a=2*pi*i/n
        N=unit([cos(a),sin(a),1.-top])
        for j,k in enumerate([1.,top]):
            v.append((cos(a)*k,sin(a)*k,j-.5,*N,i/n,j))
        l=i*2
        if i<n:f.extend([l,l+2,l+3,l,l+3,l+1])
    for s in (-1,1):
        l=len(v)
        for i in range(n):
            a=2*pi*i*s/n
            k=top if s==1 else 1.
            v.append((cos(a)*k,sin(a)*k,s*.5,0,0,s,.5+.5*cos(a),.5+.5*sin(a)))
            if i>1:f.extend([l,l+i-1,l+i])
    return register(('tube',n,top),v,f)
def cyl(x,y,z,r,h,c=IVORY,m=STONE,n=16,top=1,basis=None):
    put(tube(n,top),x,y,z,r,r,h,c,m,basis)
def disc(x,y,z,r,c,m=STONE,h=.04,n=64):
    cyl(x,y,z,r,h,c,m,n,basis=rot(pi/2,0))
@lru_cache(None)
def sphere(n):
    v=[];f=[]
    hn=max(3,n//2)
    for j in range(hn+1):
        b=pi*(j/hn-.5)
        for i in range(n+1):
            a=2*pi*i/n
            p=(cos(b)*cos(a),cos(b)*sin(a),sin(b))
            v.append((*p,*p,i/n,j/hn))
            k=len(v)-1
            if i<n and j<hn:f.extend((k,k+1,k+2+n,k,k+2+n,k+1+n))
    return register(('sphere',n),v,f)
def ball(x,y,z,w,d,h,c,m=STONE,n=12,basis=None):
    put(sphere(n),x,y,z,w,d,h,c,m,basis)
def _along(a,b):
    v=np.subtract(b,a)
    length=np.linalg.norm(v)
    z=v/max(length,.00001)
    x=unit((-z[1],z[0],0)) if abs(z[2])<.999999 else np.array((1.,0.,0.))
    y=np.array((z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]))
    return (np.add(a,b)*.5,length,np.array((x,y,z)).T)
def bar(a,b,r,c,m=STONE,n=8,top=1):
    p,h,t=_along(a,b)
    cyl(*p,r,h,c,m,n,top,t)
def beam(a,b,w,h,c,m=STONE):
    p,s,t=_along(a,b)
    box(*p,w,h,s,c,m,basis=t)
def arc(x,y,z,r,width,depth,c,m=STONE,angle=pi,start=0,n=32,flat=False,ry=None):
    ry=r if ry is None else ry
    key=('arc',round(r,5),round(width,5),round(ry,5),round(angle,6),round(start,6),n)
    if key not in MESH:
        mesh=Surface()
        for i in range(n):
            def p(j):
                a=start+angle*j/n
                return [((r+u*width)*cos(a),v,(ry+u*width)*sin(a)) for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
            A,B=p(i),p(i+1)
            for k in range(4):mesh.quad(A[k-1],A[k],B[k],B[k-1])
            if i==0:mesh.quad(*A[::-1])
            if i==n-1:mesh.quad(*B)
        mesh.build(key)
    put(key,x,y,z,1,depth,1,c,m,rot(pi/2,0) if flat else None)
def ring(x,y,z,r,width,depth,c,m=STONE,n=48,flat=True):
    arc(x,y,z,r,width,depth,c,m,tau,0,n,flat)
def ridge(x,y,z,w,d,h,c=RED,cut=None,m=ROOF):
    if cut is None:cut=min(w,d)*.42
    key=('hip',w,d,h,cut)
    if key not in MESH:
        a,b=w*.5,d*.5;u=max(.005,a-cut);v=max(.005,b-cut)
        mesh=Surface()
        for i in range(4):
            p=((-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0))
            q=((-u,-v,h),(u,-v,h),(u,v,h),(-u,v,h))
            mesh.quad(p[i-1],p[i],q[i],q[i-1])
        mesh.quad(*q)
        mesh.quad(*p[::-1])
        mesh.build(key)
    put(key,x,y,z,1,1,1,c,m)
    box(x,y,z-.13,w+.07,d+.07,.26,tone(c,.66),m)
def clear():
    rng.seed(1902)
    INST.clear();NAMES.clear()
def each(pitch,count,mid=0.):
    return (mid+(i-(count-1)/2)*pitch for i in range(count))
def line(v0,v1,n):
    return (v0+(v1-v0)*i/(n-1) for i in range(n))

