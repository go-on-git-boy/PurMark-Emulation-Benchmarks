"""gen.py OUT.wad [DEMO.lmp] [WAY.txt]: makes the whole game file of the Doom benchmark"""
import sys,os,struct,subprocess,tempfile
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../common')) if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'art.py')) else None
from art import *; from art import PAL; import tune as tu, map as mp
VERSION=2; EXPECT=(0,0,0,0)
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'expected.txt')): EXPECT=tuple(map(int,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'expected.txt')).read().split()))
L_=[]; SEEN={}
def lump(n,d=b''): L_.append((n.upper(),bytes(d)))
CL=0 # see-through colour is not needed: pictures are made of columns
def patch(ix,mask,lo=0,to=0):
    h,w=ix.shape; cols=[]
    for x in range(w):
        c=b''; y=0
        while y<h:
            if not mask[y,x]: y+=1; continue
            e=y
            while e<h and mask[e,x] and e-y<128: e+=1
            c+=bytes((y,e-y,0))+ix[y:e,x].tobytes()+b'\0'; y=e
        cols.append(c+b'\xff')
    p=8+4*w; o=[]; d=b''; seen={}
    for c in cols:
        if c not in seen: seen[c]=p+len(d); d+=c
        o.append(seen[c])
    return struct.pack('<hhhh',w,h,lo,to)+struct.pack('<%dI'%w,*o)+d
