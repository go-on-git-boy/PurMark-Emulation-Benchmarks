"""gen.py OUT.p8 : makes the PICO-8 cartridge. Python 3 with numpy"""
import sys,os,random,math
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here)
from art import *
from collections import deque
P=np.array([(0,0,0),(29,43,83),(126,37,83),(0,135,81),(171,82,54),(95,87,79),(194,195,199),(255,241,232),(255,0,77),(255,163,0),(255,236,39),(0,228,54),(41,173,255),(131,118,156),(255,119,168),(255,204,170)],float)
sh=np.zeros((128,128),int)
def put(x,y,a,k=None,d=0): i=index(a,P,(0,),d); i=np.where(k,i,0) if k is not None else i; h,w=i.shape; assert not sh[y:y+h,x:x+w].any(),(x,y); sh[y:y+h,x:x+w]=i
def spr(x,y,w,h,m,yaw=0.,s=.5,foot=None,pitch=0.): put(x,y,*pic(m,w,h,yaw,s,foot,pitch)); return [x,y,w,h]
for k,n in enumerate(('brick','stone','wood','metal')):
    t=surface(n,16,16,3) if n!='metal' else surface('metal',32,32,3)[::2,::2]
    put(k*16,0,t*1.1,d=20); put(64+k*16,0,t*.6,d=20)
