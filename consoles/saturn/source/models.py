# models.py : the things in the scenes. All are our own, made here from balls, tubes and boxes after the Dreamcast version. y up, front to +z
import math,numpy as np,sys,os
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
def quad(p,c,cell,uv=((0,1),(1,1),(1,0),(0,0)),bright=1): return Shape().add(p,[((0,1,2,3),c,cell,list(uv) if uv else None,bright)])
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
# ---- light, and the lists for the program: y and z turn round, corners go clockwise
# the light of every scene as in the Dreamcast version: colour in the shade, colour in the light, where it comes from
FLIGHT=((.42,.26,.40),(1,.86,.72),(.42,.72,.55)); FAR=((.36,.24,.36),(.86,.6,.58),(.42,.72,.55)); RACE=((.44,.26,.36),(1,.9,.78),(.42,.76,.5)); CROWD=((.26,.2,.34),(1,.95,.82),(-.25,.8,.55)); SEATS=((.13,.07,.17),(.62,.42,.40),(-.25,.8,.55)); BATTLE=((.24,.13,.26),(1,.86,.78),(.2,.78,.6)); PIT=((.16,.08,.18),(.8,.5,.42),(.2,.78,.6)); TITLE=((.30,.14,.30),(1,.86,.68),(.34,.45,.82)); INSIDE=((.24,.08,.14),(1,.82,.72),(0,.3,.9))
def emit(name,s,scale,out,light=FLIGHT,haze=0,front=0,cells=None,sh=0,flat=0): # haze: how much of the far colour is in it. front: leave out what looks away and give the order from far to near (for one bucket)
    V=[p*scale for p in s.v]; mp={}; pts=[]; idx=[]
    for p in V:
        q=(round(p[0]),round(-p[1]),round(-p[2]))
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
    if front: F=sorted([f for f in F if f[5][2]>-front*np.linalg.norm(f[5])] if front>0 else [f for f in F if f[5][2]<-front*np.linalg.norm(f[5])],key=lambda f:(1 if front>0 else -1)*sum(pts[k][2] for k in f[0])/len(f[0]),reverse=False)
    N=[n/(np.linalg.norm(n) or 1) for n in N]; L=np.array(light[2])/np.linalg.norm(light[2])
    def col(k,c,cell,br,fn):
        n=N[k]; n=n if n@fn>.55*np.linalg.norm(fn) else fn/(np.linalg.norm(fn) or 1); l=1. if br==1 else max(0,min(1,.40+.58*(n@L))); o=[]
        for q in range(3): v=c[q]*(light[0][q]+(light[1][q]-light[0][q])*l); v=v+((200,112,88)[q]-v)*haze; v=v*.6 if cell is not None else v; o.append(max(0,min(255,int(v))))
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
        G=[[] for _ in range(8)]; ks=list(use)
        for i,c,cell,u,br,n in fs:
            cs=[col(k,c,cell,br,n) for k in i]; one=flat or br==2 or len(set(cs))==1
            if one and br!=1: l=max(0,min(1,.40+.58*(n@L)/(np.linalg.norm(n) or 1))); cs=[sum(max(0,min(255,int((lambda v:(v+((200,112,88)[q]-v)*haze)*(1 if cell is None else .6))(c[q]*(light[0][q]+(light[1][q]-light[0][q])*l)))))<<8*q for q in range(3))]*len(i)
            i=[use[k] for k in i]; o=[0,3,1,2] if len(i)==4 else [0,2,1]; i=[i[k] for k in o]; cs=[cs[k] for k in o]; w=[sum(v<<8*k for k,v in enumerate(i))]+(cs[:1] if one else cs)
            if cell is not None:
                x0,y0,pal,tp=cells(cell); q=[min(255,x0+int(max(0,min(1,u[k][0]))*127))|min(255,y0+int(max(0,min(1,u[k][1]))*127))<<8 for k in o]; w+=[q[0]|pal<<16,q[1]|tp<<16,q[2]|(q[3]<<16 if len(q)>3 else 0)]
            G[(0 if len(i)==4 else 1)+(2 if cell is not None else 0)+(4 if one else 0)].append(w)
        vs=[pts[k] for k in ks]
        while len(vs)%3: vs.append(vs[-1])
        out.append(f"static const V3 {name}_v{pn}[]={{"+",".join("{%d,%d,%d,0}"%p for p in vs)+"};"); out.append(f"static const u32 {name}_f{pn}[]={{"+",".join(str(x) for g in G for w in g for x in w)+"};"); T.append("{%d,%d,%d,%d,%d,%d,%d,%d,%d,%s_v%d,%s_f%d}"%(len(vs),*(len(g) for g in G),name,pn,name,pn))
    rad=int(max(np.linalg.norm(p) for p in pts))+1; out.append(f"static const Part {name}_p[]={{"+",".join(T)+f"}}; static const Thing {name}={{{len(T)},{sh},{rad>>sh},{name}_p}};"); print(name,"points",len(pts),"faces",len(F),"parts",len(T),"reach",rad,file=sys.stderr)
