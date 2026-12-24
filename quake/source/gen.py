"""gen.py WORKDIR : makes everything for id1/pak0.pak of the Quake engine benchmark except the compiled maps and program"""
import sys,os,struct,random
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here if os.path.exists(here+'/art.py') else here+'/../common')
from art import *; import art, tune as tu
W=sys.argv[1]; [os.makedirs(W+'/'+d,exist_ok=True) for d in('maps','progs','sound','gfx')]; rnd=random.Random(5)
def put(n,b): open(W+'/'+n,'wb').write(bytes(b))
# ---- colours: rows moved so that blood is red and fire is fire in the engine's own particles
order=[0,14,13,15,1,3,2,9,4,5,6,7,10,8,2,11]; Q=art.PAL.reshape(16,16,3)[order].copy()
Q[4]=Q[4]; Q[12]=art.PAL.reshape(16,16,3)[9]; Q[15]=np.stack([(255*min(1,k/7),max(0,k-4)/11*250,max(0,k-9)/6*225) for k in range(16)]); Q=Q.reshape(256,3).round(); FULL=set(range(240,256)); ix=lambda a,d=0: index(a,Q,(255,),d)
put('gfx/palette.lmp',np.clip(Q,0,255).astype(np.uint8).tobytes())
cm=b''
for r in range(64):
    k=(63-r)/31.5 if r else 2.; k=min(k,2.); c=Q*min(k,1.) if k<=1 else Q+(255-Q)*(k-1)*.38; m=index(np.clip(c,0,255),Q,tuple(FULL)); m[240:]=np.arange(240,256); cm+=m.tobytes()
put('gfx/colormap.lmp',cm+bytes((32,)))
# ---- letters and small pictures
con=np.zeros((128,128),np.uint8)
for c in range(256):
    ch=chr(c&127).upper(); a=np.full((8,8,3),-1.); text(a,1,0,ch if ch in L and (c&127)>32 else ' ',(255,206,80) if c>127 else (250,250,250)); y,x=(c>>4)*8,(c&15)*8; b=a[...,0]>=0; con[y:y+8,x:x+8]=np.where(b,ix(np.maximum(a,0)),0)
def qpic(a,mask=None): i=ix(a); i=np.where(mask,i,255) if mask is not None else i; return struct.pack('<ii',i.shape[1],i.shape[0])+i.astype(np.uint8).tobytes()
def label(t,s=2,col=(255,214,80)): a=np.full((9*s,len(t)*6*s+s,3),-1.); text(a,0,0,t,col,s,(60,30,24)); return qpic(np.maximum(a,0),a[...,0]>=0)
def wad2(ls):
    d=b''; e=b''
    for n,t,b in ls: e+=struct.pack('<iiibbh16s',12+len(d),len(b),len(b),t,0,0,n.encode()); d+=b+bytes(-len(b)%4)
    return b'WAD2'+struct.pack('<ii',len(ls),12+len(d))+d+e
