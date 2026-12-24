"""gen.py OUTFILE : makes the LowRes NX program: pictures, maps and the text of game.bas"""
import sys,os,re,random
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here if os.path.exists(here+'/art.py') else here+'/../common')
from art import *; import art
from letters import L
from tune import tune
rnd=random.Random(5); rgb=lambda c:np.array([c>>4&3,c>>2&3,c&3],float)*85
C=lambda r,g,b:r*16+g*4+b
RED,BLUE,VIO,GRN,FIRE=(C(1,0,0),C(3,1,0),C(3,3,2)),(C(0,0,2),C(1,2,3),C(3,3,3)),(C(1,0,2),C(2,1,3),C(3,3,2)),(C(0,1,0),C(0,2,0),C(2,3,1)),(C(2,0,0),C(3,2,0),C(3,3,2))
GREY=(C(1,1,1),C(2,2,2),C(3,3,3)); PALS=[
 [(C(1,1,1),C(2,2,2),63),BLUE,VIO,GRN,FIRE,(C(2,2,3),C(3,3,3),63),(C(1,1,1),C(2,2,1),C(3,3,1)),(C(3,2,1),C(1,2,0),C(0,1,0))],
 [(C(1,1,1),C(2,2,2),63),RED,BLUE,(C(1,1,0),C(3,2,0),C(3,3,3)),FIRE,GRN,(C(1,1,1),C(0,2,0),63),(C(1,1,2),C(1,2,2),C(3,3,3))],
 [(C(1,1,1),C(2,2,2),63),RED,GRN,BLUE,GREY,FIRE,(C(1,1,1),C(2,1,1),C(2,2,1)),GREY],
 [(C(1,1,1),C(2,2,2),63),(C(1,0,0),C(2,1,0),C(3,2,1)),(C(1,0,0),C(1,0,0),C(2,1,1)),(C(0,1,1),C(0,2,2),C(2,3,3)),(C(0,0,1),C(0,1,1),C(1,2,2)),(C(1,1,1),C(2,1,1),C(3,3,2)),(C(1,1,1),C(2,2,1),C(3,3,1)),(C(0,0,1),C(2,2,2),C(3,3,3))]]