# ---- the things of the Dreamcast version (source/models/export.mjs there) with fewer corners. Same places, same sizes, same colours
C=dict(eye=(240,184,172),pink=(224,112,140),tooth=(234,223,190),dark=(58,20,32),mouth=(34,6,15),lip=(176,74,92),tongue=(216,90,120),gold=(255,208,64),flesh=(224,168,144),wine=(140,18,42),neck=(58,32,22),metal=(208,208,216),black=(34,30,40),gum=(176,58,84),bone=(240,228,200),wood=(150,96,54),velvet=(170,20,50),bile=(200,208,72),bruise=(100,60,130),white=(255,255,255),skin=(184,120,136))
furs=[tuple(min(255,int(v*1.22)) for v in c) for c in ((185,128,63),(138,132,148),(230,220,203),(92,76,90),(208,138,88),(168,154,128),(126,110,132))]
LEATHER=0
def teeth(g,oy,R,ry,z,n,s,arc,top): # only the front of each
    for i in range(n):
        a=(i-(n-1)/2)/n*arc; x=math.sin(a)*R; t=1 if top else -1; y=oy+t*math.cos(a)*ry-t*s*.5; k=1-.12*abs(i-(n-1)/2)/n; g.put(quad([(-.5,-.67,.3),(.5,-.67,.3),(.5,.67,.3),(-.5,.67,.3)],C['tooth'],None,None,0),tr(x,y,z-abs(a)*s*.3,(s*k,s*(1+.1*((i*7+3)%5-2)/2),s),0,0,-t*a*.7))