BR=np.array([[((y%4==3)*2) or (2 if (x+(y//4%2)*4)%8==7 else 9 if y%4==0 and (x*5+y)%3==0 else 4) for x in range(16)] for y in range(16)]); sh[0:16,0:16]=BR; sh[0:16,64:80]=np.choose(BR==4,[np.choose(BR==9,[1,4]),2]) # bricks, light and in the shade
f={}
f['tree']=spr(0,16,24,32,tree(0),0,.38); f['robot']=[spr(24,16,24,32,robot(0),.25,.42),spr(48,16,24,32,robot(.5),.25,.42)]; f['walker']=spr(72,16,24,32,walker(.2,'red'),.4,.46)
f['gun']=spr(96,16,32,32,[box((0,0,14),(9,11,20),(150,158,172),g=.7),box((0,0,40),(5,7,12),(104,110,130),g=.6),box((9,0,24),(3,3,16),(240,150,50),g=.4),box((0,-12,18),(6,4,10),(200,60,50)),box((0,12,18),(6,4,10),(200,60,50)),egg((0,0,53),(5,6,4),(120,215,255),g=.6)],0,.56,32,.5)
f['car']=spr(0,48,32,16,car('red'),pi,.68,17,.1); f['car2']=spr(32,48,32,16,car('gold'),pi,.68,17,.1); f['me']=spr(64,48,32,20,car('blue'),pi,.7,19,.25); f['ship']=spr(96,48,32,16,moved(ship('red',1),t=(0,0,14)),2.6,.4,14,.25)
f['saucer']=spr(0,64,32,16,moved(saucer(.2),t=(0,0,14)),0,.5,15,.25); f['glider']=spr(32,68,32,20,moved(ship('blue',1),t=(0,0,16)),pi,.5,17,.4); f['lamp']=spr(64,68,8,24,lamp(),0,.37)
f['shot']=spr(72,68,8,8,[egg((0,0,0),(5,5,5),(255,230,60)),egg((0,0,0),(3,7,3),(255,255,220))],0,.7,4)
f['blast']=[]
for i in range(4): put(i*16+(64 if i>1 else 0)*0,96-16+8,np.zeros((8,16,3)),np.zeros((8,16),bool)) if 0 else None
for i,(x,y) in enumerate(((80,68),(96,68),(112,68),(80,84))[:3]+((0,80),)): put(x,y,*blast(i,4,16)); f['blast'].append([x,y,16,16])
for k,c in enumerate(('red','blue')):
    for i in range(4): spr(k*64+i*16,96,16,16,walker(i/4,c,horn=0),.6,.25)
for i in range(4): spr(i*16,112,16,16,beast(i/4,'green'),-.9,.3)
for k,n in enumerate(('slab','marble')): put(64+k*16,112,surface(n,16,16,4),d=12)
mp=np.zeros((32,128),int)
for y in range(32):
    for x in range(128): mp[y,x]=232+((x//2+y//2)&1)*2+x%2+y%2*16
rnd=random.Random(5); M=16; g=[[1]*M for _ in range(M)]; s=[(1,1)]; g[1][1]=0
while s:
    x,y=s[-1]; z=[(a,b) for a,b in((2,0),(-2,0),(0,2),(0,-2)) if 0<x+a<M-1 and 0<y+b<M-1 and g[y+b][x+a]]
    if not z: s.pop(); continue
    a,b=rnd.choice(z); g[y+b//2][x+a//2]=g[y+b][x+a]=0; s.append((x+a,y+b))
for _ in range(34):
    x,y=rnd.randrange(1,M-2),rnd.randrange(1,M-2)
    if (x+y)&1: g[y][x]=0
for a,b in((4,4),(10,4),(4,10),(10,10)):
    for j in(-1,0,1):
        for i in(-1,0,1): g[b+j][a+i]=0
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
for t in((4,4),(10,4),(13,7),(10,10),(4,10),(1,13),(1,1)): way+=go(way[-1],t)[1:]
free=[(x,y) for y in range(M) for x in range(M) if not g[y][x] and (x,y) not in way[:3]]; rnd.shuffle(free)
def lua(v): return '{'+','.join(lua(x) if isinstance(x,list) else str(x) for x in v)+'}'
e=here+'/check.txt'; right=open(e).read().strip().lower() if os.path.exists(e) else ''
head='-- tables and places of the pictures, made by gen.py\nsine="'+''.join('%02x'%(128+round(127*math.sin(i*math.pi/128))) for i in range(256))+'"\nmazes="'+''.join(str((1+(x//3+y//3*2)%4) if g[y][x] else 0) for y in range(M) for x in range(M))+'"\nfrees="'+''.join('%02x'%(y*16+x) for x,y in free[:48])+'"\nways="'+''.join('%02x'%(y*16+x) for x,y in way)+'"\nright="'+right+'"\n'+''.join(k+'='+lua(v)+'\n' for k,v in f.items())
code=head+open(here+'/game.lua').read()
# sounds: (pitch, wave, loudness, effect) of 32 notes
def snd(speed,n): assert len(n)==32; return '01%02x0000'%speed+''.join('%02x%x%x%x'%q for q in n)
bas=[9,9,5,7]; S=[]
for b in bas: S.append(snd(12,[(b+(12 if i%8==6 else 0),3,5 if i%2==0 else 3,0) for i in range(32)]))
for k,b in enumerate(bas): S.append(snd(12,[(b+24+(0,7,12,15,12,7,3,7)[(i+k)%8],5,3,0) if i%4!=3 else (0,0,0,0) for i in range(32)]))
S.append(snd(12,[(12,6,5,0) if i%8==0 else (50,6,3,0) if i%8==4 else (0,0,0,0) for i in range(32)]))
S.append(snd(4,[(max(4,40-3*i),6,max(0,6-i//2),0) if i<12 else (0,0,0,0) for i in range(32)]))
music=['%02x %02x%02x%02x44'%(1 if k==0 else 2 if k==3 else 0,k,4+k,8) for k in range(4)]
D='0123456789abcdef'
o='pico-8 cartridge // http://www.pico-8.com\nversion 29\n__lua__\n'+code
o+='__gfx__\n'+''.join(''.join(D[v] for v in r)+'\n' for r in sh)+'__map__\n'+''.join(''.join('%02x'%v for v in r)+'\n' for r in mp)+'__sfx__\n'+'\n'.join(S)+'\n__music__\n'+'\n'.join(music)+'\n'
open(sys.argv[1],'w').write(o); print('code',len(code))