def spr(m,yaw,w,h,s=1.,below=4,pitch=0,light=True):
    a,z=pic(m,w,h,yaw,s,foot=h-below,pitch=pitch,light=light); ys,xs=np.where(z)
    if len(ys)==0: return patch(np.zeros((1,1),np.uint8),np.zeros((1,1),bool))
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; return patch(index(a[y0:y1,x0:x1]),z[y0:y1,x0:x1],w//2-x0,h-below-y0)
def label(t,col=(255,214,80),s=2,shade=(40,24,20),up=0):
    w=len(t)*6*s+s; a=np.zeros((9*s+up,w,3)); a[:]=-1; text(a,0,up,t,col,s,shade); z=a[...,0]>=0; return patch(index(np.maximum(a,0)),z)
def flat(n,c): lump(n,index(c,dither=9).tobytes())
# ---- colours
lump('PLAYPAL',b''.join(np.clip(PAL*(1-t)+np.array(c)*t,0,255).round().astype(np.uint8).tobytes() for t,c in [(0,(0,0,0))]+[(k/9*.35,(255,40,20)) for k in range(1,9)]+[(k*.05,(250,220,120)) for k in range(1,5)]+[(.12,(60,255,60))]))
lump('COLORMAP',b''.join(index(PAL*((32-k)/32)+np.array((10,12,20))*(k/32)*.4).tobytes() for k in range(32))+index(255-PAL.mean(1,keepdims=True).repeat(3,1)).tobytes()+bytes(256))
# ---- level
lumps,kinds=mp.build(); names=['THINGS','LINEDEFS','SIDEDEFS','VERTEXES','SEGS','SSECTORS','NODES','SECTORS','REJECT','BLOCKMAP']
def wad(ls,f):
    d=b''; e=b''; at={}
    for n,b in ls:
        if b not in at: at[b]=12+len(d); d+=b+bytes(-len(b)%4)
        e+=struct.pack('<II8s',at[b] if b else 0,len(b),n.encode())
    open(f,'wb').write(b'IWAD'+struct.pack('<II',len(ls),12+len(d))+d+e)
def nodes(ls):
    t=tempfile.mkdtemp(); wad([('E1M1',b'')]+[(n,ls.get(n,b'')) for n in names],t+'/a.wad'); subprocess.run(['zdbsp','-t','-R','-o',t+'/b.wad',t+'/a.wad'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); b=open(t+'/b.wad','rb').read(); n,o=struct.unpack('<II',b[4:12]); r={}
    for i in range(n): p,l,m=struct.unpack('<II8s',b[o+i*16:o+i*16+16]); r[m.rstrip(b'\0').decode()]=b[p:p+l]
    return r
def reject(d):
    # places that can't see each other: the four parts of the level
    s=np.frombuffer(d['SECTORS'],np.uint8).reshape(-1,26); n=len(s); sd=np.frombuffer(d['SIDEDEFS'],np.uint8).reshape(-1,30); ld=np.frombuffer(d['LINEDEFS'],'<i2').reshape(-1,7); vx=np.frombuffer(d['VERTEXES'],'<i2').reshape(-1,2); part=np.zeros(n,int)
    for q in ld:
        x,y=vx[q[0]]; k=0 if y>=5990 and x<-6000 else 2 if x<-6000 else 3 if y<-5000 else 1
        for z in q[5:7]:
            if z>=0: part[int(sd[z,28])+int(sd[z,29])*256]=k
    b=np.packbits((part[:,None]!=part[None,:]).ravel(),bitorder='little'); return b.tobytes()
R1=nodes(lumps); R1['REJECT']=reject(R1); lump('E1M1')
for n in names: lump(n,R1[n])
# the engine wants nine levels in the file: eight tiny rooms that are never visited
tiny=lambda:{'THINGS':struct.pack('<hhhhh',128,128,0,1,7),'VERTEXES':struct.pack('<8h',0,0,0,256,256,256,256,0),'LINEDEFS':b''.join(struct.pack('<hhhhhhh',i,(i+1)%4,1,0,0,i,-1) for i in range(4)),'SIDEDEFS':struct.pack('<hh8s8s8sh',0,0,b'-',b'-',b'STONE',0)*4,'SECTORS':struct.pack('<hh8s8shhh',0,128,b'SLAB',b'SLAB',160,0,0)}
R2=nodes(tiny())
for k in range(2,10):
    lump('E1M%d'%k)
    for n in names: lump(n,R2[n])
# ---- walls
WALL={'ROCK':'rock','STONE':'stone','BRICK':'brick','TECH':'tech','METAL':'metal','WOOD':'wood','MARBLE':'marble'}; pn=[]; tex=[]
def wall(name,w,h,parts):
    tex.append((name,w,h,[(x,y,pn.index(p)) for x,y,p in parts]))
pics={}
for n,k in WALL.items(): pics['W'+n]=index(surface(k,128,128,3),dither=9); pn.append('W'+n)
S_=sky(256,128,3); pics['WSKY']=index(S_,dither=12); pn.append('WSKY'); pics['WNONE']=index(surface('stone',64,64)); pn.append('WNONE')
wall('AASTART',64,64,[(0,0,'WNONE')])
for n in WALL: wall(n,128,128,[(0,0,'W'+n)])
wall('SKY1',256,128,[(0,0,'WSKY')])
lump('PNAMES',struct.pack('<I',len(pn))+b''.join(struct.pack('8s',p.encode()) for p in pn))
d=[struct.pack('<8sIhhIh',n.encode(),0,w,h,0,len(q))+b''.join(struct.pack('<hhhhh',x,y,i,1,0) for x,y,i in q) for n,w,h,q in tex]; o=4+4*len(d); tb=b''
for t in d: tb+=struct.pack('<I',o); o+=len(t)
lump('TEXTURE1',struct.pack('<I',len(d))+tb+b''.join(d))
lump('P_START')
for p in pn: lump(p,patch(pics[p],np.ones(pics[p].shape,bool)))
lump('P_END'); lump('F_START')
flat('F_SKY1',np.full((64,64,3),(90,130,200.)))
for n,k,s in(('SLAB','slab',1),('GRASS','grass',1),('DIRT','dirt',1),('SNOW','snow',1),('ROAD','road',1),('METALF','metal',4),('WOODF','wood',2),('ROOF','roof',2)): flat(n,surface(k,64,64,s))
r=surface('road',64,64,1); flat('LINEW',r*.3+175); g=surface('kerb',64,64,1); flat('KERBR',np.full((64,64,3),(214,54,46.))*(.85+.3*noise(64,64,8,2))[...,None]); flat('KERBW',np.full((64,64,3),(236,236,232.))*(.8+.25*noise(64,64,8,3))[...,None])
c=surface('metal',64,64,2); y,x=np.mgrid[0:64,0:64]; c[(abs(x-32)<14)&(abs(y-32)<14)]=(255,250,210); flat('TECHC',c)
for k in range(4):
    for n,s in(('FWATER','water'),('LAVA','lava')):
        a=surface(s,64,64,3); b=np.roll(surface(s,64,64,8),(k*16,k*16),(0,1)); q=np.roll(a,(-k*16,0),(0,1)); flat(n+str(k+1),q*.5+b*.5 if s=='water' else np.maximum(q,b))
lump('F_END')
# ---- figures, eight sides each
lump('S_START'); AZ='ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]'
def eight(name,fr,m,w,h,s=1.,below=4):
    for r in range(8): lump('%s%s%d'%(name,AZ[fr],r+1),spr(m,-r*pi/4,w,h,s,below))
def one(name,fr,data): lump('%s%s0'%(name,AZ[fr]),data)
def figure(name,make,walk,fight,pain,die,gibs,size,s=1.,stand=None,below=4):
    for i in range(walk): eight(name,i,make(i/walk,0,0),*size,s,below)
    for i,f in enumerate(fight): eight(name,f,make(.12,(.5,1.,.7)[i%3],0),*size,s,below)
    eight(name,pain,make(.3,.2,.12),*size,s,below); n=len(die)
    for i,f in enumerate(die): one(name,f,spr(make(.2,0,(i+1)/n),-.7,size[0]+30,size[1],s,below))
    for i,f in enumerate(gibs): one(name,f,burst(i,len(gibs)))
def burst(i,n):
    q=R(i+3); w=72; a=np.zeros((w,w,3)); z=np.zeros((w,w),bool); y,x=np.mgrid[0:w,0:w]; t=(i+1)/n
    for k in range(26):
        ang=(k*2.4)%pi; d=(10+22*q.rand())*t**.6; cx=36+cos(ang)*d; cy=min(66,66-20-sin(ang)*d*.9+38*t*t); r=2+3*q.rand(); m=(x-cx)**2+(y-cy)**2<r*r; a[m]=[(200,206,220),(240,170,60),(120,126,140)][k%3]; z|=m
    return patch(index(a),z,36,68)
W=lambda col:(lambda p,a,f:walker(p,col,a,f)); B=lambda col:(lambda p,a,f:beast(p,col,a,f)); RB=lambda p,a,f:moved(robot(p,a),rot(0,-f*1.5,0),(0,0,8*f))
figure('POSS',W('red'),4,[4,5],6,[7,8,9,10,11],range(12,21),(64,72)); figure('SPOS',RB,4,[4,5],6,[7,8,9,10,11],range(12,21),(76,84),.95)
figure('TROO',W('green'),4,[4,5,6],7,[8,9,10,11,12],range(13,21),(64,72)); figure('SARG',B('violet'),4,[4,5,6],7,[8,9,10,11,12,13],[],(80,62))
figure('BOSS',W('blue'),4,[4,5,6],7,[8,9,10,11,12,13,14],[],(72,80),1.12)
sh=lambda p,a,f:moved(ship('blue',a),rot(f*2.5,.0,0),(0,0,32-22*f)); sc=lambda p,a,f:moved(saucer(p),rot(f*.7,0,0),(0,0,28-20*f))
for i,(a,f) in enumerate([(0,0),(.4,0),(.7,0),(1,0),(.3,.08),(.3,.12)]): eight('HEAD',i,sc(i/6,a,f),84,66,1.25)
for i in range(6): one('HEAD',6+i,spr(sc(i/6,0,(i+1)/6),-.5,84,66,1.25))
for i,a in enumerate((.2,.8,1.,.6,.3)): eight('SKUL',i,moved(ship('red' if i<4 else 'gold',a),t=(0,0,26)),96,56,1.2)
def boom(name,fr,k,n,w,col=None,s=1):
    a,z=blast(k,n,w)
    if col is not None: g=a.max(-1,keepdims=True)/255; a=np.clip(np.array(col)*g*1.2+(g**6)*160,0,255)
    one(name,fr,patch(index(a),z,w//2,w//2))
for i in range(6): boom('SKUL',5+i,i,6,56)
for i in range(4): eight('CYBR',i,moved(car('red',i),s=1.7),130,64,1.,4)
for i in(4,5,6): eight('CYBR',i,moved(car('red'),s=1.7),130,64,1.,4)
for i in range(9): boom('CYBR',7+i,min(i,6),7,80)
def ball(col,w,k=0):
    y,x=np.mgrid[0:w,0:w]; d=np.hypot(x-w/2+.5,y-w/2+.5)/(w/2); a=mix(col,(255,255,255),np.clip(1.15-d*(1.7+.4*k),0,1)); return patch(index(a),d<1-.12*k,w//2,w//2)
for n,c in(('BAL1',(255,140,40)),('BAL2',(255,60,90)),('BAL7',(80,240,90)),('PLSS',(70,150,255)),('APLS',(160,255,80)),('FATB',(255,190,60)),('MANF',(255,190,60)),('MISL',(255,190,60)),('BFS1',(80,240,90))):
    for i in range(2): one(n,i,ball(c,15,i))
for n,c in(('BAL1',(255,140,40)),('BAL2',(255,80,120)),('BAL7',(80,240,90))):
    for i in range(3): boom(n,2+i,i+1,4,44,c)
for i in range(5): boom('PLSE',i,i,5,36,(80,160,255)); boom('APBX',i,i,5,36,(160,255,80)); boom('BEXP',i,i,5,96)
for i in range(3): boom('MISL',1+i,i+1,4,72); boom('FBXP',i,i+1,4,60)
for i in range(4): boom('PUFF',i,i,4,14+i*3,(210,210,220))
for i in range(3): one('BLUD',i,burst(6-i*2,9) if 0 else ball((230,170,60),9-2*i))
for i in range(10): boom('TFOG',i,min(i,9-i)+1,7,64,(90,220,255)); 
for i in range(5): boom('IFOG',i,i+1,6,40,(90,220,255))
for i in range(4): one('BON1',i,spr(moved(crystal(),rot(0,0,i*.5)),0,40,34,1.)); one('BON2',i,spr(moved(crystal((255,210,90)),rot(0,0,i*.5)),0,40,34,1.))
one('TRE1',0,spr(tree(0),0,110,150,1.5)); one('TRE2',0,spr(tree(1),0,120,170,1.75)); one('COLU',0,spr(lamp(),0,40,80,1.1))
for i in range(2): one('BAR1',i,spr(drum(),i*.4,40,44,1.))
for n,c in(('BKEY',(90,150,255)),('YKEY',(255,220,80)),('RKEY',(255,80,70)),('BSKU',(90,150,255)),('YSKU',(255,220,80)),('RSKU',(255,80,70))):
    for i in range(2): one(n,i,spr([box((0,0,12),(1.5,9,11),c,g=.6),box((1.2,0,14),(1.5,6,5),(240,244,250))],i*.3,30,34,1.))
gun=lambda f=0:[box((-14,0,0),(20,5,5),(120,128,144),g=.7),box((10,0,2),(18,3.4,3.4),(84,90,106),g=.6),box((2,0,6),(8,2,2),(255,170,60),g=.5),egg((28,0,2),(2,4+f*3,4+f*3),(120,200,255) if f else (30,30,38)),box((-20,0,-8),(7,4,8),(70,74,88))]
def weapon(n,fr,m,s,dy,yaw=pi+.16): a,z=pic(m,150,110,yaw,s,foot=62,pitch=.4); lump('%s%s0'%(n,AZ[fr]),patch(index(a),z,-(160-75),-(168-86-dy)))
weapon('PLSG',0,gun(),2.6,0); weapon('PLSG',1,gun(1),2.6,8); weapon('PISG',0,gun(),1.7,0)
for i,q in enumerate((0,6,10,4)): 
    if i: weapon('PISG',i,gun(),1.7,q)
for i in range(4): weapon('PUNG',i,[limb((-30,0,-10),(0,0,0),7,(210,60,50)),egg((6+6*i,0,2),(9,9,8),(226,200,170))],2.,-4*i)
def flash(n,fr,c): a,z=blast(1,4,48); g=a.max(-1,keepdims=True)/255; lump('%s%s0'%(n,AZ[fr]),patch(index(np.clip(np.array(c)*g+g**5*180,0,255)),z,-(160-24),-(168-100)))
flash('PLSF',0,(90,170,255)); flash('PLSF',1,(150,210,255)); flash('PISF',0,(255,200,90))
one('CELL',0,spr([box((0,0,6),(8,10,6),(90,150,255),g=.5)],.4,34,24)); one('CELP',0,spr([box((0,0,9),(10,14,9),(70,100,200),g=.5),box((0,0,19),(8,12,1),(255,220,80))],.4,44,34)); one('PLAS',0,spr(moved(gun(),t=(0,0,8)),1.2,80,30)); one('CLIP',0,spr(crystal((255,120,190)),0,40,34,1.)); one('SHEL',0,spr(crystal((140,255,150)),0,40,34,1.)); one('SHOT',0,spr(moved(gun(),t=(0,0,8),s=.8),1.4,70,26)); one('MGUN',0,spr(moved(gun(),t=(0,0,8)),1.4,80,26)); eight('PLAY',0,walker(0,'gold'),64,72)
for i in range(1,23): L_.append(('PLAY%s0'%AZ[i],L_[-1 if i>1 else -8][1]))
lump('S_END')
# ---- page and status line
def full(f): a=np.zeros((200,320,3)); f(a); ix=index(a,dither=0); return patch(ix,np.ones(ix.shape,bool))
def dark(a): a[:]=mix((12,16,32),(26,40,74),np.linspace(0,1,200)[:,None].repeat(320,1)); a[:3]=a[-3:]=(255,196,60)
Y=(255,214,80); G=(170,190,216); Wh=(250,250,250); C=(96,214,255)
def title(a):
    a[:]=sky(320,200,3,.98)*.55; text(a,34,14,'DOOM ENGINE',Y,3,(16,16,24)); text(a,34,42,'BENCHMARK',Y,3,(16,16,24))
    for i,t in enumerate(('FOUR SCENES OF ABOUT 10 SECONDS.','IT PLAYS BY ITSELF, NOTHING TO PRESS.')): text(a,34,76+i*13,t,Wh,1,(16,16,24))
    for i,t in enumerate(('TAKE THE TIME WITH A WATCH FROM THE','FIRST SCENE (FLIGHT) TO THE PAGE WITH','THE RESULTS.')): text(a,34,108+i*13,t,C,1,(16,16,24))
    text(a,34,178,'VERSION %d'%VERSION,G,1,(16,16,24))
    for m,x,s in((walker(.1,'red',1),236,.9),(car('gold'),286,.8)):
        q,z=pic(m,70,70,.6,s,foot=66); b=a[126:196,x-35:x+35] ; z=z[:,:b.shape[1]]; b[z]=q[:,:b.shape[1]][z]
lump('TITLEPIC',full(title)); lump('CREDIT',full(title)); lump('HELP1',full(title)); lump('HELP2',full(title)); lump('INTERPIC',full(dark)); lump('VICTORY2',full(dark)); lump('ENDPIC',full(dark))
def results(a):
    dark(a); text(a,50,35,'SAME RUN CHECK',C,1); text(a,254,35,'HAS TO BE',G,1)
    for i,v in enumerate(EXPECT[:3]): t='%d%%'%v; text(a,308-len(t)*6,50+i*13,t,(110,240,130),1)
    for i,t in enumerate(('AT FULL SPEED THE FOUR SCENES LAST %d.%d S.'%(EXPECT[3]//10,EXPECT[3]%10),'YOUR SPEED IN PER CENT =','%d / YOUR SECONDS BY WATCH.'%(EXPECT[3]*10),)): text(a,16,98+i*13,t,(Wh,C,C,G)[i],1)
lump('WIMAP0',full(results))
lump('WILV00',label('DOOM ENGINE BENCHMARK',Y,2,up=5)); lump('WIF',patch(np.zeros((1,1),np.uint8),np.zeros((1,1),bool))); lump('WIOSTK',label('HITS',Wh,1)); lump('WIOSTI',label('CRYSTALS',Wh,1)); lump('WISCRT2',label('PLACES',Wh,1)); lump('WIOSTS',label('PLACES',Wh,1)); lump('WITIME',label('GAME TIME',Wh,1)); lump('WIPAR',label('HAS TO BE',G,1)); lump('WIMSTT',label('IN ALL',G,1)); lump('WIENTER',label('NEXT',G,1)); lump('WIFRGS',label('HITS',G,1)); lump('WIKILRS',label('HITS',G,1)); lump('WIVCTMS',label('HITS',G,1)); lump('WISUCKS',label('LONG',G,1)); lump('WIURH0',label('*',Y,1)); lump('WIURH1',label('*',Y,1)); lump('WISPLAT',label('+',Y,1))
for i in range(1,9): lump('WILV0%d'%i,label('PLACE %d'%(i+1),Y,2))
for i in range(10): lump('WINUM%d'%i,label(str(i),Y,1))
lump('WIMINUS',label('-',Y,1)); lump('WIPCNT',label('%',Y,1)); lump('WICOLON',label(':',Y,1))
none=patch(np.zeros((1,1),np.uint8),np.zeros((1,1),bool))
for a,n in((0,3),(1,3),(2,3),(3,3),(4,3),(5,3),(6,3),(7,3),(8,3),(9,3)):
    for k in range(n): lump('WIA0%02d%02d'%(a,k),none)
def bar(a): a[:]=surface('metal',320,32,3)*.62; a[:2]*=1.6; 
a=np.zeros((32,320,3)); a[:]=surface('metal',64,64,3)[:32][:,np.arange(320)%64]*.55; a[0]=(180,190,210)
for x,w,t in((2,44,'CELLS'),(50,56,'HEALTH'),(178,58,'ARMOR')): a[3:21,x:x+w]=(16,18,28); text(a,x+(w-len(t)*6)//2+1,23,t,Y,1)
a[3:29,143:178]=(16,18,28); a[3:29,106:142]=(16,18,28); a[3:29,238:248]=(16,18,28); a[3:29,250:317]=(16,18,28)
lump('STBAR',patch(index(a),np.ones((32,320),bool))); lump('STARMS',patch(index(a[:,104:144]),np.ones((32,40),bool)))
def num(c,s): return label(c,(255,120,70) if s>1 else Y,s)
def digit(c):
    a=np.full((16,14,3),-1.); text(a,1,1,c,(255,110,70),2); a=a[:, :13]; z=a[...,0]>=0; return patch(index(np.maximum(a,0)),z)
for i in range(10):
    lump('STTNUM%d'%i,digit(str(i))); q=np.array([[int(c) for c in w] for w in ('111101101101111 010110010010111 111001111100111 111001111001111 101101111001001 111100111001111 111100111101111 111001001010010 111101111101111 111101111001111'.split()[i][k*3:k*3+3]+'0' for k in range(5))]); q=np.append(q,[[0]*4],0)
    for n,c in(('STYSNUM',Y),('AMMNUM',Y))+((('STGNUM',(110,116,130)),) if i>1 else ()): a_=np.zeros((6,4,3)); a_[:]=c; lump(n+str(i),patch(index(a_),q>0))
lump('STTMINUS',digit('-')); lump('STTPRCNT',digit('%'))
for i,c in enumerate(((90,150,255),(255,220,80),(255,80,70))*2): a=np.zeros((5,7,3)); a[:]=c; lump('STKEYS%d'%i,patch(index(a),np.ones((5,7),bool)))
def face(yaw=0.,arm=0.,pain=0): a,z=pic(moved(walker(0,'gold'),t=(0,0,-38)),24,29,yaw,1.15,foot=28); return patch(index(a),z,-5,-2)
F=[face(-.6),face(0),face(.6)]
for p in range(5):
    for k in range(3): lump('STFST%d%d'%(p,k),F[k])
    lump('STFTR%d0'%p,face(-1.1)); lump('STFTL%d0'%p,face(1.1)); lump('STFOUCH%d'%p,F[1]); lump('STFEVL%d'%p,F[1]); lump('STFKILL%d'%p,F[1])
lump('STFGOD0',F[1]); lump('STFDEAD0',F[0])
for i in range(4): a=np.zeros((32,36,3)); a[:]=(16,18,28); lump('STFB%d'%i,patch(index(a),np.ones((32,36),bool))); lump('STPB%d'%i,patch(index(a),np.ones((32,36),bool)))
for c in list(range(33,96))+[121]:
    a=np.full((9,8,3),-1.); text(a,0,0,chr(c) if c<96 else '|',Wh,1); a=a[:8,:6]; w=6 if c<96 else 4; lump('STCFN%03d'%c,patch(index(np.maximum(a[:,:w],0)),a[:,:w,0]>=0))
for n in('BRDR_T','BRDR_B','BRDR_L','BRDR_R','BRDR_TL','BRDR_TR','BRDR_BL','BRDR_BR','STDISK','STCDROM'): a=np.full((8,8,3),110.); lump(n,patch(index(a),np.ones((8,8),bool)))
MENU=dict(M_DOOM='BENCHMARK',M_NGAME='NEW GAME',M_OPTION='OPTIONS',M_LOADG='LOAD GAME',M_SAVEG='SAVE GAME',M_RDTHIS='READ THIS',M_QUITG='QUIT GAME',M_NEWG='NEW GAME',M_SKILL='HOW HARD?',M_EPISOD='WHICH PART?',M_EPI1='THE BENCHMARK',M_EPI2='-',M_EPI3='-',M_EPI4='-',M_JKILL='EASIEST',M_ROUGH='EASY',M_HURT='MIDDLE',M_ULTRA='HARD',M_NMARE='HARDEST',M_OPTTTL='OPTIONS',M_ENDGAM='END GAME',M_MESSG='MESSAGES',M_MSGON='ON',M_MSGOFF='OFF',M_DETAIL='DETAIL',M_GDHIGH='HIGH',M_GDLOW='LOW',M_SCRNSZ='PICTURE SIZE',M_MSENS='MOUSE SPEED',M_SVOL='LOUDNESS',M_SFXVOL='SOUNDS',M_MUSVOL='MUSIC',M_DISP='DISPLAY',M_PAUSE='PAUSE',M_LGTTL='LOAD GAME',M_SGTTL='SAVE GAME',M_SETUP='SETUP',M_GENERL='GENERAL',M_KEYBND='BUTTONS',M_WEAP='WEAPONS',M_STAT='STATUS LINE',M_AUTO='MAP',M_ENEM='FIGURES',M_MESS='MESSAGES',M_CHAT='CHAT',M_COLORS='COLOURS',M_COMPAT='COMPATIBLE',M_LINKPL='LINK')
for k,v in MENU.items(): lump(k,label(v,(255,110,80),2))
def mark(w,h,c): a=np.zeros((h,w,3)); a[:]=c; a[0]=a[-1]=np.array(c)*.5; return patch(index(a),np.ones((h,w),bool))
for n,w,h in(('M_THERML',6,13),('M_THERMR',6,13),('M_THERMM',8,13),('M_THERMO',6,13),('M_LSLEFT',8,14),('M_LSRGHT',8,14),('M_LSCNTR',8,14),('M_SLIDEL',6,8),('M_CELL1',10,10),('M_CELL2',10,10),('M_SLCTR1',8,8),('M_SLCTR2',8,8),('M_BUTT1',30,10),('M_BUTT2',30,10),('M_PALNO',8,8),('M_PALSEL',8,8)): lump(n,mark(w,h,(200,90,60) if n[-1] in'O2' else (90,96,120)))
q=pic(moved(saucer(),t=(0,0,8)),24,18,0,.4,foot=14); lump('M_SKULL1',patch(index(q[0]),q[1])); lump('M_SKULL2',patch(index(q[0]),q[1]))
# ---- sounds: twelve own ones under the names the engine asks for
SND=dict(engine='metal hoof bspwlk cybsit',shot='pistol shotgn dshtgn sgtatk firsht skeatk plasma sssit chgun',zap='bfg rlaunc manatk sklatk',boom='barexp rxplod firxpl skepch bospit',hit='punch claw plpain dmpain popain vipain mnpain pepain keenpn sgcock skeswg',cry='posit1 posit2 posit3 bgsit1 bgsit2 sgtsit cacsit brssit skesit kntsit bspsit vilsit mansit pesit dmact posact bgact dgact skeact bspact vilact dgsit spisit bossit',fall='podth1 podth2 podth3 bgdth1 bgdth2 sgtdth cacdth skldth brsdth skedth kntdth bspdth vildth mandth pedth keendt dgdth cybdth spidth ssdth slop pldeth pdiehi bosdth bospn boscub',get='itemup wpnup getpow secret radio',gate='telept itmbk dorcls doropn stnmov pstart pstop bdopn bdcls dbopn dbcls dbload',step='oof noway tink',click='swtchn swtchx sawup sawidl sawful sawhit flame flamst dgatk dgpain vilatk')
for k,v in SND.items():
    s=((tu.sound(k)*.8+1)*127.5).astype(np.uint8); d=struct.pack('<HHI',3,11025,len(s)+32)+bytes([s[0]])*16+s.tobytes()+bytes([s[-1]])*16
    for n in v.split(): lump('DS'+n,d)
lump('D_E1M1',tu.midi(tu.tune(0),138)); t=tu.midi(tu.tune(2),120)
for n in('INTRO','INTROA','DM2TTL','INTER','VICTOR','BUNNY')+tuple('E1M%d'%k for k in range(2,10)): lump('D_'+n,t)
# instruments for the engine's FM sound: one kind for each family of eight
def ins(ch,mu,at,dc,su,rl,w,lv,c_mu,c_at,c_dc,c_su,c_rl,c_w,fb,fixed=0,note=0):
    v=bytes((mu,at<<4|dc,su<<4|rl,w,0,lv))+bytes((fb,))+bytes((c_mu,c_at<<4|c_dc,c_su<<4|c_rl,c_w,0,0))+b'\0'+struct.pack('<h',0); return struct.pack('<HBB',1 if fixed else 0,128,note)+v+v
fam=[ins(0,0x01,15,4,4,6,0,24,0x01,14,4,5,6,0,6),ins(0,0x07,15,6,8,6,0,20,0x01,15,5,6,6,0,4),ins(0,0x22,12,2,2,6,0,18,0x21,11,2,2,6,0,8),ins(0,0x01,15,5,6,6,1,20,0x01,15,5,6,6,0,6),ins(0,0x21,15,4,4,7,0,18,0x21,15,3,3,7,0,10),ins(0,0x22,6,2,2,5,0,26,0x21,6,2,2,5,0,6),ins(0,0x22,6,2,2,5,1,26,0x21,6,2,2,5,0,8),ins(0,0x21,9,2,2,6,0,20,0x21,9,2,2,6,0,10)]; fam+=[fam[7],fam[6],ins(0,0x22,13,3,2,6,2,20,0x21,13,3,2,6,2,8),fam[5],fam[2],fam[3],fam[1],fam[6]]
dr=lambda n:ins(0,0x00,15,8,12,8,0,10,0x00,15,7,12,8,0,8,1,36) if n==36 else ins(0,0x0E,15,7,12,8,0,0,0x01,15,7,12,8,0,14,1,60) if n in(38,40) else ins(0,0x0F,15,9 if n==42 else 6,13,9,1,0,0x0C,15,9 if n==42 else 6,13,8,1,14,1,84)
lump('GENMIDI',b'#OPL_II#'+b''.join(fam[i//8] for i in range(128))+b''.join(dr(35+i) for i in range(47))+b''.join(struct.pack('32s',b'own') for _ in range(175)))
lump('DMXGUS',b'')
# ---- words and numbers
lump('DEHACKED',('''Patch File for DeHackEd v3.0
Doom version = 19
Patch format = 6

Thing 22 (car)
Width = 2621440
Height = 3670016
Far attack frame = 0
Speed = 22
Hit points = 70
Pain chance = 0

Thing 15 (saucer)
Speed = 12
Hit points = 50

Thing 3 (robot)
Hit points = 90

Thing 32 (ball)
Missile damage = 1

Thing 33 (ball)
Missile damage = 1

Thing 17 (ball)
Missile damage = 2

Thing 7 (ball)
Missile damage = 1

Misc 0
Initial Health = 900
Max Health = 900

Ammo 2
Max ammo = 999
Per ammo = 200

[STRINGS]
GOTBLUECARD = SCENE 1 OF 4: FLIGHT
GOTYELWCARD = SCENE 2 OF 4: RACE
GOTREDCARD = SCENE 3 OF 4: CROWD
GOTBLUESKUL = SCENE 4 OF 4: BATTLE
GOTPLASMA = SCENE 1 OF 4: FLIGHT
GOTCELLBOX = SCENE 1 OF 4: FLIGHT
GOTCELL = POWER
GOTHTHBONUS = SCENE 1 OF 4: FLIGHT
GOTARMBONUS = SCENE 2 OF 4: RACE
GOTCLIP = SCENE 3 OF 4: CROWD
GOTSHELLS = SCENE 4 OF 4: BATTLE
GOTSHOTGUN = SCENE 4 OF 4: BATTLE
HUSTR_E1M1 = DOOM ENGINE BENCHMARK

[PARS]
par 1 1 %d
'''%(EXPECT[3]//10)).encode())
demo=sys.argv[2] if len(sys.argv)>2 else None
lump('DEMO1',open(demo,'rb').read()+bytes(4)*35*3600+b'\x80' if demo and os.path.exists(demo) else bytes((109,0,1,1,0,0,0,0,0,1,0,0,0))+bytes(4)*35*120+b'\x80')
for k in(2,3,4): L_.append(('DEMO%d'%k,L_[-1][1]))
wad(L_,sys.argv[1])
if len(sys.argv)>3: open(sys.argv[3],'w').write('\n'.join('%d '%len(w)+' '.join('%d %d'%(x,y) for x,y in w) for w in (mp.A,mp.B[:-1],mp.C,mp.D)))
print('monsters and things',kinds, 'lumps',len(L_),'bytes',os.path.getsize(sys.argv[1]))
