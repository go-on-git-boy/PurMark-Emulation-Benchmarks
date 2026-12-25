# models.py : the things in the scenes. Our own shapes are made here from balls, tubes and boxes; Kenney's models (CC0) come from cc0/kenney.py. y up, front to +z
import math,numpy as np,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'cc0')); from kenney import K as KEN
PINK,BILE,BRUISE,BONE,DARK,GOLD=[tuple(int(h[i:i+2],16) for i in (0,2,4)) for h in ("E0708C","C8D048","4A2A5E","F0E4C8","1A0A12","FFD040")]
FURS=[(236,166,92),(170,162,186),(244,232,214),(92,70,88),(240,150,92),(206,190,152),(134,108,140)]; SKIN=(232,172,148); LIP=(214,84,108); GUM=(190,62,88)
class Shape:
    def __init__(s): s.v=[]; s.f=[] # face: (points, colour, texture cell or None, places in the texture, bright)
    def add(s,v,f): o=len(s.v); s.v+=[np.array(p,float) for p in v]; s.f+=[(tuple(i+o for i in q[0]),)+tuple(q[1:]) for q in f]; return s
    def put(s,t,m): return s.add([m(p) for p in t.v],t.f)
def tr(x=0,y=0,z=0,s=1,rx=0,ry=0,rz=0):
    S=np.array(s if hasattr(s,'__len__') else (s,s,s),float); a,b,c=rx,ry,rz
    X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]); R=Y@X@Z
    return lambda p:R@(np.asarray(p)*S)+np.array([x,y,z],float)
def lump(p,a,f,seed): x,y,z=p; return np.array(p)*(1+a*(math.sin(x*f*2.1+seed)+math.sin(y*f*2.7+seed*2)+math.sin(z*f*2.3+seed*3)))
def ball(n,m,c,a=.03,f=2,seed=0,cell=None,top=0.,bot=1.):
    s=Shape(); v=[]; fs=[]
    for j in range(m+1):
        t=math.pi*(top+(bot-top)*j/m)
        for i in range(n): u=i*2*math.pi/n; v.append(lump((math.sin(t)*math.sin(u),math.cos(t),math.sin(t)*math.cos(u)),a,f,seed))
    for j in range(m):
        for i in range(n):
            k=(i+1)%n; q=[j*n+i,(j+1)*n+i,(j+1)*n+k,j*n+k]; uv=[(i/n*2%1,j/m),(i/n*2%1,(j+1)/m),(i/n*2%1+2/n,(j+1)/m),(i/n*2%1+2/n,j/m)]
            if j==0 and top==0: q,uv=q[:3],uv[:3]
            elif j==m-1 and bot==1: q,uv=[q[0],q[1],q[3]],[uv[0],uv[1],uv[3]]
            fs.append((q,c,cell,uv if cell is not None else None,0))
    return s.add(v,fs)
def cone(n,h,c,c2=None,cell=None): # c2: the colour of the front sides
    s=Shape(); v=[(math.sin(i*2*math.pi/n+math.pi/n),0,math.cos(i*2*math.pi/n+math.pi/n)) for i in range(n)]+[(0,h,0)]; fs=[]
    for i in range(n): fr=(c2 is not None) and v[i][2]+v[(i+1)%n][2]>1.2; fs.append(((i,(i+1)%n,n),c2 if fr else c,None if fr else cell,None if fr or cell is None else [(.1,.9),(.6,.9),(.35,.3)],0))
    return s.add(v,fs)
def spline(P,n):
    P=[np.array(p,float) for p in P]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(n+1):
        t=i/n*(len(P)-3); k=min(int(t),len(P)-4); t-=k; a,b,c,d=P[k:k+4]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o
def tube(P,r,n,k,c,cell=None,ends=False):
    Q=spline(P,n); s=Shape(); v=[]; fs=[]; up=np.array([.13,.2,1.])
    for i,p in enumerate(Q):
        d=Q[min(i+1,n)]-Q[max(i-1,0)]; d/=np.linalg.norm(d); a=np.cross(up,d); a/=np.linalg.norm(a); b=np.cross(d,a); R=r(i/n) if callable(r) else r
        for j in range(k): u=j*2*math.pi/k; v.append(p+(a*math.cos(u)+b*math.sin(u))*R)
    for i in range(n):
        for j in range(k): q=(j+1)%k; fs.append(((i*k+j,i*k+q,(i+1)*k+q,(i+1)*k+j),c,cell,None if cell is None else [(j/k,i/n),((j+1)/k,i/n),((j+1)/k,(i+1)/n),(j/k,(i+1)/n)],0))
    return s.add(v,fs)
