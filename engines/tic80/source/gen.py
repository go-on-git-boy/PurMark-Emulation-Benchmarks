"""gen.py OUTFILE : makes the TIC-80 cartridge"""
import sys,os,random,struct
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here if os.path.exists(here+'/art.py') else here+'/../common')
from art import *; import art
rnd=random.Random(5); P=np.array([(0,0,0),(24,22,38),(178,48,48),(236,120,58),(250,206,104),(126,190,82),(72,148,72),(36,98,72),(58,48,92),(48,82,158),(76,130,206),(136,190,232),(246,246,240),(168,178,190),(108,114,130),(62,66,82)],float)
ix=lambda a,d=0:index(a,P,(0,),d); sh=np.zeros((256,128),int)
def put(x,y,a,k=None,d=0): i=ix(a,d); i=np.where(k,i,0) if k is not None else i; h,w=i.shape; sh[y:y+h,x:x+w]=i
def spr(x,y,w,h,m,yaw=0.,s=.5,foot=None,pitch=0.): put(x,y,*pic(m,w,h,yaw,s,foot,pitch))
for k,n in enumerate(('brick','tech','stone','wood')): put(k*32,0,surface(n,32,32,3),d=26)
for k,n in enumerate(('slab','marble','road','grass')): put(k*32,32,surface(n,32,32,3),d=26)
for i in range(4): put(i*24,64,*blast(i,4,24)); spr(i*24,128,24,32,walker(i/4,'red'),.5,.5); spr(i*24,160,24,32,walker(i/4,'blue'),.5,.5)
for i in range(2): spr(i*32,192,32,24,beast(i/2,'green'),-.95,.46); spr(i*24,216,24,32,robot(i/2),.25,.41)
spr(64,192,40,24,car('red'),pi,.6,None,.12); spr(48,216,32,40,tree(0),0,.5); spr(80,216,48,28,moved(ship('blue',1),t=(0,0,16)),2.6,.46,20,.25); spr(96,128,32,18,moved(saucer(.2),t=(0,0,14)),0,.42,14,.25); spr(96,148,32,16,walker(.2,'red',0,1.),1.2,.42,14); spr(104,164,10,28,lamp(),0,.44)
spr(96,64,16,16,[egg((0,0,0),(5,5,5),(255,230,120),g=1.),egg((0,0,0),(3,7,3),(255,255,220))],0,1.,8); spr(0,88,32,40,[box((0,0,20),(7,5,26),(120,128,146),g=.7),box((0,0,46),(4,3.4,8),(78,84,100),g=.6),box((5,0,30),(3,1.2,14),(230,140,50),g=.4),egg((0,0,55),(4,4.4,4),(120,215,255),g=.6),box((0,12,10),(5,8,8),(200,60,50))],0,.68,40,.5)
def tiles(a): return b''.join(bytes(int(a[y+j,x+i])|int(a[y+j,x+i+1])<<4 for j in range(8) for i in range(0,8,2)) for y in range(0,a.shape[0],8) for x in range(0,128,8))
mp=np.zeros((136,240),int)
for y in range(136):
    for x in range(240):
        g=x<3 or y<4 or x>=132 or y>=102; k=3 if g else (x//4+y//4)&1; mp[y,x]=64+k*4+x%4+(y%4)*16 if x<136 else ((x//8+y//8)&1)*8+4+x%4+(y%4)*16 # right part: ceiling of BATTLE
n=noise(32,32,8,21,4); L_=np.clip((n-.42)*760,0,255).astype(int); M=15; g=[[1]*M for _ in range(M)]; s=[(1,1)]; g[1][1]=0
while s:
    x,y=s[-1]; z=[(a,b) for a,b in((2,0),(-2,0),(0,2),(0,-2)) if 0<x+a<M and 0<y+b<M and g[y+b][x+a]]
    if not z: s.pop(); continue
    a,b=rnd.choice(z); g[y+b//2][x+a//2]=g[y+b][x+a]=0; s.append((x+a,y+b))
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
way=way[:30]; free=[(x,y) for y in range(M) for x in range(M) if not g[y][x] and (x,y) not in way[:4]]; rnd.shuffle(free)
j=lambda n,v:'%s={%s}\n'%(n,','.join(str(int(i)) for i in v)); e=here+'/expected.txt'
code=open(here+'/game.lua').read()+'-- made by gen.py\n'+j('LAND',L_.ravel())+'MN=%d\n'%M+j('MAZE',[(1+(x//3+y//3*2)%4) if g[y][x] else 0 for y in range(M) for x in range(M)])+j('WAY',sum(map(list,way),[]))+j('BOTS',sum(map(list,free[:64]),[]))+('MEASURE=%s\n'%os.environ['FIRST'] if 'FIRST' in os.environ else '')+'CHECK=0x%s\n'%(open(e).read().strip() if os.path.exists(e) else '0')
def wave(f): v=[int(np.clip(round(7.5+7.5*f(i/32)),0,15)) for i in range(32)]; return bytes(v[i]|v[i+1]<<4 for i in range(0,32,2))
wv=wave(lambda t:1 if t<.5 else -1)+wave(lambda t:1-2*t)+wave(lambda t:sin(2*pi*t)*.8+.3*sin(6*pi*t))+bytes(16)
def smp(w,dec,pitch=0): b=b''; 
def smp(w,dec,drop=0): return b''.join(bytes((min(15,int(i*dec))|w<<4,(0)|((-min(7,i*drop))&15)<<4)) for i in range(30))+bytes((0x08&0,0,0,0,0,0))
sf=smp(0,.7)+smp(1,1.6)+smp(2,.45)+smp(3,1.8)
ch=lambda t,b:bytes((t,))+struct.pack('<HB',len(b)&0xffff,0)+b
assert len(code)<65536; open(sys.argv[1],'wb').write(ch(12,P.astype(np.uint8).tobytes())+ch(1,tiles(sh[:128]))+ch(2,tiles(sh[128:]))+ch(4,bytes(mp.ravel().astype(np.uint8)))+ch(10,wv)+ch(9,sf)+ch(5,code.encode())); print('code',len(code))
