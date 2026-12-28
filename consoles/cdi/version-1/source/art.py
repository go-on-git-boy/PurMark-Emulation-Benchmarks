"""art.py: every picture of the engine benchmarks is made here, by formula. Needs numpy.
Models are lists of simple solids; pic() draws them from any side, mesh() makes corners and triangles of them."""
import os,pickle,hashlib
import numpy as np
from math import sin,cos,pi
R=np.random.RandomState
# ---- turning
def rot(ax,ay,az):
    cx,sx,cy,sy,cz,sz=cos(ax),sin(ax),cos(ay),sin(ay),cos(az),sin(az)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
I3=np.eye(3)
# a solid: (kind 'e' egg or 'b' box, middle, half sizes, turning, colour, shine). x forward, y left, z up
def egg(c,s,col,r=I3,g=0.): return ('e',np.array(c,float),np.array(s,float),r,np.array(col,float),g)
def box(c,s,col,r=I3,g=0.): return ('b',np.array(c,float),np.array(s,float),r,np.array(col,float),g)
def limb(a,b,w,col,kind='e'):
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); z=d/l; h=np.array([0,1,0.]); x=np.cross(h,z); x/=np.linalg.norm(x)+1e-9; y=np.cross(z,x)
    return (kind,(a+b)/2,np.array([w,w,l/2+(w*.6 if kind=='e' else 0)]),np.stack([x,y,z],1),np.array(col,float),0.)
def moved(m,r=I3,t=(0,0,0),s=1.): return [(k,r@c*s+np.array(t,float),z*s,r@q,col,g) for k,c,z,q,col,g in m]
# ---- models, about 56 high, standing on z=0
SKIN={'red':((210,60,50),(120,30,34)),'green':((70,170,80),(30,90,56)),'blue':((70,110,220),(36,50,130)),'gold':((230,170,60),(140,84,30)),'violet':((160,80,200),(84,40,120))}
def walker(ph=0.,col='red',arm=0.,fall=0.,horn=1):
    """a figure on two legs. ph 0..1 walk, arm 0..1 raised to shoot, fall 0..1 falling over"""
    a,b=SKIN[col]; w=2*pi*ph; m=[]
    for s in(-1,1):
        q=sin(w)*s; hip=np.array([0,s*6,24.]); knee=hip+np.array([6*q+2,s*1,-11+abs(q)*1.5]); foot=knee+np.array([-6*max(0,-q)-1+3*q,0,-11+4*max(0,-q)])
        m+=[limb(hip,knee,4.6,b),limb(knee,foot,3.8,b),egg(foot+[3,0,-.5],(6,3.6,2.6),(60,56,64))]
        sh=np.array([0,s*12,42.]); el=sh+np.array([-5*q*(1-arm)+6*arm,s*3*(1-arm),-10+6*arm]); ha=el+np.array([7+3*arm,-s*3*arm,-3+6*arm])
        m+=[egg(sh,(5.4,5,5.4),a,g=.3),limb(sh,el,3.4,a),limb(el,ha,3.,b),egg(ha,(3.2,3.2,3.2),(226,200,170))]
    if arm>.3: m+=[box((20,0,42),(9,2,2.2),(90,96,110),g=.5)]
    m+=[egg((0,0,34),(8,10.5,12),a,g=.2),egg((1,0,27),(7,9,6),b),box((5.5,0,37),(3,5,5),(200,204,214),g=.6),egg((2,0,52),(7,7,7.4),(226,196,160)),egg((0,0,55.5),(7.6,7.8,5.6),a,g=.5)]
    for s in(-1,1): m+=[egg((8.2,s*2.8,52.5),(1.3,1.6,1.8),(250,250,240)),egg((9.2,s*2.8,52.3),(.7,.8,.9),(16,16,24))]
    if horn:
        for s in(-1,1): m+=[limb((0,s*6,58),(-1,s*10,65),1.7,(240,230,200))]
    if fall: m=moved(m,rot(0,-fall*pi/2*.97,0),(0,0,6*fall))
    return m
