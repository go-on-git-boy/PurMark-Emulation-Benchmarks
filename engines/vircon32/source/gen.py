# gen.py OUTDIR : draws all pictures, makes all sounds and the number tables of the game. Everything here is our own work
import sys,math,wave,os
import numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import art,letters
O=sys.argv[1]; pi=math.pi
def png(n,a): Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA' if a.shape[2]==4 else 'RGB').convert('RGBA').save(f"{O}/{n}.png")
def solid(c): return np.dstack([c,np.full(c.shape[:2],255.)])
def cell(sheet,k,m,yaw,scale,foot=122,pitch=.0,z=128):
    c,f=art.pic(m,z,z,yaw,scale,foot,pitch); y,x=k//8*128,k%8*128; sheet[y:y+z,x:x+z,:3]=c; sheet[y:y+z,x:x+z,3]=f*255.
# 0 letters 16 by 24, small things, explosions
s=np.zeros((256,1024,4))
for i in range(64):
    for r,b in enumerate(letters.rows(chr(32+i))):
        for x in range(8):
            if b>>x&1: X,Y=i%64*16+x*2,r*2; s[Y:Y+2,X:X+2]=(255,255,255,255)
y,x=np.mgrid[0:64,0:64]; d=np.hypot(x-31.5,y-31.5)/32
s[32:96,0:64]=np.dstack([np.full((64,64),255.)]*3+[np.clip(1-d,0,1)**2*255])               # glow
s[32:96,64:128]=np.dstack([np.zeros((64,64))]*3+[np.clip(1.6-d*1.6,0,1)*120])              # shadow
s[32:96,128:192]=255                                                                      # white
for k in range(8):
    c,f=art.blast(k,8,128); s[128:256,k*128:k*128+128]=np.dstack([c,f*255.])