def eyes(g,s,x,y,z,r,lid,c,n,look=0,pit=0): # a glassy eye, the lid hangs over it, a bag below
    q=Shape()
    if n>3: # as in the Dreamcast version: a ball, half a ball above and half a ball below
        k=8 if n>6 else 6; v=[(0,0,1.03)]; f=[]
        for a,zz in ((.62,.80),(1.0,.05)): v+=[(a*math.sin(i*2*math.pi/k),a*math.cos(i*2*math.pi/k),zz) for i in range(k)]
        uv=lambda i:(.5+v[i][0]*.72,.5-v[i][1]*.72)
        for i in range(k):
            j=(i+1)%k; f.append(((0,1+j,1+i),(255,255,255),EYE,[uv(0),uv(1+j),uv(1+i)],0)); f.append(((1+i,1+j,1+k+j,1+k+i),(255,255,255),EYE,[uv(1+i),uv(1+j),uv(1+k+j),uv(1+k+i)],0))
        q.add(v,f); q.v=[p*r for p in q.v]; e=Shape(); e.put(q,tr(0,0,0,1,pit*.6,0,0)); D,M_=(10,3) if n>6 else (7,2)
        e.put(ball(D,M_,c,0,1,0,FUR,0,lid/2),tr(0,0,0,1.2*r,.55)); e.put(ball(D,M_,c,0,1,0,FUR,0,.55/2),tr(0,0,0,1.19*r,math.pi-.55)); g.put(dull(e) if n<=6 else e,tr(x,y,.72,1,0,s*.12)); return
    q.put(plate(look*.5,-.02-pit*.3,.0,.31,.27,(190,165,160),EYE),tr()); xs=[-1+2*i/n for i in range(n+1)]; k=lambda t:math.sqrt(max(0,1-t*t)); edge=.30*(1.02-lid*1.12)
    def shell(rows):
        for (a,za),(b,zb) in zip(rows,rows[1:]):
            for p,w in zip(xs,xs[1:]): q.add([(p*.36,a(p),za(p)),(w*.36,a(w),za(w)),(w*.36,b(w),zb(w)),(p*.36,b(p),zb(p))],[((0,1,2,3),c,FUR,[((p+1)/4+.1,.9),((w+1)/4+.1,.9),((w+1)/4+.1,.6),((p+1)/4+.1,.6)],0)])
    up=lambda t:edge*k(t)-.04; mid=lambda t:up(t)*.35+.25*k(t)-.02
    if n>3: shell([(up,lambda t:.05+.12*k(t)),(mid,lambda t:.05+.09*k(t)),(lambda t:.42*k(t)-.04,lambda t:-.15)])
    else: shell([(up,lambda t:.05+.12*k(t)),(lambda t:.42*k(t)-.04,lambda t:-.08)])
    shell([(lambda t:-.05-.34*k(t),lambda t:-.05),(lambda t:-.05-.125*k(t),lambda t:.05+.09*k(t))])
    if n>3:
        for p,w in zip(xs,xs[1:]): q.add([(p*.35,up(p)-.025,.06+.12*k(p)),(w*.35,up(w)-.025,.06+.12*k(w)),(w*.36,up(w)+.012,.07+.12*k(w)),(p*.36,up(p)+.012,.07+.12*k(p))],[((0,1,2,3),(52,16,34),None,None,1)])
    g.put(dull(q),tr(x,y,z,r/.29,0,s*.12*1.4))
