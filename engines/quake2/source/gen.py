"""gen.py WORKDIR : makes everything for baseq2/pak0.pak of the Quake II engine benchmark except the compiled maps.
The four runs are calculated here, ten steps a second, and written as demo files (.dm2), which the engine plays"""
import sys,os,struct,random
from math import *
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here if os.path.exists(here+'/art.py') else here+'/../common')
from art import *; import art, tune as tu
W=sys.argv[1]; [os.makedirs(W+'/'+d,exist_ok=True) for d in 'maps demos textures pics env models sound sound/weapons sound/world sound/misc'.split()]
def put(n,b): os.makedirs(os.path.dirname(W+'/'+n) or W,exist_ok=True); open(W+'/'+n,'wb').write(bytes(b))
# ---- colours: rows moved so that the engine's own sparks and fire get red, green and orange
R=art.PAL.reshape(16,16,3); Q=R[[0,4,2,14,1,13,6,7,8,9,10,11,12,5,3,15]].copy()
for k in(4,13,14): Q[k]=Q[k][::-1]
Q=Q.reshape(256,3).round(); Q[255]=(255,255,255); ix=lambda a,d=0: index(a,Q,(255,),d)
def pcx(i):
    h,w=i.shape; o=bytearray(struct.pack('<BBBBHHHHHH48xBBHH58x',10,5,1,8,0,0,w-1,h-1,w,h,0,1,w,1))
    for r in i.astype(int):
        x=0
        while x<w:
            n=1
            while x+n<w and n<63 and r[x+n]==r[x]: n+=1
            if n>1 or r[x]>=192: o.append(192+n)
            o.append(int(r[x])); x+=n
    return bytes(o)+b'\x0c'+np.clip(Q,0,255).astype(np.uint8).tobytes()
def tga(a): h,w=a.shape[:2]; return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,w,h,24,0)+np.clip(a,0,255).astype(np.uint8)[::-1,:,::-1].tobytes()
cm=np.zeros((320,256),np.uint8)
for r in range(64):
    k=min((63-r)/31.5,2.); c=Q*k if k<=1 else Q+(255-Q)*(k-1)*.38; cm[r]=index(np.clip(c,0,255),Q,(255,)); cm[r,255]=255
a,b=np.mgrid[0:256,0:256]; cm[64:]=index(Q[a]*.66+Q[b]*.34,Q,(255,)); put('pics/colormap.pcx',pcx(cm))
con=np.full((128,128),255,np.uint8)
for c in range(256):
    ch=chr(c&127).upper(); a=np.full((8,8,3),-1.); text(a,1,0,ch if ch in L and (c&127)>32 else ' ',(255,206,80) if c>127 else (250,250,250)); y,x=(c>>4)*8,(c&15)*8; b=a[...,0]>=0; con[y:y+8,x:x+8]=np.where(b,ix(np.maximum(a,0)),255)