def beast(ph=0.,col='green',bite=0.,fall=0.):
    a,b=SKIN[col]; w=2*pi*ph; m=[egg((0,0,20),(19,10,10),a,g=.2),egg((-12,0,20),(10,9,9),b)]
    for i,(x,s) in enumerate([(11,-1),(11,1),(-12,-1),(-12,1)]):
        q=sin(w+pi*((i+(i>>1))&1)); m+=[limb((x,s*7,17),(x+4*q,s*9,9),4,b),limb((x+4*q,s*9,9),(x+8*q,s*9,2+3*max(0,-q)),3,a)]
    m+=[egg((21,0,28),(9,7.5,7.5),a,g=.2),egg((28,0,28+bite*2),(6,5,3),b),egg((27,0,24-bite*4),(6,4,2),(180,40,50))]
    for s in(-1,1): m+=[egg((27,s*4,32),(1.8,1.8,2.2),(255,240,120)),limb((18,s*4,34),(14,s*7,43),1.8,(240,230,200))]
    m+=[limb((-19,0,24),(-30,3*sin(w),33),2.4,b)]
    if fall: m=moved(m,rot(fall*pi/2,0,0),(0,0,9*fall))
    return m
def ship(col='blue',fire=0.):
    a,b=SKIN[col]; m=[egg((4,0,0),(30,6.5,5.5),(196,202,214),g=.7),egg((10,0,4),(9,4,4),(70,190,240),g=1.),egg((29,0,0),(7,3.6,3.2),a,g=.5)]
    for s in(-1,1): m+=[box((-6,s*14,-1),(9,10,1.2),a,rot(0,0,-s*.5),g=.4),box((-14,s*24,1),(9,1.4,4),b,g=.3),egg((-18,s*7,0),(9,3.6,3.6),(110,116,130),g=.5),egg((-27-3*fire,s*7,0),(5+5*fire,2.8,2.8),(255,190,70))]
    return m+[box((-18,0,8),(7,1.1,7),b,rot(0,.4,0),g=.3)]
def saucer(ph=0.,col='violet'):
    a,b=SKIN[col]; m=[egg((0,0,0),(26,26,6),(180,186,200),g=.7),egg((0,0,6),(12,12,10),(110,230,220),g=1.),egg((0,0,-3),(16,16,5),a,g=.4)]
    for i in range(8):
        q=2*pi*(i/8+ph/8); m+=[egg((23*cos(q),23*sin(q),1.5),(2.6,2.6,2.6),(255,230,90) if i&1 else (255,110,90))]
    return m
def car(col='red',ph=0.):
    a,b=SKIN[col]; m=[box((0,0,11),(32,14,5),a,g=.6),box((-4,0,19),(15,12,5.5),(70,110,150),g=1.),box((-5,0,25),(13,11.5,1.2),a,g=.6),box((30,0,9),(4,14.4,3),(190,194,204),g=.5),box((-31,0,9),(3,14.4,3),(190,194,204),g=.5),box((-29,0,19),(3,14,1),b)]
    for x in(-19,20):
        for s in(-1,1): m+=[egg((x,s*14,7),(7.4,3,7.4),(34,34,40)),egg((x,s*16.4,7),(3.4,1.2,3.4),(210,214,220),g=.6)]
    for s in(-1,1): m+=[egg((32.4,s*9,12.5),(2,3,2),(255,250,190)),egg((-32.4,s*9,12.5),(1.6,3,2),(255,60,50))]
    return m
def tree(k=0):
    r=R(k+5); m=[limb((0,0,0),(1,1,44),4.4,(116,78,44))]; g=[(56,140,60),(200,130,50),(90,160,60)][k%3]
    for i in range(13): q=r.rand()*6.28; h=r.rand(); m+=[egg((cos(q)*17*(1-h*.5),sin(q)*17*(1-h*.5),46+h*34),(13-4*h,13-4*h,11-3*h),np.array(g)*(.75+.45*r.rand()))]
    return m
def robot(ph=0.,arm=0.):
    q=sin(2*pi*ph); m=[box((0,0,40),(11,15,12),(150,158,172),g=.6),box((10,0,42),(2,9,6),(60,70,90),g=.8),egg((12.4,0,42),(1.6,5,2.4),(255,70,50)),box((0,0,56),(8,8,5),(110,118,134),g=.6),egg((8,0,57),(1.4,5,1.6),(255,220,80)),limb((0,0,60),(0,0,70),1,(200,200,210),'b')]
    for s in(-1,1): m+=[box((3*q*s,s*8,20),(5,4.6,9),(104,112,128),g=.4),box((6*q*s+3,s*8,5+2*max(0,q*s)),(10,6,5),(80,86,100),g=.4),box((8,s*20,40),(14,4,5),(180,120,50),g=.5),egg((23+4*arm,s*20,40),(3+5*arm,3+3*arm,3+3*arm),(255,200,90) if arm else (40,40,46))]
    return m
