"""gen.py OUTFOLDER : makes every file of the Flashback engine benchmark. Needs python3 and numpy.
The engine plays films of filled polygons and ellipses: a .POL file holds shapes and colours, a .CMD file says what to draw in each picture."""
import sys,os,struct
import numpy as np
from math import sin,cos,pi,hypot
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common')]
import art,tune
from letters import L
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
TURN=int(os.environ.get('TURN','1')); W,H=240,128; N=140 # one picture lasts 75 ms, so a scene lasts 10.5 s
be=lambda *v: b''.join(struct.pack('>H',int(x)&0xffff) for x in v)
# colours of things (second palette)
THINGS=[(20,20,32),(74,78,96),(136,144,164),(206,212,224),(250,250,246),(120,28,36),(224,58,48),(24,78,48),(66,164,72),(34,52,136),(84,150,238),(240,138,40),(252,222,92),(112,72,42),(228,186,140),(150,74,196)]
BLACK,DGREY,GREY,LGREY,WHITE,DRED,RED,DGREEN,GREEN,DBLUE,BLUE,ORANGE,YELLOW,BROWN,SKIN,VIOLET=range(16)
pal=lambda c: be(*[int(r/17+.5)<<8|int(g/17+.5)<<4|int(b/17+.5) for r,g,b in c])
strings=[]
def sid(s):
    if s not in strings: strings.append(s)
    return strings.index(s)
def clip(P,x0,y0,x1,y1):
    for ax,lim,sg in((0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)):
        o=[]
        for i in range(len(P)):
            a,b=P[i-1],P[i]; da,db=(a[ax]-lim)*sg,(b[ax]-lim)*sg
            if (da<0)!=(db<0): t=da/(da-db); o.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
            if db>=0: o.append(b)
        P=o
        if len(P)<3: return []
    return P
