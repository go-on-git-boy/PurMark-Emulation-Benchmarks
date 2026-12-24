# common.py: the tables that all of the small consoles share, made for the size of their display
import math,ast,random,os
from pics import P,FONT,cell
from mini import Mini
LETTERS="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ .-"
VIEW=1.8 # how far one step of a thing's place is: it is seen up to 120 away (version 1: .9 and 64)
def knob(n,v): return int(os.environ.get(n,v)) # to try other amounts
def near8(small,middle,large,dot=None): # the picture for each eighth of the way, by its real distance
    return [dot or small,dot or small,dot or small,small,small,middle,middle,large]
def b8(v): return int(v)&255
def maze():
    r=random.Random(5); m=[[1]*16 for _ in range(16)]
    def dig(x,y):
        m[y][x]=0; d=[(2,0),(-2,0),(0,2),(0,-2)]; r.shuffle(d)
        for a,b in d:
            if 0<x+a<15 and 0<y+b<15 and m[y+b][x+a]: m[y+b//2][x+a//2]=0; dig(x+a,y+b)
    dig(1,1)
    for y in range(1,14):
        for x in range(1,14):
            if (x%4 in(1,2) and y%4 in(1,2)) or r.random()<.3: m[y][x]=0
    return m
def hills(w,h):
    v=[.5+.2*math.sin(2*math.pi*x/w*3)+.17*math.sin(2*math.pi*x/w*7+1)+.12*math.sin(2*math.pi*x/w*13+2) for x in range(w)]
    t=[h-1-round(max(0,min(1,q))*(h-2)) for q in v]
    u=[min(h-1,t[x]+2+round(1.5+1.5*math.sin(2*math.pi*x/w*9+1))) for x in range(w)] # a second row of hills in front, and trees on it
    return [[1 if y==t[x] or (y>=u[x] and (y==u[x] or (x*5+y*3)%(11 if x//9%3 else 4)<2)) or (t[x]<y<u[x] and (x*3+y*2)%7==0) else 0 for x in range(w)] for y in range(h)]
def tables(W,H,HZ,vert,hill=8,wave=None,fov=64,deep=48,fast=1):
    """everything that depends on the display only; vert: a byte holds 8 points of a column, the uppermost lowest"""
    G=H-HZ; near=7.0; K=(G-1)*near; far=lambda d: K/(d+1.0) if d<G-1 else near
    T={}; T["FAR"]=[min(200,round(K/(d+.6)*fast)) for d in range(G)]                      # how far away the land in line d is
    dist=lambda z: near+(63-z)*VIEW; T["LINE"]=[min(G-1,round(K/dist(z))) for z in range(64)] # the line of a thing z
    half=W*.62; T["SIZE"]=[min(255,round(255*near/dist(z)*1.0)) for z in range(64)]
    T["WIDE"]=[max(1,round((d+1.5)/G*W*.40)) for d in range(G)]
    T["SIN"]=[round(15*math.sin(a*math.pi/128)) if False else round(3*math.sin(a*math.pi/128)) for a in range(256)]
    T["TEXTL"]=0; del T["TEXTL"]
    land=[]                                                            # the fields: lines of them, 8 places each
    for d in range(G):
        per=16*T["SIZE"][min(63,max(0,63-round((K/(d+1)-near)/VIEW)))]/255*2.2*W/96
        for ph in range(8):
            row=[]
            for x in range(W):
                u=((x-W/2)/max(per,.1)+ph/8)
                if per<5: v=(x+d)&1
                else: v=1 if u%1<.5 else 0
                row.append(v)
            land.append(row)
    T["land"]=land
    # the light half of a field is empty, the dark one dotted: the turned one the other way round
    T["TALL"]=[min(H//2,round(H*.62*16/(n/4*1.0+.01)/2.6)) if n else H//2 for n in range(256)]
    T["COSH"]=[b8(int(math.floor(512*math.cos(a*math.pi/128)))>>8) for a in range(256)]; T["COSL"]=[b8(math.floor(512*math.cos(a*math.pi/128))) for a in range(256)]
    T["SINH"]=[b8(int(math.floor(512*math.sin(a*math.pi/128)))>>8) for a in range(256)]; T["SINL"]=[b8(math.floor(512*math.sin(a*math.pi/128))) for a in range(256)]
    NR=W//4; ang=[round(math.atan((c+.5-NR/2)/(NR/2)*math.tan(fov/2*math.pi/128))*128/math.pi) for c in range(NR)]; T["RAY"]=[b8(a) for a in ang]; T["FC"]=[min(255,round(255*math.cos(a*math.pi/128))) for a in ang]
    m=maze(); T["MAZE"]=[c for r in m for c in r]; free=[y*16+x for y in range(16) for x in range(16) if not m[y][x]]; random.Random(3).shuffle(free); T["FREE"]=free[:16]
    v=[0,.35,.9,.5,0,-.4,-1,-.7,-.2,.3,1,.8,.2,-.5,-.9,-.3]; T["CURVEH"]=[b8(math.floor(q*W/96*14)>>8) for q in v]; T["CURVEL"]=[b8(math.floor(q*W/96*14)) for q in v]
    T["CARV"]=[1,1,0,2,0,255,1,0]; T["HOPS"]=[0,1,2,3,4,5,5,6,6,5,5,4,3,2,1,0]
    T["TUNE"]=[1,5,8,13,10,8,5,8, 3,6,10,15,13,10,6,10, 1,5,8,13,17,13,8,5, 6,10,13,18,15,11,8,3]
    return T
NOTE=[262*2**(k/12) for k in range(-1,20)]
NAMES=["FLIGHT","RACE  ","CROWD ","BATTLE"]
FN="at put orp andp andrun skip src get mulh add2 asr asm neg range down".split()
def logic(text,names):
    """the logic's own names get a line behind them, so that no name can be one of the processor's"""
    m=ast.parse(text)
    class R(ast.NodeTransformer):
        def visit_Name(s,n): n.id=n.id if n.id in names else n.id+"_"; return n
        def visit_arg(s,n): n.arg+="_"; return n
        def visit_Call(s,n):
            s.generic_visit(n); return n
        def visit_FunctionDef(s,n): n.name+="_"; s.generic_visit(n); return n
    return ast.unparse(R().visit(m))