def crystal(col=(120,230,255)): return [limb((0,0,2),(0,0,24),6,col,'b'),limb((3,-7,1),(8,-12,15),3.4,col,'b'),limb((-3,7,1),(-7,12,17),3.8,col,'b'),egg((0,0,2),(13,13,3),(110,104,120))]
def drum(): return [limb((0,0,0),(0,0,32),11,(150,56,44),'b'),box((0,0,10),(11.8,11.8,1.5),(210,200,70)),box((0,0,24),(11.8,11.8,1.5),(210,200,70)),egg((0,0,32),(8,8,2),(60,50,50))]
def lamp(): return [limb((0,0,0),(0,0,52),2.2,(110,112,124),'b'),egg((0,0,2),(8,8,3),(90,92,104)),egg((0,0,56),(7,7,7),(255,240,170))]
# ---- drawing a model: straight view, light from upper left. out: rgb 0..255, mask
LIGHT=np.array([.45,.42,.79]); LIGHT/=np.linalg.norm(LIGHT)
def pic(*a,**k):
    """keeps finished pictures in the folder ARTCACHE, if there is one"""
    d=os.environ.get('ARTCACHE')
    if not d: return draw(*a,**k)
    f=d+'/'+hashlib.md5(pickle.dumps((a,k))).hexdigest()
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    r=draw(*a,**k); os.makedirs(d,exist_ok=True); pickle.dump((r[0].astype(np.float32),r[1]),open(f,'wb')); return r
def draw(m,w,h,yaw=0.,scale=1.,foot=None,pitch=0.,aa=2,light=True):
    """yaw 0: it looks at you. foot: picture row of z=0 (default the last)"""
    W,H=w*aa,h*aa; foot=h if foot is None else foot
    X=((np.arange(W)+.5)/aa-w/2)/scale; Z=(foot-(np.arange(H)+.5)/aa)/scale; X,Z=np.meshgrid(X,Z)
    q=rot(0,pitch,0)@rot(0,0,yaw); o=np.stack([np.full(X.shape,400.),X,Z],-1); d=np.array([-1.,0,0])
    best=np.full(X.shape,1e9); rgb=np.zeros(X.shape+(3,)); L=LIGHT
    for k,c,s,r,col,g in m:
        A=q@r; qc=q@c; ry=np.sqrt(((A[1]*s)**2).sum())*(1 if k=='e' else 1.8)+1/scale; rz=np.sqrt(((A[2]*s)**2).sum())*(1 if k=='e' else 1.8)+1/scale
        x0=int(max(0,((qc[1]-ry)*scale+w/2)*aa)); x1=int(min(W,((qc[1]+ry)*scale+w/2)*aa+2)); y0=int(max(0,(foot-(qc[2]+rz)*scale)*aa)); y1=int(min(H,(foot-(qc[2]-rz)*scale)*aa+2))
        if x0>=x1 or y0>=y1: continue
        sl=(slice(y0,y1),slice(x0,x1)); p=(o[sl]-qc)@A/s; e=(d@A)/s
        if k=='e':
            a=e@e; b=p@e; cc=(p*p).sum(-1)-1; D=b*b-a*cc; hit=D>0; t=np.where(hit,(-b-np.sqrt(np.maximum(D,0)))/a,1e9); n=(p+t[...,None]*e)/s
        else:
            e2=np.where(abs(e)<1e-9,1e-9,e); t1=(-1-p)/e2; t2=(1-p)/e2; lo=np.minimum(t1,t2); hi=np.maximum(t1,t2); t=lo.max(-1); hit=(t<hi.min(-1)); ax=lo.argmax(-1); n=np.zeros(p.shape); np.put_along_axis(n,ax[...,None],-np.sign(e2)[ax][...,None],-1); t=np.where(hit,t,1e9)
        z=hit&(t<best[sl])
        if not z.any(): continue
        n=n@A.T; n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; dl=np.clip(n@L,0,1); hv=L+np.array([1.,0,0]); hv/=np.linalg.norm(hv); sp=np.clip(n@hv,0,1)**24*g
        c3=col*(.42+.72*dl+.1*np.clip(n[...,2],-1,1))[...,None]+sp[...,None]*170 if light else np.broadcast_to(col,n.shape)
        best[sl]=np.where(z,t,best[sl]); rgb[sl][z]=c3[z]
    mask=best<1e8; f=mask.reshape(h,aa,w,aa).sum((1,3)); s=(rgb*mask[...,None]).reshape(h,aa,w,aa,3).sum((1,3)); return np.clip(s/np.maximum(f,1)[...,None],0,255).astype(np.float32),f*2>=aa*aa