sh=[np.zeros((96,128),int) for _ in range(4)]
def spr(p,ch,w,h,pal,a,k):   # a picture into the characters, its light parts to the light colours
    P=np.array([rgb(c) for c in PALS[p][pal]]); g=np.asarray(a,float); d=((g[:,:,None]-P)**2).sum(-1); bay=np.tile([[0,2],[3,1]],(h//2,w//2))*2600.; q=np.sort(d,2); i=np.argsort(d,2); o=np.where((q[...,1]-q[...,0]<bay*.7),i[...,1],i[...,0])+1
    o=np.where(np.asarray(k)>.5,o,0); y,x=ch//16*8,ch%16*8; sh[p][y:y+h,x:x+w]=o
def fig(p,ch,s,pal,m,yaw=0.,sc=.5,foot=None,pitch=0.): spr(p,ch,s,s,pal,*pic(m,s,s,yaw,sc,foot,pitch))
up=lambda m,z:moved(m,t=(0,0,z))
for s,ch,k in((32,64,.56),(16,68,.28)): fig(0,ch,s,3,tree(0),0,k)
sh[0][48:56,32:40]=np.array([[int(c) for c in r] for r in('00022000','00223200','02232220','02222210','00211100','00011000','00011000','00010000')])
for i in range(4): spr(0,72+i*2,16,16,4,*blast(i,4,16))
A,B=('00000003','30000330','22222232','12222221','01112200','00011220','00000011','00000000'),('00000000','00033000','00322300','02222220','22322322','01111110','00100100','00000000')
for k,r in enumerate((A,B)): sh[0][48:56,40+k*8:48+k*8]=[[int(c) for c in l] for l in r]
sh[0][48:56,56:64]=[[int(c) for c in l] for l in('00000000','00022000','00233200','02333320','02333320','00233200','00022000','00000000')]
fig(0,128,32,1,up(ship('blue',1),14),2.6,.62,24,.25); fig(0,132,32,2,up(saucer(.2),12),0,.62,24,.25); fig(0,136,32,1,up(ship('blue',0),14),-2.4,.62,24,.3); fig(0,140,16,1,up(ship('blue',1),14),2.6,.32,12,.25); fig(0,142,16,2,up(saucer(.2),12),0,.32,12,.25)
fig(1,128,32,1,car('red'),pi,.52,28,.12); fig(1,132,16,1,car('red'),pi,.26,14,.12); sh[1][64:72,48:56]=[[int(c) for c in l] for l in('00000000','00333300','03111130','22222222','23222232','22222222','11000011','00000000')]; sh[1][64:72,56:64]=sh[0][48:56,32:40]
fig(1,136,32,5,tree(0),0,.56); fig(1,140,16,5,tree(0),0,.28)
for i in range(2):
    fig(2,64+i*2,16,1,walker(i/2+.1,'red'),1.2,.27); fig(2,68+i*2,16,2,beast(i/2,'green'),.7,.3); fig(2,128+i*2,16,4,robot(i/2),.6,.24)
fig(2,74,16,1,walker(.2,'red',0,1.),1.2,.3,12); spr(2,78,16,16,5,*pic([egg((0,0,0),(3,3,3),(255,230,120),g=1.)],16,16,0,1.,8))
for i in range(3): spr(2,136+i*2,16,16,5,*blast(i,3,16))
rb=[(k,c,z,q,np.minimum(255,np.array(col)*1.5),g) for k,c,z,q,col,g in robot(.2)]; fig(3,64,32,7,rb,.3,.46); fig(3,68,16,7,rb,.3,.23); sh[3][32:40,64:72]=[[int(c) for c in l] for l in('00111100','00122100','00111100','01133110','01211210','01111110','00100100','00100100')]; sh[3][32:40,72:80]=sh[0][48:56,56:64]; spr(3,74,16,16,6,*blast(1,3,16))
spr(3,136,32,32,0,*pic([box((0,0,20),(7,5,26),(150,150,150),g=.7),box((0,0,46),(4,3.4,8),(78,84,100),g=.6),box((5,0,30),(3,1.2,14),(240,240,240),g=.4),egg((0,0,55),(4,3.4,4),(255,255,255),g=1.)],32,32,.3,.55,32))
# backgrounds: a picture of 0-3 cut into characters, the same ones only once
def cut(p,im,first,last,pal,flip=True):
    seen={np.zeros((8,8),int).tobytes():(0,0)}; n=first; o=b''
    for y in range(0,im.shape[0],8):
        for x in range(0,im.shape[1],8):
            t=im[y:y+8,x:x+8].copy(); hit=None
            for f in((0,1,2,3) if flip else (0,)):
                q=t[:,::-1] if f&1 else t; q=q[::-1] if f&2 else q; k=q.copy().tobytes()
                if k in seen: hit=(seen[k][0],f); break
            if hit is None:
                assert n<=last,('characters',p,n); seen[t.tobytes()]=(n,0); sh[p][n//16*8:n//16*8+8,n%16*8:n%16*8+8]=t; hit=(n,0); n+=1
            pl=pal(y,x) if callable(pal) else pal; o+=bytes((hit[0],pl|hit[1]<<3))
    print('scene',p+1,'background characters',n-first); return o
def land():            # heights at the corners of the cells: 0 water 1 grass 2 wood
    n=noise(32,32,8,24,3); c=(n>np.quantile(n,.5)).astype(int)+(n>np.quantile(n,.82)); im=np.zeros((256,256),int)
    for y in range(32):
        for x in range(32):
            a,b,d,e=c[y,x],c[y,(x+1)%32],c[(y+1)%32,x],c[(y+1)%32,(x+1)%32]; u,v=np.meshgrid((np.arange(8)+.5)/8,(np.arange(8)+.5)/8); f=(a*(1-u)+b*u)*(1-v)+(d*(1-u)+e*u)*v
            t=np.where(f<.42,0,np.where(f<.6,1,np.where(f<1.4,2,3))); q=(np.arange(8)[:,None]*3+np.arange(8)*5)%13==0; im[y*8:y*8+8,x*8:x*8+8]=np.where((t==2)&q,3,np.where((t==3)&q,2,np.where((t==0)&((np.arange(8)[:,None]%8==3)&(np.arange(8)//3%3==1)),0,t)))
    return im
m0=cut(0,land(),16,63,7)
sh[0][0:8,80:88]=[[int(c) for c in l] for l in('00000000','00001110','00122221','01222222','12222322','22223322','12222221','01111110')]; sh[0][0:8,88:96]=[[int(c) for c in l] for l in('00000000','01110000','12222110','22233221','22222222','22222222','12222221','01111110')]
r=np.zeros((128,256),int); hl=noise(256,16,32,9,4)[0]; X=np.arange(256)
for y in range(56): r[y]=np.where(y>=54-np.round((hl-.2)*36/2)*2,np.where((y<56-(hl-.2)*36+4)&(hl>.55),3,np.where((X//2+y//2)%4==0,2,1)),0) if y>=24 else 0
for y in range(56,128):
    w=6+(y-56)*1.02; d=abs(X-127.5); e=max(1.5,w*.1); r[y]=np.where(d>w,2,np.where(d>w-e,3,np.where((d<max(.6,w*.03)),3,1)))
m1=cut(1,r,1,127,lambda y,x:7 if y<56 else 6)
f=np.zeros((256,256),int); ST=[index(surface(k,16,16,3),np.array([rgb(c) for c in PALS[2][6]]),(),20)+1 for k in('slab','stone')]
f=np.tile(np.block([[ST[0],ST[0],ST[1],ST[1]]]),(16,4)); f=np.where((np.arange(256)[:,None]//32)%2==1,np.roll(f,32,1),f); m2=cut(2,f,1,63,6)
for k in range(3):       # three walls of two characters and the slanted edges
    for j in range(2):
        t=np.full((8,8),2)
        if k==0: t[3]=1; t[7]=1; t[:3,3 if j else 7]=1; t[4:7,6 if j else 2]=1; t[0,:3]=3
        elif k==1: t[0]=3; t[:,0]=3; t[7]=1; t[:,7]=1; t[3:5,3:5]=1 if j else 3
        else: t[(np.arange(8)[:,None]+np.arange(8)*(1 if j else -1))%4==0]=1; t[0]=3
        q=3+k*2+j; sh[3][0:8,q*8:q*8+8]=t
for i in range(8): t=np.full((8,8),2); t[:i]=0; t[i]=3; sh[3][8:16,i*8:i*8+8]=t
def chars(a): return b''.join(np.packbits(a[y:y+8,x:x+8]&1,axis=1).tobytes()+np.packbits(a[y:y+8,x:x+8]>>1,axis=1).tobytes() for y in range(0,a.shape[0],8) for x in range(0,128,8))
font=np.zeros((32,128),int)
for i in range(64):
    for y,h in enumerate(L.get(chr(32+i),'').split()):
        for x in range(5):
            if int(h,16)>>(4-x)&1: font[i//16*8+y,i%16*8+1+x]=3
def grad(stops): return [int(round(np.interp(i,[s[0] for s in stops],[s[1][0] for s in stops]))) *16+int(round(np.interp(i,[s[0] for s in stops],[s[1][1] for s in stops])))*4+int(round(np.interp(i,[s[0] for s in stops],[s[1][2] for s in stops]))) for i in range(128)]
SKY=grad([(0,(0,1,2)),(24,(1,2,3)),(47,(2,3,3)),(48,(1,2,3)),(60,(0,2,3)),(80,(0,1,3)),(127,(0,1,2))])+grad([(0,(0,0,2)),(30,(1,1,3)),(48,(3,2,2)),(55,(3,3,2)),(56,(0,1,0))])+grad([(0,(0,0,0)),(40,(0,0,1)),(63,(0,0,0)),(64,(0,0,0)),(80,(1,1,1)),(127,(2,1,1))])
M=16; g=[[1]*M for _ in range(M)]; N=15; s=[(1,1)]; g[1][1]=0
while s:
    x,y=s[-1]; z=[(a,b) for a,b in((2,0),(-2,0),(0,2),(0,-2)) if 0<x+a<N and 0<y+b<N and g[y+b][x+a]]
    if not z: s.pop(); continue
    a,b=rnd.choice(z); g[y+b//2][x+a//2]=g[y+b][x+a]=0; s.append((x+a,y+b))
for _ in range(24):
    x,y=rnd.randrange(1,N-1),rnd.randrange(1,N-1)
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
way=way[:26]; free=[(x,y) for y in range(N) for x in range(N) if not g[y][x] and (x,y) not in way[:3] and min(abs(x-a)+abs(y-b) for a,b in way)<3]; rnd.shuffle(free)
ROM={1:('PALETTES',bytes(sum(([0]+list(p) for q in PALS for p in q),[]))),2:('FLIGHT CHARACTERS',chars(sh[0])),4:('RACE CHARACTERS',chars(sh[1])),5:('CROWD CHARACTERS',chars(sh[2])),6:('BATTLE CHARACTERS',chars(sh[3])),3:('LAND',m0),7:('SKIES',bytes(SKY)),8:('LETTERS',chars(font)),9:('ROAD',m1),10:('FLOOR',m2),
 11:('HALLS',bytes((1+(x//3+y//3*2)%3) if g[y][x] else 0 for y in range(M) for x in range(M))),12:('WAY',bytes(sum(map(list,way),[]))),13:('ROBOTS',bytes(sum(map(list,free[:16]),[])))}
print('data',sum(len(d) for _,d in ROM.values()),'of 32768')
b=open(here+'/game.bas').read(); e=here+'/expected.txt'; b=re.sub(r'(?<![\d\w.])\.(\d)',r'0.\1',b).replace('@CHECK@',open(e).read().strip() if os.path.exists(e) else '-')
o=[]
for l in b.split('\n'): o+=[l] if l.startswith("'") or '"' in l and ' : ' not in l else [q.strip() for q in l.split(' : ')]
t=[[0,0] for _ in range(32)]
for a,l,v,n,loud in tune(0,16):
    if a%2==0 and a<128 and v in(0,2): t[a//4%32 if a<128 else 0][0 if v==0 else 1]=int(np.clip(n-23+(12 if v else 0),1,96))
o.append('DATA '+','.join('%d,%d'%tuple(q) for q in t)+'\n')
for k in sorted(ROM): h=ROM[k][1].hex().upper(); o.append('#%d:%s\n'%(k,ROM[k][0])+'\n'.join(h[i:i+64] for i in range(0,len(h),64))+'\n')
open(sys.argv[1],'w').write('\n'.join(o))