def box(x0,x1,y0,y1,z0,z1,c,front=None,bright=0,skip=''):
    v=[(x,y,z) for z in (z0,z1) for y in (y0,y1) for x in (x0,x1)]; F={'f':(4,5,7,6),'b':(1,0,2,3),'l':(0,4,6,2),'r':(5,1,3,7),'t':(6,7,3,2),'d':(0,1,5,4)}
    return Shape().add(v,[(q,c if not(k=='f' and front) else front[1],front[0] if k=='f' and front else None,[(0,1),(1,1),(1,0),(0,0)] if k=='f' and front else None,bright) for k,q in F.items() if k not in skip])
def quad(p,c,cell,uv=((0,1),(1,1),(1,0),(0,0)),bright=1): return Shape().add(p,[((0,1,2,3),c,cell,list(uv),bright)])
def plate(x,y,z,w,h,c,cell,**k): return quad([(x-w,y-h,z),(x+w,y-h,z),(x+w,y+h,z),(x-w,y+h,z)],c,cell,**k)
def torus(R,r,n,k,c,sy=1.):
    v=[]; fs=[]
    for i in range(n):
        a=i*2*math.pi/n
        for j in range(k): b=j*2*math.pi/k; q=R+r*math.cos(b); v.append((q*math.sin(a),q*math.cos(a)*sy,r*math.sin(b)))
    for i in range(n):
        for j in range(k): A,B=i*k+j,i*k+(j+1)%k; C,D=((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j; fs.append(((A,D,C,B),c,None,None,0))
    return Shape().add(v,fs)
FUR,EYE,MOUTH,SPEAK,GRID,FRET,SORRY,WOOD,VELVET,TOOTH,TAPE=2,9,8,3,10,14,12,6,5,13,15
FURCELL=FUR
def eyeball(c,lid,n,fine,iris,s): # a stoned eye: glassy and red, the lid hangs down to the middle of the pupil, a bag below it. The lids are bent shells in front of a flat eye, so nothing of the eye can poke through
    g=Shape(); g.put(plate(0,-.02,0,.31,.24,(255,255,255),EYE+iris),tr()); edge=.3*(.95-lid*1.15); xs=[-1+2*i/n for i in range(n+1)]; k=lambda x:math.sqrt(max(0,1-x*x)); bag=mix3(c,(150,60,90),.35)
    def shell(rows,col): # rows: height at x, how far it stands out
        for (a,za),(b,zb) in zip(rows,rows[1:]):
            for p,q in zip(xs,xs[1:]): g.add([(p*.36,a(p),za(p)),(q*.36,a(q),za(q)),(q*.36,b(q),zb(q)),(p*.36,b(p),zb(p))],[((0,1,2,3),col,FURCELL,[((p+1)/4+.1,.9),((q+1)/4+.1,.9),((q+1)/4+.1,.6),((p+1)/4+.1,.6)],0)])
    up=lambda x:edge*k(x)-.05; lo=lambda x:-.05-.085*k(x)
    shell([(up,lambda x:.05+.12*k(x)),(lambda x:.43*k(x)-.04,lambda x:-.05)] if n==3 else [(up,lambda x:.05+.12*k(x)),(lambda x:up(x)*.3+.26*k(x)-.02,lambda x:.05+.08*k(x)),(lambda x:.43*k(x)-.04,lambda x:-.15)],c)
    if n==3: xs=[-1,0,1]
    shell([(lambda x:-.05-.32*k(x),lambda x:-.05),(lo,lambda x:.05+.09*k(x))],bag)
    if fine:
        for p,q in zip(xs,xs[1:]): g.add([(p*.35,up(p)-.03,.06+.12*k(p)),(q*.35,up(q)-.03,.06+.12*k(q)),(q*.36,up(q)+.012,.07+.12*k(q)),(p*.36,up(p)+.012,.07+.12*k(p))],[((0,1,2,3),(52,16,34),None,None,1)])
    return g
def mix3(a,b,t): return tuple(int(x+(y-x)*t) for x,y in zip(a,b))
def head(d,opened,c,seed=1,lid=.5,iris=0): # d: 2 fine, 1 middle, 0 for the crowd
    g=Shape(); n,m=((6,4),(8,6),(12,8),(6,3),(6,4))[d]; crowd=d==3; small=d==4; d%=3; FUR=None if crowd else FURCELL; g.put(ball(n,m,c,.022,2,seed,FUR),tr(0,0,0,(1.12,.96,.92)))
    for s in (-1,1):
        g.put(cone(3 if d==0 else 5,1,c,PINK if d else None,FUR),tr(s*.66,.55,-.03,(.4,.95,.3),0,0,-s*.3))
        if d: 
            g.put(ball(*((4,2) if small else ((5,3),(8,5))[d-1]),c,.03,3,seed+s*2,FUR),tr(s*.29,-.28-.06*bool(opened),.8,(.37,.27,.28)))
            fine=d==2; g.put(eyeball(c,lid+(.07 if s<0 else 0),3 if small else 6,fine,iris,s),tr(s*.43,.21,.9,1,0,s*.18))
    if d==0:
        for s in (-1,1): g.put(plate(0,0,0,.36,.3,(255,255,255),EYE+iris),tr(s*.45,.18,.9,1,0,s*.3))
    if d: g.put(ball(5,3,PINK,.02),tr(0,-.08,1.08,(.14,.1,.1)))
    if opened:
        y,rx,ry=-.55-opened*.32,.36+opened*.2,.22+opened*.42; g.put(ball(6,3,c,.03,3,seed+4,FUR),tr(0,y-.12,.42,(rx*1.45,ry*1.15,.5))); g.put(plate(0,0,0,rx,ry,(255,255,255),MOUTH),tr(0,y,1.04)); 
        if d: g.put(torus(1,.17,6 if small else (8,12)[d-1],3 if small else 4,LIP),tr(0,y,1.03,(rx,ry,.7)))
    else:
        if not crowd: g.put(ball(*((5,3) if small else ((6,4),(6,4),(8,5))[d]),c,.03,3,seed+4,FUR),tr(0,-.6,.5,(.55,.3,.42)))
        if d:
            P=[(-.38,-.47),(-.19,-.6),(0,-.5),(.19,-.6),(.38,-.47)]
            for a,b in zip(P,P[1:]): g.add([(a[0],a[1]-.035,1.0+.1*(1-abs(a[0]*2.5))),(b[0],b[1]-.035,1.0+.1*(1-abs(b[0]*2.5))),(b[0],b[1]+.035,1.0+.1*(1-abs(b[0]*2.5))),(a[0],a[1]+.035,1.0+.1*(1-abs(a[0]*2.5)))],[((0,1,2,3),(64,18,34),None,None,1)])
    return g
def cat(c,seed,opened=0,arms=None,lid=.6,iris=0,legs=1,q=4):
    LIMB=None if q==4 else FUR; dim=tuple(v*.62 for v in c) if q==4 else c
    g=Shape(); g.put(head(q,opened,c,seed,lid,iris),tr(0,1.75,.05)); g.put(ball(*((6,4) if q==4 else (7,5)),c,.05,2,3,FUR),tr(0,.35,-.1,(.72,1.0,.6))); arms=arms or [(1.15,1.05,.3),(-1.15,1.05,.3)]
    for i,a in enumerate(arms): s=-1 if i else 1; g.put(tube([(s*.5,.85,0),((s*.5+a[0])/2+s*.25,(.85+a[1])/2-.15,a[2]/2),a],.15,2 if q==4 else 3,3 if q==4 else 4,dim,LIMB),tr()); g.put(ball(*((4,2) if q==4 else (5,3)),SKIN,.05,4),tr(a[0],a[1]+.12,a[2],(.2,.27,.12)))
    if legs:
        for s in (-1,1): g.put(tube([(s*.36,-.2,0),(s*.5,-.7,.18),(s*.45,-1.2,.1)],.19,2 if q==4 else 3,3 if q==4 else 4,dim,LIMB),tr()); g.put(ball(*((4,2) if q==4 else (5,3)),SKIN,.03),tr(s*.45,-1.25,.24,(.22,.13,.34)))
    g.put(tube([(0,-.3,-.5),(.7,-.5,-1.1),(1.3,.2,-1.2),(1.5,1.0,-.8)],.1,3 if q==4 else 5,3,dim,LIMB),tr()); return g
def ears(P): # cuts a flat outline into triangles
    I=list(range(len(P))); o=[]; cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(I)>3:
        for k in range(len(I)):
            a,b,c=I[k-1],I[k],I[(k+1)%len(I)]
            if cr(P[a],P[b],P[c])<=0: continue
            if any(cr(P[a],P[b],P[q])>=0 and cr(P[b],P[c],P[q])>=0 and cr(P[c],P[a],P[q])>=0 for q in I if q not in (a,b,c)): continue
            o.append((a,b,c)); I.pop(k); break
        else: break
    return o+[tuple(I)]
def slab(P,z0,z1,c,c2):
    n=len(P); v=[(x,y,z1) for x,y in P]+[(x,y,z0) for x,y in P]; return Shape().add(v,[(t,c,None,None,0) for t in ears(P)]+[((i,i+n,(i+1)%n+n,(i+1)%n),c2,None,None,0) for i in range(n)])
def guitar(d=1): # seven strings
    g=Shape(); P=[(0,-1.1),(.55,-1.45),(1.05,-1.7),(.7,-.7),(.62,-.1),(1.0,.75),(.3,.3),(-.3,.3),(-.85,.65),(-.62,-.15),(-.75,-.8),(-1.15,-1.8),(-.5,-1.4)]
    if not d: P=[(0,-1.1),(1.05,-1.7),(.62,-.1),(1.0,.75),(0,.3),(-.85,.65),(-.62,-.15),(-1.15,-1.8)]
    g.put(slab(P,-.1,.1,(196,24,58),(96,10,30)),tr()); h=[(-.24,3.5),(.24,3.5),(.5,4.35),(0,4.85),(-.38,4.45)]; g.put(slab(h,-.04,.1,(196,24,58),(96,10,30)),tr())
    for k in range(2 if d else 1): y0,y1=(0,3.5) if not d else (k*1.75,k*1.75+1.75); g.put(quad([(-.24,y0,.17),(.24,y0,.17),(.24,y1,.17),(-.24,y1,.17)],(230,230,230),FRET,uv=((0,1),(1,1),(1,0),(0,0))),tr())
    if d:
        g.put(box(-.24,.24,0,3.5,.02,.16,(70,40,30),skip='ftd'),tr())
        for y in (-.15,-.75): g.put(box(-.32,.32,y-.1,y+.1,.1,.2,(34,32,44),skip='b'),tr())
        g.put(box(-.32,.32,-1.1,-1.0,.1,.22,(214,214,224),skip='b'),tr())
        for i in range(7): s=-1 if i<4 else 1; g.put(box(s*.4-.12,s*.4+.12,3.72+(i%4)*.2,3.8+(i%4)*.2,0,.08,(214,214,224),skip='bd'),tr())
    return g
def kenney(n,recolour=None,s=1):
    v,f,c=KEN[n]; g=Shape(); cnt={}
    for q,k in zip(f,c): cnt[k]=cnt.get(k,0)+1
    big=max((k for k in cnt if max(k)-min(k)>60),key=cnt.get,default=None)
    return g.add([np.array(p)*s for p in v],[(q,recolour if recolour and k==big else k,None,None,0) for q,k in zip(f,c)])
def car(c,h,lo,cab,taper=.16,stripe=None,bar=0,lamp=(255,240,180)): # a small car of flat pieces. cab: where the cabin starts and ends; front is +z
    g=Shape(); glass=(44,40,66); dark=(34,28,40)
    def face(p,col,br=0,mid=(0,.6,0)):
        p=[np.array(q,float) for q in p]; n=np.cross(p[1]-p[0],p[2]-p[0]); p=p if n@(sum(p)/len(p)-np.array(mid))>0 else p[::-1]; g.add(p,[(tuple(range(len(p))),col,None,None,br)])
    def block(x,y0,y1,z0,z1,x2,a,b,col,skip=()):
        P=lambda s,t,u:(s*(x2 if t else x),y1 if t else y0,(z1-b if t else z1) if u else (z0+a if t else z0))
        for n,q in (('l',[P(-1,0,0),P(-1,0,1),P(-1,1,1),P(-1,1,0)]),('r',[P(1,0,0),P(1,0,1),P(1,1,1),P(1,1,0)]),('f',[P(-1,0,1),P(1,0,1),P(1,1,1),P(-1,1,1)]),('b',[P(-1,0,0),P(1,0,0),P(1,1,0),P(-1,1,0)]),('t',[P(-1,1,0),P(1,1,0),P(1,1,1),P(-1,1,1)])):
            if n in skip: continue
            face(q,col)
            if n in 'lrfb' and x2<x: # a window in it
                m=sum(np.array(k) for k in q)/4; d=np.array({'l':(-.05,0,0),'r':(.05,0,0),'f':(0,0,.05),'b':(0,0,-.05)}[n]); w=[m+(np.array(k)-m)*(.8 if n in 'lr' else .84,.66,.84)+d for k in q]
                if n in 'lr' and not lo: t=lambda a,b,f:a+(b-a)*f; face([w[0],t(w[0],w[1],.46),t(w[3],w[2],.46),w[3]],glass); face([t(w[0],w[1],.54),w[1],w[2],t(w[3],w[2],.54)],glass)
                else: face(w,glass)
    block(.66,.24,.78,-1.3,1.3,.66,0,.06,c); block(.62,.78,h,cab[0],cab[1],.62-taper,(cab[1]-cab[0])*.1,(cab[1]-cab[0])*(.3 if cab[1]<.8 else .16),c)
    if stripe: [face([(s*.67,.46,-1.28),(s*.67,.46,1.22),(s*.67,.6,1.22),(s*.67,.6,-1.28)],stripe) for s in (-1,1)]
    if bar: face([(-.4,h+.01,-.1),(.4,h+.01,-.1),(.4,h+.14,-.1),(-.4,h+.14,-.1)],(90,120,255),1,(0,h,1)); face([(-.4,h+.14,-.1),(.4,h+.14,-.1),(.4,h+.14,.1),(-.4,h+.14,.1)],(255,70,70),1)
    for s in (-1,1):
        face([(s*.3,.5,-1.38),(s*.6,.5,-1.38),(s*.6,.68,-1.38),(s*.3,.68,-1.38)],(255,50,50),1)
        if not lo: face([(s*.3,.5,1.38),(s*.6,.5,1.38),(s*.6,.68,1.38),(s*.3,.68,1.38)],lamp,1)
        for z in (-.8,.8):
            R=[(math.cos(k*math.pi/3)*.31,math.sin(k*math.pi/3)*.31) for k in range(6)]; o=[(s*.72,.3+b,z+a) for a,b in R]; i=[(s*.4,.3+b,z+a) for a,b in R]; q=(s*.4,.3,z)
            face(o[:4],dark,0,q); face([o[3],o[4],o[5],o[0]],dark,0,q)
            if not lo:
                [face([o[k],o[k-1],i[k-1],i[k]],dark,0,q) for k in (0,1,2,3,4,5)]; face([(s*.73,.3+b*.45,z+a*.45) for a,b in (R[0],R[1],R[3],R[4])],(190,186,200),0,q)
    face([(-.66,.24,-1.3),(.66,.24,-1.3),(.66,.24,1.3),(-.66,.24,1.3)],dark)
    if not lo: face([(-.2,.36,-1.38),(.2,.36,-1.38),(.2,.48,-1.38),(-.2,.48,-1.38)],(240,228,200))
    return g
def coffin(): # the old six-cornered kind, standing; its lid looks to +z
    P=[(-.34,-1.25),(.34,-1.25),(.66,.55),(.4,1.25),(-.4,1.25),(-.66,.55)]; g=Shape(); wood=(120,66,58); n=len(P)
    for k in range(n): a,b=P[k],P[(k+1)%n]; g.add([np.array(q,float) for q in ((a[0],a[1],-.3),(b[0],b[1],-.3),(b[0],b[1],.1),(a[0],a[1],.1))],[((0,1,2,3),(84,44,48),None,None,0)]); g.add([np.array(q,float) for q in ((a[0],a[1],.1),(b[0],b[1],.1),(b[0]*.84,b[1]*.9,.2),(a[0]*.84,a[1]*.9,.2))],[((0,1,2,3),(170,100,76),None,None,0)])
    Q=[np.array((x*.84,y*.9,.2)) for x,y in P]; uv=[(.5+q[0]*.6,.5-q[1]*.4) for q in Q]; g.add(Q,[((0,1,2,5),(210,150,140),WOOD,[uv[k] for k in (0,1,2,5)],0),((5,2,3,4),(210,150,140),WOOD,[uv[k] for k in (5,2,3,4)],0)])
    for x0,y0,x1,y1 in ((-.06,-.6,.06,.85),(-.27,.35,.27,.47)): g.add([np.array(q,float) for q in ((x0,y0,.27),(x1,y0,.27),(x1,y1,.27),(x0,y1,.27))],[((0,1,2,3),(255,208,64),None,None,1)])
    return g
def mic():
    g=Shape(); g.put(tube([(0,-1.9,0),(0,-1.1,0),(0,-.3,0)],lambda t:.24+.14*t,2,6,(70,68,84)),tr()); g.put(ball(10,7,(235,235,245),0,1,0,GRID),tr(0,.6,0,1.2)); g.put(torus(1.2,.1,10,4,GOLD),tr(0,.55,0,1,math.pi/2)); return g
def lips(n=14): g=Shape(); g.put(torus(1.5,.24,n,5,(224,84,112),.62),tr()); g.put(plate(0,0,-.05,1.45,.86,(255,255,255),MOUTH),tr()); g.put(plate(0,0,-.1,1.45,.86,(110,30,48),MOUTH),tr(0,0,0,1,0,math.pi)); return g
def faceman(): # one of the six people who are the mountains
    c=(216,140,150); g=Shape(); g.put(ball(7,4,c,.03,2,2,0,0,.62),tr(0,0,0,(9.5,14,7))); g.put(ball(5,4,(226,150,158),.04),tr(0,4.2,6.6,(1.5,2.9,2.0)))
    for s in (-1,1):
        g.put(ball(6,3,(196,116,134),.03),tr(s*3.7,6.6,5.5,(2.1,1.1,1.1))); g.put(quad([(s*3.7-1.9,6.1,6.75),(s*3.7+1.9,6.1,6.75),(s*3.7+1.9,6.5,6.8),(s*3.7-1.9,6.5,6.8)],(60,20,40),None,None),tr()) if 0 else None
        P=[(s*2.0,6.3,6.9),(s*3.7,5.7,7.0),(s*5.4,6.4,6.4)]; P=P if s>0 else P[::-1]
        for a,b in zip(P,P[1:]): g.add([(a[0],a[1]-.22,a[2]),(b[0],b[1]-.22,b[2]),(b[0],b[1]+.22,b[2]),(a[0],a[1]+.22,a[2])],[((0,1,2,3),(70,24,44),None,None,1)])
        g.put(ball(5,3,(206,126,140),.05),tr(s*9.3,4.5,-.5,(1.1,2.5,1.5)))
    P=[(-2.8,-.2,7.1),(0,.6,7.5),(2.8,-.2,7.1)]
    for a,b in zip(P,P[1:]): g.add([(a[0],a[1]-.35,a[2]),(b[0],b[1]-.35,b[2]),(b[0],b[1]+.35,b[2]),(a[0],a[1]+.35,a[2])],[((0,1,2,3),(130,36,60),None,None,1)])
    return g
# ---- light, and the lists for the program: x and y turn round, corners go clockwise
def emit(name,s,scale,out,key=(.35,.75,.65),amb=.42,kk=.75,rim=(.35,.12,.22),cells=None):
    V=[p*scale for p in s.v]; mp={}; pts=[]; idx=[]
    for p in V:
        q=(round(-p[0]),round(-p[1]),round(p[2]))
        if q not in mp: mp[q]=len(pts); pts.append(q)
        idx.append(mp[q])
    N=[np.zeros(3) for _ in pts]; F=[]
    for f in s.f:
        i=[idx[k] for k in f[0]]; u=f[3]
        keep=[k for k in range(len(i)) if i[k] not in i[:k]]
        if len(keep)<3: continue
        i=[i[k] for k in keep]; u=[u[k] for k in keep] if u else None; p=[V[f[0][k]] for k in keep]; n=np.cross(p[1]-p[0],p[2]-p[0])+(np.cross(p[2]-p[0],p[3]-p[0]) if len(p)>3 else 0)
        for k in i: N[k]=N[k]+n
        F.append((i,f[1],f[2],u,f[4],n))
    N=[n/(np.linalg.norm(n) or 1) for n in N]; L=np.array(key)/np.linalg.norm(key)
    def col(k,c,cell,br,fn):
        n=N[k]; n=n if n@fn>.55*np.linalg.norm(fn) else fn/(np.linalg.norm(fn) or 1); l=1. if br else amb+kk*max(0,n@L); r=0 if br else max(0,-n[0]*.8-n[2]*.3+n[1]*.1); o=[]
        for q in range(3): v=c[q]*l+255*rim[q]*r*(.5 if cell is not None else .6); v=v/2 if cell is not None else v; o.append(max(0,min(255,int(v))))
        return o[0]|o[1]<<8|o[2]<<16
    parts=[]; todo=F[:]
    while todo: # at most 120 points in one part
        use={}; now=[]; rest=[]
        for f in todo:
            new=[k for k in dict.fromkeys(f[0]) if k not in use]
            if len(use)+len(new)<=120:
                for k in new: use[k]=len(use)
                now.append(f)
            else: rest.append(f)
        parts.append((use,now)); todo=rest
    T=[]
    for pn,(use,fs) in enumerate(parts):
        G=[[],[],[],[]]; ks=list(use)
        for i,c,cell,u,br,n in fs:
            cs=[col(k,c,cell,br,n) for k in i]; i=[use[k] for k in i]; o=[0,3,1,2] if len(i)==4 else [0,2,1]; i=[i[k] for k in o]; cs=[cs[k] for k in o]; w=[sum(v<<8*k for k,v in enumerate(i))]+cs
            if cell is not None:
                x0,y0,pal,tp=cells(cell); q=[min(255,x0+int(max(0,min(1,u[k][0]))*127))|min(255,y0+int(max(0,min(1,u[k][1]))*127))<<8 for k in o]; w+=[q[0]|pal<<16,q[1]|tp<<16,q[2]|(q[3]<<16 if len(q)>3 else 0)]
            G[(0 if len(i)==4 else 1)+(2 if cell is not None else 0)].append(w)
        vs=[pts[k] for k in ks]
        while len(vs)%3: vs.append(vs[-1])
        out.append(f"static const V3 {name}_v{pn}[]={{"+",".join("{%d,%d,%d,0}"%p for p in vs)+"};"); out.append(f"static const u32 {name}_f{pn}[]={{"+",".join(str(x) for g in G for w in g for x in w)+"};"); T.append("{%d,%d,%d,%d,%d,%s_v%d,%s_f%d}"%(len(vs),*(len(g) for g in G),name,pn,name,pn))
    rad=int(max(np.linalg.norm(p) for p in pts))+1; out.append(f"static const Part {name}_p[]={{"+",".join(T)+f"}}; static const Thing {name}={{{len(T)},{rad},{name}_p}};"); print(name,"points",len(pts),"faces",len(F),"parts",len(T),"reach",rad,file=sys.stderr)
def everything(cells):
    o=[]; e=lambda n,s,k,**q:emit(n,s,k,o,cells=cells,**q); a=FURS
    e('titlecat',head(2,0,a[0],1,.62),400); e('towercat',head(2,1,a[0],1,.5),400); e('towerfar',head(1,1,a[0],1,.5),400); e('kitten0',cat(a[0],1),100); e('kitten1',cat(a[1],2,.5,iris=0),100); e('kitten2',cat(a[2],3),100); e('kitten3',cat(a[3],4),100); e('kitten4',cat(a[4],5,.6),100); e('kitten5',cat(a[5],6),100); e('kitten6',cat(a[6],7),100)
    c=Shape(); c.put(head(1,0,a[1],2,.66),tr(-.15,1.7,.25,1,.5,0,.3)); b=cat(a[1],2,0,q=1,arms=[(.32,3.7,.5),(-.32,3.55,.5)]); n=len(head(1,0,a[1],2,.6).v); c.add(b.v,b.f[len(head(1,0,a[1],2,.6).f):]); e('comic',c,150)
    e('mike',mic(),150); e('mikemouth',lips(12),75); e('laughter',lips(14),130); g=Shape(); g.put(tube([(0,0,0),(.2,-.9,.3),(0,-2.0,0)],.15,4,4,SKIN),tr()); g.put(ball(5,3,SKIN,.02),tr(0,-2.05,.2,(.22,.13,.38))); e('shank',g,130)
    e('watcher',head(3,0,(150,98,50),1),100); e('watcherfan',head(3,.8,(172,112,58),1),100); e('watcherdark',head(3,0,(62,44,58),1),100,amb=.4,kk=.7,key=(0,.7,-.9),rim=(.25,.1,.45))
    e('bigguitar',guitar(1),330); e('axe',guitar(0),75)
    CARS=[((255,190,48),1.475,(-.85,.6),{}),((240,232,220),1.6,(-1.28,.95),dict(stripe=(224,40,60),bar=1,taper=.08)),((224,72,120),1.375,(-.8,.55),{}),((70,170,150),1.34,(-1.25,.9),dict(taper=.1)),((200,208,72),.98,(-.7,.4),dict(taper=.2)),((120,90,190),1.34,(-1.25,.9),dict(taper=.1))]
    for i,(c,h,cab,q) in enumerate(CARS): e(f'car{i}',car(c,h,0,cab,**q),160,kk=.8,amb=.5); e(f'car{i}lo',car(c,h,1,cab,**q),160,kk=.8,amb=.5)
    for n in ('skeleton','vampire','ghost','zombie'): e(n,kenney(n),330,amb=.5)
    t=Shape(); t.put(ball(12,5,(224,112,140),.02,2,1,1,0,.55),tr(0,0,0,(6,3.2,7))); e('tongue',t,100,amb=.45,kk=.6,key=(0,.5,-1)); e('coffin',coffin(),200); e('mountain',faceman(),100,amb=.62,kk=.5,key=(-.3,.6,.7))
    t=Shape(); t.put(box(-.75,.75,-.4,2.4,-.85,.85,(250,240,214),skip='d'),tr()); v=[lump(p,.03,2,1) for p in t.v]; t.v=v; e('tooth',t,100,amb=.55,kk=.55); e('gum',ball(5,4,GUM,.05,2,1,None,0,.6).put(Shape(),tr()),120)
    s=Shape(); s.put(box(-8.5,8.5,9.9,13.3,-.3,.3,(244,236,216),front=(SORRY,(255,255,255)),bright=1,skip='fb'),tr())
    for k in range(4): x0,x1=-8.5+k*4.25,-8.5+(k+1)*4.25; s.put(quad([(x0,9.9,.3),(x1,9.9,.3),(x1,13.3,.3),(x0,13.3,.3)],(255,255,255),SORRY,uv=((k/4,.5),((k+1)/4,.5),((k+1)/4,0),(k/4,0))),tr())
    e('sorry',s,100); g=Shape(); g.put(tube([(0,0,0),(1.2,-5,2.0),(0,-10.6,-.4)],.62,6,5,SKIN),tr()); g.put(ball(6,3,SKIN,.03),tr(0,-10.7,.8,(1,.55,1.9))); e('sorryleg',g,100)
    e('amp',box(-1,1,0,2.7,-.75,.75,(64,40,62),front=(SPEAK,(255,255,255)),skip='d'),100,amb=.7,kk=.5); e('stack',Shape().put(box(-1,1,0,2.7,-.75,.75,(64,40,62),front=(SPEAK,(235,215,235)),skip='d'),tr()),200,amb=.6)
    b=Shape() # the tape around the head
    for i in range(20):
        p,q=i*2*math.pi/20,(i+1)*2*math.pi/20; f=lambda w,y:(1.27*math.sin(w),y+.05*math.sin(w),1.05*math.cos(w)); b.add([f(p,-.11),f(q,-.11),f(q,.11),f(p,.11)],[((0,1,2,3),(255,255,255),TAPE,[(i%5/5,.25),((i%5+1)/5,.25),((i%5+1)/5,0),(i%5/5,0)],0)])
    e('tape',b,400,amb=.55,kk=.6); return "\n".join(o)
