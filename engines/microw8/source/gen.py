"""gen.py uw8|w4 OUTDIR : pictures, tables and letters as data.h"""
import sys,os,random
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here if os.path.exists(here+'/art.py') else here+'/../common')
from art import *; import art
K,OUT=sys.argv[1:3]; W4=K=='w4'; o=[]; rnd=random.Random(5)
P=art.PAL.copy(); lum=lambda a:np.clip((np.asarray(a,float)@np.array([.30,.55,.15]))/255*1.16,0,1)
ix=lambda a:(np.clip(lum(a)**.9*56,1,56).astype(int) if W4 else index(a,P,(0,)))
def arr(n,a,t='u8'): a=np.asarray(a).ravel(); o.append('static const %s %s[%d]={%s};'%(t,n,len(a),','.join(map(str,a.astype(int)))))
def df(**k): o.extend('#define %s %s'%(a,b) for a,b in k.items())
arr('SIN',[round(4096*sin(2*pi*i/256)) for i in range(256)],'s16')
# letters
G=[]
for c in range(32,96): r=L.get(chr(c)) ; G.append([int(v,16) for v in r.split()] if r else [0]*7)
o.append('static const u8 FONT[64][7]={%s};'%','.join('{%s}'%','.join(map(str,g)) for g in G))
# figures
px=[]; tab=[]
def spr(name,m,w,h,yaw=0.,scale=1.,foot=None,pitch=0.):
    a,k=pic(m,w,h,yaw,scale,foot,pitch); i=ix(a); i=np.where(k,np.maximum(i,1),0); ys=np.where(k.any(1))[0]; xs=np.where(k.any(0))[0]; i=i[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; tab.append((i.shape[1],i.shape[0],len(px))); px.extend(i.ravel().tolist())
    if name: df(**{name:len(tab)-1})
    return i.shape
q=.42 if W4 else 1.; S=lambda v:max(4,int(round(v*q)))
wn=3 if W4 else 6; bn=2 if W4 else 4; rn=2 if W4 else 4
for i in range(wn): spr('WALK' if i==0 else None,walker(i/wn,'red'),S(48),S(64),.5,q*.95)
for i in range(bn): spr('BEAST' if i==0 else None,beast(i/bn,'green'),S(64),S(52),-.95,q)
for i in range(rn): spr('ROBOT' if i==0 else None,robot(i/rn),S(56),S(64),.25,q*.85,None if 0 else S(64))
spr('FALL',walker(.2,'red',0,1.),S(80),S(40),1.2,q*.95,S(34)); spr('SAUCER',moved(saucer(.2),t=(0,0,14)),S(80),S(44),0,q*.95,S(32),.25); spr('SHIP',moved(ship('blue',1),t=(0,0,16)),S(96),S(56),2.6,q*.9,S(40),.25); spr('CAR',car('red'),S(72),S(44),pi,q,None,.12); spr('TREE',tree(0),S(72),S(96),0,q*1.2); spr('LAMP',lamp(),S(24),S(72),0,q*1.05)
for i in range(4): c,k=blast(i,4,S(36)); a=np.where(k,np.maximum(ix(c),1),0); tab.append((a.shape[1],a.shape[0],len(px))); px.extend(a.ravel().tolist()); (df(BLAST=len(tab)-1) if i==0 else None)
spr('SHOT',[egg((0,0,0),(5,5,5),(255,230,120),g=1.),egg((0,0,0),(3,7,3),(255,255,220))],S(16),S(16),0,q,S(8)); spr('GUN',[box((0,0,20),(7,5,26),(120,128,146),g=.7),box((0,0,46),(4,3.4,8),(78,84,100),g=.6),box((5,0,30),(3,1.2,14),(230,140,50),g=.4),egg((0,0,55),(4,4.4,4),(120,215,255),g=.6),box((0,12,10),(5,8,8),(200,60,50))],S(64),S(88),.0,q*1.45,S(88),.5)
arr('PIX',px); o.append('static const u16 SPR[%d][3]={%s};'%(len(tab),','.join('{%d,%d,%d}'%t for t in tab)))
# walls and floor
TN=32 if W4 else 64
tx=[ix(surface(n,TN,TN,3)) for n in('brick','metal','stone','wood','tech')]; arr('TEX',np.concatenate([t.ravel() for t in tx])); FN=32 if W4 else 128
f=np.zeros((FN,FN,3)); h=FN//2; a=surface('marble',FN,FN,3); b=surface('slab',FN,FN,3); f=np.where(((np.arange(FN)[:,None]//h+np.arange(FN)[None]//h)&1)[...,None]>0,a,b); f[0]*=.5; f[h]*=.5; f[:,0]*=.5; f[:,h]*=.5; arr('FLR',ix(f))
# land
N=64 if W4 else 128; n=noise(N,N,N//4,21,5); n2=noise(N,N,N//16,7,3); H_=np.clip((n-.42)*620,0,255); gx=np.roll(H_,1,1)-H_; gy=np.roll(H_,1,0)-H_; lit=np.clip(1+(gx+gy)*.012*(N/64),.45,1.5)[...,None]; wat=H_<=2; c=np.where((H_>170)[...,None],(236,240,250),np.where((H_>105)[...,None],(142,124,104),np.where((H_<16)[...,None],(222,202,136),(88,156,66)))).astype(float); c=c*(.8+.4*n2[...,None])*lit; c[wat]=mix((36,84,170),(80,140,214),n2)[wat]; t=(n2>.62)&(H_>20)&(H_<110); c[t]=(38,96,44); H2=H_+np.where(t,16,0); arr('HGT',np.clip(H2,0,255)); arr('COL',ix(np.clip(c,0,255)))
# maze
M=15; g=[[1]*M for _ in range(M)]; st=[(1,1)]; g[1][1]=0
while st:
    x,y=st[-1]; z=[(dx,dy) for dx,dy in((2,0),(-2,0),(0,2),(0,-2)) if 0<x+dx<M and 0<y+dy<M and g[y+dy][x+dx]]
    if not z: st.pop(); continue
    dx,dy=rnd.choice(z); g[y+dy//2][x+dx//2]=g[y+dy][x+dx]=0; st.append((x+dx,y+dy))
for _ in range(24):
    x,y=rnd.randrange(1,M-1),rnd.randrange(1,M-1)
    if (x+y)&1: g[y][x]=0
for a,b in((4,4),(10,4),(4,10),(10,10),(7,7)):
    for j in(-1,0,1):
        for i in(-1,0,1): g[b+j][a+i]=0
from collections import deque
def go(a,b):
    q=deque([a]); pr={a:None}
    while q:
        c=q.popleft()
        if c==b: break
        for dx,dy in((1,0),(0,1),(-1,0),(0,-1)):
            e=(c[0]+dx,c[1]+dy)
            if not g[e[1]][e[0]] and e not in pr: pr[e]=c; q.append(e)
    r=[]
    while c: r.append(c); c=pr[c]
    return r[::-1]
way=[(1,1)]
for t in((4,4),(7,7),(10,4),(13,7),(10,10),(4,10)): way+=go(way[-1],t)[1:]
way=way[:30]; free=[(x,y) for y in range(M) for x in range(M) if not g[y][x] and (x,y) not in way[:4]]; rnd.shuffle(free); bots=free[:68]
o.append('static const u8 MAZE[%d][%d]={%s};'%(M,M,','.join('{%s}'%','.join(str((1+(x//3+y//3*2)%5) if g[y][x] else 0) for x in range(M)) for y in range(M)))); o.append('static const u8 WAY[%d][2]={%s};'%(len(way),','.join('{%d,%d}'%p for p in way))); o.append('static const u8 BOTS[%d][2]={%s};'%(len(bots),','.join('{%d,%d}'%p for p in bots)))
c1=lambda r,g_,b:int(ix(np.array([[r,g_,b]],float))[0]); c=lambda *a:c1(*a)
df(MN=M,WAYN=len(way),BOTN=len(bots),LN=N,FN=FN,TN=TN,NS=24 if W4 else 48,FSH=10 if W4 else 8,WALKN=wn,BEASTN=bn,ROBN=rn,CROWDN=48 if W4 else 140,LAYERS=44 if W4 else 128,FOC=160 if W4 else 320,RK=64000//2 if W4 else 96000)
df(GRAS0=c(76,150,60),GRAS1=c(64,130,52),KERB0=c(230,60,50),KERB1=c(240,240,240),ROAD0=c(104,106,116),ROAD1=c(96,98,108),LINE=c(236,236,224),CLOUD=c(226,230,240),HILL0=c(70,96,110),HILL1=c(104,132,140),YEL=60 if W4 else c(255,214,90),WHITE=60 if W4 else c(255,255,255),BLACK=1 if W4 else c(12,12,18))
if W4: df(SKY0=30,SKYN=24,FOGN=30,FOGR=20,DIM=34)
else: df(SKY0=9*16+5,SKYN=10,FOGN=9,FOGR=6,DIM=6)
df(SHIPH=150,SAUCH=130,REL=3,LAMPH=110,TREEH=150,CARH=46,WALKH=150,BEASTH=110,FALLH=70,ROBH=170,FALLH2=70,GUNH=110)
o.append('static const u8 BASS[8]={45,45,41,43,45,48,41,43}; static const u8 ARP[8]={0,7,12,15,12,7,3,7};')
if W4: o.append('static const u8 BAY[16]={0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5};'); o.append('static const u32 PALS[6][4]={%s};'%','.join('{%s}'%','.join('0x%02x%02x%02x'%v for v in p) for p in [((16,20,40),(60,72,120),(150,150,190),(255,240,190)),((14,34,60),(44,108,92),(132,176,120),(236,244,220)),((30,30,50),(76,104,92),(166,160,140),(255,240,214)),((44,20,40),(120,60,70),(206,140,110),(255,240,200)),((14,14,30),(74,48,80),(172,100,90),(255,224,160)),((16,20,40),(60,72,120),(150,150,190),(255,240,190))]))
else: o.append('static const u32 PAL32[256]={%s};'%','.join('0x%08x'%(0xff000000|int(b)<<16|int(g_)<<8|int(r)) for r,g_,b in P))
o.append('#define TITLE "%s"'%('WASM-4' if W4 else 'MICROW8')); e=here+'/expected_%s.txt'%K; o.append('#define CHECK 0x%su'%(open(e).read().strip() if os.path.exists(e) else '0'))
open(OUT+'/data.h','w').write('\n'.join(o)+'\n'); print(K,'figures',len(px),'land',N*N*2)