put('pics/conchars.pcx',pcx(con)); put('pics/conback.pcx',pcx(ix(sky(320,240,3,.98)*.4)))
def label(t,s=2): a=np.full((9*s,len(t)*6*s+s,3),-1.); text(a,0,0,t,(255,214,80),s,(60,30,24)); return pcx(np.where(a[...,0]>=0,ix(np.maximum(a,0)),255))
put('pics/loading.pcx',label('LOADING'))
def page(ls,bg):
    a=np.asarray(bg,float).copy(); y=(240-sum(l[2] for l in ls))//2
    for t,c,h,s in ls: text(a,(320-len(t)*6*s)//2,y,t,c,s,(10,10,16)); y+=h
    return a
Y,O_=(250,250,250),(255,206,80)
bg=sky(320,240,3,.98)*.34
put('pics/x.pcx',pcx(ix(page([('QUAKE II',O_,20,2),('ENGINE BENCHMARK',O_,32,2),('THE RUN IS OVER',Y,24,1),('AT FULL SPEED THE FOUR SCENES',Y,13,1),('LAST 42.0 SECONDS',Y,24,1),('YOUR SPEED IN PER CENT =',O_,13,1),('4200 / YOUR SECONDS BY WATCH',O_,24,1),('VERSION 1',Y,10,1)],bg))))
for n,s in(('ft',1),('lf',2),('bk',3),('rt',4)): a=np.concatenate([sky(256,128,3,.99),np.full((128,256,3),(62,84,92.))]); a=np.roll(a,64*s,1); m=np.clip(np.minimum(np.arange(256),255-np.arange(256))/40,0,1)[None,:,None]; a=a*m+a[:,:1]*0+(1-m)*a.mean(1,keepdims=True); put('env/own%s.pcx'%n,pcx(ix(a,6))); put('env/own%s.tga'%n,tga(a))
for n,c in(('up',sky(256,128,3,.99)[0].mean(0)),('dn',(70,110,90))): a=np.zeros((256,256,3))+c; put('env/own%s.pcx'%n,pcx(ix(a))); put('env/own%s.tga'%n,tga(a))
# ---- models: shading is painted on the skin, one strip of light for each colour
def moved2(m,s,lift): return moved(m,rot(0,0,0),(0,0,lift),s)
def md2(name,sets,frames,s=1.,n=6,lift=0):
    F=[mesh(moved(m,rot(0,0,0),(0,0,lift),s),n) for m in frames]; assert len({len(f[0]) for f in F})==1,name; V0,N0,T,_=F[0]; ns=len(frames[0]); sw=(ns*4+3)//4*4; own=[]
    for k,(kd,*_r) in enumerate(frames[0]): own+=[k]*(24 if kd=='b' else n*(max(2,n//2)-1)+2)
    own=np.array(own); l=np.clip(N0@LIGHT*.5+.5,0,1); st=np.stack([own*4+2,np.clip(l*31,0,31).astype(int)],1); sk=b''
    for i,m in enumerate(sets):
        c=np.array([p[4] for p in m]); g=np.array([p[5] for p in m]); t=np.linspace(0,1,32)[:,None]; a=c[None]*(.38+.85*t[...,None])+(t[...,None]**9)*150*g[None,:,None]; f='models/%s/s%d.pcx'%(name,i); put(f,pcx(ix(np.clip(a,0,255).repeat(4,1)[:, :sw]))); sk+=struct.pack('64s',f.encode())
    tr=b''.join(struct.pack('<6h',*(int(q[k]) for k in(0,2,1)),*(int(q[k]) for k in(0,2,1))) for q in T); stb=b''.join(struct.pack('<hh',int(x),int(y)) for x,y in st); fr=b''
    for i,(V,_n,_t,_c) in enumerate(F): lo=V.min(0)-.01; sc=(V.max(0)+.01-lo)/255; q=np.clip(((V-lo)/sc).round(),0,255).astype(np.uint8); fr+=struct.pack('<6f16s',*sc,*lo,b'f%d'%i)+np.concatenate([q,np.full((len(q),1),5,np.uint8)],1).tobytes()
    gl=b''.join(struct.pack('<i',3)+b''.join(struct.pack('<ffi',(st[int(q[k])][0]+.5)/sw,(st[int(q[k])][1]+.5)/32,int(q[k])) for k in(0,2,1)) for q in T)+struct.pack('<i',0); o=[68]; [o.append(o[-1]+len(x)) for x in(sk,stb,tr,fr,gl)]
    put('models/%s/tris.md2'%name,struct.pack('<4s16i',b'IDP2',8,sw,32,40+4*len(V0),len(sets),len(V0),len(st),len(T),len(gl)//4,len(F),*o[:6])+sk+stb+tr+fr+gl); return len(T)
C4=('red','blue','green','gold'); t={}
fr=[(i/8,0,0) for i in range(8)]+[(.1,.6,0),(.1,1,0),(.1,.8,0)]+[(.2,0,(i+1)/5) for i in range(5)]
wk=lambda p,c,a=0,f=0:walker(p,c,a,f) if a>.3 else (lambda m:m[:14]+[box((0,0,34),(1,1,1),(90,96,110),g=.5)]+m[14:])(walker(p,c,a,f)) # the same parts in every picture
t['walker']=md2('walker',[wk(0,c) for c in C4],[wk(p,'red',a,f) for p,a,f in fr]); t['beast']=md2('beast',[beast(0,c) for c in('violet','green','gold','blue')],[beast(p,'red',a,f) for p,a,f in fr])
t['robot']=md2('robot',[robot()],[moved(robot(p,1. if a else 0.),rot(0,-f*1.5,0),(0,0,8*f)) for p,a,f in fr],n=8)
t['ship']=md2('ship',[ship('blue'),ship('red')],[ship('blue',1)],s=1.3,n=8); t['saucer']=md2('saucer',[saucer(0,'violet'),saucer(0,'green')],[saucer(i/8) for i in range(4)],s=1.2,n=8); t['car']=md2('car',[car(c) for c in('red','gold','blue','violet')],[car('red')],s=1.35,n=10)
t['tree']=md2('tree',[tree(0)],[tree(0)],s=1.7,lift=-9); t['lamp']=md2('lamp',[lamp()],[lamp()],s=1.8,lift=-5); t['crystal']=md2('crystal',[crystal()],[crystal()],s=1.6,lift=-9)
r=[limb((-9,0,0),(9,0,0),2.6,(210,214,224)),egg((-12,0,0),(6,2.6,2.6),(255,180,60)),box((-7,0,0),(3,6,.5),(210,60,50)),box((-7,0,0),(3,.5,6),(210,60,50))]; t['rocket']=md2('rocket',[r],[r]); r=[egg((0,0,0),(8,2.4,2.4),(255,230,120),g=1.),egg((0,0,0),(4,4,4),(255,150,50))]; t['bolt']=md2('bolt',[r],[r])
gun=lambda f=0:[box((14,-6,-9),(14,2.6,2.6),(130,138,154),g=.7),box((30,-6,-8),(8,1.6,1.6),(84,90,106),g=.6),box((29,-6,-6.2),(5,.4,.4),(200,120,40),g=.2),egg((38,-6,-8),(1+f,1.8+f*2,1.8+f*2),(255,210,120)),box((8,-6,-14),(3,2,5),(70,74,88))]
t['gun']=md2('gun',[gun()],[gun(),gun(1)])
def puff(k,seed,cols):
    q=random.Random(seed); g=[8+k*2.1,10+k*2.4][seed&1]; return [egg((q.uniform(-1,1)*g,q.uniform(-1,1)*g,q.uniform(-1,1)*g),(g*.9*q.uniform(.6,1.1),)*3,cols[j%len(cols)]) for j in range(7)]
heat=[[(255,255,230),(255,240,170)],[(255,240,160),(255,200,90)],[(255,210,90),(255,160,50)],[(255,170,60),(230,110,40)],[(220,110,40),(150,70,40)],[(150,80,50),(100,70,60)],[(100,84,76),(80,74,70)],[(80,76,74),(66,64,64)]]
t['blast']=md2('objects/r_explode',[puff(0,2,h) for h in heat],[puff(k,s,heat[0]) for s in(2,3) for k in range(15)]+[puff(k*.8,4,heat[0]) for k in range(20)]); md2('objects/r_explode2',[puff(0,2,h) for h in heat],[puff(k*2,s,heat[0]) for s in(2,3) for k in range(15)]+[puff(k*1.6,4,heat[0]) for k in range(20)],s=1.3)
s_=lambda k:[egg((0,0,0),(3+k*2,)*3,(255,220,120)),egg((0,0,0),(6+k*3,1.5,1.5),(255,170,70)),egg((0,0,0),(1.5,6+k*3,1.5),(255,170,70))]
md2('objects/explode',[s_(0)],[s_(k) for k in range(5)]); md2('objects/smoke',[s_(0)],[s_(k) for k in range(5)]); md2('objects/flash',[s_(0)],[s_(k) for k in range(5)]); print('triangles',t)
# ---- sounds
def wav(n,s,rate=11025): d=(np.clip(s,-1,1)*.8*32767).astype('<i2').tobytes(); put('sound/'+n+'.wav',b'RIFF'+struct.pack('<I',36+len(d))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,1,rate,rate*2,2,16)+b'data'+struct.pack('<I',len(d))+d)
wav('tune',tu.wave(tu.tune(1,12),11025,138)); [wav(a,tu.sound(b)) for a,b in(('shot','shot'),('zap','zap'),('weapons/lashit','hit'),('weapons/rocklx1a','boom'),('weapons/grenlx1a','boom'),('world/ric1','step'),('world/ric2','step'),('world/ric3','step'),('weapons/railgf1a','zap'),('misc/menu1','click'),('misc/menu2','click'),('misc/menu3','click'))]
# ---- walls
def wal(n,a,fl=0,co=0):
    h,w=a.shape[:2]; b=b''
    for k in range(4): b+=ix(a.reshape(h>>k,1<<k,w>>k,1<<k,3).mean((1,3)),6 if k<2 else 0).astype(np.uint8).tobytes()
    put('textures/%s.wal'%n,struct.pack('<32sIIIIII32sIII',n.encode(),w,h,100,100+w*h,100+w*h*5//4,100+w*h*21//16,b'',fl,co,0)+b)
for n in 'brick stone rock tech metal wood marble slab grass dirt snow road roof crate sand'.split(): wal(n,surface(n,128,128,3))
wal('water',surface('water')); wal('lava',surface('lava')); wal('kerb',surface('kerb',64,64)); c=surface('metal',64,64,2); yy,xx=np.mgrid[0:64,0:64]; c[(abs(xx-32)<20)&(abs(yy-32)<20)]=(255,250,215); wal('lit',c); g=np.zeros((64,64,3)); g[:]=(18,24,44); wal('dark',g*.6); g[:]=(120,170,226); wal('sky1',g)
FLAG={'*water':(32,8),'*lava':(8,8),'sky1':(1,4)}
a=np.zeros((256,512,3))+(14,18,34); y=6
for tx,c,h,z in(('QUAKE II',O_,24,3),('ENGINE BENCHMARK',O_,38,3),('FOUR SCENES OF ABOUT 10 SECONDS',Y,24,2),('IT PLAYS BY ITSELF',Y,24,2),('NOTHING TO PRESS',Y,34,2),('TAKE THE TIME WITH A WATCH',O_,24,2),('FROM THE FIRST SCENE (FLIGHT)',O_,24,2),('TO THE RESULTS',O_,26,2),('VERSION 1',Y,10,2)): text(a,(512-len(tx)*6*z)//2,y,tx,c,z,(4,6,12)); y+=h
wal('page',a)
for n in 'ch1 ch2 ch3'.split(): put('pics/%s.pcx'%n,pcx(np.full((8,8),255,np.uint8)))
def sign(ts,w=192,h=16):
    """a small board with one skin for each text"""
    sk=b''
    for i,tx in enumerate(ts): a=np.zeros((h,w,3))+(16,20,38); text(a,(w-len(tx)*6)//2,4,tx,Y,1); put('models/sign/s%d.pcx'%i,pcx(ix(a))); sk+=struct.pack('64s',b'models/sign/s%d.pcx'%i)
    c=[(0,0),(w-1,0),(w-1,h-1),(0,h-1)]; V=[(0,255,255),(0,0,255),(0,0,0),(0,255,0)]; tr=[(0,1,2),(0,2,3),(2,1,0),(3,2,0)]; st=b''.join(struct.pack('<hh',*p) for p in c); tb=b''.join(struct.pack('<6h',*(q+q)) for q in tr); fr=struct.pack('<6f16s',.01,24/255,2/255,0,-12,-1,b'f')+b''.join(bytes(v)+b'\5' for v in V)
    gl=b''.join(struct.pack('<i',3)+b''.join(struct.pack('<ffi',(c[k][0]+.5)/w,(c[k][1]+.5)/h,k) for k in q) for q in tr)+struct.pack('<i',0); o=[68]; [o.append(o[-1]+len(x)) for x in(sk,st,tb,fr,gl)]
    put('models/sign/tris.md2',struct.pack('<4s16i',b'IDP2',8,w,h,56,len(ts),4,4,4,len(gl)//4,1,*o[:6])+sk+st+tb+fr+gl)
sign(['SCENE %d OF 4: %s'%(i+1,n) for i,n in enumerate(('FLIGHT','RACE','CROWD','BATTLE'))])
# ---- maps
MAPS_={}; LS_=.55
class Map:
    def __init__(s,sun=0,extra='',low=14): s.b=[]; s.e=[]; s.t=[]; s.head='"classname" "worldspawn"\n"_sunlight" "%d"\n"_sun_mangle" "35 -52 0"\n"_sunlight2" "%d"\n"_minlight" "%.3f"\n"sky" "own"\n%s'%(sun*.42,sun*.18,max(low/255*1.2,.17),extra)
    def solid(s,fs):
        """fs: (corners against the clock seen from outside, picture)"""
        o='{\n'
        for p,t in fs:
            t,sc=t if isinstance(t,tuple) else (t,1.); a,b,c=p[2],p[1],p[0]; co,fl=FLAG.get(t,(1,0)); o+='( %g %g %g ) ( %g %g %g ) ( %g %g %g ) %s %g %g 0 %g %g %d %d 0\n'%(*a,*b,*c,t.strip('*'),*(sc if isinstance(sc,tuple) else (0,0,sc,sc)),co,fl)
        s.b.append(o+'}\n')
    def box(s,x0,y0,z0,x1,y1,z1,t,top=None,bot=None):
        top=top or t; bot=bot or t; A,B,C,D=(x0,y0),(x1,y0),(x1,y1),(x0,y1); s.solid([([(*A,z1),(*B,z1),(*C,z1)],top),([(*C,z0),(*B,z0),(*A,z0)],bot)]+[([(*p,z0),(*q,z0),(*q,z1)],t) for p,q in((A,B),(B,C),(C,D),(D,A))])
    def prism(s,P,z0,t,side='rock'):
        """three corners of a slope, down to z0"""
        a,b,c=P
        if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])<0: b,c=c,b
        s.solid([([a,b,c],t),([(*c[:2],z0),(*b[:2],z0),(*a[:2],z0)],side)]+[([(*p[:2],z0),(*q[:2],z0),q],side) for p,q in((a,b),(b,c),(c,a))])
    def ent(s,**k): s.e.append('{\n'+''.join('"%s" "%s"\n'%(a,b) for a,b in k.items())+'}\n')
    def light(s,x,y,z,v=300,style=0,col=None): k=dict(classname='light',origin='%d %d %d'%(x,y,z),light=v*LS_); k.update({'style':style} if style else {}); s.ent(**k)
    def static(s,m,x,y,z,a=0): s.t.append((m,(x,y,z),a))
    def sky(s,x0,y0,z0,x1,y1,z1,floor='dirt'):
        w=16; s.box(x0-w,y0-w,z1,x1+w,y1+w,z1+w,'sky1'); s.box(x0-w,y0-w,z0-w,x1+w,y1+w,z0,floor)
        for q in((x0-w,y0-w,x0,y1+w),(x1,y0-w,x1+w,y1+w),(x0,y0-w,x1,y0),(x0,y1,x1,y1+w)): s.box(q[0],q[1],z0,q[2],q[3],z1,'sky1')
    def save(s,n): MAPS_[n]=s; s.ent(classname='info_player_start',origin='-1152 -1152 40' if n=='battle' else '0 0 40' if n=='title' else '0 0 800'); open(W+'/maps/%s.map'%n,'w').write('{\n'+s.head+''.join(s.b)+'}\n'+''.join(s.e))
# FLIGHT
rnd=random.Random(5)
LW,LH,LS=33,17,176; LX,LY=-LS*(LW-1)//2,-LS*(LH-1)//2; n=noise(LW,LH,8,21,3); n2=noise(LW,LH,4,5,2); H=np.zeros((LH,LW)); m=Map(230)
for j in range(LH):
    for i in range(LW): H[j,i]=round(max(-1,(n[j,i]*1.5-.5)*560+(n2[j,i]-.5)*90)+max(0,abs(j-8)-5)**2*22)//4*4
def slope(m,tri,z0):
    a,b,c=[np.array(p,float) for p in tri]; q=np.cross(b-a,c-a); st=abs(q[2])/np.linalg.norm(q); z=(a[2]+b[2]+c[2])/3; m.prism(tri,z0,('snow' if z>330 else 'rock' if st<.72 else 'sand' if z<46 else 'grass' if (n2[int((a[1]-LY)//LS)%LH,int((a[0]-LX)//LS)%LW]>.42) else 'dirt',2.5))
m.sky(LX,LY,-64,LX+LS*(LW-1),LY+LS*(LH-1),1100)
for j in range(LH-1):
    for i in range(LW-1): p=[(LX+(i+a)*LS,LY+(j+b)*LS,H[j+b,i+a]) for a,b in((0,0),(1,0),(1,1),(0,1))]; slope(m,(p[0],p[1],p[2]),-64); slope(m,(p[0],p[2],p[3]),-64)
m.box(LX,LY,-60,LX+LS*(LW-1),LY+LS*(LH-1),24,'*water')
def at(x,y):
    u,v=(x-LX)/LS,(y-LY)/LS; i,j=int(u),int(v); u-=i; v-=j; a,b,c,d=H[j,i],H[j,i+1],H[j+1,i],H[j+1,i+1]; return a+(b-a)*u+(d-b)*v if u>v else a+(d-c)*u+(c-a)*v
k=0
while k<150:
    x,y=rnd.uniform(LX+90,-LX-90),rnd.uniform(LY+90,-LY-90); z=at(x,y)
    if z>40 and z<330: m.static('tree' if k%6 else 'crystal',x,y,z+10,rnd.random()*360); k+=1
for k in range(16):
    i,j=rnd.randrange(3,LW-3),rnd.randrange(3,LH-3); x,y=LX+(i+.5)*LS,LY+(j+.5)*LS; z=at(x,y)
    if z<44: continue
    m.box(x-52,y-40,z-60,x+52,y+40,z+80,'brick'); m.box(x-62,y-50,z+80,x+62,y+50,z+92,'roof'); m.box(x-40,y-28,z+92,x+40,y+28,z+110,'roof')
m.save('flight'); #qc+=['#define LW %d\n#define LH %d\n#define LS %d\n#define LX (%d)\n#define LY (%d)'%(LW,LH,LS,LX,LY),'float land[%d]={%s};'%(LW*LH,','.join('%d'%max(24,v) for v in H.ravel()))]
# RACE
m=Map(230); N=58; Lr=104; a=0; x=y=0; C=[]
for i in range(N+1): C.append((x,y,a)); a=.75*sin(i*.17)+.35*sin(i*.41); x+=Lr*cos(a); y+=Lr*sin(a)
mx,my=(min(c[0] for c in C)+max(c[0] for c in C))/2,(min(c[1] for c in C)+max(c[1] for c in C))/2; C=[(c[0]-mx,c[1]-my,c[2]) for c in C]; off=[-780,-460,-250,-206,-190,0,190,206,250,460,780]; g=noise(N+1,11,6,8,3); hill=[60*sin(i*.21)+34*sin(i*.5+1)+110 for i in range(N+1)]
up=[0,0,6,2,0,0,0,2,6,0,0]; X=[[(round(c[0]-o*sin(c[2])),round(c[1]+o*cos(c[2])),round(hill[i]+up[k]+(0 if 2<=k<=8 else (20+90*g[k,i]) if k in(1,9) else 150+330*g[k,i]))) for k,o in enumerate(off)] for i,c in enumerate(C)]
xs=[p[0] for r in X for p in r]; ys=[p[1] for r in X for p in r]; m.sky(min(xs)-64,min(ys)-64,-64,max(xs)+64,max(ys)+64,1300)
for i in range(N):
    for k in range(10):
        p=[X[i][k],X[i+1][k],X[i+1][k+1],X[i][k+1]]; s=min(k,9-k); t=('rock' if s==0 else 'grass' if s==1 else 'grass' if s==2 else 'kerb' if s==3 else 'road'); 
        for tri in((p[0],p[1],p[2]),(p[0],p[2],p[3])): m.prism(tri,-60,(t,1. if s==3 else 2.5),'stone')
    cx,cy,ca=C[i]
    for s in(-1,1):
        if rnd.random()<.85: o=s*rnd.uniform(300,420); f=(abs(o)-250)/210; kk=1 if s<0 else 9; z=hill[i]+6+f*(X[i][kk][2]-hill[i]-6); m.static('lamp' if i%4==0 else 'tree',cx-o*sin(ca),cy+o*cos(ca),z+10,rnd.random()*360)
    if i%9==5:
        for s in(-1,1): m.box(cx-240*s*sin(ca)-16,cy+240*s*cos(ca)-16,-60,cx-240*s*sin(ca)+16,cy+240*s*cos(ca)+16,hill[i]+230,'metal')
m.save('race'); #qc+=['#define RN %d'%(N+1),'vector road[%d]={%s};'%(N+1,','.join("'%d %d %d'"%X[i][5] for i in range(N+1)))]
# CROWD
m=Map(200); R_=1180; m.sky(-R_,-R_,-32,R_,R_,1000)
for j in range(-9,9):
    for i in range(-9,9):
        z=0; x,y=i*128,j*128
        if (i in(-7,-6,5,6) and j in(-3,-2,-1,0,1,2)): m.box(x,y,-32,x+128,y+128,-24,'dirt'); continue
        m.box(x,y,-32,x+128,y+128,0,'slab' if (i//2+j//2)&1 else 'marble')
for s in(-1,1): m.box(-896 if s<0 else 640,-384,-24,-640 if s<0 else 896,384,-8,'*water')
for i in range(6): d=192-i*32; m.box(-d,-d,i*24,d,d,(i+1)*24,'stone','slab')
m.box(-24,-24,144,24,24,400,'marble'); m.box(-44,-44,400,44,44,424,'metal'); m.light(0,0,470,500,2)
for k in range(28):
    a=k*2*pi/28; x,y=cos(a)*1060,sin(a)*1060; m.box(x-30,y-30,0,x+30,y+30,260,'marble'); m.box(x-42,y-42,260,x+42,y+42,284,'stone'); m.box(x-42,y-42,0,x+42,y+42,18,'stone'); m.static('lamp',cos(a+.112)*1040,sin(a+.112)*1040,8); m.light(cos(a+.112)*1020,sin(a+.112)*1020,110,190,[0,1,4,5][k%4])
for s in range(4):
    a=s*pi/2; q=rot(0,0,a); lo=q@np.array([1096,-1180,0]); hi=q@np.array([1180,1180,0]); m.box(min(lo[0],hi[0]),min(lo[1],hi[1]),0,max(lo[0],hi[0]),max(lo[1],hi[1]),340,'brick','roof')
m.save('crowd')
# BATTLE
m=Map(0,low=34); n=15; S=192; g=[[1]*n for _ in range(n)]; st=[(1,1)]; g[1][1]=0; O=-n*S/2
while st:
    x,y=st[-1]; q=[(dx,dy) for dx,dy in((2,0),(-2,0),(0,2),(0,-2)) if 0<x+dx<n and 0<y+dy<n and g[y+dy][x+dx]]
    if not q: st.pop(); continue
    dx,dy=rnd.choice(q); g[y+dy//2][x+dx//2]=g[y+dy][x+dx]=0; st.append((x+dx,y+dy))
for _ in range(26):
    x,y=rnd.randrange(1,n-1),rnd.randrange(1,n-1)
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
    o=[]
    while c: o.append(c); c=pr[c]
    return o[::-1]
way=[(1,1)]
for t in((4,4),(7,7),(10,4),(13,7),(10,10),(4,10),(1,13)): way+=go(way[-1],t)[1:]
way=way[:44]; walls=['brick','stone','tech','metal','wood']; bots=[]; hh=208
m.box(O-16,O-16,-32,-O+16,-O+16,-16,'dark'); m.box(O-16,O-16,hh+32,-O+16,-O+16,hh+48,'dark')
for y in range(n):
    for x in range(n):
        X0,Y0=O+x*S,O+y*S; z=(x//3+y//3*2)%5
        if g[y][x]: m.box(X0,Y0,-16,X0+S,Y0+S,hh+32,walls[z]); continue
        room=any(max(abs(x-a),abs(y-b))==0 for a,b in((4,4),(10,4),(4,10),(10,10),(7,7))); h=hh-((x*3+y)%3)*16
        if room and (x,y)!=(7,7): m.box(X0,Y0,-16,X0+S,Y0+S,-8,'*lava' if (x+y)%3 else '*water'); m.light(X0+96,Y0+96,30,380,3 if (x+y)%3 else 0)
        else: m.box(X0,Y0,-16,X0+S,Y0+S,0,['slab','dirt','metal','slab','wood'][z])
        m.box(X0,Y0,h,X0+S,Y0+S,hh+32,['wood','stone','metal','tech','wood'][z])
        if (x*7+y*3)%3==0: m.box(X0+64,Y0+64,h-10,X0+128,Y0+128,h,'metal',None,'lit'); m.light(X0+96,Y0+96,h-30,480,[0,1,0,3,5,0,4][(x*3+y)%7])
        elif (x+y)&1: m.box(X0+80,Y0,h-24,X0+112,Y0+S,h,'wood'); m.light(X0+96,Y0+96,h-50,240)
        for dx,dy in((0,0),(1,0),(0,1),(1,1)):
            if room or (x*5+y*3+dx+dy*2)%4: continue
            px,py=X0+dx*(S-20),Y0+dy*(S-20); m.box(px,py,0,px+20,py+20,h,'marble')
        if (x,y) not in way[:5] and (x*7+y*13)%5<3 and not room: bots.append((X0+96+((x*5)%3-1)*34,Y0+96+((y*5)%3-1)*34))
        elif (x*3+y*5)%7==0 and (x,y) not in way and not room: m.box(X0+30,Y0+30,0,X0+78,Y0+78,48,'crate')
m.save('battle'); #qc+=['#define WN %d\n#define BN %d\n#define WSPEED %.5f'%(len(way),len(bots),(len(way)-2.2)/630),'vector way[%d]={%s};'%(len(way),','.join("'%d %d 0'"%(O+(x+.5)*S,O+(y+.5)*S) for x,y in way)),'vector bots[%d]={%s};'%(len(bots),','.join("'%d %d 0'"%b for b in bots))]
m=Map(0,low=130); m.solid([([(396,256,56),(396,-256,56),(396,-256,312),(396,256,312)],('page',(256,312,-1,1)))]+[(p,'dark') for p in([(400,-256,56),(400,256,56),(400,256,312),(400,-256,312)],[(396,256,312),(396,-256,312),(400,-256,312),(400,256,312)],[(396,-256,56),(396,256,56),(400,256,56),(400,-256,56)],[(396,-256,56),(400,-256,56),(400,-256,312),(396,-256,312)],[(400,256,56),(396,256,56),(396,256,312),(400,256,312)])]); m.box(-64,-256,-16,512,256,0,'slab'); m.box(-64,-256,340,512,256,356,'dark'); m.box(-80,-256,-16,-64,256,356,'dark'); m.box(512,-256,-16,528,256,356,'dark'); m.box(-64,-272,-16,512,-256,356,'dark'); m.box(-64,256,-16,512,272,356,'dark'); m.light(120,150,120,280); m.light(120,-150,120,280); m.light(230,0,150,240); m.save('title')
# ---- the runs. One step is a tenth of a second; the engine draws the pictures between them
MODELS=['walker','beast','robot','ship','saucer','car','tree','lamp','crystal','rocket','bolt','gun','sign']; MI={n:i+2 for i,n in enumerate(MODELS)}; SOUNDS=['tune','shot','zap']; NS=105
STYLE=['m','mmnmmommommnonmmonqnmmo','abcdefghijklmnopqrstuvwxyzyxwvutsrqponmlkjihgfedcba','mmamammmmammamamaaamammma','nmonqnmomnmomomno','jklmnopqrstuvwxyzyxwvutsrqponmlkj']
wrap=lambda a:(a+180)%360-180
class Thing:
    def __init__(s,m,p,yaw=0,skin=0,fx=0): s.m=m; s.p=np.array(p,float); s.yaw=yaw; s.pitch=0; s.skin=skin; s.fx=fx; s.f=0; s.old=None; s.hot=0; s.rx=0; s.fixed=False
def pos(p): return struct.pack('<3h',*(int(round(v*8)) for v in p))
class Run:
    def __init__(s,name,mp,label=None,layout=None):
        s.name=name; s.out=[]; s.sent={}; s.ids={}; s.free=list(range(1023,1,-1)); s.n=0; s.ev=b''; s.gun=0; s.gf=0; s.most=0; s.big=0; s.cut=0; s.label=label; s.things=[Thing(k,p,a) for k,p,a in mp.t]; [setattr(q,'fixed',True) for q in s.things]
        cs=lambda i,t: b'\x0d'+struct.pack('<h',i)+t.encode()+b'\0'
        o=b'\x0c'+struct.pack('<iiB',34,1000+len(name)*7+ord(name[0]),1)+b'\0'+struct.pack('<h',0)+b'QUAKE II ENGINE BENCHMARK\0'; o+=cs(2,'own')+cs(30,'1')+cs(33,'maps/%s.bsp'%name)
        for k,i in MI.items(): o+=cs(32+i,'models/%s/tris.md2'%k)
        for k,x in enumerate(SOUNDS): o+=cs(288+k+1,x+'.wav')
        for k,x in enumerate(STYLE): o+=cs(800+k,x)
        o+=cs(863,'m')+b'\x0bprecache\n\0'; s.lay=b'\x04'+layout.encode('latin1')+b'\0' if layout else b''; s.show=bool(layout); s.msg(o)
    def msg(s,b): assert len(b)<=1400,len(b); s.big=max(s.big,len(b)); s.out.append(struct.pack('<i',len(b))+b)
    def add(s,*a,**k): t=Thing(*a,**k); s.things.append(t); return t
    def te(s,kind,p,up=True): s.ev+=b'\x03'+bytes((kind,))+pos(p)+(b'\x05' if up else b'')
    def snd(s,n,p=None,v=200):
        s.ev+=b'\x09'+(struct.pack('<BBB',5,n+1,v)+pos(p) if p is not None else struct.pack('<BBBBh',11,n+1,v,0,1<<3|3))
    def step(s,cam,yaw,pitch=0):
        s.n+=1; cam=np.array(cam,float); f=np.array([cos(radians(yaw))*cos(radians(pitch)),sin(radians(yaw))*cos(radians(pitch)),-sin(radians(pitch))])
        head=s.lay; s.lay=b''
        s.sign(cam,yaw,pitch,f)
        head+=b'\x14'+struct.pack('<iiBB',s.n,s.n-1 if s.n>1 else -1,0,32)+b'\xff'*32
        first=s.n==1; fl=2|(1<<8)|(1<<13)|(1<<12); fl|=(1|16|1<<11) if first else 0
        head+=head_ps(fl,first,cam,yaw,pitch,s)
        body=b'\x12'; ls=[]
        for t in s.things:
            d=t.p-cam; r=float(np.linalg.norm(d)); c=float(d@f)/max(r,1)
            if r<140 or c>.6: ls.append((r,t))
        ls.sort(key=lambda q:q[0]); room=1390-len(head)-len(s.ev); keep=[]; used=3
        for r,t in ls:
            if len(keep)>=122: s.cut+=1; continue
            i=s.ids.get(t); b=s.enc(t,i if i in s.sent else None,r)
            if used+len(b[1])+5>room-60: s.cut+=1; continue
            used+=len(b[1]); keep.append((t,b))
        kt={id(t) for t,_ in keep}; out=[]
        for t in list(s.ids):
            if id(t) not in kt: i=s.ids.pop(t); del s.sent[i]; s.free.insert(0,i); out.append((i,s.num(1<<6,i)))
        for t,(st,by) in keep:
            i=s.ids.get(t)
            if i is None: i=s.take({x[0] for x in out}); s.ids[t]=i; _,by=s.enc(t,None,0,i)
            s.sent[i]=st
            if by: out.append((i,by))
        body+=b''.join(b for _,b in sorted(out,key=lambda q:q[0]))+b'\0\0'; s.most=max(s.most,len(keep)); s.msg(head+body+s.ev); s.ev=b''
        for t in s.things: t.old=t.p.copy()
    def sign(s,cam,yaw,pitch,f):
        """the name of the scene on a small board that hangs before the camera"""
        if s.label is None: return
        if s.n==1: s.b=s.add('sign',cam,skin=s.label); s.b.rx=24
        if s.n>26:
            if s.b in s.things: s.things.remove(s.b)
            return
        u=np.array([cos(radians(yaw))*sin(radians(pitch)),sin(radians(yaw))*sin(radians(pitch)),cos(radians(pitch))]); s.b.p=cam+f*21+u*9.5; s.b.yaw=yaw; s.b.pitch=pitch
        if s.n==1: s.b.old=s.b.p.copy()
    def take(s,bad):
        for k in range(len(s.free)-1,-1,-1):
            if s.free[k] not in bad: return s.free.pop(k)
    def num(s,bits,i):
        if i>255: bits|=1<<8
        if bits>>24: bits|=1<<23|1<<15|1<<7
        elif bits>>16: bits|=1<<15|1<<7
        elif bits>>8: bits|=1<<7
        n=4 if bits>>24 else 3 if bits>>16 else 2 if bits>>8 else 1; return struct.pack('<I',bits)[:n]+(struct.pack('<h',i) if i>255 else bytes((i,)))
    def enc(s,t,i,r,force=None):
        st=(MI[t.m],int(t.f),t.skin,t.fx,tuple(int(round(v*8)) for v in t.p),int(round(t.pitch*256/360))&255,int(round(t.yaw*256/360))&255,t.rx); o=s.sent[i] if i is not None else (0,0,0,0,(0,0,0),0,0,0); i=force if force else i if i is not None else 1000; b=0; d=b''
        if st[0]!=o[0]: b|=1<<11; d+=bytes((st[0],))
        if st[1]!=o[1]: b|=1<<4; d+=bytes((st[1],))
        if st[2]!=o[2]: b|=1<<16; d+=bytes((st[2],))
        if st[3]!=o[3]:
            if st[3]<256: b|=1<<14; d+=bytes((st[3],))
            else: b|=1<<14|1<<19; d+=struct.pack('<i',st[3])
        if st[7]!=o[7]: b|=1<<12; d+=bytes((st[7],))
        for k,bit in((0,1),(1,2),(2,1<<9)):
            if st[4][k]!=o[4][k]: b|=bit; d+=struct.pack('<h',st[4][k])
        if st[5]!=o[5]: b|=1<<10; d+=bytes((st[5],))
        if st[6]!=o[6]: b|=1<<2; d+=bytes((st[6],))
        if o[0]==0: b|=1<<24; d+=pos(t.old if t.old is not None else t.p)
        return st,(s.num(b,i)+d if b else b'')
    def save(s): put('demos/%s.dm2'%s.name[0],b''.join(s.out)+struct.pack('<i',-1)); print(s.name,s.n,'steps, most things',s.most,'biggest message',s.big,'left out',s.cut,'size',sum(map(len,s.out))//1024,'KB')
def head_ps(fl,first,cam,yaw,pitch,s):
    a16=lambda a:struct.pack('<H',int(round(a*65536/360))&65535); o=b'\x11'+struct.pack('<H',fl)+(b'\4' if first else b'')+pos(cam)+(b'\x40' if first else b'')+a16(pitch)+a16(yaw)+a16(0)+bytes((MI['gun'] if s.gun else 0,))+bytes((s.gf,0,0,0,0,0,0))+(bytes((90,)) if first else b'')
    return o+(struct.pack('<Ih',1<<13,1) if first and s.show else struct.pack('<I',0))
rnd=random.Random(11); sd=lambda a:sin(radians(a)); cd=lambda a:cos(radians(a)); MAPS=dict(MAPS_)
def aim(a,b): d=b-a; return degrees(atan2(d[1],d[0])),-degrees(atan2(d[2],hypot(d[0],d[1])))
def shots(R,ls,targets,wall):
    """moves what flies and lets it hit"""
    for q in list(ls):
        n=q.p+q.v; hit=wall(q.p,n); q.life-=1
        for e in targets:
            if e is not q.by and not e.hot and abs(e.p[0]-n[0])<34 and abs(e.p[1]-n[1])<34 and abs(e.p[2]+q.high-n[2])<44: e.hot=14; hit=n; break
        if hit is not None or q.life<0: R.te(7,hit if hit is not None else n,False) if q.m=='rocket' else R.te(2,hit if hit is not None else n); ls.remove(q); R.things.remove(q)
        else: q.p=n
def fire(R,ls,by,p,v,kind,life,high=0): q=R.add(kind,p,skin=0,fx=0x10 if kind=='rocket' else 0x40 if kind=='bolt' else 0); q.yaw,q.pitch=aim(np.zeros(3),np.array(v,float)); q.v=np.array(v,float); q.by=by; q.life=life; q.high=high; ls.append(q); return q
# FLIGHT
R=Run('flight',MAPS['flight'],0); fl=[]; ls=[]
for i in range(44): q=R.add('saucer' if i%3==0 else 'ship',(0,0,0),skin=i%2); q.a=rnd.uniform(0,360); q.r=rnd.uniform(200,560); q.w=rnd.choice((-1,1))*rnd.uniform(3,6); q.c=(rnd.uniform(-300,2500),rnd.uniform(-420,420),rnd.uniform(130,330)); fl.append(q)
R.snd(0,v=170)
for k in range(NS):
    st=k*6; ox=LX+300+st*6.1; oy=LY+LS*(LH-1)/2+sd(st*.55)*330; oz=max(at(ox+120,oy)+190+60*sd(st*.9),at(ox,oy)+100)
    for q in fl:
        if q.hot:
            q.hot-=1; q.yaw+=40; q.p=q.p-np.array([0,0,9])
            if q.hot<1: R.te(7,q.p,False); q.r=rnd.uniform(200,560); q.c=(ox+rnd.uniform(500,1500),rnd.uniform(-420,420),rnd.uniform(130,330)); q.old=None
        if not q.hot:
            q.a+=q.w; p=np.array([q.c[0]+cd(q.a)*q.r,q.c[1]+sd(q.a)*q.r*.7,0]); x=min(max(p[0],LX+20),-LX-20); y=min(max(p[1],LY+20),-LY-20); p=np.array([x,y,max(q.c[2]+40*sd(q.a*3),at(x,y)+50)]); q.p=p; q.yaw=q.a+(90 if q.w>0 else -90); q.f=k%4 if q.m=='saucer' else 0
            if q.old is None: q.old=p.copy()
            if rnd.random()<.09 and len(ls)<14: a=radians(q.yaw); fire(R,ls,q,p,(cos(a)*95,sin(a)*95,-9),'rocket',18); R.snd(1,p,150)
    shots(R,ls,fl,lambda a,b: b if not(LX+8<b[0]<-LX-8 and LY+8<b[1]<-LY-8) or b[2]<max(24,at(b[0],b[1])) else None)
    R.step((ox,oy,oz),cd(st*.55)*28,14+5*sd(st*.8))
R.save()
# RACE
R=Run('race',MAPS['race'],1); P=np.array([X[i][5] for i in range(N+1)],float); cars=[]; R.snd(0,v=170)
def road(s,off):
    s=min(max(s,0),N-1.001); i=int(s); f=s-i; p=P[i]+(P[i+1]-P[i])*f; j=min(i+1,N-1); d=(P[i+1]-P[i])*(1-f)+(P[j+1]-P[j])*f; h=atan2(d[1],d[0]); g=hypot(d[0],d[1]); return p+np.array([-sin(h)*off,cos(h)*off,0]),degrees(h),-degrees(atan2(d[2],g))
for i in range(26): q=R.add('car',(0,0,0),skin=i%4); q.s=1.6+i*.62; q.v=.36+.02*(i%5); q.o=((i*97)%300)-150; q.k=i; cars.append(q)
cam=0; cz=None
for k in range(NS):
    cam=.2+k*.40
    for q in cars:
        q.s+=q.v*(1+.12*sd(k*7+q.k*50)); off=q.o+30*sd(k*4+q.k*80)
        if q.s<cam+.5: off=off*.3+(120 if q.o>0 else -120)
        if q.s>N-2: q.s=cam+2.5; q.old=None
        p,h,t=road(q.s,off); q.p=p+np.array([0,0,1]); q.yaw=h+4*cd(k*4+q.k*80); q.pitch=t
        if q.old is None: q.old=q.p.copy()
        if (k+q.k)%5==0: R.te(9,p+np.array([-28*cd(h),-28*sd(h),6]))
    p,h,t=road(cam,60*sd(k*3)); R.step(p+np.array([0,0,62]),h+6*sd(k*4.4),t+9)
R.save()
# CROWD
R=Run('crowd',MAPS['crowd'],2); W_=[]; ls=[]; R.snd(0,v=170)
for i in range(92): a=rnd.uniform(0,360); r=rnd.uniform(260,940); q=R.add('beast' if i%4==3 else 'walker',(cd(a)*r,sd(a)*r,0),skin=i%4); q.d=rnd.uniform(0,360); q.g=rnd.uniform(0,8); q.w=rnd.randrange(4,40); q.v=rnd.uniform(9,15); W_.append(q)
for k in range(NS):
    st=k*6
    for q in W_:
        if q.hot:
            q.hot-=1; q.f=11+min(4,14-q.hot)
            if q.hot<1: a=rnd.uniform(0,360); q.p=np.array([cd(a)*930,sd(a)*930,0]); q.d=a+180; q.old=None
            else: continue
        r=hypot(q.p[0],q.p[1])
        if r>960: q.d=degrees(atan2(-q.p[1],-q.p[0]))+rnd.uniform(-30,30)
        if r<225: q.d=degrees(atan2(q.p[1],q.p[0]))
        for e in rnd.sample(W_,10):
            if e is not q and not e.hot and abs(e.p[0]-q.p[0])<34 and abs(e.p[1]-q.p[1])<34: q.d+=50
        q.p=q.p+np.array([cd(q.d)*q.v,sd(q.d)*q.v,0]); q.g=(q.g+1.5)%8; q.f=int(q.g); q.w-=1; q.yaw=q.d
        if q.old is None: q.old=q.p.copy()
        if q.w<2: q.f=8+q.w%3
        if q.w<0: q.w=rnd.randrange(14,50); fire(R,ls,q,q.p+np.array([cd(q.d)*30,sd(q.d)*30,38]),(cd(q.d)*60,sd(q.d)*60,0),'rocket' if q.skin==0 else 'bolt',14,30); R.snd(1 if q.skin==0 else 2,q.p,110) if rnd.random()<.4 else None
    shots(R,ls,W_,lambda a,b: b if hypot(b[0],b[1])>1030 or (max(abs(b[0]),abs(b[1]))<200 and b[2]<144-(max(abs(b[0]),abs(b[1]))-32)*.75) else None)
    a=200+st*.42; o=(cd(a)*(620-st*.35),sd(a)*(620-st*.35),80+130*(1-cd(st*.57))*.5); R.step(o,a+180+22*sd(st*.9),6+o[2]*.09)
R.save()
# BATTLE
S=192; n=15; O=-n*S/2; R=Run('battle',MAPS['battle'],3); R.gun=1; B=[]; ls=[]; R.snd(0,v=170); cell=lambda p:(int((p[0]-O)//S),int((p[1]-O)//S)); wp=[np.array([O+(x+.5)*S,O+(y+.5)*S,0]) for x,y in way]
def block(a,b):
    if b[2]<0 or b[2]>170: return b
    for k in range(1,7):
        q=a+(b-a)*k/6; x,y=cell(q)
        if not(0<=x<n and 0<=y<n) or g[y][x]: return a+(b-a)*(k-1)/6
def sees(a,b):
    m=int(np.linalg.norm(b-a)//48)+1
    for k in range(1,m):
        x,y=cell(a+(b-a)*k/m)
        if g[y][x]: return False
    return True
for i,(x,y) in enumerate(bots): q=R.add('robot' if i%3<2 else 'walker',(x,y,0),skin=i%4 if i%3==2 else 0); q.h=q.p.copy(); q.a=rnd.uniform(0,360); q.g=rnd.uniform(0,8); q.w=rnd.randrange(3,14); B.append(q)
def wayat(s): s=min(max(s,0),len(wp)-2.01); i=int(s); return wp[i]+(wp[i+1]-wp[i])*(s-i)
yaw=90
for k in range(NS):
    s=k*(len(wp)-2.2)/NS; o=wayat(s); d=wayat(s+1.1)-o; yaw+=wrap(degrees(atan2(d[1],d[0]))-yaw)*(1 if k<1 else .45); eye=o+np.array([0,0,52+2*sd(k*54)]); R.gf=0
    for q in B:
        far=float(np.linalg.norm(q.p-o))
        if q.hot:
            q.hot-=1; q.f=11+min(4,14-q.hot)
            if q.hot<1: R.te(8,q.p+np.array([0,0,30]),False); q.p=q.h.copy(); q.old=None
            continue
        q.p=q.h+np.array([sd(k*6.6+q.a)*34,cd(k*5.4+q.a)*34,0]); q.g=(q.g+.9)%8; q.f=int(q.g)
        if q.old is None: q.old=q.p.copy()
        if far<900:
            v=eye-(q.p+np.array([0,0,42])); q.yaw=degrees(atan2(v[1],v[0]))
            if sees(q.p,o):
                q.w-=1
                if q.w<2: q.f=8+q.w%3
                if q.w<0: q.w=rnd.randrange(5,14); v=v/np.linalg.norm(v)*85; fire(R,ls,q,q.p+np.array([0,0,42])+v*.4,v,'bolt',14,30); R.snd(2,q.p,150)
    if k%3==0: a=radians(yaw); v=np.array([cos(a),sin(a),0])*130; r=np.array([sin(a),-cos(a),0]); q=fire(R,ls,None,eye+v*.25+r*7-np.array([0,0,8]),v,'rocket' if k%2 else 'bolt',12,30); R.gf=1; R.snd(1,eye,110)
    shots(R,ls,B,block)
    allt=[t for t in R.things if t.m!='sign']; R.things=[t for t in R.things if t.m=='sign' or np.linalg.norm(t.p-o)<200 or sees(t.p,o) or np.linalg.norm(t.p-o)<420]; R.step(eye,yaw,3*sd(k*12)); [setattr(t,'old',t.p.copy()) for t in allt]; R.things=allt
R.save()
# TITLE: a dark room with some of the models
R=Run('title',MAPS['title']); Tt=[R.add(q,(330,y,2),a) for q,a,y in(('walker',200,190),('beast',150,70),('car',215,-60),('robot',165,-190))]
for k in range(41): 
    for t in Tt: t.f=int(k*1.2)%8 if t.m!='car' else 0
    R.step((30,0,172),0,0)
R.save()
put('default.cfg','unbindall\nbind ESCAPE togglemenu\nalias d1 "map t.dm2+f.dm2+r.dm2+c.dm2+b.dm2+x.pcx"\nset sw_maxsurfs 16000\nset sw_maxedges 64000\nset r_maxsurfs 16000\nset crosshair 0\nset viewsize 100\nset scr_centertime 2.6\nset cl_gun 1\nset hand 0\nset sw_surfcacheoverride 16777216\nset scr_conspeed 100\nset con_notifytime 0\n'.encode())