def mesh(m,n=6):
    """corners, normals, triangles, colour per triangle. eggs get n by n/2+1 points"""
    V,N,T,C=[],[],[],[]
    for k,c,s,r,col,g in m:
        b=len(V)
        if k=='b':
            for ax in range(3):
                for sg in(-1,1):
                    u,v=(ax+1)%3,(ax+2)%3; b=len(V)
                    for a1,a2 in((-1,-1),(1,-1),(1,1),(-1,1)):
                        p=np.zeros(3); p[ax]=sg; p[u]=a1; p[v]=a2; V.append(r@(p*s)+c); e=np.zeros(3); e[ax]=sg; N.append(r@e)
                    T+=[(b,b+1,b+2),(b,b+2,b+3)] if sg>0 else [(b,b+2,b+1),(b,b+3,b+2)]; C+=[col,col]
        else:
            q=max(2,n//2); P=[(0,0,1)]+[(sin(pi*j/q)*cos(2*pi*i/n),sin(pi*j/q)*sin(2*pi*i/n),cos(pi*j/q)) for j in range(1,q) for i in range(n)]+[(0,0,-1)]
            for p in P: p=np.array(p); V.append(r@(p*s)+c); e=r@(p/s); N.append(e/np.linalg.norm(e))
            for i in range(n):
                i2=(i+1)%n; T.append((b,b+1+i,b+1+i2)); C.append(col)
                for j in range(q-2): x=b+1+j*n; T+=[(x+i,x+n+i,x+n+i2),(x+i,x+n+i2,x+i2)]; C+=[col,col]
                x=b+1+(q-2)*n; T.append((x+i,b+1+(q-1)*n,x+i2)); C.append(col)
    return np.array(V),np.array(N),np.array(T),np.array(C)
# ---- surfaces that fit together at their edges. all give h,w,3 floats
def noise(w,h,step,seed,oct=4,fall=.55):
    r=R(seed); o=np.zeros((h,w)); amp=1.; tot=0
    for k in range(oct):
        s=max(1,step>>k); gw,gh=max(1,w//s),max(1,h//s); g=r.rand(gh,gw); y,x=np.mgrid[0:h,0:w]; fx=x*gw/w; fy=y*gh/h; ix=fx.astype(int); iy=fy.astype(int); u=fx-ix; v=fy-iy; u=u*u*(3-2*u); v=v*v*(3-2*v); a=g[iy%gh,ix%gw]; b=g[iy%gh,(ix+1)%gw]; c=g[(iy+1)%gh,ix%gw]; d=g[(iy+1)%gh,(ix+1)%gw]
        o+=amp*((a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v); tot+=amp; amp*=fall
    return o/tot
def mix(a,b,t): t=np.asarray(t)[...,None]; return np.array(a,float)*(1-t)+np.array(b,float)*t
def bump(h,k=1.): return 1+k*((h-np.roll(h,(1,1),(0,1))))
def tiles(w,h,tw,th,off,seed,base,joint,var=.25,edge=2,rough=.35):
    y,x=np.mgrid[0:h,0:w]; row=y//th; xx=(x+(row%2)*off)%w; bx=xx//tw; r=R(seed).rand(h//th+1,w//tw+2); v=r[row,bx]; ex=xx%tw; ey=y%th
    e=np.minimum(np.minimum(ex,tw-1-ex),np.minimum(ey,th-1-ey)); n=noise(w,h,16,seed+1); c=np.array(base,float)*(1-var/2+var*v+rough*(n-.5))[...,None]
    c=c*np.where((ex<edge+1)|(ey<edge+1),1.18,1.)[...,None]*np.where((ex>=tw-edge-1)|(ey>=th-edge-1),.74,1.)[...,None]; return np.where((e<edge/2)[...,None],np.array(joint,float)*(.8+.4*n)[...,None],c)
def surface(name,w=64,h=64,seed=1):
    y,x=np.mgrid[0:h,0:w]; n=noise(w,h,max(4,w//4),seed); f=noise(w,h,4,seed+7,2); q=w//64 or 1
    if name=='brick': return tiles(w,h,w//4,h//8 if h>=64 else h//4,w//8,seed,(176,82,58),(92,84,80),.4)
    if name=='stone': return tiles(w,h,w//2,h//4,w//4,seed,(136,132,126),(62,60,62),.35,2,.6)
    if name=='slab': return tiles(w,h,w//2,h//2,0,seed,(150,142,124),(76,70,62),.2,2,.5)
    if name=='grass': return mix((38,92,34),(112,160,58),np.clip(n*.8+f*.6-.2,0,1))
    if name=='dirt': return mix((84,58,38),(158,118,78),np.clip(n*.7+f*.7-.2,0,1))
    if name=='rock': return mix((70,64,62),(168,152,134),np.clip(n*1.5-.25,0,1))*bump(n,5)[...,None]
    if name=='snow': return mix((178,194,220),(248,250,255),n)
    if name=='sand': return mix((186,150,92),(232,204,146),np.clip(n*.6+f*.4+.12*np.sin(2*pi*(y/h*8+n)),0,1))
    if name=='water':
        c=.5+.25*np.sin(2*pi*(x/w*2+n*1.6))+.25*np.sin(2*pi*(y/h*3-n*1.9)); return mix((22,60,130),(110,190,236),c**2)
    if name=='lava':
        c=np.clip(abs(n-.5)*5,0,1); return mix((255,214,70),(120,24,12),c)
    if name=='road': return mix((62,62,68),(98,98,104),np.clip(n*.5+f*.6,0,1))
    if name=='metal':
        c=mix((104,112,126),(146,154,168),n)*np.where((y%(h//2)<2)|(x%(w//2)<2),1.35,1.)[...,None]*np.where((y%(h//2)>h//2-3)|(x%(w//2)>w//2-3),.55,1.)[...,None]
        for a in(6,w//2-7):
            for b in(6,h//2-7): z=((x%(w//2)-a)**2+(y%(h//2)-b)**2)<5; c[z]=(212,218,226)
        return c
    if name=='tech':
        c=mix((60,68,84),(92,102,122),n); m=(y%(h//4)<3); c[m]*=.5; r=R(seed); 
        for i in range(10*q):
            a,b=r.randint(3,w-9),r.randint(0,4)*(h//4)+h//12; k=[(90,240,140),(250,190,70),(250,80,70),(90,180,255)][r.randint(4)]; c[b:b+max(3,h//16),a:a+6]=k
        return c
    if name=='wood': return mix((102,64,34),(176,122,70),np.clip(.5+.5*np.sin(2*pi*(x/w*6+n*1.4)),0,1)*.7+f*.3)*np.where(x%(w//4)<2,.5,1.)[...,None]
    if name=='kerb': return np.where(((x*4//w)&1)[...,None],np.array((214,50,46.)),np.array((236,236,236.)))*(.8+.3*n)[...,None]
    if name=='crate':
        c=surface('wood',w,h,seed); e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y)); c[e<w//10]*=1.3; c[(abs(x*h//w-y)<w//14)&(e>=w//10)]*=1.25; c[(e==w//10)]*=.4; return c
    if name=='roof': return tiles(w,h,w//4,h//4,w//8,seed,(150,60,60),(70,30,34),.35,2,.3)
    if name=='marble':
        m=noise(w,h,w//2,seed+3,3,.4); c=np.clip(abs(np.sin(2*pi*(x/w+y/h+m*1.6)))*1.5,0,1); return mix((120,136,128),(214,216,204),c)*(.92+.16*n)[...,None]
    raise KeyError(name)
def sky(w=256,h=128,seed=3,hor=.86,ground=(70,110,90)):
    y,x=np.mgrid[0:h,0:w]; t=np.clip(y/(h*hor),0,1); c=mix((40,84,170),(190,214,236),t**1.4); n=noise(w,h,w//4,seed,5); c=mix(c,(252,250,246),np.clip((n-.52)*5,0,1)*(1-t*.5))
    for k in range(3):
        r=noise(w,1,w//(4<<k),seed+k*5+9,4)[0]; top=h*(hor-.30+.1*k)-(r-.5)*h*(.42-.1*k); z=y>top[None,:]; lit=np.clip((np.roll(r,2)-r)*30+.5,0,1)[None,:]; col=[(142,160,190),(104,126,150),(66,92,96)][k]; f=mix(np.array(col)*.72,np.array(col)*1.18,np.broadcast_to(lit,(h,w)))
        if k==0: f=np.where((y-top[None,:]<h*.05)[...,None],np.array((238,242,250.)),f)
        c[z]=f[z]
    return c
def blast(k,n,w):
    """picture k of n of an explosion"""
    y,x=np.mgrid[0:w,0:w]; q=(k+1)/n; d=np.hypot(x-w/2+.5,y-w/2+.5)/(w/2); m=noise(w,w,w//4,40+k,3); r=(.35+.65*q**.6)*(.72+.5*m); heat=np.clip((r-d)/r*1.7*(1-q*.55),0,1); c=mix((120,30,16),(255,140,40),np.clip(heat*2,0,1)); c=mix(c,(255,250,210),np.clip(heat*2-1,0,1)); hole=(q>.55)&(d<r*(q-.55)*1.7*m*1.6); return c,(d<r)&~hole
# ---- colours: 16 rows of 16. row 0 greys
def palette():
    base=[(1,1,1),(1,.36,.30),(1,.58,.30),(1,.80,.40),(1,1,.52),(.62,1,.40),(.34,.90,.40),(.40,.86,.72),(.44,.84,1),(.42,.58,1),(.56,.44,1),(.88,.46,1),(1,.52,.74),(.92,.74,.56),(.72,.60,.46),(.74,.84,.96)]; p=np.zeros((256,3))
    for i,b in enumerate(base):
        for k in range(16):
            t=(k+.6)/15.6; c=np.array(b)*t**1.15; c=c+(1-c)*max(0,(t-.72))*1.25 if i else np.full(3,k/15.); p[i*16+k]=np.clip(c,0,1)*255
    return np.round(p)
PAL=palette()
LUT={}
def index(rgb,pal=None,skip=(),dither=0.):
    pal=PAL if pal is None else pal; s=np.asarray(rgb,float); sh=s.shape[:-1]
    if dither and len(sh)==2: y,x=np.mgrid[0:sh[0],0:sh[1]]; b=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47; s=s+(b[y&3,x&3]*dither)[...,None]
    key=(pal.tobytes(),tuple(skip))
    if key not in LUT:
        g=(np.arange(64)+.5)*4; c=np.stack(np.meshgrid(g,g,g,indexing='ij'),-1).reshape(-1,3).astype(np.float32); w=np.array([.55,.8,.42],np.float32); p=(pal*w).astype(np.float32); c*=w; o=np.empty(len(c),np.uint8); pp=(p*p).sum(1)
        for a in range(0,len(c),32768): d=pp-2*c[a:a+32768]@p.T; d[:,list(skip)]=1e12; o[a:a+32768]=d.argmin(1)
        LUT[key]=o.reshape(64,64,64)
    q=(np.clip(s,0,255.9).astype(int)>>2); return LUT[key][q[...,0],q[...,1],q[...,2]]
# ---- writing
from letters import L
def text(img,x,y,t,col,s=1,shade=None):
    """5 by 7 letters, one square thicker, s times as big, onto an h,w,3 picture (or numbers onto h,w)"""
    for ch in t:
        ch=ch.upper() if ch.upper() in L else '?'
        for j,v in enumerate(L[ch].split()):
            for i in range(5):
                if int(v,16)>>(4-i)&1:
                    X,Y=x+i*s,y+j*s
                    if shade is not None: img[Y+s:Y+2*s,X+s:X+s*2+max(1,s//2)]=shade
        for j,v in enumerate(L[ch].split()):
            for i in range(5):
                if int(v,16)>>(4-i)&1: img[y+j*s:y+j*s+s,x+i*s:x+i*s+s+(s//2 if s>1 else 0)]=col
        x+=6*s
    return x
def save(f,a): open(f,'wb').write(b'P6 %d %d 255\n'%(a.shape[1],a.shape[0])+np.clip(a,0,255).astype(np.uint8).tobytes())