HQ={'title':dict(m=(14,9),ear=6,muz=(9,6),chin=(8,5),eye=9,mouth=8),'near':dict(m=(9,5),ear=4,muz=(6,3),chin=(5,3),eye=4,lip=(11,3),teeth=7),'mid':dict(m=(8,5),ear=3,muz=(5,3),chin=(5,3),eye=2,lip=(8,3),teeth=5),'far':dict(m=(8,5),ear=3,muz=(5,3),chin=(5,3),eye=3,lip=(8,3),teeth=0,mouth=4),'small':dict(m=(6,4),ear=3,muz=(4,2),chin=(5,2),eye=2,lip=(8,3),teeth=0,mouth=4)}
def dull(s): s.f=[f[:4]+(f[4] or 2,) for f in s.f]; return s # one light for each face: cheaper
def dchead(q,c,opened=0,lid=.8,seed=0,pit=0):
    o=HQ[q]; g=Shape(); g.put(ball(*o['m'],c,.022,2,seed,FUR),tr(0,0,0,(1.12,.96,.92)))
    for s in (-1,1):
        g.put(dull(cone(o['ear'],.85,c,None,FUR)),tr(s*(.68-.425*.34),.98-.41,-.05,(.42,1,.42),0,0,-s*.34)); g.put(quad([(-.25,0,.0),(.25,0,.0),(-s*.05+.02,.6,-.02),(-s*.05-.02,.6,-.02)],C['pink'],None,None,0),tr(s*(.67-.3*.34),.98-.38,.41,1,-.35,0,-s*.34))
        eyes(g,s,s*.43,.22,.92,.29,lid+(.03 if s<0 else 0),c,o['eye'],0,pit); g.put(ball(*o['muz'],c,.03,3,seed+s*2,FUR),tr(s*.27,-.28-opened*.05,.84,(.36,.26,.26)))
    g.put(dull(ball(*((4,2) if q=='small' else (5,3)),C['pink'],.02)),tr(0,-.1,1.06,(.13,.09,.1))); g.put(ball(*o['chin'],c,.03,3,seed+4,FUR),tr(0,-.62-opened*.75,.48,(.55,.3,.42)))
    if opened:
        y,ry,rx=-.52-opened*.3,.2+opened*.42,.34+opened*.2; n,k=o['lip']; v=[(math.sin(i*2*math.pi/n)*rx,y+math.cos(i*2*math.pi/n)*ry,1.14) for i in range(n)]; g.add(v,[((0,min(i+2,n-1),min(i+1,n-1),i) if i+2<n else (0,i+1,i),C['mouth'],None,None,1) for i in range(1,n-1,2)]); g.put(dull(torus(1,.13,n,k,C['lip'])),tr(0,y,1.17,(rx,ry,.8)))
        if o['teeth']: teeth(g,y,rx*.86,ry*.92,1.2,o['teeth'],.12*8/o['teeth'],2.3,1); teeth(g,y,rx*.8,ry*.9,1.2,o['teeth'],.1*8/o['teeth'],2.1,0)
    else:
        n=o.get('mouth',6); P=spline([(-.36,-.5,.95),(-.18,-.59,1.05),(0,-.5,1.1),(.18,-.59,1.05),(.36,-.5,.95)],n); P=[p+np.array([0,0,.03]) for p in P]; w=.03
        for a,b in zip(P,P[1:]): g.add([(a[0],a[1]-w,a[2]),(b[0],b[1]-w,b[2]),(b[0],b[1]+w,b[2]),(a[0],a[1]+w,a[2])],[((0,1,2,3),C['dark'],None,None,1)])
    return g
def dccat(q,c,opened,lid,seed,arms,legs,hr=None,hp=(0,1.9,0),pit=0,big=0):
    g=Shape(); h=dchead(q,c,opened,lid,seed,pit); H=tr(hp[0],hp[1],hp[2],1,*(hr or (0,0,0))); g.put(h,H); g.put(ball(*((8,6) if big else (6,3)),c,.05,2,3,FUR),tr(0,.35,-.1,(.72,1.0,.62)))
    for i,a in enumerate(arms): s=-1 if i else 1; g.put(tube([(s*.5,.85,0),((s*.5+a[0])/2+s*.25,(.85+a[1])/2-.15,a[2]/2),a],.13,5 if big else 2,5 if big else 3,c,FUR),tr()); big and g.put(ball(5 if big else 4,3 if big else 2,C['flesh'],.03),tr(a[0],a[1]+.05,a[2],(.2,.24,.16)))
    for l in legs: g.put(tube([(l[0]*.8,-.2,0),(l[0]*1.15,(-.2+l[1])/2,.18),l],.18,4 if big else 2,5 if big else 3,c,FUR),tr()); big and g.put(ball(5 if big else 4,3 if big else 2,C['flesh'],.03),tr(l[0],l[1],l[2]+.12,(.2,.12,.32)))
    g.put(tube([(0,-.3,-.5),(.7,-.5,-1.1),(1.3,.2,-1.2),(1.5,1.0,-.8)],.09,6 if big else 3,3,c,FUR),tr()); return g
