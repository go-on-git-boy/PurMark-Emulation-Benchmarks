"""gen.py OUTDIR : writes all parts of the ScummVM engine benchmark (pictures, figures, letters, tune, sounds, program). build.sh puts them together"""
import sys,os,struct
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here if os.path.exists(here+'/art.py') else here+'/../common')
from art import *; from art import PAL; import tune as tu
from letters import rows
O=sys.argv[1]; os.makedirs(O,exist_ok=True); w=lambda n,b:open(O+'/'+n,'wb').write(b)
CHECK=open(here+'/expected.txt').read().strip() if os.path.exists(here+'/expected.txt') else '0'
STEPS=630; HOR=52                       # pictures a scene; first row of the ground in RACE
# ---------------------------------------------------------------- colours: 232..255 are the ones that move (ground, road, kerb)
PAL=PAL.copy(); MOVE=list(range(232,256)); pi=np.pi
for i in range(8): PAL[232+i]=(58,132,58) if i<4 else (78,158,70); PAL[240+i]=(74,76,86) if i<4 else (236,236,226); PAL[248+i]=(214,50,46) if i<4 else (236,236,236)
PAL[0]=0; SKIPR=[0]+MOVE
def bmp(n,ix,pal=PAL):
    ix=np.asarray(ix,np.uint8); h,W=ix.shape; q=len(pal); s=(W+3)&~3; a=np.zeros((h,s),np.uint8); a[:,:W]=ix; p=np.zeros((q,4),np.uint8); p[:,:3]=np.asarray(pal)[:,::-1]
    w(n,b'BM'+struct.pack('<IIIIiiHHIIiiII',54+4*q+h*s,0,54+4*q,40,W,h,1,8,0,h*s,2835,2835,q,q)+p.tobytes()+a[::-1].tobytes())
def room(n,a,d=6): bmp(n,index(a,PAL,skip=SKIPR,dither=d))
def blit(a,q,z,x,y,m=None):
    h,W=z.shape; y0,x0=max(0,-y),max(0,-x); y1,x1=min(h,a.shape[0]-y),min(W,a.shape[1]-x)
    if y1<=y0 or x1<=x0: return
    k=z[y0:y1,x0:x1]; s=(slice(y+y0,y+y1),slice(x+x0,x+x1)); a[s][k]=q[y0:y1,x0:x1][k]
    if m is not None: m[s][k]=1
