"""gen.py OUTFOLDER : makes every file of the Cave Story engine benchmark. Needs python3 and numpy.
The engine (NXEngine) reads maps, things on the maps, scripts, pictures, music and sounds from files. All of them are made here."""
import sys,os,struct
import numpy as np
from math import pi,sin,cos
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common')]
import art,tune
from names import FILES,RECT
OUT=sys.argv[1]; R=np.random.RandomState
def put(name,data):
    f=os.path.join(OUT,name); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(data)
# ---- pictures: 8 bits a pixel, colour 0 is black and means "nothing here"
def median(px,n):
    """n colours that fit the pixels"""
    B=[px]
    while len(B)<n:
        s=[(b.max(0)-b.min(0)).max()*len(b)**.4 if len(b)>1 else -1 for b in B]; i=int(np.argmax(s))
        if s[i]<=0: break
        b=B.pop(i); c=int((b.max(0)-b.min(0)).argmax()); b=b[np.argsort(b[:,c],kind='stable')]; B+=[b[:len(b)//2],b[len(b)//2:]]
    return np.array([b.mean(0) for b in B])
def bmp(img,mask=None):
    h,w=img.shape[:2]; img=np.clip(np.round(img),0,255); mask=np.ones((h,w),bool) if mask is None else mask; px=img[mask]; pal=np.zeros((256,3)); ix=np.zeros((h,w),np.uint8)
    if len(px):
        q=np.maximum(median(px[::max(1,len(px)//40000)].astype(float),255),9); pal[1:1+len(q)]=np.round(q); pal[1+len(q):]=(255,0,255)
        y,x=np.nonzero(mask); b=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47; d=px+(b[y&3,x&3]*5)[:,None]; p=pal[1:1+len(q)]; o=np.empty(len(d),np.uint8); pp=(p*p).sum(1)
        for a in range(0,len(d),20000): o[a:a+20000]=(pp-2*d[a:a+20000]@p.T).argmin(1)+1
        ix[mask]=o
    s=-w%4; body=b''.join(ix[j].tobytes()+b'\0'*s for j in range(h-1,-1,-1)); P=np.zeros((256,4),np.uint8); P[:,:3]=pal[:,::-1]
    return b'BM'+struct.pack('<IHHI',1078+len(body),0,0,1078)+struct.pack('<IiiHHIIiiII',40,w,h,1,8,0,len(body),2835,2835,256,0)+P.tobytes()+body
class Sheet:
    all={}
    def __init__(s,w=320,h=240): s.i=np.zeros((h,w,3)); s.m=np.zeros((h,w),bool)
    @classmethod
    def get(c,n):
        if n not in c.all: c.all[n]=Sheet(400 if 'Caret' in n else 320,240)
        return c.all[n]
    def draw(s,x,y,rgb,mask):
        h,w=mask.shape; m=mask[:s.m.shape[0]-y,:s.m.shape[1]-x]; h,w=m.shape; s.i[y:y+h,x:x+w][m]=rgb[:h,:w][m]; s.m[y:y+h,x:x+w]|=m
def sprite(name,f):
    """f(step,side) gives picture and mask of the size the engine wants. side 0 looks right, 1 left"""
    sh,w,h,F=RECT[name]; s=Sheet.get(sh); done=set()
    for i,ds in enumerate(F):
        for d,(x,y) in enumerate(ds):
            if (x,y) in done: continue
            done.add((x,y)); r=f(i,d)
            if r is None: continue
            rgb,m=r; s.m[y:y+h,x:x+w]=False; s.draw(x,y,rgb[:h,:w],m[:h,:w])
def edged(p,col=(14,12,22)):
    rgb,m=p; rgb=rgb.copy(); g=m.copy()
    for a,b in((0,1),(0,-1),(1,0),(-1,0)):
        q=np.roll(m,(a,b),(0,1))
        if a==1: q[0]=0
        if a==-1: q[-1]=0
        if b==1: q[:,0]=0
        if b==-1: q[:,-1]=0
        g|=q
    rgb[g&~m]=col; return rgb,g
def pic(model,w,h,yaw,scale,foot=None,edge=True): p=art.pic(model,w,h,yaw,scale,foot); return edged(p) if edge else p
SIDE={0:pi/2,1:-pi/2} # looking right, looking left
SIDE={k:v*.86 for k,v in SIDE.items()}
# ---- things that move
def flame(w,h,i,back=True,hot=(255,250,200),cool=(255,120,30)):
    y,x=np.mgrid[0:h,0:w]; u=(x+.5)/w if back else 1-(x+.5)/w; r=(h*.46)*u**.7; d=abs(y-h/2+.5+sin(i*2.1)*(1-u)*2); L=.12+.16*(i%2); m=(d<r)&(u>L); return art.mix(cool,hot,np.clip(u*1.5-d/h*1.6,0,1)),m
def bigship(i,d):
    w,h=128,64; rgb=np.zeros((h,w,3)); m=np.zeros((h,w),bool); b=[z for z in art.ship('blue',0.) if tuple(z[4])!=(255,190,70)][:-1]+[art.egg((-8,0,20),(12,4.4,4.4),(110,116,130),g=.6),art.box((-8,0,12),(6,1.4,7),(36,50,130),g=.3)]
    p,q=art.pic(b,104,64,SIDE[0],1.45,36); rgb[:,22:126]=p; m[:,22:126]=q; return edged((rgb,m))
def flip(p): return p[0][:,::-1],p[1][:,::-1]
sprite('HELICOPTER',lambda i,d: bigship(i,d))
sprite('HELICOPTER_BLADE_2',lambda i,d:(lambda q:(np.pad(q[0],((3,0),(12,22),(0,0))),np.pad(q[1],((3,0),(12,22)))))(flame(38,13,i,True)))
sprite('SKY_DRAGON',lambda i,d: pic(art.saucer(i*.5,'violet'),40,36,.3*i,.66,22) if i>1 else pic(art.saucer(0,'gold'),40,36,0,.66,22))
sprite('IKACHAN',lambda i,d:(lambda a,f:(np.where(a[1][...,None],a[0],f[0]),a[1]|f[1]))(pic(art.ship('red'),16,16,SIDE[0],.24,8),(lambda q:(np.pad(q[0],((5,5),(0,11),(0,0))),np.pad(q[1],((5,5),(0,11)))))(flame(5,6,i))))
def cloud(w,h,seed,light):
    y,x=np.mgrid[0:h,0:w]; r=R(seed); f=np.zeros((h,w))
    for k in range(max(5,w//10)):
        a=r.rand(); cx=w*(.12+.76*a); cy=h*(.62-.2*r.rand()*sin(pi*a)); rx=min(h*(.26+.2*r.rand()),(cx-1)/1.3,(w-1-cx)/1.3,cy-1,(h-1-cy)*1.6); f=np.maximum(f,1-np.hypot((x-cx)/rx/1.25,(y-cy)/rx))
    n=art.noise(w,h,max(4,h//4),seed); m=(f+(n-.5)*.35>.06)&(f>.02)&(y<h-1)&(x>0)&(x<w-1); s=np.clip(1-y/h*.75+(n-.5)*.4+f*.2,0,1); return art.mix(np.array((150,166,206))*light,np.array((255,255,255))*light,s),m
for k in range(4): sprite('CLOUD_%d'%(k+1),lambda i,d,k=k: cloud(*RECT['CLOUD_%d'%(k+1)][1:3],k+3,(1,.95,.88,.8)[k]))
bike=lambda col:(lambda i,d: pic(art.car(col,0),32,28,SIDE[0],.46,27))
sprite('MOTORBIKE_MOUNTED',lambda i,d: bike(('red','gold')[d])(i,d)); sprite('MOTORBIKE',lambda i,d: pic(art.car('green'),32,16,SIDE[0],.44,15))
FARM=lambda i,d: pic(art.walker((0,0,0,.25,.5,.75)[i],('red','blue')[d],0,0,0),16,16,SIDE[d]*.9,.232,16)
sprite('MIMIGA_FARMER',FARM)
sprite('BEHEMOTH',lambda i,d: pic(art.beast((i%4)/4,'green',.5*(i&1)),32,24,SIDE[d],.52,23))
def bird(i,d):
    w=h=16; y,x=np.mgrid[0:h,0:w]; x=x if d==0 else 15-x; m=np.hypot((x-8)/4.5,(y-8)/2.6)<1; m|=np.hypot(x-12,y-6)<2.3; a=(-5,-1,4,0)[i]; t=np.clip((9-x)/6,0,1); m|=(abs(y-8-a*t)<1.4)&(x>2)&(x<9); rgb=art.mix((250,170,60),(255,240,160),(y<8)*.7+0.); rgb[(x==13)&(y==5)]=(20,20,30); return edged((rgb,m))
sprite('BAT',lambda i,d: bird((0,1,0,1,2,3)[i],d))
# the great machine of the last scene: two halves, open, hit, closed
def machine(i):
    w,h=154,111; rgb=np.zeros((h,w,3)); m=np.zeros((h,w),bool); a=(1.,1.,0.)[i]; body=[art.egg((0,0,0),(60,34,40),(150,158,176),g=.7),art.egg((-34,0,4),(34,30,34),(96,104,124),g=.5),art.egg((10,0,20),(40,30,22),(184,60,56),g=.6),art.box((-40,0,-4),(26,34,10),(70,78,96),g=.4),art.box((-66,0,14),(8,22,18),(84,92,112),g=.4)]
    for s in(-1,1): body+=[art.egg((44,s*15,16),(9,9,9),(255,220,80),g=1.),art.egg((51,s*15,16),(3.5,4,5),(30,16,20)),art.limb((8,s*20,34),(-14,s*28,52),4,(224,220,200)),art.egg((-20,s*34,-14),(22,7,9),(120,128,146),g=.6),art.egg((6,s*36,-14),(7,5,5),(255,140,50))]
    if a: body+=[art.egg((48,0,-14),(14,20,13),(70,14,20)),art.egg((57,0,-14),(7,13,8),(255,150,60) if i==0 else (255,250,220))]
    else: body+=[art.box((50,0,-13),(9,20,3),(60,66,84),g=.6)]
    for k in range(7): body+=[art.box((52+(a*4),-15+k*5,-4+a*4),(4,1.6,3.4),(240,236,220)),art.box((50+(a*4),-15+k*5,-22+(1-a)*5),(4,1.6,3.4),(240,236,220))]
    p,q=art.pic(body,w,h,-pi/2*.72,1.06,58)
    if i==1: p=np.clip(p*.6+110,0,255)
    return edged((p,q))
MACH=[machine(i) for i in range(3)]
sprite('CORE_FRONT',lambda i,d:(MACH[i][0][:,:72],MACH[i][1][:,:72])); sprite('CORE_BACK',lambda i,d:(MACH[i*1][0][:,72:],MACH[i*1][1][:,72:]))
def guard(i,d):
    p,q=art.pic(art.saucer((0,.5,.25)[i],('red','red','blue')[i]),62,40,.2,1.08,24)
    if i==1: p=np.clip(p*.7+(20,60,110),0,255)
    return edged((p,q))
sprite('MINICORE',guard)
def glow(w,h,i,col,k=.46):
    y,x=np.mgrid[0:h,0:w]; d=np.hypot(x-w/2+.5,y-h/2+.5)/(min(w,h)*(k-.05*(i%2))); return art.mix(np.array(col)*.75,(255,255,240),np.clip(1.25-d*1.3,0,1)),d<1
sprite('MINICORE_SHOT',lambda i,d: glow(16,16,i,(255,120,60),.4))
COLS=['red','green','blue','gold','violet']
sprite('IRONH_BRICK',lambda i,d: pic(art.ship(COLS[i%5],1.),16,16,SIDE[0],.24+.012*(i%3),8)); sprite('IRONH_BIGBRICK',lambda i,d: pic(art.ship('gold',1.),32,32,SIDE[0],.48,16))
def meteor(i,d):
    y,x=np.mgrid[0:16,0:16]; q=i*pi/8; r=6.6+np.sin(3*(np.arctan2(y-7.5,x-7.5)+q))*.9; dd=np.hypot(x-7.5,y-7.5); n=np.roll(art.noise(16,16,8,9),i*4,1); return art.mix((90,34,24),(255,200,90),np.clip(n*1.4-dd/14,0,1)),dd<r
sprite('DOCTOR_SHOT',lambda i,d: meteor(i,d) if i==0 else glow(16,16,i,((255,190,80),(255,130,50),(190,70,40))[i-1],.5-.07*i))
def smoke(i,d):
    n=len(RECT['SMOKE_CLOUD'][3]); c,m=art.blast(i,n,16); y,x=np.mgrid[0:16,0:16]
    if i>2: m=m&(np.hypot(x-7.5,y-7.5)<7.6-(i-2)*.7)
    g=art.mix((104,96,100),(236,230,226),np.clip(art.noise(16,16,8,i)*1.2,0,1)); t=i/(n-1); return c*(1-t)+g*t,m
sprite('SMOKE_CLOUD',smoke)
def wheel(i,d):
    y,x=np.mgrid[0:16,0:16]; r=np.hypot(x-7.5,y-7.5); a=np.arctan2(y-7.5,x-7.5)+i*pi/10; c=np.full((16,16,3),(36.,36,44)); c[r<5]=(150,156,170); c[(r<5)&(np.cos(5*a)>.35)]=(232,236,244); c[r<1.7]=(70,74,90); return c,r<7.6
sprite('FIREPLACE',wheel)
sprite('SMOKETRAIL',lambda i,d:(np.full((8,8,3),(236,232,228.))*(1-.05*i),np.hypot(*(np.mgrid[0:8,0:8]-3.5))<1.6+.34*i))
sprite('BOOMFLASH',lambda i,d: glow(32,32,i,(255,190,70),.48)); sprite('FISHY',lambda i,d: glow(RECT['FISHY'][1],RECT['FISHY'][2],i,(255,200,90),.45-.06*i))
NAMES=('FLIGHT','RACE','CROWD','BATTLE')
def label(i,d):
    rgb=np.zeros((48,48,3)); m=np.zeros((48,48),bool)
    if not 1<=i<=4: return rgb,m
    m[5:20,1:47]=True; rgb[5:20,1:47]=(24,30,60); rgb[5,1:47]=rgb[19,1:47]=rgb[5:20,1]=rgb[5:20,46]=(255,220,120); t=NAMES[i-1]; art.text(rgb,25-len(t)*3,9,t,(250,250,246)); return rgb,m
sprite('FACES',label)
def diamond(i,d): y,x=np.mgrid[0:16,0:16]; return np.full((16,16,3),(6.,6,12)),abs(x-7.5)+abs(y-7.5)<(i+1)*1.05
sprite('FADE_DIAMOND',diamond)
# ---- backgrounds. five strips of the first kind move at 0, 1/2, 1, 2 and 4 dots a step
Y=(0,81,123,146,177,241)
def ridge(w,h,seed,step,lo,hi): n=art.noise(w,1,step,seed,4)[0]; n=(n-n.min())/(n.max()-n.min()); return h-(lo+(hi-lo)*n)
def paste(b,x,y,p):
    rgb,m=p; h,w=m.shape; W=b.shape[1]
    for i in range(w):
        q=m[:,i]; yy=np.arange(h)[q]+y; ok=(yy>=0)&(yy<b.shape[0]); b[yy[ok],(x+i)%W]=rgb[q,i][ok]
def land(w=640):
    b=np.zeros((240,w,3)); y,x=np.mgrid[0:240,0:w]; b[:]=art.mix((34,60,140),(236,206,190),np.clip(y/170,0,1)**1.2); r=R(4)
    d=np.hypot((x%320)-236,y-36); b=np.where((d<20)[...,None],art.mix((255,250,226),(250,220,170),np.clip(d/20,0,1)),b); g=np.clip(1-(d-20)/24,0,1)*(d>=20); b+=(np.array((255,236,190))-b)*(g*.45)[...,None]
    t=ridge(w,240,3,80,121,154); m=(y>t)&(y>=Y[1]); lit=np.clip((np.roll(t,3)-t)*.16+.5,0,1); c=art.mix((120,126,170),(196,186,206),np.broadcast_to(lit,(240,w))); c=np.where((y-t<5)[...,None],(246,244,250),c); b[m]=c[m]
    t=ridge(w,240,8,64,98,114); m=(y>t)&(y>=Y[2]); lit=np.clip((np.roll(t,2)-t)*.3+.5,0,1); c=art.mix((62,104,110),(120,160,120),np.broadcast_to(lit,(240,w))); b[m]=c[m]
    b[Y[3]:]=art.mix((44,92,60),(70,124,66),art.noise(w,240-Y[3],16,5))
    for i in range(46): s=.34+.12*r.rand(); paste(b,r.randint(w),Y[3]+int(3+8*r.rand())-2,pic(art.tree(i%3),24,34,0,s,28,False))
    g=art.surface('grass',w,63,3); q=art.surface('water',w,63,3); v=np.arange(177,240)[:,None]; a=197+7*np.sin(2*pi*np.arange(w)/w*2)[None,:]; e=v-a; b[177:]=np.where((abs(e)<8)[...,None],q,np.where((abs(e)<10)[...,None],(214,190,130),g))
    for i in range(12):
        X=int(i*w/12+r.randint(20)); a0=224+r.randint(10); fx=np.arange(X,X+38)%w; b[a0-8:a0+6,fx]=art.mix((150,120,50),(222,190,90),((np.arange(38)//3)%2)[None,:]*np.ones((14,1)))
        k=art.surface('brick',32,32,i); hx=(X+r.randint(44,50))%w; hy=212+r.randint(6)
        for j in range(18):
            top=hy-int(8-abs(j-8.5)*.9); b[top:hy,(hx+j)%w]=(170,60,50) if j%3 else (130,44,40); b[hy:hy+11,(hx+j)%w]=k[:11,j]
        b[hy+4:hy+8,[(hx+4)%w,(hx+5)%w,(hx+12)%w,(hx+13)%w]]=(255,226,130)
    for i in range(18): paste(b,r.randint(w),203+r.randint(4)-20,pic(art.tree(i%3),30,36,0,.42,34,False))
    return b
def city(w=640):
    b=np.zeros((240,w,3)); y,x=np.mgrid[0:240,0:w]; b[:]=art.mix((16,14,48),(206,92,120),np.clip(y/150,0,1)**1.5); r=R(9)
    for i in range(130): b[r.randint(70),r.randint(w)]=r.randint(150,255)
    d=np.hypot((x%320)-236,y-34); b=np.where((d<15)[...,None],np.array((246,240,214.))-8*(np.hypot((x%320)-231,y-31)<4)[...,None],b)
    def houses(y0,y1,lo,hi,wd,col,win,seed):
        r=R(seed); X=0
        while X<w:
            k=min(w-X,r.randint(*wd)); t=y1-r.randint(lo,hi); t=max(t,y0); c=np.array(col)*(.8+.4*r.rand()); b[t:y1,X:X+k]=c; b[t:y1,X]=c*1.4; b[t:t+1,X:X+k]=c*1.6; b[t:y1,X+k-1]=c*.6
            for a in range(t+3,y1-2,5):
                for u in range(X+3,X+k-3,4):
                    if r.rand()<.55: b[a:a+3,u:u+2]=np.array(win)*(.6+.4*r.rand())
            X+=k
    houses(Y[1],Y[2],14,41,(16,34),(64,42,88),(250,190,120),1); houses(Y[2],Y[3],8,22,(22,46),(44,38,74),(255,220,140),2)
    b[Y[3]:Y[4]]=art.mix((26,52,46),(48,84,60),art.noise(w,31,8,3)); b[Y[4]-6:Y[4]]=(120,118,130)
    for i in range(26): paste(b,int(i*w/26),Y[3]-2,pic(art.tree(i%3),24,32,0,.36,29,False))
    for i in range(10): paste(b,int(i*w/10)+20,Y[3]-3,pic(art.lamp(),14,32,0,.5,30,False))
    for i in range(0,w,16): b[Y[4]-9:Y[4],i:i+2]=(170,168,178)
    b[Y[3]-0:Y[3]]=0; b[Y[4]:]=art.surface('road',w,63,2); q=(x//10)%2; b[Y[4]:Y[4]+4]=np.where(q[Y[4]:Y[4]+4,:,None],(210,56,50),(236,234,230))
    for a in(197,216): b[a:a+2][:,(np.arange(w)%40)<22]=(236,226,170)
    b[236:]=(226,226,230); return b
def storm(w=640):
    y,x=np.mgrid[0:240,0:w]; b=art.mix((40,20,58),(214,96,70),np.clip(y/230,0,1)); r=R(6)
    for k,(a,c) in enumerate((((74,40,84),0),((120,60,88),60),((168,84,84),120))):
        n=art.noise(w,240,120>>k,11+k,4); m=np.clip((n+(y-c-70)/520-.5)*5,0,1); b=b+(np.array(a)*(.7+.7*n)[...,None]-b)*(m*.7)[...,None]
    return b
def valley(w=320): return art.sky(w,240,5,.95,(60,110,90))
def page(kind):
    b=art.sky(320,240,3 if kind=='title' else 12,.9,(40,70,80))*(.62 if kind=='title' else .4); y,x=np.mgrid[0:240,0:320]
    W=(250,250,246); G=(255,220,120); S=(10,12,24); mid=lambda y,t,c,s=1: art.text(b,160-len(t)*3*s,y,t,c,s,S)
    if kind=='title':
        mid(20,'CAVE STORY ENGINE',G,3); mid(48,'BENCHMARK',G,3)
        for k,(m,ya,sc,X,Yy) in enumerate(((art.ship('blue',1.),SIDE[0],1.5,10,84),(art.car('red'),SIDE[0],1.25,112,96),(art.walker(.25,'gold'),.5,1.,204,84),(art.saucer(.3,'violet'),.3,1.2,238,84))): paste(b,X,Yy,pic(m,100,76,ya,sc,(38,60,70,44)[k]))
        mid(168,'A TEST FOR NXENGINE. ALL PARTS ARE OUR OWN:',W); mid(180,'NOTHING OF THE ORIGINAL GAME IS IN IT.',W); mid(198,'PRESS NOTHING. IT STARTS BY ITSELF',W); mid(210,'AND STAYS ON ITS LAST PAGE.',W); mid(226,'VERSION 2',(170,200,230))
    else:
        mid(16,'RUN FINISHED',G,3); T=['THE RUN HAD 4 SCENES OF 630 STEPS:','FLIGHT, RACE, CROWD, BATTLE.','','AT FULL SPEED THEY LAST 42 SECONDS','(60 STEPS A SECOND).','','SPEED IN PER CENT = 4200 / SECONDS','FROM THE START OF FLIGHT TO THIS PAGE,','TAKEN WITH A WATCH.','','THIS ENGINE CAN NOT COUNT PICTURES OR','SHOW A CHECK NUMBER FROM ITS SCRIPTS.','','TO RUN IT AGAIN, RESET THE GAME.']
        b[44:226,24:296]=b[44:226,24:296]*.35
        for i,t in enumerate(T): mid(52+i*12,t,W if i!=6 else G)
    return b
# ---- maps. a tile is 16 by 16. codes: 0 nothing, 0x40 in front of the figures, 0x41 solid
class Tiles:
    def __init__(s): s.s=Sheet(256,256); s.n=1; s.c=bytearray(256)
    def add(s,rgb,m=None,code=0):
        """cuts a picture into tiles, gives their numbers"""
        h,w=rgb.shape[:2]; m=np.ones((h,w),bool) if m is None else m; o=np.zeros((h//16,w//16),int)
        for j in range(h//16):
            for i in range(w//16):
                q=m[j*16:j*16+16,i*16:i*16+16]
                if q.any(): s.s.draw(s.n%16*16,s.n//16*16,rgb[j*16:j*16+16,i*16:i*16+16],q); s.c[s.n]=code; o[j,i]=s.n; s.n+=1; assert s.n<=256
        return o
def pxm(t): h,w=t.shape; return b'PXM\x10'+struct.pack('<HH',w,h)+bytes(int(v) for v in t.ravel())
def pxe(E): return b'PXE\0'+struct.pack('<I',len(E))+b''.join(struct.pack('<6H',*e) for e in E) # x,y,flag,number,kind,settings
def tsc(t):
    b=t.replace('\n','\r\n').encode(); k=len(b)//2; key=b[k]; return bytes(c if i==k else (c+key)&255 for i,c in enumerate(b))
KIND=dict(NULL=0,SMOKE=4,BEHEMOTH=2,WHEEL=38,BIKE=192,DRAGON=212,FARMER=221,BIRD=26,BLAST=264,SHIP=254,SPAWN=272,CLOUDS=296,PAN=302,DRONES=336,NONE=0)
RIGHT=0x1000; EMPTY=np.zeros((17,22),int); GROUND=0
stages={}
def stage(no,file,tiles,back,scroll,m,E,script,boss=0): stages[no]=(file,tiles,back,scroll,boss); put('data/Stage/%s.pxm'%file,pxm(m)); put('data/Stage/%s.pxe'%file,pxe(E)); put('data/Stage/%s.tsc'%file,tsc(script))
class Play:
    """a scene script: at(step, commands), in steps of 1/60 second"""
    def __init__(s): s.e={}
    def at(s,t,c): s.e.setdefault(t,[]).append(c)
    def text(s,start,end,to):
        o='#0100\n'+start; t=0; k=sorted(s.e)
        for a in k:
            if a>t: o+='<WAI%04d'%(a-t-1); t=a
            o+=''.join(s.e[a])
        return o+'<WAI%04d'%(end-t-1)+to+'\n'
N=630-int(os.environ.get('LESS','0')); LABEL=lambda t:'<HMC<MS2<FAC%04d'%(NAMES.index(t)+1)
for d in FILES:
    for n in FILES[d]: # sprites.sif is built into the engine. every other file: ours, but empty
        e=d.rsplit('.',1)[1]
        if e=='sif': continue
        put(d.replace('*',n),{'pbm':bmp(np.zeros((16,16,3)),np.zeros((16,16),bool)),'tsc':tsc('#0001\n<END\n'),'pxa':bytes(256),'pxe':pxe([]),'pxm':pxm(EMPTY)}.get(e,b'\0'*16))
# table of the kinds of things: settings (8 = flies through walls), life, sheet, sounds, smoke, points, harm. nothing here can be hit or hurt anybody
fl=[0]*361
for k in(176,178,179,192,197,212,218,233,254,255,271,295,335): fl[k]=8
put('data/npc.tbl',struct.pack('<361H',*fl)+struct.pack('<361H',*[1]*361)+bytes(361*4)+bytes(361*8))
# title page
stage(72,'Kings','0','bk0',0,EMPTY,[],'#0100\n<HMC<CMU0024<FAI0000<WAI%04d<TRA0001:0100:0000:0000\n'%(240-34))
# FLIGHT
p=Play(); E=[(8,7,0,200,KIND['SHIP'],0)]+[(22+i,5+i%3,0,0,KIND['CLOUDS'],RIGHT) for i in range(2)]+[(0,1+i,0,210,KIND['DRONES'],0) for i in range(3)]
p.at(2,'<ANP0200:0020:0000'); r=R(3)
for i,(x,y) in enumerate(((15,3),(17,5),(15,9),(18,8),(3,3),(2,10),(12,11),(19,11),(11,2),(5,12))+tuple((1+(i*7)%19,1+(i*5)%13) for i in range(76))): E.append((x,y,0,220+i,KIND['DRAGON'],0)); p.at(1+i*2,'<ANP%04d:0010:0002'%(220+i)); p.at(470+i,'<ANP%04d:0020:0002'%(220+i))
p.at(210,'<ANP0210:0010:0002'); p.at(560,'<ANP0210:0001:0002')
stage(1,'Pens1','0','bkMoon',6,EMPTY,E,p.text(LABEL('FLIGHT'),N,'<TRA0002:0100:0000:0000'))
# RACE
T=Tiles(); c,m=pic(art.car('blue'),112,64,SIDE[0],1.68,52); H=[(16,32),(80,32)]; yy,xx=np.mgrid[0:64,0:112]; m=m.copy()
for a,b in H: m&=np.hypot(xx-a-7.5,yy-b-7.5)>8.2
M=EMPTY.copy(); M[11:15,4:11]=T.add(c,m,0x40); p=Play(); E=[(22+i,1+i,0,0,KIND['CLOUDS'],RIGHT) for i in range(2)]
for i in range(60): E.append((22,10,0,300+i,KIND['BIKE'],0)); p.at(0,'<ANP%04d:0010:0000'%(300+i))
r=R(5)
for k in range(300):
    t=4+k*2; i=k%60; lane=(11,12,13)[(k*2+k//3)%3]; x=(22,12,8,17,5,14)[k%6]
    if t<N-30: p.at(t,'<MNP%04d:%04d:%04d:0000<ANP%04d:0030:0000'%(300+i,x if t>40 or x>20 else 22,lane,300+i))
# the wheels lie on whole tiles, the car is drawn to fit them
E+=[(5,13,0,0,KIND['WHEEL'],0),(9,13,0,0,KIND['WHEEL'],0)]
stage(2,'Eggs','Barr','bkFog',6,M,E,p.text('<CMU0001'+LABEL('RACE'),N,'<TRA0003:0100:0011:0000'))
# CROWD
C=Tiles(); g=art.surface('grass',64,16,2); dd=art.surface('dirt',64,64,2); top=dd[:16].copy(); top[:6]=g[:6]; top[6:8]*=.6
tg=C.add(top,None,0x41); tdirt=C.add(dd[16:48],None,0x41); st=art.surface('stone',64,16,4); st[0]*=1.4; st[15]*=.5; ts=C.add(st,None,0x41); tb=C.add(art.surface('brick',64,64,3)*.62); wn=art.surface('brick',32,32,3)*.62; wn[5:28,6:26]=(40,36,60); wn[7:26,8:24]=(250,214,120); wn[7:26,15:17]=(40,36,60); tw=C.add(wn); ro=np.zeros((16,64,3)); ro[:]=art.surface('roof',64,64,3)[:16]; tr=C.add(ro)
tt=[C.add(*art.pic(art.tree(k),48,80,0,.95,80)) for k in range(3)]
wm,hm=104,17; M=np.zeros((hm,wm),int); r=R(7)
for x in range(3,wm-8,13):
    w=r.randint(4,7); h=r.randint(4,8)
    for a in range(w):
        for b in range(h): M[14-1-b,x+a]=tb[b%4,a%4]
        M[14-1-h,x+a]=tr[0,a%4]
    for a in range(1,w-2,3):
        for b in range(1,h-2,3): M[14-1-b-1:14-1-b+1,x+a:x+a+2]=tw
for x in range(9,wm-4,7):
    q=tt[(x//7)%3]; z=M[9:14,x:x+3]; z[(q>0)&(z==0)]=q[(q>0)&(z==0)]
for x in range(wm): M[14,x]=tg[0,x%4]; M[15,x]=tdirt[0,x%4]; M[16,x]=tdirt[1,x%4]
PLAT=[]
for row,off in((11,0),(8,7),(5,3)):
    x=off
    while x<wm-4:
        w=r.randint(6,12)
        for a in range(x,min(wm,x+w)): M[row,a]=ts[0,a%4]
        PLAT.append((x,min(wm,x+w),row)); x+=w+r.randint(2,5)
E=[(11,8,0,900,KIND['PAN'],0)]+[(24+i*22,1+i%2,0,0,KIND['CLOUDS'],RIGHT) for i in range(4)]; p=Play(); p.at(0,'<FON0900:0001<ANP0900:0020:0002')
for x in range(1,wm-1):
    E.append((x,13,0,0,KIND['FARMER'],RIGHT if x&1 else 0))
    E+=[(x,12-k,0,0,KIND['FARMER'],RIGHT*(k&1)) for k in range(3)]
    if x%3==0: E.append((x,12,0,0,KIND['BEHEMOTH'],RIGHT if x&2 else 0))
for a,b,row in PLAT:
    for x in range(a,b-1):
        for k in range(5): E.append((x,row-1,0,0,KIND['FARMER'],RIGHT if x&1 else 0))
    if b-a>7: E.append((a+2,row-2,0,0,KIND['BEHEMOTH'],RIGHT))
for x in range(6,wm-4): E+=[(x,1+(x*7+k*5)%10,0,0,KIND['BIRD'],0) for k in range(6)]
stage(3,'Weed','Weed','bkGreen',1,M,E,p.text(LABEL('CROWD'),N,'<TRA0004:0100:0062:0000'))
# BATTLE
D=Tiles(); st=art.surface('metal',64,64,2); td=D.add(st[:32],None,0x41); yb,xb=np.mgrid[0:32,0:64]; gun,gm=pic(art.robot(0,1.),48,64,SIDE[0],.86,64); tgun=D.add(gun,gm)
wm=84; M=np.zeros((20,wm),int)
for x in range(wm): M[15,x]=td[0,x%4]; M[16,x]=td[1,x%4]; M[17:,x]=td[1,x%4]
for x in(62,66,72): M[11:15,x:x+3]=tgun
p=Play(); E=[(72,8,0,900,0,0),(84,3,0,0,KIND['CLOUDS'],RIGHT)]; p.at(0,'<FON0900:0001<BOA0200')
for i in range(52): E.append((61+i%4,3+i%11,0,0,KIND['SPAWN'],RIGHT))
r=R(8); k=0
for t in range(20,N-30,3): # turning balls of fire that leave a trail, from both sides
    E.append((62 if k%3 else 82,2+r.randint(12),0,400+k,0,0)); p.at(t,'<CNP%04d:%04d:%04d'%(400+k,KIND['BLAST'],2 if k%3 else 0)); k+=1
for t in range(60,N-6,8): # explosions, more and more
    for j in range(1+(t>250)+(t>540)*2):
        x,y=r.randint(63,81),r.randint(2,14); E+=[(x+a,y+b,0,500+k,0,0) for a,b in((0,0),(1,0),(0,1),(1,1),(-1,0),(0,-1))]; p.at(t+j*3,'<CNP%04d:0004:0000'%(500+k)+('<SOU0035' if j==0 and (t//8)%4==1 else '')); k+=1
# the mouth opens at step 235 and shuts at 401. state 211: open, but without the ghosts, whose places differ between builds of the engine
p.at(150,'<SOU0044'); p.at(235,'<BOA0211'); p.at(440,'<SOU0044')
stage(4,'Sand','Almond','bkRed',5,M,E,p.text(LABEL('BATTLE'),N,'<TRA0005:0100:0000:0000'),4)
# result page: silent, stays
stage(5,'Mimi','0','bkBlack',0,EMPTY,[],'#0100\n<HMC<CMU0000<CSS<WAI1000<EVE0200\n#0200\n<HMC<HMC<HMC<WAI5000<EVE0200\n')
# pages that only show after a button was pressed: the engine then leaves the run for its own menu
stage(13,'Start','0','bkGray',0,EMPTY,[],'#0091\n<EVE0200\n#0200\n<HMC<KEY<CMU0000<CSS<FAI0000<WAI1000<EVE0201\n#0201\n<HMC<KEY<HMC<WAI5000<EVE0201\n')
def words(w,h,t,sc=1,y=2):
    a=np.zeros((h,w,3)); art.text(a,w//2-len(t)*3*sc,y,t,(250,220,120),sc); return a,a.any(-1)
sprite('TITLE',lambda i,d: words(140,32,'RUN STOPPED',2,8)); PXB,_=words(160,16,'RESET THE GAME TO RUN IT',1,4)
b=np.zeros((240,320,3)); b[:]=(24,28,52); art.text(b,160-11*9,70,'RUN STOPPED',(255,220,120),3); art.text(b,160-23*3,118,'A BUTTON STOPPED THE RUN.',(250,250,246)); art.text(b,160-29*3,134,'RESET THE GAME TO RUN IT AGAIN.',(250,250,246)); put('data/bkGray.pbm',bmp(b))
# ---- write pictures
for n,b in(('bk0',page('title')),('bkBlack',page('end')),('bkMoon',land()),('bkFog',city()),('bkGreen',valley()),('bkRed',storm())): put('data/%s.pbm'%n,bmp(b))
for n,t in(('Barr',T),('Weed',C),('Almond',D)):
    s=Sheet.all.pop('Stage/Prt%s.pbm'%n,None); assert s is None
    put('data/Stage/Prt%s.pbm'%n,bmp(t.s.i,t.s.m)); put('data/Stage/%s.pxa'%n,bytes(t.c))
for n,s in Sheet.all.items(): put('data/'+n,bmp(s.i,s.m))
# ---- music (Org-02) and sounds, where the engine looks for them in its program file
def org(kind,bars=16,bpm=132):
    ms=round(60000/bpm/4); V={0:[],1:[],2:[],8:[],9:[],10:[]}
    for t,l,v,n,g in tune.tune(kind,bars): V[v if v<3 else {36:8,38:9}.get(n,10)].append((t,l,n,g))
    o=b'Org-02'+struct.pack('<HBBII',ms,4,4,0,bars*16); body=b''
    for c in range(16):
        q=V.get(c,[]); Q=[]
        for i,(t,l,n,g) in enumerate(q):
            if Q and Q[-1][0]==t: continue
            Q.append([t,l,n,g])
        for i in range(len(Q)-1): Q[i][1]=min(Q[i][1],Q[i+1][0]-Q[i][0])
        w={0:0,1:1,2:2,8:0,9:2,10:4}.get(c,0); o+=struct.pack('<HBBH',1000,w,0,len(Q)); lo={0:150,1:110,2:190,8:230,9:190,10:110}.get(c,0); pan={0:7,1:4,10:8}.get(c,6)
        body+=b''.join(struct.pack('<I',e[0]) for e in Q)+bytes(29 if c>7 else e[2]-24 if e[2]>=24 else e[2]-12 for e in Q)+bytes(max(1,e[1]) for e in Q)+bytes(min(254,int(lo*e[3]/112)) for e in Q)+bytes([pan]*len(Q))
    return o+body
exe=bytearray(b'Program file place holder for the Cave Story engine benchmark. It is no program: it only holds our own music, sounds and list of maps where NXEngine looks for them.\r\n'); exe+=bytes(0x16722f+1400-len(exe))
def at(a,b): exe[a:a+len(b)]=b
q=PXB.any(-1).astype(int); at(0x16722f,struct.pack('<BHHIIiiII',0,1,4,0,1280,0,0,16,0)+bytes(4)+bytes((120,220,250,0,52,28,24,0))+bytes(52)+b''.join(bytes((2-q[j,i])<<4|(2-q[j,i+1]) for i in range(0,160,2)) for j in range(15,-1,-1)))
s=org(3); assert len(s)<=19626; at(0x0feb20,s); s=org(0); assert len(s)<=25738; at(0x0a11ac,s)
w=np.zeros((100,256)); q=np.arange(256)/256
w[0]=np.where(q<.5,1,-1)*.5+(2*q-1)*.4; w[1]=1-4*abs(q-.5); w[2]=np.tanh(2.2*np.sin(2*pi*q)+.6*(2*q-1)); at(0x110664,np.round(np.clip(w,-1,1)*90).astype(np.int8).tobytes())
SINE,TRI,SAWUP,SAWDOWN,SQUARE,NOISE,WHITE,PULSE=range(8)
def snd(a,*ch):
    """each voice: size, (shape,turns,loud,middle) of the tone, of its pitch and of its loudness, first level, three (time,level)"""
    b=b''
    for size,m,pm,vm,ini,env in ch:
        b+=struct.pack('<II',1,size)
        for q in(m,pm,vm): b+=struct.pack('<I4xdii',*q)
        b+=struct.pack('<7i',ini,*[v for e in env for v in e])+b'\0'*4
    at(a,b)
FLAT=(0,0.,0,0); D3=[(40,34),(120,12),(255,0)]
snd(0x0922d0,(4400,(SINE,16.,60,0),(SAWDOWN,1.,40,0),FLAT,63,[(60,44),(140,14),(255,0)]))
snd(0x0923b0,(3600,(NOISE,60.,44,0),FLAT,FLAT,63,D3),(2400,(TRI,20.,34,0),(SAWDOWN,1.,20,0),FLAT,50,D3))
snd(0x092570,(1300,(NOISE,60.,40,0),FLAT,FLAT,50,[(30,24),(90,8),(255,0)]))
snd(0x090eb0,(14000,(NOISE,30.,60,0),(SAWDOWN,1.,40,0),FLAT,63,[(40,50),(120,24),(255,0)]),(12000,(SINE,40.,50,0),(SAWDOWN,1.,50,0),FLAT,63,[(60,40),(150,16),(255,0)]))
snd(0x091700,(12000,(NOISE,26.,60,0),(SAWDOWN,1.,40,0),FLAT,63,D3))
snd(0x090c80,(6000,(NOISE,20.,48,0),(SAWDOWN,1.,30,0),FLAT,60,D3))
snd(0x090b30,(9000,(NOISE,8.,46,0),FLAT,FLAT,40,[(80,40),(160,20),(255,0)]))
snd(0x091000,(5000,(SQUARE,130.,26,0),(SAWDOWN,1.,50,0),FLAT,56,D3))
snd(0x0915b0,(9000,(SAWUP,60.,30,0),(TRI,1.,40,0),FLAT,40,[(60,50),(160,30),(255,0)]))
snd(0x091930,(14000,(NOISE,70.,40,0),(SAWDOWN,1.,40,0),FLAT,60,D3)); snd(0x092ab0,(11000,(SAWUP,30.,34,0),(SINE,1.,30,0),FLAT,30,[(80,50),(160,30),(255,0)]))
f=lambda s,n: s.encode().ljust(n,b'\0'); L=b''
for i in range(95):
    file,ti,ba,sc,boss=stages.get(i,('Mimi','0','bkBlack',0,0)); L+=f(ti,32)+f(file,32)+struct.pack('<i',sc)+f(ba,32)+f('0',32)+f('0',32)+bytes([boss])+f('',35)
assert len(L)==95*200; at(0x937B0,L)
put('Doukutsu.exe',bytes(exe))