png("t0",s)
png("t1",art.sky(1024,360,3,.62)[:360])
# 2 land seen from above, 512 across and repeated once, so that a row may start anywhere
def land(w,h):
    n=art.noise(w,h,256,21,6)+.045; c=np.zeros((h,w,3))
    t={k:np.tile(art.surface(k,256,256,5),(h//256,w//256,1)) for k in('grass','sand','rock','snow','water')}
    c[:]=t['grass']; c=np.where((n<.47)[...,None],t['sand'],c); c=np.where((n<.45)[...,None],t['water'],c); c=np.where((n>.56)[...,None],t['rock'],c); c=np.where((n>.62)[...,None],t['snow'],c)
    f=art.tiles(w,h,128,64,64,8,(150,170,70),(60,90,40),.9,3,.3); m=(n>.49)&(n<.535); return np.where(m[...,None],f,c)*art.bump(n,9)[...,None]
png("t2",np.tile(land(512,1024),(1,2,1)))
def plaza():
    a=np.tile(art.surface('slab',128,128,4),(4,4,1)); y,x=np.mgrid[0:512,0:512]; b=np.tile(art.surface('marble',256,256,2),(2,2,1)); g=np.tile(art.surface('grass',256,256,3),(2,2,1)); r=np.tile(art.surface('brick',128,128,6),(4,4,1))
    a=np.where(((x//64+y//64)%2==0)[...,None],a,b); q=(abs(x-256)<70)&(abs(y-256)<70); a=np.where(((abs(x-256)<78)&(abs(y-256)<78))[...,None],r*1.1,a); return np.where(q[...,None],g,a)
png("t3",np.tile(plaza(),(1,2,1)))
# 4 the road: 1024 across, the road itself 480 to 1, 512 long
def road():
    w,h=1024,512; y,x=np.mgrid[0:h,0:w]; g=np.tile(art.surface('grass',256,256,3),(2,4,1))*np.where((y//128)%2,1.,.86)[...,None]; r=np.tile(art.surface('road',256,256,9),(2,4,1))*np.where((y//64)%2,1.,.93)[...,None]; e=abs(x-511.5)
    c=np.where((e<300)[...,None],np.tile(art.surface('dirt',256,256,2),(2,4,1)),g); k=np.where(((y//32)%2)[...,None],np.array((222,50,46.)),np.array((240,240,240.))); c=np.where((e<262)[...,None],k,c); c=np.where((e<236)[...,None],r,c)
    c=np.where(((e<228)&(e>220))[...,None],np.array((236,236,226.)),c); return np.where((((abs(e-78)<5))&((y//64)%2==0))[...,None],np.array((240,236,200.)),c)
png("t4",road())
W=['brick','stone','tech','metal','crate','marble','wood','lava']; s=np.zeros((512,1024,3))
for i,n in enumerate(W): s[i//4*256:i//4*256+256,i%4*256:i%4*256+256]=art.surface(n,256,256,i+3)
png("t5",s)
a=np.zeros((1024,1024,4)); b=np.zeros((1024,1024,4))
for k in range(8): p=k/8; cell(a,k,art.walker(p,'red'),.5,1.9); cell(a,8+k,art.walker(p,'blue'),-.5,1.9); cell(a,16+k,art.beast(p),.6,1.9); cell(a,24+k,art.robot(p),0.,1.9)
for k in range(8): cell(a,32+k,art.walker(k/8,'gold'),pi+.4,1.9)
for k in range(4): cell(b,k,art.ship('blue',k%2),pi+(k//2-.5)*.7,2.2,72,.3); cell(b,4+k,art.ship('red',k%2),pi+(k//2-.5)*.7,2.2,72,.3); cell(b,8+k,art.saucer(k/4),0.,2.1,70,.35)
for k,c in enumerate(('red','blue','gold','green')):
    for j in range(3): cell(b,16+k*4+j,art.car(c),pi+(j-1)*.35,2.3,110,.18)
for k,m in enumerate((art.tree(0),art.tree(1),art.crystal(),art.drum(),art.lamp())): cell(b,32+k,m,.5,(1.7,1.7,2.4,2.2,1.9)[k])
png("t6",a); png("t7",b)
# sounds, 44100 steps a second
R=44100
def wav(n,a,st=0):
    a=np.asarray(a); a=np.stack([a,np.roll(a,st) if st else a],1); f=wave.open(f"{O}/{n}.wav","wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((np.clip(a,-1,1)*32000).astype('<i2').tobytes()); f.close()
T=lambda s:np.arange(int(R*s))/R
r=np.random.RandomState(5); t=T(.3); wav("s0",np.sin(2*pi*(50*t+9*(1-np.exp(-t*30))))*np.exp(-t*11))
t=T(.2); wav("s1",(r.rand(len(t))*2-1)*np.exp(-t*20)*.6+np.sin(2*pi*190*t)*np.exp(-t*25)*.5)
t=T(.06); n=r.rand(len(t))*2-1; wav("s2",(n-np.roll(n,1))*np.exp(-t*70)*.5)
def tone(f,s,h,dec,det=0.):
    t=T(s); a=sum(np.sin(2*pi*f*k*(1+det*(k%2))*t)*np.exp(-t*dec*(1+k*.35))/k for k in range(1,h+1)); a/=abs(a).max(); a[-400:]*=np.linspace(1,0,400); return a
wav("s3",tone(110,.35,9,5)); wav("s4",tone(440,.5,7,6,.002),200)
P=2*R; t=np.arange(P)/R; pad=sum(np.sin(2*pi*round(220*q*2)/2*t+i)*(.7+.3*np.sin(2*pi*(1+i%2)*t/2+i)) for i,q in enumerate((1,1.2599,1.4983,2.))); wav("s5",pad/abs(pad).max()*.8,300)
P=R//5; t=np.arange(P)/R; e=sum(np.sin(2*pi*55*k*t+k*k)/k**.8 for k in range(1,14)); wav("s6",e/abs(e).max()*.8)
t=T(.25); wav("s7",np.sin(2*pi*(300*t+600*(1-np.exp(-t*9))/9*3))*np.exp(-t*14)*.8)
t=T(.8); n=r.rand(len(t))*2-1; n=np.convolve(n,np.ones(40)/40,'same'); wav("s8",np.clip(n*9*np.exp(-t*5),-1,1)*.9)
# tables
with open(O+"/tables.h","w") as f:
    f.write("int[256] SIN={%s};\n"%",".join(str(round(math.sin(i*pi/128)*4096)) for i in range(256)))
    m=["################","#..1...#...2...#","#..1.......2...#","#..11..#...22..#","#......#.......#","##.#####..3.3.##","#..............#","#..4..#..#..5..#","#..4..#..#..5..#","#..............#","##.3.3..#####.##","#.......#......#","#..66...#..77..#","#...6.......7..#","#...6...#...7..#","################"]
    f.write("int[256] MAP={%s};\n"%",".join(str({'#':1,'.':0}.get(c,None) if c in'#.' else int(c)+1) for l in m for c in l))
    f.write("float[25] NOTE={%s};\n"%",".join("%.6f"%(2**(i/12)/2) for i in range(25)))