# ---------------------------------------------------------------- figures: a costume has up to 31 colours, pictures and steps
def costume(name,frames,anims,foot):
    """frames: {name:(rgb,mask)}, all of one size, feet at column w/2, row foot. anims: {name:(direction:[frames])}"""
    use=np.concatenate([index(a,PAL,skip=SKIPR)[z] for a,z in frames.values()]); c=np.bincount(use,minlength=256)
    # the 31 colours: take the most used, melt the others into the nearest one
    keep=[]; left=c.astype(float).copy()
    while len(keep)<31 and left.max()>0:
        k=int(left.argmax()); keep.append(k); d=((PAL-PAL[k])**2).sum(1); left[d<90]=0; left[k]=0; left*=np.where(d<700,.55,1)
    keep+= [keep[0]]*(31-len(keep)); P=np.vstack([[255,0,255],PAL[keep]]); t='palette(0,%s);\n'%','.join(map(str,keep))
    for f,(a,z) in frames.items():
        ys,xs=np.where(z); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; a=a[y0:y1,x0:x1].astype(float); z=z[y0:y1,x0:x1]
        d=((a[:,:,None]-PAL[keep][None,None])**2).sum(-1).argmin(-1)+1; bmp('%s_%s.bmp'%(name,f),np.where(z,d,0),P)
        t+='picture %s = { path = "%s_%s.bmp", position = { %d, %d } };\n'%(f,name,f,x0-next(iter(frames.values()))[1].shape[1]//2,y0-foot)
    t+='limb body;\n'
    for n,ds in anims.items(): t+='anim %s = {\n'%n+''.join('  %s = { body(%s)%s };\n'%(d,', '.join(f),'' if n!='die' else ' !LOOP') for d,f in ds.items())+'};\n'
    w(name+'.scost',t.encode())
YAW={'S':0.,'W':-pi/2,'E':pi/2,'N':pi}
def body(name,make,n,s,W,H,fall=None,every='WESN'):
    fr={}; an={'init':{},'walk':{},'stand':{}}
    for d in every:
        for i in range(n): fr['%s%d'%(d,i)]=pic(make(i/n),W,H,YAW[d]+.35*(d in 'SN'),s,foot=H-4,pitch=.12)
        an['walk'][d]=['%s%d'%(d,i) for i in range(n)]; an['init'][d]=an['stand'][d]=['%s0'%d]
    if fall:
        an['die']={}
        for i in range(4): fr['F%d'%i]=pic(fall((i+1)/4),W,H,.6,s,foot=H-4,pitch=.12)
        for d in every: an['die'][d]=['F0','F1','F2','F3']
    costume(name,fr,an,H-4)
body('red',lambda p:walker(p,'red'),6,.86,64,72,lambda f:walker(.2,'red',0,f)); body('blue',lambda p:walker(p,'blue'),6,.86,64,72,lambda f:walker(.2,'blue',0,f))
body('beast',beast,6,.9,72,60,lambda f:beast(.2,'green',0,f)); body('robot',robot,4,.86,72,72)
one=lambda name,l,foot,seq=None:costume(name,{'P%d'%i:q for i,q in enumerate(l)},{k:{'S':seq or ['P%d'%i for i in range(len(l))]} for k in('init','stand','walk')},foot)
up=lambda m,z:moved(m,t=(0,0,z))
one('ship',[pic(up(ship('blue',i&1),20),88,48,pi/2-.25,1.15,foot=44,pitch=.2) for i in range(2)],24)
one('enemy',[pic(up(ship('red',i&1),20),72,40,-pi/2+.3,.95,foot=36,pitch=.2) for i in range(2)],20)
one('saucer',[pic(up(saucer(i/4),16),60,36,0,1.,foot=32,pitch=.25) for i in range(4)],18)
for c in('red','blue','gold'): one('car'+c,[pic(car(c),84,56,pi+(.12 if i else -.12),1.15,foot=48,pitch=.22) for i in range(2)],48,['P0']*6+['P1']*6)
one('tree',[pic(tree(0),72,100,0,1.,foot=96)],96); one('tree2',[pic(tree(1),72,100,.6,1.,foot=96)],96); one('lamp',[pic(lamp(),32,80,0,1.15,foot=76)],76)
one('shot',[pic([egg((0,0,0),(9+i,3.4,3.4),(255,210,90),g=1.),egg((2,0,0),(5,1.8,1.8),(255,255,240),g=1.)],28,16,pi/2,1.,foot=8) for i in range(2)],8)
one('ball',[pic([egg((0,0,0),(6+i,6+i,6+i),(110,220,255),g=1.),egg((2,0,0),(5,3,3),(255,255,255),g=1.)],20,20,0,1.,foot=10) for i in range(2)],10)
one('boom',[(a,z) for a,z in (blast(i,6,64) for i in range(6))],32)
# ---------------------------------------------------------------- rooms
Y,WH,CY,SH=(255,214,80),(244,244,236),(110,220,240),(20,16,14)
def centre(a,y,t,c,s=1): text(a,(a.shape[1]-len(t)*6*s)//2,y,t,c,s,SH)
a=np.tile(sky(320,200,5,.78),1).copy(); centre(a,14,'SCUMMVM ENGINE',Y,3); centre(a,42,'BENCHMARK',Y,3); centre(a,76,'FOUR SCENES OF ABOUT 10 SECONDS.',WH); centre(a,90,'NOTHING TO PRESS. THE RESULTS COME',WH); centre(a,104,'AT THE END AND STAY.',WH)
for i,(m,yw,sc) in enumerate(((walker(.1,'red'),.4,.85),(beast(.2),-.7,.85),(car('red'),-.6,.75),(robot(.2),-.4,.75))): q,z=pic(m,64,64,yw,sc,foot=60); blit(a,q,z,30+i*66,118)
centre(a,186,'VERSION 2',CY); room('title.bmp',a)
b=surface('metal',64,64,3)*.34; a=np.tile(b,(1,5,1))[:64].copy(); centre(a,8,'SCUMMVM ENGINE BENCHMARK',Y,2); centre(a,34,'VERSION 2',CY); room('result.bmp',a)
# FLIGHT: 1280 points of land that start anew after the end (a room can be 1600 wide) with towers and trees; plane 1 holds what stands in front of the ships
FW=1280; a=np.zeros((160,FW,3)); y=np.mgrid[0:160,0:1][0][:,0]; a[:]=mix((36,76,168),(196,216,236),np.clip(y/120.,0,1)**1.3)[:,None]; n=noise(256,160,64,5,5); n=np.tile(n,(1,5)); t=np.clip((n-.5)*5,0,1)*(1-np.clip(y/110.,0,1))[:,None]; a=a*(1-t[...,None])+np.array((252,250,246))*t[...,None]
for k in range(3):
    r=np.tile(noise(1280,1,320>>k,k*5+9,4)[0],1); top=96+14*k-(r-.5)*(110-26*k); z=y[:,None]>top[None,:]; lit=np.clip((np.roll(r,2)-r)*40+.5,0,1)[None,:]; col=np.array([(142,160,190),(104,126,150),(62,104,84)][k]); f=mix(col*.7,col*1.2,np.broadcast_to(lit,(160,FW)))
    if k==0: f=np.where((y[:,None]-top[None,:]<9)[...,None],np.array((238,242,250.)),f)
    a[z]=f[z]
g=np.tile(surface('grass',128,40,3),(1,10,1)); a[136:]=g[:24]; m=np.zeros((160,FW),np.uint8); r=R(4)
st=np.tile(surface('stone',64,160,3),(1,2,1)); te=surface('tech',64,160,4)
for i,x in enumerate(range(40,FW-110,130)):
    x+=r.randint(0,20); k=i%4
    if k==1:
        W,h=44,r.randint(70,112); s=(slice(150-h,150),slice(x,x+W)); f=(st if i&4 else np.tile(te,(1,2,1)))[:h,:W]*(1.15-.6*abs(np.linspace(-.7,1,W)))[None,:,None]; a[s]=f; a[150-h:153-h,x-3:x+W+3]=(210,214,224); m[s]=1; m[150-h:153-h,x-3:x+W+3]=1
    else: q,z=pic(tree(0 if k else 1),72,100,0,(.75,.95,.6,.85)[k],foot=96); blit(a,q,z,x,50+r.randint(0,8),m)
    if r.rand()<.5: q,z=pic(crystal(),40,48,.4,1.1,foot=46); blit(a,q,z,x+70,106,m)
a=np.hstack([a,a[:,:320]]); m=np.hstack([m,m[:,:320]]); room('flight.bmp',a); MASK=np.array([(0,0,0),(255,255,255)]); bmp('flight_z.bmp',m,MASK)
# RACE: a road that goes away from you. rows of the ground hold colours 232.. by distance, and moving the colours makes it run
s=sky(320,200,8,.60)[52:52+HOR+6].copy(); s=sky(320,72,8,.86)[:HOR]; ix=np.zeros((160,320),np.uint8); ix[:HOR]=index(s,PAL,skip=SKIPR,dither=6); X=np.arange(320)-159.5
for j in range(HOR,160):
    d=2600./(j-HOR+3.); p=int(d*.353)%8; c=(j-HOR+3)/110.; hw=c*150; row=np.full(320,232+p); row[abs(X)<hw*1.14]=248+p; road=abs(X)<hw; row[road]=index(np.full((1,1,3),62+30*(j-HOR)/110.),PAL,skip=SKIPR)[0,0]
    for l in(-.34,.34): row[abs(X-l*hw)<max(.6,hw*.022)]=240+p
    ix[j]=row
bmp('race.bmp',ix)
# CROWD: a square 640 wide with columns in front (plane 1)
a=np.zeros((160,640,3)); a[:60]=np.tile(sky(320,90,12,.7)[:60],(1,2,1)); gx=np.arange(640)
for i,x in enumerate(range(0,640,80)):
    h=30+(i*37%23); f=np.tile(surface(('brick','stone','roof')[i%3],64,64,i+1),(1,2,1))[:h,:80]*(.95-.12*(i%2)); a[60-h:60,x:x+80]=f
    for u in range(3):
        for v in range(2): a[66-h+v*14:73-h+v*14,x+12+u*24:x+22+u*24]=(250,220,120) if (u+v+i)%3 else (50,60,90)
sl=surface('slab',64,64,3)
for j in range(60,160):
    d=1500./(j-48); u=((gx-320)*d/22.).astype(int)%64; v=int(d*6)%64; a[j]=sl[v][u]*(.72+.28*(j-60)/100)
m=np.zeros((160,640),np.uint8)
for x in(90,250,410,570):
    q,z=pic(lamp(),40,150,0,2.1,foot=146); blit(a,q,z,x,12,m)
room('crowd.bmp',a); bmp('crowd_z.bmp',m,MASK)
box=lambda x0,y0,x1,y1,k:struct.pack('<8hBBH',x0,y0,x1,y0,x1,y1,x0,y1,0,0,k)
B=[struct.pack('<8hBBH',*([-32000]*8),0,0,255)]; YS=(74,100,126,156); XS=(6,150,165,310,325,470,485,634)
rects=[(6,74,634,92),(6,93,120,124),(200,93,280,124),(360,93,440,124),(520,93,634,124),(6,125,634,156)]
for q in rects: B.append(box(*q,0x8000))
blk=lambda t,d:t+struct.pack('>I',len(d)+8)+d
w('crowd.boxd',blk(b'BOXD',struct.pack('<H',len(B))+b''.join(B)))
# way from box to box: 1 and 6 touch all others
mx=b''
for i in range(len(B)):
    mx+=b''.join(bytes((j,j,j if i in(0,j) or 1 in(i,j) or 6 in(i,j) else 1)) for j in range(1,len(B)) if i)+b'\xff'
w('crowd.boxm',blk(b'BOXM',mx)); w('crowd.scal',blk(b'SCAL',struct.pack('<4h',120,74,255,156)+struct.pack('<4h',255,0,255,199)*3))
# BATTLE: a hall 640 wide; four gates are objects that open and shut
a=np.zeros((160,640,3)); a[:70]=np.tile(surface('tech',64,70,5),(1,10,1))*.75; a[70:76]=(150,156,170); pl=surface('metal',64,64,9)
for j in range(76,160):
    d=1500./(j-62); a[j]=pl[int(d*5)%64][((gx-320)*d/20.).astype(int)%64]*(.4+.5*(j-76)/84)
gate=np.tile(surface('metal',64,64,3),(1,1,1))[:56,:48]*np.linspace(1.2,.7,56)[:,None,None]; gate[::14]=(230,190,60); hole=np.zeros((56,48,3)); hole[:]=(26,22,34); hole[:, :4]=hole[:,-4:]=(255,120,60)
m=np.zeros((160,640),np.uint8); GX=(56,216,376,536)
for x in GX: a[16:72,x:x+48]=gate; a[12:16,x-4:x+52]=(210,190,110)
br=surface('brick',64,160,3)
for x in(0,160,320,480):
    f=br[:150,:24]*(1.2-.8*abs(np.linspace(-.8,1,24)))[None,:,None]; a[2:152,x:x+24]=f; m[2:152,x:x+24]=1
    q,z=pic(drum(),32,48,0,1.,foot=44); blit(a,q,z,x+60,104,m)
room('battle.bmp',a); bmp('battle_z.bmp',m,MASK); room('gate_open.bmp',hole)
room('panel.bmp',(lambda p:(p.__setitem__((slice(0,2),),(150,170,190)),p)[1])(np.tile(surface('metal',64,64,3)*.3,(1,5,1))[:40]))
# ---------------------------------------------------------------- letters (two bits a dot: letter and shadow)
G=[]
for c in range(128):
    q=chr(c).upper(); a=np.zeros((9,7),int)
    if 32<c<96 or 97<=c<123:
        a2=np.zeros((9,3)); text(np.zeros((12,12,3)),0,0,'A',WH)
        im=np.zeros((9,7,3)); text(im,0,0,q,(255,0,0),1,(0,255,0)); a=np.where(im[...,0]>0,1,np.where(im[...,1]>0,2,0))
    bits=''.join('{:02b}'.format(int(v)) for v in a.flatten()); bits+='0'*(-len(bits)%8); G.append(bytes((6 if c<=32 else 7,9,0,0))+(int(bits,2).to_bytes(len(bits)//8,'big') if c>32 else bytes((14,)) and b''.join(bytes((0,)) for _ in range(14))))
G=[(g if c>32 else bytes((6,1,0,0,0,0))) for c,g in enumerate(G)]
def char():
    # 7 dots drawn, 6 dots of way: the last number of a letter's head can't do that, so a letter is 6 wide and starts anew over the shadow
    H=bytes((2,9))+struct.pack('<H',128); off=[]; d=b''; p=4+128*4
    for g in G: off.append(p+len(d)); d+=g
    b=struct.pack('<I',0)+b'\x63\x03'+bytes((15,0)+(0,)*13)+H+struct.pack('<128I',*off)+d; b=struct.pack('<I',len(b)-15)+b[4:]
    w('letters.char',blk(b'CHAR',b))
char()
# ---------------------------------------------------------------- sounds and tune. the tune is also the clock: 52.8 marks a second
def voc(n,name,rate=11111):
    q=((tu.sound(name,rate)*.6+1)*127.5).astype(np.uint8).tobytes(); w(n+'.voc',b'Creative Voice File\x1a'+struct.pack('<HHH',26,0x10a,0x1129)+b'\1'+struct.pack('<I',len(q)+2)[:3]+bytes((256-1000000//rate,0))+q+b'\0')
for n in('shot','boom','cry','zap','gate','get'): voc(n,n)
b=[]
for i,k in enumerate((0,1,2,3)): b+=[(t+i*128,l,v,n,g) for t,l,v,n,g in tu.tune(k,8)]
M=bytearray(tu.midi(b,132,(81,4,38),1)); M[12:14]=struct.pack('>H',8); i=M.index(b'\xff\x51\x03'); M[i+3:i+6]=struct.pack('>I',int(60e6/132*8/96))[1:]; w('tune.mid',bytes(M))
# ---------------------------------------------------------------- program
SIN=','.join(str(int(round(100*np.sin(2*pi*i/64)))) for i in range(64))
C=lambda c:int(index(np.array([[c]],float),PAL,skip=SKIPR+list(range(16)))[0,0])
src=open(here+'/bench.scc').read()
for k,v in dict(STEPS=STEPS,HOR=HOR,SINE=SIN,CHECKNR=CHECK,CW=C(WH),CY=C(Y),CC=C(CY)).items(): src=src.replace('@%s@'%k,str(v))
def mod(s):   # the language has no operator for the rest of a division
    while 'MOD(' in s:
        i=s.rindex('MOD('); d=0; c=0
        for j in range(i+3,len(s)):
            d+=(s[j]=='(')-(s[j]==')')
            if s[j]==',' and d==1: c=j
            if d==0: break
        a,b=s[i+4:c].strip(),s[c+1:j].strip(); s=s[:i]+'((%s) - (%s) / %s * %s)'%(a,a,b,b)+s[j+1:]
    return s
w('bench.scc',mod(src).encode())