def dcguitar(d):
    g=Shape(); P=[(0,-1.1),(.55,-1.45),(1.05,-1.7),(.7,-.7),(.62,-.1),(1.0,.75),(.3,.3),(-.3,.3),(-.85,.65),(-.62,-.15),(-.75,-.8),(-1.15,-1.8),(-.5,-1.4)]; side=(90,10,26)
    if not d: P=[(0,-1.1),(1.05,-1.7),(.62,-.1),(1.0,.75),(0,.3),(-.85,.65),(-.62,-.15),(-1.15,-1.8)]
    g.put(slab(P,-.1,.1,C['wine'],side),tr()); g.put(slab([(-.24,3.5),(.24,3.5),(.5,4.35),(0,4.85),(-.38,4.45)],0,.12,C['wine'],side),tr())
    for k in range(2 if d else 1): y0,y1=(-.9,3.5) if not d else (-1+k*2.25,1.25+k*2.25); g.put(quad([(-.24,y0,.17),(.24,y0,.17),(.24,y1,.17),(-.24,y1,.17)],(255,255,255),FRET,bright=0),tr())
    if d:
        for y in (-.15,-.75): g.put(plate(0,y,.19,.3,.1,C['black'],None,uv=None,bright=0),tr())
        g.put(plate(0,-1.05,.2,.3,.05,C['metal'],None,uv=None,bright=0),tr())
        for i in range(7): s=-1 if i<4 else 1; g.put(plate((-.34 if i<4 else .42)-(.05 if i<4 else -.05),3.65+(i%4)*.2,.14,.12,.03,C['metal'],None,uv=None,bright=0),tr())
    return g
def person_(i): # one of the six people who are the mountains; only the front
    f=Shape(); c=C['flesh']; f.put(ball(8,5,c,.03,2,i),tr(0,5,0,(9.5,12+i%3*2,7))); f.put(ball(4,3,c,.04,2,i),tr(0,6.5,7,(1.7,3.2,2.3)))
    def line(P,w,col):
        for a,b in zip(P,P[1:]): f.add([(a[0],a[1]-w,a[2]),(b[0],b[1]-w,b[2]),(b[0],b[1]+w,b[2]),(a[0],a[1]+w,a[2])],[((0,1,2,3),col,None,None,1)])
    for s in (-1,1):
        f.put(ball(4,2,c,.03),tr(s*3.9,8.6,5.7,(2.2,1.2,1.2))); f.put(ball(4,2,c,.05),tr(s*9.4,6,-1,(1.2,2.6,1.6)))
        for P in ([(s*2.2,8.2,7.6),(s*3.9,7.7,7.7),(s*5.6,8.3,6.8)],[(s*2,10.8,7.1),(s*4,11.6,6.9),(s*6,10.6,6.0)]): line(P if s>0 else P[::-1],.3,(90,40,50))
    line([(-3,.6,7.3),(0,1.5,8.0),(3,.5,7.3)],.45,C['lip']); return f
