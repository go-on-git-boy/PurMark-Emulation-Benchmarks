# draw.py : a small painter for four shades. 0 light, 1, 2, 3 dark; -1 lets what is behind show.
# Shapes are painted four times as large and every point takes the shade that most of it got: smooth edges, no grey mush.
import numpy as np
from PIL import Image,ImageDraw
S=4; CLEAR=255
def grid(w,h,v=-1): return np.full((h,w),v,np.int8)
class Paint:
    def __init__(s,w,h,v=-1):
        s.w,s.h=w,h; s.im=Image.new("L",(w*S,h*S),CLEAR if v<0 else v); s.d=ImageDraw.Draw(s.im)
    def v(s,v): return CLEAR if v<0 else v
    def ell(s,cx,cy,rx,ry,v):
        if rx<=0 or ry<=0: return
        s.d.ellipse(((cx-rx)*S,(cy-ry)*S,(cx+rx)*S-1,(cy+ry)*S-1),fill=s.v(v))
    def poly(s,pts,v): s.d.polygon([(x*S,y*S) for x,y in pts],fill=s.v(v))
    def rect(s,x0,y0,x1,y1,v):
        if x1>x0 and y1>y0: s.d.rectangle((x0*S,y0*S,x1*S-1,y1*S-1),fill=s.v(v))
    def line(s,pts,v,w=1):
        p=[(x*S,y*S) for x,y in pts]; s.d.line(p,fill=s.v(v),width=max(1,int(w*S)),joint="curve")
        r=w*S/2
        for x,y in (p[0],p[-1]): s.d.ellipse((x-r,y-r,x+r,y+r),fill=s.v(v))
    def done(s):
        a=np.asarray(s.im).reshape(s.h,S,s.w,S).transpose(0,2,1,3).reshape(s.h,s.w,S*S)
        n=np.stack([(a==k).sum(2) for k in (0,1,2,3)],2); o=n.argmax(2).astype(np.int8)
        o[n.sum(2)<8]=-1; return o

def dot(g,x,y,v):
    if 0<=x<g.shape[1] and 0<=y<g.shape[0]: g[y,x]=v
def rect(g,x0,y0,x1,y1,v):
    """both corners belong to it"""
    x0=max(0,x0); y0=max(0,y0)
    if x1>=x0 and y1>=y0: g[y0:y1+1,x0:x1+1]=v
def line(g,x0,y0,x1,y1,v):
    dx,dy=abs(x1-x0),-abs(y1-y0); sx=1 if x0<x1 else -1; sy=1 if y0<y1 else -1; e=dx+dy
    while 1:
        dot(g,x0,y0,v)
        if x0==x1 and y0==y1: return
        t=2*e
        if t>=dy: e+=dy; x0+=sx
        if t<=dx: e+=dx; y0+=sy
def outline(g,v=3):
    o=np.full((g.shape[0]+2,g.shape[1]+2),-1,np.int8); o[1:-1,1:-1]=g
    m=o>=0; n=m.copy()
    n[1:]|=m[:-1]; n[:-1]|=m[1:]; n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]
    o[n&~m]=v; return o
def stamp(g,s,x,y):
    h,w=s.shape
    x0=max(0,x); y0=max(0,y); x1=min(g.shape[1],x+w); y1=min(g.shape[0],y+h)
    if x1>x0 and y1>y0:
        a=s[y0-y:y1-y,x0-x:x1-x]; d=g[y0:y1,x0:x1]; d[a>=0]=a[a>=0]
BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])
def bayer(h,w): y,x=np.mgrid[0:h,0:w]; return (BAYER[y%4,x%4]+.5)/16
def blend(g,a,b,v0,v1):
    """rows a to b of g: from shade v0 to shade v1 in an even pattern"""
    h=b-a; t=np.linspace(0,1,h)[:,None]*np.ones((1,g.shape[1]))
    g[a:b]=np.where(t>bayer(h,g.shape[1]),v1,v0)

# ------------------------------------------------------------------ letters: 5 by 7, own
L={' ':"0 0 0 0 0 0 0",'.':"0 0 0 0 0 C C",'%':"19 1A 2 4 8 B 13",'=':"0 0 1F 0 1F 0 0",'/':"1 1 2 4 8 10 10",'-':"0 0 0 1F 0 0 0",
'0':"E 11 13 15 19 11 E",'1':"4 C 4 4 4 4 E",'2':"E 11 1 6 8 10 1F",'3':"1E 1 1 E 1 1 1E",'4':"2 6 A 12 1F 2 2",'5':"1F 10 1E 1 1 11 E",'6':"6 8 10 1E 11 11 E",'7':"1F 1 2 2 4 4 4",'8':"E 11 11 E 11 11 E",'9':"E 11 11 F 1 2 C",
'A':"E 11 11 1F 11 11 11",'B':"1E 11 11 1E 11 11 1E",'C':"E 11 10 10 10 11 E",'D':"1E 11 11 11 11 11 1E",'E':"1F 10 10 1E 10 10 1F",'F':"1F 10 10 1E 10 10 10",'G':"E 11 10 17 11 11 F",'H':"11 11 11 1F 11 11 11",'I':"E 4 4 4 4 4 E",'J':"1 1 1 1 1 11 E",'K':"11 12 14 18 14 12 11",'L':"10 10 10 10 10 10 1F",'M':"11 1B 15 15 11 11 11",'N':"11 19 19 15 13 13 11",'O':"E 11 11 11 11 11 E",
'P':"1E 11 11 1E 10 10 10",'Q':"E 11 11 11 15 12 D",'R':"1E 11 11 1E 14 12 11",'S':"F 10 10 E 1 1 1E",'T':"1F 4 4 4 4 4 4",'U':"11 11 11 11 11 11 E",'V':"11 11 11 11 A A 4",'W':"11 11 11 15 15 1B 11",'X':"11 11 A 4 A 11 11",'Y':"11 11 A 4 4 4 4",'Z':"1F 1 2 4 8 10 1F"}
def glyph(c):
    g=grid(5,7)
    for y,h in enumerate(L[c].split()):
        for x in range(5):
            if int(h,16)>>(4-x)&1: g[y,x]=1
    return g
def width(s): return 6*len(s)-1
def text(g,x,y,s,v):
    for c in s:
        a=glyph(c); h=g[y:y+7,x:x+5]; h[a[:h.shape[0],:h.shape[1]]>0]=v; x+=6
def centre(g,y,s,v): text(g,(g.shape[1]-width(s))//2,y,s,v)