class Film:
    def __init__(s): s.V=b''; s.vi=[]; s.vk={}; s.S=b''; s.si=[]; s.pals=[]; s.cmd=bytearray(); s.sk={}; s.prims=0; s.count=[]
    def vert(s,b):
        if b not in s.vk: s.vk[b]=len(s.vi); s.vi.append(len(s.V)); s.V+=b
        return s.vk[b]
    def poly(s,P):
        P=[(int(round(x)),int(round(y))) for x,y in P]; Q=[]
        for p in P:
            if not Q or p!=Q[-1]: Q.append(p)
        if len(Q)>1 and Q[0]==Q[-1]: Q.pop()
        if len(Q)<3 or max(q[1] for q in Q)==min(q[1] for q in Q): return None
        if sum(Q[i-1][0]*Q[i][1]-Q[i][0]*Q[i-1][1] for i in range(len(Q)))*TURN<0: Q=[Q[0]]+Q[:0:-1] # the engine fills only one way round
        d=[]
        for i in range(len(Q)-1):
            dx,dy=Q[i+1][0]-Q[i][0],Q[i+1][1]-Q[i][1]; n=max(1,-(-max(abs(dx),abs(dy))//120)); x=y=0
            for k in range(1,n+1): a,b=round(dx*k/n),round(dy*k/n); d.append((a-x,b-y)); x,y=a,b
        assert len(d)<38; return s.vert(bytes([len(d)])+be(*Q[0])+b''.join(struct.pack('bb',*q) for q in d))
    def shape(s,prims,key=None):
        """prims: ('p',points,colour[,alpha]) or ('e',x,y,rx,ry,colour[,alpha])"""
        if key is not None and key in s.sk: return s.sk[key]
        b=b''; n=0
        for p in prims:
            if p[0]=='p': v=s.poly(p[1]); c=p[2]; a=len(p)>3
            else: v=s.vert(b'\x80'+be(*[round(q) for q in p[1:5]])) if p[3]>=1 and p[4]>=1 else None; c=p[5]; a=len(p)>6
            if v is None: continue
            b+=be(v|(0x4000 if a else 0))+bytes([c]); n+=1
        i=len(s.si); s.si.append(len(s.S)); s.S+=be(n)+b; s.count.append(n); assert i<2048
        if key is not None: s.sk[key]=i
        return i
    def op(s,o,*b): s.cmd.append(o<<2); s.cmd+=b''.join(b)
    def begin(s): s.op(1,b'\1')
    def things(s): s.op(1,b'\0')
    def end(s): s.op(0)
    def draw(s,i,x=0,y=0): s.op(3,be(i|0x8000,x,y)); s.prims+=s.count[i]
    def scaled(s,i,x,y,z): s.op(10,be(i|0x8000,round(x),round(y),max(8,round(z*512))-512),b'\0\0'); s.prims+=s.count[i]
    def turned(s,i,x,y,a): s.op(11,be(i|0x8000,round(x),round(y)),bytes((W//2,H//2)),be(round(a)%360)); s.prims+=s.count[i]
    def text(s,x,y,t,c=YELLOW):
        s.op(13,be(sid(''.join(chr(ord(q)|128) if q!=' ' else q for q in t))),struct.pack('bb',x,y)) # the shade: a second set of letters, black
        s.op(13,be(sid(t)|c<<12),struct.pack('bb',x,y))
    def center(s,y,t,c=WHITE): s.text((30-len(t))//2,y,t,c)
    def palette(s,first,second=THINGS):
        for k,c in((1,first),(0,second)):
            p=pal(c)
            if p not in s.pals: s.pals.append(p)
            s.op(4,bytes((s.pals.index(p),k)))
    def jump(s,to): s.op(14,b'\3',be(to))  # key 3 is no key: always goes there
    def save(s,name):
        h=20; so=be(*s.si); pa=b''.join(s.pals); vo=be(*s.vi); a=h; b=a+len(so); c=b+len(pa); d=c+len(vo); e=d+len(s.S)+(len(s.S)&1)
        assert e<65536 and len(s.V)<65536,(name,e,len(s.V))
        f=bytearray(be(0,a,0,b,0,c,0,d,0,e)); assert len(f)==20
        open(f'{OUT}/{name}.POL','wb').write(bytes(f)+so+pa+vo+s.S+b'\0'*(len(s.S)&1)+s.V); open(f'{OUT}/{name}.CMD','wb').write(be(0)+bytes(s.cmd)+b'\x80\x80')
        print(name,'shapes',len(s.si),'forms',len(s.vi),'bytes',len(s.S),len(s.V),'commands',len(s.cmd))
# ---- a solid model as flat shapes
Lt=art.LIGHT
def near(c): c=np.clip(c,0,255); return int(min(range(16),key=lambda i:sum(w*(c[k]-THINGS[i][k])**2 for k,w in enumerate((.3,.5,.2)))))
def flat(m,yaw=0.,pitch=0.,k=2.,roll=0.,simple=False):
    """k points for one unit; (0,0) is the foot"""
    q=art.rot(roll,0,0)@art.rot(0,pitch,0)@art.rot(0,0,yaw); o=[]
    for kind,c,s,r,col,g in m:
        A=q@r; C=q@c; x,y=C[1]*k,-C[2]*k
        if kind=='e':
            M=(A*s)@(A*s).T*k*k; a,b,d=M[1,1],-M[1,2],M[2,2]; rx,ry=a**.5,d**.5; p=[]
            if max(rx,ry)<(3 if simple else 1.3): continue
            dark,mid,lit=near(col*.62),near(col*.92),near(col*1.25+30*g)
            def add(x,y,f,c):
                if abs(b)<.12*rx*ry: p.append(('e',x,y,rx*f,ry*f,c))
                else:
                    t,e=(a+d)/2,(((a-d)/2)**2+b*b)**.5; l1,l2=(t+e)**.5,max(.5,t-e)**.5; an=.5*np.arctan2(2*b,a-d); p.append(('p',[(x+f*(l1*cos(w)*cos(an)-l2*sin(w)*sin(an)),y+f*(l1*cos(w)*sin(an)+l2*sin(w)*cos(an))) for w in np.arange(12)*pi/6],c))
            if simple: add(x,y,1,mid)
            else:
                add(x,y,1,dark)
                if min(rx,ry)>2: add(x-rx*.10,y-ry*.13,.82,mid)
                if min(rx,ry)>5 and lit!=mid: add(x-rx*.3,y-ry*.36,.36,lit)
            o.append((C[0]+.4*M[0,0]**.5/k,p))
        else:
            p=[]
            for ax in range(3):
                n=A[:,ax]; sg=1 if n[0]>0 else -1
                if abs(n[0])<.03: continue
                n=n*sg; u,v=(ax+1)%3,(ax+2)%3; F=C+n*s[ax]; P=[F+A[:,u]*s[u]*i+A[:,v]*s[v]*j for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; l=.42+.72*max(0,n@Lt)+.1*n[2]
                p.append(('p',[(P_[1]*k,-P_[2]*k) for P_ in P],near(col*l+20*g)))
            o.append((C[0]+.3*np.abs(A[0]*s).sum(),p))
    o.sort(key=lambda e:e[0]); return [p for _,l in o for p in l]
def bang(k):
    r=np.random.RandomState(40+k); o=[]; q=(k+1)/6
    for c,f in((DRED,1.),(RED,.82),(ORANGE,.64),(YELLOW,.44),(WHITE,.2)):
        R=60*(.4+.6*q)*f*(1 if c in(DRED,RED) else 1.15-q*.8); 
        if R>3: o.append(('p',[(R*(.72+.4*r.rand())*cos(a),R*(.72+.4*r.rand())*sin(a)) for a in np.arange(12)*pi/6],c))
    for i in range(7): a=r.rand()*6.28; o.append(('e',72*q*cos(a),72*q*sin(a),5-3*q,5-3*q,YELLOW if i&1 else ORANGE))
    return o
def ring():
    o=[]
    for i in range(14):
        a,b=2*pi*i/14,2*pi*(i+1.08)/14; o.append(('p',[(f*cos(t),f*sin(t)) for f,t in((60,a),(60,b),(47,b),(47,a))],YELLOW if i in(8,9,10,11) else ORANGE if i not in(1,2,3,4) else BROWN))
    return o
def house(k):
    c,d=((SKIN,BROWN),(WHITE,GREY))[k&1]; return [('p',[(-40,0),(-40,-44),(20,-44),(20,0)],c),('p',[(20,0),(20,-44),(44,-38),(44,0)],d),('p',[(-46,-42),(-34,-76),(14,-76),(26,-42)],(RED,BLUE)[k&1]),('p',[(26,-42),(14,-76),(48,-36)],(DRED,DBLUE)[k&1]),('p',[(-10,0),(-10,-26),(6,-26),(6,0)],DGREY),('p',[(-32,-16),(-32,-32),(-18,-32),(-18,-16)],BLUE)]
def cloud(k):
    r=np.random.RandomState(k); return [('e',(i-3)*22,-r.randint(4,20)*(1-abs(i-3)/4),26-abs(i-3)*4,14-abs(i-3)*2,c) for c in(LGREY,WHITE) for i in range(7)]
def word(t,s,col,shade=BLACK):
    o=[]
    for c,(dx,dy) in((shade,(1.5,1.5)),(col,(0,0))):
        x=-len(t)*3*s
        for ch in t:
            for j,v in enumerate(L[ch].split()):
                b=int(v,16); i=0
                while i<5:
                    if b>>(4-i)&1:
                        e=i
                        while e<4 and b>>(3-e)&1: e+=1
                        o.append(('p',[(x+i*s+dx,j*s+dy),(x+(e+1)*s-1+s*.35+dx,j*s+dy),(x+(e+1)*s-1+s*.35+dx,(j+1)*s+dy),(x+i*s+dx,(j+1)*s+dy)],c)); i=e
                    i+=1
            x+=6*s
    return o
# ---- the view. depth z ahead, x to the right, height y above the ground
class Cam:
    def __init__(s,h,hor,f=170.): s.h,s.hor,s.f=h,hor,f
    def at(s,x,y,z): return W/2+s.f*x/z,s.hor+s.f*(s.h-y)/z
    def quad(s,P,near=14.):
        o=[]
        for i in range(len(P)):
            a,b=P[i-1],P[i]
            if (a[2]<near)!=(b[2]<near): t=(near-a[2])/(b[2]-a[2]); o.append([a[j]+(b[j]-a[j])*t for j in range(3)])
            if b[2]>=near: o.append(b)
        return [s.at(*p) for p in o]
def hills(seed,hor,amp,n=16,w=480):
    r=np.random.RandomState(seed); q=[hor-amp*(.35+.65*r.rand()) if i&1 else hor-amp*.3*r.rand() for i in range(n)]; return [(i*w/n-w/4,y) for i,y in enumerate(q)]
def mountains(o,seed,hor,amp,dark,lit,snow=None,step=30):
    r=np.random.RandomState(seed)
    for i in range(-3,14):
        x=i*step+r.randint(-8,8); h=amp*(.5+.5*r.rand()); w=step*(.8+.5*r.rand()); o+=[('p',[(x-w,hor+2),(x,hor-h),(x+w,hor+2)],dark),('p',[(x-w,hor+2),(x,hor-h),(x+w*.18,hor-h*.55),(x-w*.1,hor-h*.3),(x+w*.1,hor+2)],lit)]
        if snow is not None: o+=[('p',[(x-w*.3,hor-h*.7),(x,hor-h),(x+w*.3,hor-h*.7),(x+w*.1,hor-h*.76),(x,hor-h*.62),(x-w*.12,hor-h*.76)],snow)]
def sprite(f,key,x,y,z): # leave out what can't be seen
    f.scaled(f.sk[key],x,y,z)
def head(f,name,n): f.text(0,-2,name); f.text(23,-2,'%03d/%d'%(n+1,N),WHITE)
FOOT='FLASHBACK ENGINE BENCHMARK V2'
VX=(-70,-60,W+70,H+60) # what is drawn around the picture, for turning
# ==== film 1: title page and FLIGHT
f=Film()
SKY=[(0,0,0),(74,150,66),(104,176,78),(212,190,98),(58,120,212),(96,112,150),(40,96,66),(132,184,240), (92,144,224),(48,104,50),(68,124,56),(160,136,66),(40,84,164),(156,176,206),(48,96,196),(232,242,252)]
for y in range(8): f.shape(flat(art.ship('red'),2*pi*y/8+.3,.35,1.4),('ship',y)); f.shape(flat(art.robot(y/8.,0),2*pi*y/8+.4,.12,1.),('rob',y)); f.shape(flat(art.car('blue',0),2*pi*y/8+.9,.3,1.2),('tcar',y))
bg=[('p',[(0,0),(W,0),(W,32),(0,32)],14),('p',[(0,30),(W,30),(W,60),(0,60)],8),('p',[(0,56),(W,56),(W,82),(0,82)],7)]; mountains(bg,5,84,30,5,13,15); bg+=[('p',[(0,82),(W,82),(W,H),(0,H)],1)]
for i in range(9): bg.append(('p',[(120+(i-4)*16,82),(120+(i-3.5)*16,82),(120+(i-3.5)*66,H),(120+(i-4)*66,H)],2))
bg+=[('e',44,112,34,6,1,1),('e',120,119,24,5,1,1),('e',196,115,36,6,1,1)]
back=f.shape(bg); big=f.shape(word('FLASHBACK ENGINE',2.2,YELLOW)); big2=f.shape(word('BENCHMARK',2.2,YELLOW))
def title(f,back,k):
    f.begin(); f.draw(back)
    f.things(); f.draw(f.sk['ship',k//3%8],44,92+round(3*sin(k*.4))); f.draw(f.sk['rob',k//3%8],120,120); f.draw(f.sk['tcar',k//3%8],196,114); f.draw(big,120,8); f.draw(big2,120,28)
    f.center(-3,'VERSION 2',WHITE); f.center(17,'FOUR SCENES, ALWAYS THE SAME',WHITE); f.center(19,'STARTS BY ITSELF, NO BUTTONS',LGREY); f.end()
f.palette(SKY)
for k in range(53): title(f,back,k)
cam=Cam(46,50); P=28; CELL=70.; SP=2*CELL*4/P/2 # 28 pictures until the ground repeats
def fields(ph):
    o=[('p',[(VX[0],VX[1]),(VX[2],VX[1]),(VX[2],20),(VX[0],20)],14),('p',[(VX[0],16),(VX[2],16),(VX[2],36),(VX[0],36)],8),('p',[(VX[0],32),(VX[2],32),(VX[2],54),(VX[0],54)],7)]
    mountains(o,8,51,24,5,13,15); o.append(('p',[(VX[0],50),(VX[2],50),(VX[2],VX[3]),(VX[0],VX[3])],1)); o.append(('p',[(VX[0],50),(VX[2],50),(VX[2],54),(VX[0],54)],6))
    for zi in range(9,-2,-1):
        for xi in range(-5,6):
            z=zi*CELL-ph*SP; zz=zi%4; kind=(zz*7+xi*5+(xi*xi))%6
            if kind in(1,2,4) and z<620:
                Q=cam.quad([(xi*CELL,0,z),(xi*CELL+CELL*.9,0,z),(xi*CELL+CELL*.9,0,z+CELL*.92),(xi*CELL,0,z+CELL*.92)])
                Q=clip(Q,*VX) if len(Q)>2 else []
                if Q: o.append(('p',Q,{1:2,2:3,4:9}[kind]))
    a=[];b=[]
    for i in range(0,41):
        z=16+i*i*.42; wz=z+ph*SP; x=34*sin(2*pi*wz/(CELL*4))+20*sin(4*pi*wz/(CELL*4)); 
        if i%2==0: a.append(cam.at(x-16,0,z)); b.append(cam.at(x+16,0,z))
    for i in range(len(a)-1,0,-1):
        Q=clip([a[i],b[i],b[i-1],a[i-1]],*VX)
        if Q: o.append(('p',Q,4))
    return o
G=[f.shape(fields(p)) for p in range(P)]
for k in range(3): f.shape(flat(art.tree(k),k,.1,2.),('tree',k))
for k in range(2): f.shape(flat(art.tree(k),k,.1,2.,simple=True)[:9],('far',k)); f.shape(house(k),('house',k)); f.shape(cloud(k+3),('cloud',k))
for k in range(4): f.shape(flat(art.saucer(k/2.,'violet' if k&1 else 'green'),0,.35,2.),('sau',k))
for k in range(7): f.shape(flat(art.ship('red',k&1),pi+(k-3)*.10,.30,1.4,(k-3)*.22),('me',k))
f.shape(ring(),'ring')
rs=np.random.RandomState(12); OBJ=[]
for i in range(72): OBJ.append((rs.choice([-1,1])*(62+rs.rand()*(190 if i<26 else 420)),rs.randint(0,280),('tree',rs.randint(3)) if i%4 else ('house',rs.randint(2))))
for n in range(N):
    t=n; sw=sin(n*2*pi/70); bank=-13*cos(n*2*pi/70); f.begin(); f.turned(G[n%P],-sw*10,3*sin(n*.09),bank)
    a=bank*pi/180
    def put(key,x,y,z,size,big=0):
        X,Y=cam.at(x,y,z); X-=sw*10; Y+=3*sin(n*.09); dx,dy=X-W/2,Y-H/2; X,Y=W/2+dx*cos(a)-dy*sin(a),H/2+dx*sin(a)+dy*cos(a); s=cam.f/z*size
        if -60*s*2<X<W+60*s*2 and s>.02: f.scaled(f.sk[key],X,Y,s)
    f.things(); D=[]
    for i in range(9): D.append((900+i,('cloud',i&1),-440+i*110,170+i*37%90,900,1.4))
    for x,z,k in OBJ:
        for r in range(0,4):
            Z=(z-t*SP)%280+r*280+20
            if Z<840: D.append((Z,k if Z<230 else (('far',k[1]&1) if k[0]=='tree' else k),x,0,Z,.42))
    for i in range(12):
        Z=(i*65-t*7.)%780+30; D.append((Z,'ring',34*sin(i*2.1),46+16*sin(i*1.3),Z,.42))
    for i in range(24): Z=90+i*24+30*sin(n*.05+i); D.append((Z,('sau',(n//3+i)%4),(i*7%24-11.5)*(14+i*.5)+46*sin(n*.045+i*1.7),52+20*sin(n*.06+i*2.2),Z,.42))
    D.sort(key=lambda d:-d[0])
    for _,k,x,y,z,s in D: put(k,x,y,z,s)
    b=int(np.clip(round(3+3*cos(n*2*pi/70)),0,6)); f.draw(f.sk['me',b],round(W/2+46*sw),round(92+5*sin(n*.13))); head(f,'FLIGHT',n); f.end()
A=f; f.save('LOGOS'); np1=f.prims
# ==== film 2: RACE and CROWD
f=Film(); f.pals=[]
ROAD=[(0,0,0),(62,142,62),(84,164,70),(112,112,122),(244,244,244),(98,116,152),(216,52,46),(150,196,242), (106,160,232),(40,100,46),(54,116,52),(72,72,82),(170,170,180),(158,176,204),(70,130,220),(236,244,252)]
f.palette(ROAD); cam=Cam(30,48); sky=[('p',[(-60,0),(W+60,0),(W+60,18),(-60,18)],14),('p',[(-60,16),(W+60,16),(W+60,34),(-60,34)],8),('p',[(-60,32),(W+60,32),(W+60,50),(-60,50)],7)]; mountains(sky,21,49,24,5,13,15); sky=f.shape(sky)
VR=(0,0,W-1,H-1); SR=9.; ST=36.
def turf(p):
    o=[('p',[(0,48),(W-1,48),(W-1,H),(0,H)],1)]
    for i in range(12,-1,-1):
        z=i*2*ST-p*SR; a,b=max(z,12),max(z+ST,12)
        if b>a: o.append(('p',clip([(0,cam.at(0,0,b)[1]),(W,cam.at(0,0,b)[1]),(W,cam.at(0,0,a)[1]),(0,cam.at(0,0,a)[1])],0,48,W,H+2) or [(0,0)]*3,2))
    return [q for q in o if len(q[1])>2]
T=[f.shape(turf(p)) for p in range(8)]
for k in range(3): f.shape(flat(art.tree(k),k,.1,2.),('tree',k)); f.shape(flat(art.tree(k),k,.1,2.,simple=True)[:8],('far',k))
f.shape(flat(art.lamp(),0,0,2.),('lamp',0)); f.shape(house(0),('house',0)); f.shape(house(1),('house',1))
for i,c in enumerate(('red','blue','gold','green')):
    for k in range(3) if i==0 else (1,): f.shape(flat(art.car(c),pi+(k-1)*.35,.22,2.),('car',i,k))
Z=[15,19,25,33,44,60,85,125,190,300,520]
def bend(s): return 1.1*sin(s*.0052)+.7*sin(s*.0131+1)
for n in range(N):
    s=n*SR; c=bend(s+120); f.begin(); f.draw(sky,round(-26*sin(s*.0052)),0); f.draw(T[n%8])
    X=lambda z: c*(z/40.)**2*2.2-10*sin(s*.0052)*min(1,30/z)
    E=lambda x,z: cam.at(X(z)+x,0,z); o=[]
    def strip(a,b,z0,z1,col):
        zz=[z0]+[z for z in Z if z0<z<z1]+[z1]; Q=clip([E(a,z) for z in zz]+[E(b,z) for z in reversed(zz)],*VR)
        if len(Q)>2: o.append(('p',Q,col))
    strip(-30,30,15,520,3)
    for i in range(6,-1,-1):
        z=i*4*ST-(s%(4*ST)); a,b=max(z,15),max(z+2*ST,15)
        if b>a+1 and a<400:
            for q in(-1,1): strip(q*30-2.4,q*30+2.4,a,b,6)
        a,b=max(z,15),max(z+ST,15)
        if b>a+1 and a<300: strip(-1,1,a,b,4)
        a,b=max(z+2*ST,15),max(z+3*ST,15)
        if b>a+1 and a<300: strip(-1,1,a,b,4)
    f.draw(f.shape(o)); D=[]
    for i in range(88):
        z=(i*10-s*1.)%880+16; k=i*7%11
        if z<620: D.append((z,(('house',i&1) if k==3 else ('lamp',0) if k%4==2 else ('tree' if z<180 else 'far',k%3)),(1 if i&1 else -1)*(46+k*6+(i//22)*34),.42))
    for i in range(16): z=62+((i*61+n*(1.6-.5*(i%3)))%466); D.append((z,('car',1+i%3,1),(-15,15)[i&1],.36))
    D.sort(key=lambda d:-d[0])
    f.things()
    for z,k,x,sz in D:
        a,b=E(x,z); q=cam.f/z*sz
        if -110*q<a<W+110*q: f.scaled(f.sk[k],a,b,q)
    q=bend(s+120)-bend(s+60); f.scaled(f.sk['car',0,1+(-1 if c>.6 else 1 if c<-.6 else 0)],W/2+14*sin(n*.05),121+(n&1),.95); head(f,'RACE',n); f.end()
PLAZA=[(0,0,0),(176,166,146),(148,138,120),(92,160,72),(218,208,186),(146,152,176),(104,72,52),(214,226,242), (150,188,232),(122,114,100),(100,92,82),(60,112,54),(160,150,132),(112,118,142),(196,214,236),(240,246,252)]
f.palette(PLAZA); cam=Cam(78,26,150.); PC=20; TL=60.; SC=TL*2/PC
def plaza(p):
    o=[('p',[(0,0),(W,0),(W,14),(0,14)],8),('p',[(0,12),(W,12),(W,28),(0,28)],14)]
    for i in range(9): x=i*30-8; h=8+(i*37%13); o+=[('p',[(x,28),(x,28-h),(x+24,28-h),(x+24,28)],5 if i&1 else 13),('p',[(x+4,26),(x+4,30-h),(x+8,30-h),(x+8,26)],15),('p',[(x+14,26),(x+14,30-h),(x+18,30-h),(x+18,26)],15)]
    o.append(('p',[(0,27),(W,27),(W,H),(0,H)],1))
    for i in range(11,-1,-1):
        z=i*TL-p*SC
        for j in range(-7,7):
            if (i+j)&1:
                Q=cam.quad([(j*TL,0,z),(j*TL+TL,0,z),(j*TL+TL,0,z+TL),(j*TL,0,z+TL)],20.); Q=clip(Q,0,0,W,H) if len(Q)>2 else []
                if Q: o.append(('p',Q,2))
    return o
PL=[f.shape(plaza(p)) for p in range(PC)]; C=('red','green','blue','gold','violet')
for k in range(6):
    for i,c in enumerate(C): f.shape(flat(art.walker(k/6.,c),.25,.12,1.6),('wa',i,k))
    for i in(0,1): f.shape(flat(art.beast(k/6.,C[1+i*3]),.8,.12,1.6),('be',i,k))
sh=f.shape([('e',0,0,34,9,1,1)],'shadow'); r=np.random.RandomState(7)
M=[((j-5.5)*25+r.randint(-6,7),i*32+r.randint(-7,8),r.randint(6),r.randint(7)) for i in range(13) for j in range(12)]
for n in range(N):
    f.begin(); f.draw(PL[n%PC]); D=[]
    for x,z,ph,c in M:
        z=(z-n*(SC+(1.1 if c>4 else 0)))%414+62; D.append((z,x*(1+z/900.)+6*sin(n*.05+ph),ph,c))
    D.sort(key=lambda d:-d[0]); V=[]
    for z,x,ph,c in D:
        a,b=cam.at(x,0,z); q=cam.f/z*.44
        if -40*q<a<W+40*q and b-100*q<H: V.append((a,b,q,ph,c)); f.scaled(sh,a,b,q)
    f.things()
    for a,b,q,ph,c in V: f.scaled(f.sk[('wa',c,(n//2+ph)%6) if c<5 else ('be',c-5,(n//2+ph)%6)],a,b,q*1.25)
    head(f,'CROWD',n); f.end()
f.save('INTRO1'); np2=f.prims
# ==== film 3: BATTLE and the result page
f=Film(); f.jump(0); fix=len(f.cmd)-2
HALL=[(0,0,0),(70,82,108),(98,112,140),(52,60,84),(44,132,186),(150,60,60),(66,70,80),(120,130,150), (24,28,52),(120,134,164),(150,164,190),(90,102,132),(130,220,250),(240,120,90),(110,114,126),(190,200,216)]
back=[('p',[(0,0),(W,0),(W,40),(0,40)],0),('p',[(0,38),(W,38),(W,70),(0,70)],8)]; r=np.random.RandomState(3)
for i in range(40): x,y=(r.randint(4,40),r.randint(205,W-4))[i&1],r.randint(2,66); back.append(('p',[(x,y),(x+1,y),(x+1,y+1),(x,y+1)],15 if i&1 else 11))
back+=[('e',196,34,18,18,3),('e',192,30,13,13,1),('e',188,26,6,6,2),('p',[(0,70),(W,70),(W,H),(0,H)],3)]
for i in range(-9,10): back.append(('p',clip([(120+i*9,70),(121+i*9,70),(124+i*46,H),(119+i*46,H)],0,0,W,H) or [(0,0)]*3,1))
back+=[('e',50,112,32,7,1,1),('e',190,112,30,7,1,1)]; back=[b for b in back if b[0]=='e' or len(b[1])>2]
RP=len(f.cmd); RB=f.shape(back); f.shape(flat(art.robot(0,0),.5,.12,.78),'r1'); rw=f.shape(word('RESULT',3,YELLOW)); f.palette(HALL); LOOP=len(f.cmd)
for k in range(8): f.shape(flat(art.ship('blue',0),2*pi*k/8+.3,.35,1.),('sh',k))
for k in range(16):
    f.begin(); f.draw(RB); f.things(); f.draw(rw,120,4); f.draw(f.sk['r1'],40,125); f.draw(f.sk['sh',k//2],190,98)
    f.center(-5,'THE RUN IS OVER',WHITE)
    for y,t,c in((-3,'560 PICTURES SHOWN',LGREY),(5,'AT FULL SPEED THE FOUR',WHITE),(7,'SCENES LAST 42.0 SECONDS',WHITE),(17,'SPEED IN PER CENT =',YELLOW),(19,'4200 / YOUR SECONDS BY WATCH',YELLOW)): f.center(y,t,c)
    f.end()
f.jump(LOOP); main=len(f.cmd); f.cmd[fix:fix+2]=be(main)
f.palette(HALL); cam=Cam(34,58,150.); PH=16; SG=64.; SV=SG*2/PH; HW,HH=62.,84.
def hall(p):
    o=[('p',[(-30,-20),(W+30,-20),(W+30,H+20),(-30,H+20)],0)]; B=(-30,-20,W+30,H+20)
    def q(P,c,a=0):
        P=cam.quad(P,14.); P=clip(P,*B) if len(P)>2 else []
        if len(P)>2: o.append(('p',P,c)+((1,) if a else ()))
    for i in range(11,-1,-1):
        z=i*SG-p*SV; e=z+SG; k=i&1
        q([(-HW,0,z),(HW,0,z),(HW,0,e),(-HW,0,e)],6 if k else 3); q([(-HW,HH,z),(HW,HH,z),(HW,HH,e),(-HW,HH,e)],3 if k else 8)
        q([(-14,0,z+6),(14,0,z+6),(14,0,e-6),(-14,0,e-6)],14 if k else 7)
        for s in(-1,1):
            x=s*HW; q([(x,0,z),(x,HH,z),(x,HH,e),(x,0,e)],1 if k else 2); q([(x*.99,16,z+8),(x*.99,60,z+8),(x*.99,60,e-8),(x*.99,16,e-8)],3 if k else 11)
            q([(x*.98,62,z+4),(x*.98,70,z+4),(x*.98,70,e-4),(x*.98,62,e-4)],4 if k else 12)
            if k: q([(x*.98,24,z+20),(x*.98,44,z+20),(x*.98,44,e-20),(x*.98,24,e-20)],13)
            q([(x*.9,0,z-3),(x*.9,HH,z-3),(x*.9,HH,z+3),(x*.9,0,z+3)],7); q([(x*.9,0,z-3),(x,0,z-3),(x,HH,z-3),(x*.9,HH,z-3)],15 if k else 10)
        q([(-HW,HH*.93,z-3),(HW,HH*.93,z-3),(HW,HH,z-3),(-HW,HH,z-3)],9)
        q([(-20,HH-1,z+12),(20,HH-1,z+12),(20,HH-1,e-12),(-20,HH-1,e-12)],12 if k else 4)
    return o
HL=[f.shape(hall(p)) for p in range(PH)]
for k in range(6):
    f.shape(flat(art.robot(k/6.,k%3==0),0,.05,1.8),('ro',k)); f.shape(bang(k),('ba',k))
for k in range(4): f.shape(flat(art.saucer(k/2.,'violet' if k&1 else 'red'),0,.25,1.8),('sau',k))
f.shape(flat(art.drum(),0,.2,2.),'drum'); f.shape(flat(art.crystal(),0,.2,2.),'cry')
f.shape([('e',0,0,20,20,DBLUE),('e',0,0,15,15,BLUE),('e',0,0,8,8,WHITE)],'shot'); f.shape([('e',0,0,18,18,RED),('e',0,0,12,12,ORANGE),('e',0,0,6,6,WHITE)],'foe'); f.shape([('e',0,0,34,8,3,1)],'shadow')
gun=f.shape([('p',[(-9,0),(-6,-40),(6,-40),(9,0)],DGREY),('p',[(-5,0),(-3,-40),(1,-40),(0,0)],LGREY),('p',[(-13,4),(-11,-14),(11,-14),(13,4)],GREY),('e',0,-40,6,3,BLUE),('e',0,-18,5,4,ORANGE)])
flash=f.shape([('p',[(20*(1 if i&1 else .45)*cos(i*pi/6),20*(1 if i&1 else .45)*sin(i*pi/6)) for i in range(12)],YELLOW),('e',0,0,7,7,WHITE)])
r=np.random.RandomState(9); E=[((r.rand()-.5)*96,i*5+20,i%5,r.randint(6)) for i in range(88)] # x, picture in which it is shot, kind
for n in range(N):
    dx,dy=round(9*sin(n*.07)),round(3*sin(n*.21)); f.begin(); f.draw(HL[n%PH],dx,dy); D=[]
    def put(z,k,x,y,s): D.append((z,k,x,y,s))
    for i in range(20): z=(i*32-n*SV+30)%640+18; put(z,'drum' if i&1 else 'cry',(-46,46)[i%2],0,.42)
    for x,t,k,ph in E:
        z=60+(t-n)*4.2+(t%7)*9
        if n<t and z<520:
            if k in(1,3): put(z,('sau',(n//2+ph)%4),x+14*sin(n*.1+ph),44+9*sin(n*.13+ph),.45)
            else: put(z,('ro',(n//2+ph)%6),x,0,.45)
            if (n+ph)%14<9 and z>90: q=(n+ph)%14; z-q*22>55 and put(z-q*22,'foe',x*(1-q*.08),40,.18)
        elif t<=n<t+12: put(max(46,60+(t%7)*9),('ba',(n-t)//2),x,36,.40)
        if t-6<=n<t: q=(t-n)/6.; put(30+(1-q)*60,'shot',x*(1-q)+10*q*0,30+6*(1-q),.24)
    D.sort(key=lambda d:-d[0])
    for z,k,x,y,s in D:
        if y==0: a,b=cam.at(x,0,z); f.scaled(f.sk['shadow'],a+dx,b+dy,cam.f/z*s)
    f.things()
    for z,k,x,y,s in D: a,b=cam.at(x,y,z); f.scaled(f.sk[k],a+dx,b+dy,cam.f/z*s)
    fire=any(t-6<=n<t-4 for _,t,_,_ in E); gx=W//2+18+round(6*sin(n*.18)); f.draw(gun,gx,H+(4 if fire else 0)+round(2*abs(sin(n*.18))))
    if fire: f.draw(flash,gx,H-38)
    head(f,'BATTLE',n); f.end()
f.palette(HALL); f.jump(LOOP); f.save('INTRO2')
print('forms a picture',np1//(53+N),np2//(2*N),f.prims//(N+16))
# ==== letters, texts and the rest
F=bytearray(32*224)
for c in range(33,127):
    ch=chr(c)
    if ch in L:
        for add,d in((0,0),(128,1)):
            g=np.zeros((8,8),int)
            for j,w in enumerate(L[ch].split()):
                for i in range(5):
                    if int(w,16)>>(4-i)&1: g[j+d,1+i+d]=15
            k=(c+add-32)*32; F[k:k+32]=bytes(int(g[j,2*i])<<4|int(g[j,2*i+1]) for j in range(8) for i in range(4))
open(OUT+'/FB_TXT.FNT','wb').write(F); o=b''; t=b''
for s in strings: o+=be(len(t)); t+=s.encode('latin1')+b'\n'
open(OUT+'/ENGCINE.BIN','wb').write(o); open(OUT+'/ENGCINE.TXT','wb').write(t)
open(OUT+'/LEVEL1.MAP','wb').write(b'Flashback Engine Benchmark. Open this file in the emulator. It holds no level: the run is in the .CMD and .POL files.\n')
# ==== music: Protracker modules of our own
PER=[856,808,762,720,678,640,604,570,538,508,480,453,428,404,381,360,339,320,302,285,269,254,240,226,214,202,190,180,170,160,151,143,135,127,120,113]
RT=3546895/428.; x=np.arange(int(RT*.7))/RT
def tone(v,hz):
    p=(hz*x)%1; e=np.minimum(1,x*300)*np.minimum(1,(.7-x)*30)
    return [lambda:(np.where(p<.5,1,-1)*.5+(2*((hz*1.004*x)%1)-1)*.5)*np.exp(-x*3),lambda:(1-4*abs(p-.5))*np.exp(-x*5),lambda:np.tanh(2.2*np.sin(2*pi*p)+.8*(2*p-1))*np.exp(-x*3)][v]()*e
r=np.random.RandomState(2); y=x[:1600]; drums=[np.sin(2*pi*(46*y+3.4*(1-np.exp(-y*34))))*np.exp(-y*17),(r.rand(1600)*2-1)*np.exp(-y*24)*.7+np.sin(2*pi*185*y)*np.exp(-y*28)*.5,np.diff(np.append(r.rand(1600)*2-1,0))*np.exp(-y*60)*.6]
ROOT=(84,72,36); SAM=[tone(v,440*2**((ROOT[v]-69)/12)) for v in range(3)]+drums
def module(name,kind,pats,tempo,order):
    P=[]; nt=tune.tune(kind,max(16,pats*4))
    for p in range(pats):
        g=[[0]*4 for _ in range(64)]
        for t,l,v,m,a in nt:
            if p*64<=t<p*64+64 and v<3:
                per=PER[int(np.clip(m-ROOT[v]+12,0,35))]; g[t-p*64][v]=per<<16|(v+1)<<12|0xC00|int(a/127*(44,30,56)[v])
        for t,l,v,m,a in nt:
            if p*64<=t<p*64+64 and v==3:
                k={36:4,38:5}.get(m,6)
                if g[t-p*64][3]==0 or k<6: g[t-p*64][3]=428<<16|k<<12|0xC00|(24 if k==6 else 60)
        P.append(b''.join(struct.pack('>I',q) for w in g for q in w))
    g=[[0]*4 for _ in range(64)]; g[0]=[0xC00,0xC00,0xF00|32,0xF1F]; P.append(b''.join(struct.pack('>I',q) for w in g for q in w)) # silence, two and a half minutes long
    # speed and tempo go into the first line of every pattern, because the engine jumps back once in "intro"
    for p in range(pats):
        a=bytearray(P[p])
        for c,e in((1,0xF06),(2,0xF00|tempo)): q=struct.unpack('>I',a[c*4:c*4+4])[0]; a[c*4:c*4+4]=struct.pack('>I',(q&0xfffff000)|e)
        P[p]=bytes(a)
    order=[p if p>=0 else pats for p in order]; order+= [pats]*(120-len(order)); d=name.encode().ljust(20,b'\0'); s=b''
    for i in range(31):
        if i<6: b=np.clip(np.round(SAM[i]/abs(SAM[i]).max()*110),-127,127).astype(np.int8); b[:2]=0; b=b[:len(b)&~1].tobytes(); d+=(b'own sound %d'%(i+1)).ljust(22,b'\0')+be(len(b)//2)+bytes((0,(44,20,48,60,60,24)[i]))+be(0,1); s+=b
        else: d+=bytes(22)+be(0)+b'\0\0'+be(0,1)
    open(OUT+'/'+name,'wb').write(d+bytes((len(order),127))+bytes(order).ljust(128,b'\0')+b'M.K.'+b''.join(P)+s)
module('logo',2,2,132,[0,1])
module('intro',0,3,152,[0,1,2]) # the engine plays 0 1 2 1 2, 31.6 seconds; then silence