def truck(k,near): # the trucks of Kenney's racing kit, drawn again from flat pieces: 0 yellow, 1 green, 2 red with an open bed. We see them from behind, the front is -z
    col=((255,200,64),(58,158,100),(255,116,62))[k]; dk=tuple(int(v*.72) for v in col); g=Shape(); grey=(212,196,212); glass=(66,58,84); tyre=(52,46,54); plank=(250,138,86); lamp=(236,84,52)
    def b(x0,x1,y0,y1,z0,z1,c,skip=''): g.put(box(x0,x1,y0,y1,z0,z1,c,skip=skip),tr())
    # z here: towards the viewer. The rear bumper is at +1.4
    b(-.68,.68,.45,.78,-1.35,1.28,col,'d'); b(-.78,.78,.42,.62,1.28,1.46,grey,'b'+('' if near else 'lr')); b(-.6,.6,.78,1.42,-.75,.1,col,'d')
    if near: g.put(plate(0,1.14,.11,.5,.2,glass,None,uv=None,bright=0),tr()); [g.put(quad([(s*.61,.9,-.65),(s*.61,.9,0),(s*.61,1.32,-.08),(s*.61,1.32,-.55)][::-s],glass,None,None,0),tr()) for s in (-1,1)]
    if k==2:
        g.put(quad([(-.6,.79,1.2),(.6,.79,1.2),(.6,.79,.1),(-.6,.79,.1)],plank,None,None,0),tr())
        for s in (-1,1):
            b(s*.66-.06,s*.66+.06,.78,1.16,1.1,1.26,plank,'d'+('' if near else 'b')); b(s*.66-.05,s*.66+.05,.94,1.1,.15,1.12,plank,'fb'+('' if near else 'd'))
            if near: b(s*.66-.06,s*.66+.06,.78,1.16,.2,.36,plank,'db')
    else:
        b(-.68,.68,.78,1.1,.1,1.26,col,'db')
        for s in (-1,1): g.put(plate(s*.46,.94,1.275,.14,.13,lamp,None,uv=None,bright=1),tr())
        for s in (-1,1): b(s*.56-.06,s*.56+.06,1.1,1.6,.1,.24,grey,'d'+('' if near else 'b'))
        b(-.62,.62,1.5,1.62,.1,.24,grey,'b')
        if k==1:
            for s in (-1,1): b(s*.26-.12,s*.26+.12,1.62,1.74,-.5,.75,plank,'b'+('d' if not near else ''))
    for s in (-1,1):
        for z in (-.857,.657):
            if not near: b(s*.55-.15,s*.55+.15,.02,.58,z-.26,z+.26,tyre,'dt'+('b' if z<0 else 'b')+('r' if s<0 else 'l')); continue
            R=[(math.cos(j*math.pi/4)*.3,math.sin(j*math.pi/4)*.3) for j in range(8)]; o=[(s*.7,.3+q,z+p) for p,q in R]; i=[(s*.4,.3+q,z+p) for p,q in R]
            w=Shape().add(o+i,[((0,1,2,3),tyre,None,None,0),((3,4,5,6),tyre,None,None,0),((0,3,6,7),tyre,None,None,0)]+[((j,(j+1)%8,(j+1)%8+8,j+8),tyre,None,None,0) for j in (7,0,1,6,5)])
            if s<0: # looks to the left: turn the corners round
                w.f=[(q[0],)+q[1:] for q in w.f]; w.f=[(q[0] if n<3 else q[0][::-1],)+q[1:] for n,q in enumerate(w.f)]
            else: w.f=[(q[0][::-1] if n<3 else q[0],)+q[1:] for n,q in enumerate(w.f)]
            g.put(w,tr())
    return g
def limb(P,r,n,k,c): # r: at the start, in the middle, at the end
    return tube(P,lambda t:r[0]+(r[1]-r[0])*t*2 if t<.5 else r[1]+(r[2]-r[1])*(t*2-1),n,k,c)
SH=(C['bone'],C['velvet'],C['black'],C['bruise']); FA=(C['bone'],C['skin'],C['white'],C['bile'])
def body(i): # one of the band, without the head
    g=Shape(); s1=SH[i]; g.put(ball(6,4,s1,0),tr(0,1.9,0,(.36,.62,.24)))
    for s in (-1,1):
        g.put(limb([(s*.17,1.45,0),(s*.42,.75,.16),(s*.34,.08,0)],(.17,.14,.11),2,4,C['black']),tr()); g.put(ball(4,3,C['dark'],0),tr(s*.36,.1,.12,(.13,.1,.3)))
    A=[[(.34,2.28,0),(.72,1.7,.1),(.16,1.45,.42)],[(-.34,2.28,0),(-.85,1.75,.15),(-.95,2.0,.5)]]
    for P in A:
        Q=spline(P,4); g.put(tube(Q[:3],.13,2,3,s1),tr()); g.put(tube(Q[2:],.1,2,3,FA[i]),tr()); g.put(ball(4,2,FA[i],0),tr(*P[2],(.12,.12,.12)))
    if i!=2: g.put(dcguitar(0),tr(.05,1.35,.42,.55,0,0,.18*2*math.pi))
    return g