none=qpic(np.zeros((8,8,3)),np.zeros((8,8),bool)); dg=lambda c,col=(255,206,80): qpic(np.maximum(DG(c,col),0),DG(c,col)[...,0]>=0)
def DG(c,col): a=np.full((24,24,3),-1.); text(a,5,4,c,col,2,(40,24,20)); return a
bar=surface('metal',64,64,3)*.55; big=lambda w,h:qpic(bar[np.arange(h)%64][:,np.arange(w)%64])
face=pic(moved(walker(0,'gold'),t=(0,0,-38)),24,24,0,1.,foot=22); face=qpic(face[0],face[1]); gfx=[('conchars',0x44,con.tobytes()),('backtile',0x42,big(64,64)),('sbar',0x42,big(320,24)),('ibar',0x42,big(320,24)),('scorebar',0x42,big(320,24)),('disc',0x42,none),('ram',0x42,none),('net',0x42,none),('turtle',0x42,none)]
for i in range(10): gfx+=[('num_%d'%i,0x42,dg(str(i))),('anum_%d'%i,0x42,dg(str(i),(255,90,70)))]
gfx+=[(n,0x42,dg(c)) for n,c in(('num_minus','-'),('anum_minus','-'),('num_colon',':'),('num_slash','/'))]
for g in 'shotgun sshotgun nailgun snailgun rlaunch srlaunch lightng'.split(): gfx+=[(p+g,0x42,none) for p in ['inv_','inv2_']+['inva%d_'%k for k in range(1,6)]]
gfx+=[(n,0x42,none) for n in 'sb_shells sb_nails sb_rocket sb_cells sb_armor1 sb_armor2 sb_armor3 sb_key1 sb_key2 sb_invis sb_invuln sb_suit sb_quad sb_sigil1 sb_sigil2 sb_sigil3 sb_sigil4 sb_wsuit sb_eshld'.split()]
gfx+=[(n,0x42,face) for n in ['face%d'%k for k in range(1,6)]+['face_p%d'%k for k in range(1,6)]+['face_invis','face_invul2','face_inv2','face_quad']]
put('gfx.wad',wad2([(n[:15],t,b) for n,t,b in gfx]))
bg=sky(320,200,3,.98)*.4; put('gfx/conback.lmp',qpic(bg))
for n,t in dict(complete='RESULT',inter='TIME',finale='RESULT',loading='LOADING',p_load='LOAD',p_save='SAVE',p_multi='MULTIPLAYER',p_option='OPTIONS',ttl_main='BENCHMARK',ttl_sgl='SINGLE',ttl_cstm='BUTTONS',ranking='RANKING').items(): put('gfx/%s.lmp'%n,label(t))
put('gfx/qplaque.lmp',qpic(bar[:64][np.arange(144)%64][:,np.arange(32)%64]))
def lines(ts): a=np.full((20*len(ts),240,3),-1.); [text(a,2,20*i+2,t,(255,214,80),2,(60,30,24)) for i,t in enumerate(ts)]; return qpic(np.maximum(a,0),a[...,0]>=0)
put('gfx/mainmenu.lmp',lines(('NEW RUN','MULTIPLAYER','OPTIONS','HELP','QUIT'))); put('gfx/sp_menu.lmp',lines(('NEW RUN','LOAD','SAVE'))); put('gfx/mp_menu.lmp',lines(('JOIN','NEW','SETUP')))
for i in range(6): put('gfx/help%d.lmp'%i,qpic(bg)); q=pic(moved(saucer(i/6),t=(0,0,8)),16,16,0,.28,foot=11); put('gfx/menudot%d.lmp'%(i+1),qpic(q[0],q[1]))
for n in 'bl bm br ml mm mm2 mr tl tm tr'.split(): put('gfx/box_%s.lmp'%n,big(8 if n[1] in'lr' else 16,8))
put('gfx/bigbox.lmp',big(72,72)); put('gfx/menuplyr.lmp',face)
# ---- models: shading is painted on the skin, one strip of light for each colour
def mdl(name,sets,frames,flags=0,s=1.,turn=0,n=6,lift=0):
    """sets: the solids in each skin's colours; frames: list of solids"""
    F=[mesh(moved(m,rot(0,0,turn),(0,0,lift),s),n) for m in frames]; V0,N0,T,_=F[0]; ns=len(frames[0]); sw=(ns*4+3)//4*4; own=[]
    for k,(kd,*_r) in enumerate(frames[0]): own+=[k]*(24 if kd=='b' else n*(max(2,n//2)-1)+2)
    own=np.array(own); l=np.clip(N0@LIGHT*.5+.5,0,1); st=np.stack([own*4+2,np.clip(l*31,0,31).astype(int)],1)
    allv=np.concatenate([f[0] for f in F]); lo=allv.min(0)-.01; hi=allv.max(0)+.01; sc=(hi-lo)/255; b=b''
    for sk in sets:
        c=np.array([p[4] for p in sk]); g=np.array([p[5] for p in sk]); t=np.linspace(0,1,32)[:,None]; a=c[None]*(.38+.85*t[...,None])+(t[...,None]**9)*150*g[None,:,None]; b+=struct.pack('<i',0)+ix(np.clip(a,0,255).repeat(4,1)[:, :sw],0).astype(np.uint8).tobytes()
    b+=b''.join(struct.pack('<iii',0,int(x),int(y)) for x,y in st)+b''.join(struct.pack('<iiii',1,int(q[0]),int(q[2]),int(q[1])) for q in T)
    for i,(V,_n,_t,_c) in enumerate(F):
        q=np.clip(((V-lo)/sc).round(),0,255).astype(np.uint8); e=np.concatenate([q,np.full((len(q),1),5,np.uint8)],1); b+=struct.pack('<i',0)+bytes(q.min(0))+b'\5'+bytes(q.max(0))+b'\5'+struct.pack('16s',b'f%d'%i)+e.tobytes()
    size=6.; r=float(np.linalg.norm(allv,axis=1).max()); h=b'IDPO'+struct.pack('<i3f3ff3f8if',6,*sc,*lo,r,0,0,0,len(sets),sw,32,len(V0),len(T),len(F),0,flags,size); assert len({len(f[0]) for f in F})==1,name; put('progs/'+name+'.mdl',h+b); return len(T)
C4=('red','blue','green','gold')
fr=[(i/8,0,0) for i in range(8)]+[(.1,.6,0),(.1,1,0),(.1,.8,0)]+[(.2,0,(i+1)/5) for i in range(5)]; t={}
wk=lambda p,c,a=0,f=0:walker(p,c,a,f) if a>.3 else (lambda m:m[:14]+[box((0,0,34),(1,1,1),(90,96,110),g=.5)]+m[14:])(walker(p,c,a,f)) # the same parts in every picture: the hidden gun stays inside the body
t['walker']=mdl('walker',[wk(0,c) for c in C4],[wk(p,'red',a,f) for p,a,f in fr]); t['beast']=mdl('beast',[beast(0,c) for c in('violet','green','gold','blue')],[beast(p,'red',a,f) for p,a,f in fr])
t['robot']=mdl('robot',[robot()]*4,[moved(robot(p,1. if a else 0.),rot(0,-f*1.5,0),(0,0,8*f)) for p,a,f in fr],n=8)
t['ship']=mdl('ship',[ship('blue'),ship('red')],[ship('blue',1)],s=1.3,n=8); t['saucer']=mdl('saucer',[saucer(0,'violet'),saucer(0,'green')],[saucer(i/8) for i in range(4)],s=1.2,n=8); t['car']=mdl('car',[car(c) for c in('red','gold','blue','violet')],[car('red')]*4,s=1.35,n=10)
t['tree']=mdl('tree',[tree(0)],[tree(0)],s=1.7,lift=-9); t['lamp']=mdl('lamp',[lamp()],[lamp()],s=1.8,lift=-5); t['crystal']=mdl('crystal',[crystal()],[crystal()],s=1.6,lift=-9)
t['orb']=mdl('orb',[[egg((0,0,0),(5,5,5),(120,220,255),g=1.),egg((0,0,0),(9,2,2),(255,255,255)),egg((0,0,0),(2,9,2),(255,255,255))]],[[egg((0,0,0),(5,5,5),(120,220,255),g=1.),egg((0,0,0),(9,2,2),(255,255,255)),egg((0,0,0),(2,9,2),(255,255,255))]]); r=[limb((-9,0,0),(9,0,0),2.6,(210,214,224)),egg((-12,0,0),(6,2.6,2.6),(255,180,60)),box((-7,0,0),(3,6,.5),(210,60,50)),box((-7,0,0),(3,.5,6),(210,60,50))]; t['rocket']=mdl('rocket',[r],[r])
gun=lambda f=0:[box((14,-6,-9),(14,2.6,2.6),(130,138,154),g=.7),box((30,-6,-8),(8,1.6,1.6),(84,90,106),g=.6),box((29,-6,-6.2),(5,.4,.4),(200,120,40),g=.2),egg((38,-6,-8),(1+f,1.8+f*2,1.8+f*2),(120,210,255)),box((8,-6,-14),(3,2,5),(70,74,88))]
mdl('player',[[box((0,0,0),(1,1,1),(90,96,110))]],[[box((0,0,0),(1,1,1),(90,96,110))]]) # the engine asks for a file of this name
t['gun']=mdl('gun',[gun()],[gun(),gun(1)]); print('triangles',t)
# ---- sounds
def wav(n,s,loop=False,rate=11025): d=((np.clip(s,-1,1)*.85+1)*127.5).astype(np.uint8).tobytes(); d+=b'\x80'*(len(d)&1); c=b'fmt '+struct.pack('<IHHIIHH',16,1,1,rate,rate,1,8); c+=b'cue '+struct.pack('<II4sIIII',28,1,b'data'[:4],0,0,0,0)[:0]+b'' if 0 else b''; c+=b'cue '+struct.pack('<IIIIIIII',28,1,1,0,0x61746164,0,0,0) if loop else b''; c+=b'data'+struct.pack('<I',len(d))+d; put('sound/'+n+'.wav',b'RIFF'+struct.pack('<I',4+len(c))+b'WAVE'+c)
wav('tune',tu.wave(tu.tune(1,12),11025,138),True); [os.makedirs(W+'/sound/'+d,exist_ok=True) for d in('wizard','hknight','weapons','misc','ambience')]
for n in 'shot zap boom hit'.split(): wav(n,tu.sound(n))
for n,k in {'weapons/r_exp3':'boom','weapons/tink1':'step','weapons/ric1':'step','weapons/ric2':'step','weapons/ric3':'step','wizard/hit':'hit','hknight/hit':'hit','misc/menu1':'click','misc/menu2':'click','misc/menu3':'click','misc/talk':'click','ambience/water1':'step','ambience/wind2':'step'}.items(): wav(n,tu.sound(k)*.7)
# ---- walls
def mip(n,a,liquid=False):
    h,w=a.shape[:2]; o=struct.pack('<16sIIIIII',n.encode(),w,h,40,40+w*h,40+w*h*5//4,40+w*h*21//16); d=b''
    for k in range(4): q=a.reshape(h>>k,1<<k,w>>k,1<<k,3).mean((1,3)); d+=ix(q,6 if k<2 else 0).astype(np.uint8).tobytes()
    return (n,0x44,o+d)
tex=[mip(n,surface(n,128,128,3)) for n in 'brick stone rock tech metal wood marble slab grass dirt snow road roof crate sand'.split()]; tex+=[mip('*water',surface('water')),mip('*lava',surface('lava')),mip('kerb',surface('kerb',64,64))]
y,x=np.mgrid[0:128,0:128]; back=mix((58,104,190),(120,170,226),noise(128,128,64,4,3)); front=noise(128,128,64,9,5); sk=np.zeros((128,256),np.uint8); sk[:,128:]=ix(back,10); f=ix(mix((190,206,226),(250,250,250),np.clip(front*2-.8,0,1)),10); sk[:,:128]=np.where(front+noise(128,128,4,3,1)*.12>.58,np.where(f==0,1,f),0)
d=sk.tobytes(); o=struct.pack('<16sIIIIII',b'sky1',256,128,40,40+32768,40+32768*5//4,40+32768*21//16)+d+sk[::2,::2].tobytes()+sk[::4,::4].tobytes()+sk[::8,::8].tobytes(); tex.append(('sky1',0x44,o)); c=surface('metal',64,64,2); yy,xx=np.mgrid[0:64,0:64]; c[(abs(xx-32)<20)&(abs(yy-32)<20)]=(255,250,215); tex.append(mip('lit',c)); g=np.zeros((64,64,3)); g[:]=(18,24,44); tex.append(mip('dark',g))
put('bench.wad',wad2(tex))
# ---- maps
class Map:
    def __init__(s,sun=0,extra='',low=14): s.b=[]; s.e=[]; s.head='"classname" "worldspawn"\n"wad" "bench.wad"\n"_sunlight" "%d"\n"_sun_mangle" "35 -52 0"\n"_sunlight2" "%d"\n"light" "%d"\n%s'%(sun,sun//2,low,extra)
    def solid(s,fs):
        """fs: (corners against the clock seen from outside, picture)"""
        o='{\n'
        for p,t in fs: 
            t,sc=t if isinstance(t,tuple) else (t,1.); a,b,c=p[2],p[1],p[0]; o+='( %g %g %g ) ( %g %g %g ) ( %g %g %g ) %s 0 0 0 %g %g\n'%(*a,*b,*c,t,sc,sc)
        s.b.append(o+'}\n')
    def box(s,x0,y0,z0,x1,y1,z1,t,top=None,bot=None):
        top=top or t; bot=bot or t; A,B,C,D=(x0,y0),(x1,y0),(x1,y1),(x0,y1); s.solid([([(*A,z1),(*B,z1),(*C,z1)],top),([(*C,z0),(*B,z0),(*A,z0)],bot)]+[([(*p,z0),(*q,z0),(*q,z1)],t) for p,q in((A,B),(B,C),(C,D),(D,A))])
    def prism(s,P,z0,t,side='rock'):
        """three corners of a slope, down to z0"""
        a,b,c=P
        if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])<0: b,c=c,b
        s.solid([([a,b,c],t),([(*c[:2],z0),(*b[:2],z0),(*a[:2],z0)],side)]+[([(*p[:2],z0),(*q[:2],z0),q],side) for p,q in((a,b),(b,c),(c,a))])
    def ent(s,**k): s.e.append('{\n'+''.join('"%s" "%s"\n'%(a,b) for a,b in k.items())+'}\n')
    def light(s,x,y,z,v=300,style=0,col=None): k=dict(classname='light',origin='%d %d %d'%(x,y,z),light=v); k.update({'style':style} if style else {}); s.ent(**k)
    def static(s,m,x,y,z,a=0): s.ent(classname='static_thing',netname='progs/%s.mdl'%m,origin='%d %d %d'%(x,y,z),angle=a)
    def sky(s,x0,y0,z0,x1,y1,z1,floor='dirt'):
        w=16; s.box(x0-w,y0-w,z1,x1+w,y1+w,z1+w,'sky1'); s.box(x0-w,y0-w,z0-w,x1+w,y1+w,z0,floor)
        for q in((x0-w,y0-w,x0,y1+w),(x1,y0-w,x1+w,y1+w),(x0,y0-w,x1,y0),(x0,y1,x1,y1+w)): s.box(q[0],q[1],z0,q[2],q[3],z1,'sky1')
    def save(s,n): s.ent(classname='info_player_start',origin='0 0 40'); open(W+'/maps/%s.map'%n,'w').write('{\n'+s.head+''.join(s.b)+'}\n'+''.join(s.e))
qc=[]
# FLIGHT
LW,LH,LS=33,17,176; LX,LY=-LS*(LW-1)//2,-LS*(LH-1)//2; n=noise(LW,LH,8,21,3); n2=noise(LW,LH,4,5,2); H=np.zeros((LH,LW)); m=Map(230)
for j in range(LH):
    for i in range(LW): H[j,i]=round(max(-1,(n[j,i]*1.5-.5)*560+(n2[j,i]-.5)*90)+max(0,abs(j-8)-5)**2*22)//4*4
def slope(m,tri,z0):
    a,b,c=[np.array(p,float) for p in tri]; q=np.cross(b-a,c-a); st=abs(q[2])/np.linalg.norm(q); z=(a[2]+b[2]+c[2])/3; m.prism(tri,z0,('snow' if z>330 else 'rock' if st<.72 else 'sand' if z<46 else 'grass' if (n2[int((a[1]-LY)//LS)%LH,int((a[0]-LX)//LS)%LW]>.42) else 'dirt',1.5))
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
m.save('flight'); qc+=['#define LW %d\n#define LH %d\n#define LS %d\n#define LX (%d)\n#define LY (%d)'%(LW,LH,LS,LX,LY),'float land[%d]={%s};'%(LW*LH,','.join('%d'%max(24,v) for v in H.ravel()))]
# RACE
m=Map(230); N=58; Lr=104; a=0; x=y=0; C=[]
for i in range(N+1): C.append((x,y,a)); a=.75*sin(i*.17)+.35*sin(i*.41); x+=Lr*cos(a); y+=Lr*sin(a)
mx,my=(min(c[0] for c in C)+max(c[0] for c in C))/2,(min(c[1] for c in C)+max(c[1] for c in C))/2; C=[(c[0]-mx,c[1]-my,c[2]) for c in C]; off=[-780,-460,-250,-206,-190,0,190,206,250,460,780]; g=noise(N+1,11,6,8,3); hill=[60*sin(i*.21)+34*sin(i*.5+1)+110 for i in range(N+1)]
up=[0,0,6,2,0,0,0,2,6,0,0]; X=[[(round(c[0]-o*sin(c[2])),round(c[1]+o*cos(c[2])),round(hill[i]+up[k]+(0 if 2<=k<=8 else (20+90*g[k,i]) if k in(1,9) else 150+330*g[k,i]))) for k,o in enumerate(off)] for i,c in enumerate(C)]
xs=[p[0] for r in X for p in r]; ys=[p[1] for r in X for p in r]; m.sky(min(xs)-64,min(ys)-64,-64,max(xs)+64,max(ys)+64,1300)
for i in range(N):
    for k in range(10):
        p=[X[i][k],X[i+1][k],X[i+1][k+1],X[i][k+1]]; s=min(k,9-k); t=('rock' if s==0 else 'grass' if s==1 else 'grass' if s==2 else 'kerb' if s==3 else 'road'); 
        for tri in((p[0],p[1],p[2]),(p[0],p[2],p[3])): m.prism(tri,-60,(t,1.5 if s<3 else 1.),'stone')
    cx,cy,ca=C[i]
    for s in(-1,1):
        if rnd.random()<.85: o=s*rnd.uniform(300,420); f=(abs(o)-250)/210; kk=1 if s<0 else 9; z=hill[i]+6+f*(X[i][kk][2]-hill[i]-6); m.static('lamp' if i%4==0 else 'tree',cx-o*sin(ca),cy+o*cos(ca),z+10,rnd.random()*360)
    if i%9==5:
        for s in(-1,1): m.box(cx-240*s*sin(ca)-16,cy+240*s*cos(ca)-16,-60,cx-240*s*sin(ca)+16,cy+240*s*cos(ca)+16,hill[i]+230,'metal')
m.save('race'); qc+=['#define RN %d'%(N+1),'vector road[%d]={%s};'%(N+1,','.join("'%d %d %d'"%X[i][5] for i in range(N+1)))]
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
m.save('battle'); qc+=['#define WN %d\n#define BN %d\n#define WSPEED %.5f'%(len(way),len(bots),(len(way)-2.2)/630),'vector way[%d]={%s};'%(len(way),','.join("'%d %d 0'"%(O+(x+.5)*S,O+(y+.5)*S) for x,y in way)),'vector bots[%d]={%s};'%(len(bots),','.join("'%d %d 0'"%b for b in bots))]
# TITLE and RESULT: a dark room with some of the models
for nme in('title','result'):
    m=Map(0,low=30); m.box(-64,-256,-16,512,256,0,'slab'); m.box(-64,-256,200,512,256,216,'dark'); m.box(-80,-256,-16,-64,256,216,'dark'); m.box(512,-256,-16,528,256,216,'dark'); m.box(-64,-272,-16,512,-256,216,'dark'); m.box(-64,256,-16,512,272,216,'dark'); m.light(120,150,120,280); m.light(120,-150,120,280); m.light(230,0,150,240)
    if nme=='title':
        for k,(q,a) in enumerate((('walker',200),('beast',150),('car',215),('robot',165))): m.static(q,250 if q!='car' else 260,(150,64,-50,-165)[k],2,a)
    m.save(nme)
def say(ls,k):
    o=''
    for l in ls:
        if isinstance(l,tuple): o+='wh(ha);wh(hb);'; continue
        o+=''.join('w(%d);'%(ord(c)+(128 if l[:1]=='~' and c>' ' else 0)) for c in l.lstrip('~'))
    return 'void() %s={%s w(0);};'%(k,o)
qc+=['#define SHOW \'0 0 62\'\n#define SHOWYAW 0','void(float n) w={WriteByte(1,n);}; void(float v) wd={ if (v<10) w(48+v); else w(55+v); }; void(float v) wh={ local float d; d=floor(v/4096); wd(d); v=v-d*4096; d=floor(v/256); wd(d); v=v-d*256; d=floor(v/16); wd(d); wd(v-d*16); };']
EXP=open(here+'/expected.txt').read().split() if os.path.exists(here+'/expected.txt') else ['0','0']
qc+=[say(['~QUAKE ENGINE BENCHMARK\n\n','FOUR SCENES OF ABOUT 10 SECONDS.\n\nIT PLAYS BY ITSELF, NOTHING TO PRESS.\n\n','~TAKE THE TIME WITH A WATCH FROM THE\n\n','~FIRST SCENE (FLIGHT) TO THE RESULTS.\n\n','VERSION 1\n\n\n\n\n'],'p_title'),say(['~QUAKE ENGINE BENCHMARK, VERSION 1\n\n','AT FULL SPEED THE FOUR SCENES\n\nLAST 42.0 SECONDS.\n\n','~YOUR SPEED IN PER CENT =\n\n','~4200 / YOUR SECONDS BY WATCH.\n\n','SAME RUN CHECK ',(1,)],'p_res0'),]
qc[-1]=qc[-1].replace(' w(0);};',' if (ha==%s) if (hb==%s) { %s w(0); return; } %s w(0);};'%(EXP[0],EXP[1],''.join('w(%d);'%(ord(c)+(128 if c>' ' else 0)) for c in '\n\nAS IT SHOULD BE'),''.join('w(%d);'%ord(c) for c in '\n\nNOT AS IT SHOULD BE')))
qc[-1]=qc[-1].replace('p_res0','p_result'); qc+=['#define PAGETEXT if (scene) p_result(); else p_title();']
open(W+'/paths.qc','w').write('\n'.join(qc)+'\n')
open(W+'/quake.rc','w').write('exec default.cfg\nexec config.cfg\nexec bench.cfg\nmap title\n'); open(W+'/default.cfg','w').write('bind ESCAPE togglemenu\nbind ~ toggleconsole\n'); open(W+'/bench.cfg','w').write('viewsize 120\ncrosshair 0\nlookspring 0\ncl_bob 0\nv_idlescale 0\nscr_conspeed 10000\nscr_centertime 2\nskill 1\ndeathmatch 0\ncoop 0\nr_maxsurfs 16000\nr_maxedges 64000\n+left\n+lookdown\n')