def bandhead(i):
    g=Shape(); hair=(255,190,52) if i==1 else C['dark']; f=FA[i]; g.put(ball(7,5,f,0),tr(0,.38,0,(.38,.46,.36)))
    for s in (-1,1):
        g.put(plate(s*.15,.44,.36,.1,.1,C['eye'],None,uv=None,bright=0),tr(0,0,0,1)); g.put(plate(s*.13,.43,.385,.05,.055,(10,6,12),None,uv=None,bright=1),tr())
        g.put(limb([(s*.16,.78,0),(s*.44,.4,-.1),(s*.42,-.45,-.12)],(.17,.17,.06),3,3,hair),tr())
    g.put(limb([(0,.84,.1),(0,.6,-.36),(0,-.4,-.35)],(.24,.28,.1),3,4,hair),tr()); g.put(plate(0,.16,.38,.13,.045,C['mouth'],None,uv=None,bright=1),tr()); return g
def flatbox(x0,y0,z0,x1,y1,z1,c,skip='bd'): return box(x0,x1,y0,y1,-z1,-z0,c,skip=skip) # corners as in scenes.h of the Dreamcast version
def everything(cells):
    out=[]; global CUT
    def e(name,s,sh,light,cut=None,scale=None,haze=0,flat=0):
        if cut is not None: # these never turn round: leave out what nobody sees
            f=[]
            for q in s.f:
                p=[s.v[k] for k in q[0]]; n=np.cross(p[1]-p[0],p[2]-p[0])+(np.cross(p[2]-p[0],p[3]-p[0]) if len(p)>3 else 0); l=np.linalg.norm(n)
                if l<1e-9 or n[2]/l>-cut: f.append(q)
            s.f=f; use=sorted({k for q in f for k in q[0]}); mp={k:i for i,k in enumerate(use)}; s.v=[s.v[k] for k in use]; s.f=[(tuple(mp[k] for k in q[0]),)+tuple(q[1:]) for q in f]
        emit(name,s,scale or 80<<sh,out,light,haze,0,cells,sh,flat)
    t=dchead('title',tuple(int(v*.9) for v in furs[0]),0,.56,1); r=Shape(); n=28
    for i in range(n):
        a,b=[(.5+(i+k)/n/2)*2*math.pi for k in (0,1)]; P=[]
        for w in (a,b): x,z,y=math.cos(w)*1.21,-math.sin(w)*1.13,.58+math.cos(w)*.05; P.append((x,y,z))
        A,B=P; r.add([(A[0],A[1]-.09,A[2]),(B[0],B[1]-.09,B[2]),(B[0],B[1]+.09,B[2]),(A[0],A[1]+.09,A[2])],[((0,1,2,3),(255,250,235),TAPE,[(i%2/2,1),(i%2/2+.49,1),(i%2/2+.49,0),(i%2/2,0)],1 if .32<i/n<.7 else 0)])
    t.put(r,tr()); e('titlehead',t,0,TITLE,.35,400)
    for i in range(7):
        e(f'chain_near{i}',dchead('near',furs[i],1,.66,1,-.2),2,FLIGHT,.3); e(f'chain_mid{i}',dchead('mid',furs[i],1,.66,2,-.2),2,FLIGHT,.3); e(f'chain_far{i}',dchead('small',furs[i],1,.66,2,-.2),2,FLIGHT,.3,flat=1)
    for i in range(3): e(f'person{i}',person_(i),0,FAR,.05,None,.55)
    for k in range(3): e(f'truck{k}',truck(k,1),2,RACE,.5,flat=1); e(f'truckfar{k}',truck(k,0),2,RACE,.2,flat=1)
    e('comedian',dccat('mid',furs[1],0,1.35,2,[(.32,3.75,.5),(-.32,3.6,.5)],[(.3,-1.6,.1),(-.3,-1.6,.1)],(.55,0,.32),(-.15,1.75,.25),.25,1),2,CROWD,.3)
    g=Shape(); g.put(limb([(0,-1.9,0),(0,-1.1,0),(0,-.3,0)],(.36,.3,.24),2,7,C['black']),tr()); g.put(ball(12,8,(255,255,255),0,1,0,GRID),tr(0,.6,0,1.2)); g.put(torus(1.24,.13,14,4,(255,220,90)),tr(0,.55,0,1,math.pi/2)); e('mic',g,2,CROWD,.3)
    g=Shape(); n=10; v=[(math.sin(i*2*math.pi/n)*.62,-.08+math.cos(i*2*math.pi/n)*.32,1.12) for i in range(n)]; g.add(v,[((0,i+2,i+1,i) if i+2<n else (0,i+1,i),C['mouth'],None,None,1) for i in range(1,n-1,2)]); g.put(torus(1,.17,n,4,C['lip']),tr(0,-.08,1.12,(.62,.32,.6))); teeth(g,0,.5,.27,1.15,6,.15,2.2,1); g.put(ball(5,2,C['tongue'],0),tr(0,-.25,1.14,(.32,.1,.1))); e('micmouth',g,2,CROWD,.2)
    g=Shape(); n=14; v=[(math.sin(i*2*math.pi/n)*1.45,2.4+math.cos(i*2*math.pi/n)*.85,.2) for i in range(n)]; g.add(v,[((0,i+2,i+1,i) if i+2<n else (0,i+1,i),C['mouth'],None,None,1) for i in range(1,n-1,2)]); g.put(torus(1,.2,n,5,C['lip']),tr(0,2.4,.1,(1.5,.9,.9))); teeth(g,2.4,1.25,.8,.2,9,.27,2.5,1); teeth(g,2.4,1.15,.78,.2,9,.22,2.3,0); g.put(tube([(1.5,2.3,0),(2.1,1.8,.5),(1.7,1.4,1)],.1,5,4,C['flesh']),tr()); g.put(box(1.25,1.95,1.47,1.83,1.08,1.12,C['gold'],skip='b'),tr()); e('laughter',g,2,CROWD,.4)
    g=Shape(); g.put(tube([(0,0,0),(.25,-1,.35),(0,-2.3,0)],.13,5,5,C['flesh']),tr()); g.put(ball(5,3,C['flesh'],0),tr(0,-2.35,.2,(.2,.12,.36))); e('leg',g,2,CROWD)
    for i in range(7): e(f'kitten{i}',dccat('small',furs[i],.5 if i%3==1 else 0,1.0,i,[(.9,.4,.5),(-.9,.4,.5)],[(.4,-.9,.5),(-.4,-.9,.5)]),2,BATTLE,.45,flat=1)
    for i in range(4): e(f'band{i}',body(i),2,BATTLE,.35,flat=1); e(f'bandhead{i}',bandhead(i),2,BATTLE,flat=1)
    e('bigguitar',dcguitar(1),2,BATTLE,.2,flat=1)
    g=flatbox(-2.2,0,-.8,2.2,.9,.8,C['wood']); g.put(flatbox(-2.0,.9,-.65,2.0,.95,.65,C['velvet']),tr()); e('coffin',g,1,BATTLE); e('coffinlid',flatbox(-2.2,0,-.1,2.2,.12,1.6,C['wood'],''),1,BATTLE)
    for i in range(2):
        g=Shape(); g.put(box(-.75,.75,-1.7,1.7,-.6,.6,C['tooth'],skip='tb'),tr()); 
        for q in g.v: q[:]=lump(q,.025,1.5,i*2)
        g.put(ball(8,6,C['gum'],.04,2,i),tr(0,2.2,-.45,(1.2,1.5,1.1))); e(f'wide{i}',g,1,INSIDE)
    return "\n".join(out)
