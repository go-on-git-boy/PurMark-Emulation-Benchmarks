"""gen.py OUTDIR : makes the game: wolf3d.bin (two names, the engine looks for them) and the file with everything of the Wolfenstein 3D engine benchmark (for ECWolf)"""
import sys,os,re,io,struct,random,zipfile,zlib
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here if os.path.exists(here+'/art.py') else here+'/../common')
from art import *; from art import PAL; import tune as tu
from letters import L as GL
from math import atan2
EXPECT=int(open(here+'/expected.txt').read()) if os.path.exists(here+'/expected.txt') else 0
F={}; rnd=random.Random(5)
def png(ix,mask=None,ox=None,oy=None):
    ix=np.asarray(ix,np.uint8); a=np.where(mask,ix,0).astype(np.uint8) if mask is not None else ix
    raw=b''.join(b'\0'+r.tobytes() for r in a); ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    o=b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',a.shape[1],a.shape[0],8,3,0,0,0))
    if ox is not None: o+=ch(b'grAb',struct.pack('>ii',ox,oy))
    o+=ch(b'PLTE',PAL.round().astype(np.uint8).tobytes())
    if mask is not None: o+=ch(b'tRNS',b'\0')
    return o+ch(b'IDAT',zlib.compress(raw,9))+ch(b'IEND',b'')
def spr(name,m,yaw=0.,w=64,h=64,s=1.,foot=None,pitch=0.,ox=None,oy=None):
    a,z=pic(m,w,h,yaw,s,foot=h-2 if foot is None else foot,pitch=pitch); i=index(a,skip=(0,)); F['sprites/%s.png'%name]=png(i,z,w//2 if ox is None else ox,h if oy is None else oy)
def words(w,h,lines,bg=None,sh=(20,16,14)):
    a=np.zeros((h,w,3)) if bg is None else bg.copy(); m=np.zeros((h,w),bool) if bg is None else np.ones((h,w),bool)
    if bg is None: a[:]=-1
    for x,y,t,c,s in lines: text(a,x if x is not None else (w-len(t)*6*s)//2,y,t,c,s,sh)
    if bg is None: m=a[...,0]>=0; a=np.maximum(a,0)
    return a,m
Y,WH,CY=(255,214,80),(244,244,236),(110,220,240)
# ---------------------------------------------------------------- names and pictures that the engine asks for
F['benchpal.lmp']=PAL.round().astype(np.uint8).tobytes()
S=sky(320,200,5,.72); t,_=words(320,200,[(None,18,'WOLF ENGINE',Y,3),(None,46,'BENCHMARK',Y,3),(None,84,'PRESS A UNTIL THE FIRST PICTURE',WH,1),(None,98,'OF THE GAME COMES (3 TIMES A).',WH,1),(None,112,'THEN IT PLAYS BY ITSELF.',WH,1),(None,184,'VERSION 2',CY,1)],S)
for i,(m,yw,sc) in enumerate(((walker(.1,'red',.6),.5,.9),(beast(.2),-.8,.9),(car('red'),-.6,.8),(robot(.2,.5),.4,.8))):
    q,z=pic(m,64,64,yw,sc,foot=60); t[116:180,32+i*64:96+i*64]=np.where(z[...,None],q,t[116:180,32+i*64:96+i*64])
F['graphics/titlepic.png']=png(index(t,dither=6)); blank=np.zeros((8,8),np.uint8)
hd=lambda s:(lambda q:png(index(q[0]),q[1]))(words(len(s)*12+4,18,[(2,2,s,Y,2)]))
F['graphics/m_option.png']=hd('MENU'); F['graphics/m_howtgh.png']=hd('BENCHMARK'); F['graphics/m_normal.png']=png(blank,np.zeros((8,8),bool))
a,z=words(24,16,[(2,1,'>',Y,2)]); F['graphics/m_curs1.png']=png(index(a),z); a,z=words(24,16,[(4,1,'>',WH,2)]); F['graphics/m_curs2.png']=png(index(a),z)
F['graphics/backdrop.png']=png(index(sky(320,200,5,.9)*.35))
b=surface('metal',64,64,3)*.45; b=np.tile(b,(1,5,1))[:40]; b[:2]=160; b[-2:]=30; bar,_=words(320,40,[(14,6,'SCORE',CY,1),(104,6,'THE SAME RUN MAKES %d POINTS'%EXPECT,CY,1),(104,22,'WOLF ENGINE BENCHMARK, VERSION 2',WH,1)],b); F['graphics/stbar.png']=png(index(bar,dither=6)); F['graphics/stback.png']=F['graphics/stbar.png']
F['graphics/getpsych.png']=png(index(words(224,48,[(None,16,'GET READY',Y,2)],np.full((48,224,3),40.))[0]))
for n in('knife','pistol'): F['graphics/%s.png'%n]=png(blank,np.zeros((8,8),bool))
for c in range(32,96):
    a,z=words(8,12,[(0,2,chr(c),WH,1)]) if c>32 else (np.zeros((12,8,3)),np.zeros((12,8),bool)); d=png(index(a),z)
    for f in('stcfn%03d','fontl%03d','fontn%03d','fonty%03d','stcfn%03d'): F['graphics/'+f%c+'.png']=d
for c in range(33,96): F['graphics/bigf%03d.png'%c]=F['graphics/stcfn%03d.png'%c]
F['fontdefs.txt']=b'BigFont\n{\n\tTemplate "BIGF%03d"\n}\n'
F['latchcfg.txt']=b'ScoreX = 1\nScoreY = 20\nScoreDigits = 6\nAmmoEnabled = 0\nFloorEnabled = 0\nHealthEnabled = 0\nKeysEnabled = 0\nLivesEnabled = 0\nMugshotEnabled = 0\nWeaponEnabled = 0\nItemsEnabled = 0\n'
# ---------------------------------------------------------------- walls and floors
WALLS={'ROCK':'rock','STONE':'stone','BRICK':'brick','TECH':'tech','METAL':'metal','WOOD':'wood','MARBLE':'marble'}
for n,k in WALLS.items(): F['textures/%s.png'%n.lower()]=png(index(surface(k,64,64,3),dither=9))
def flat(n,a): F['flats/%s.png'%n.lower()]=png(index(a,dither=9))
for n,k in(('GRASS','grass'),('ROAD','road'),('SLAB','slab'),('TILES','marble'),('PLATE','metal'),('PLANK','wood')): flat(n,surface(k,64,64,3))
q=noise(64,64,16,31,3)[...,None]; flat('SEA',np.array((30,80,170))*(.7+.7*q)+np.array((120,170,200))*np.clip(q-.62,0,1)*3); flat('SAND',np.array((206,176,110))*(.85+.3*noise(64,64,8,3,3)[...,None])); q=noise(64,64,32,77,4)[...,None]; flat('CLOUDS',np.array((96,150,224))*(1-np.clip((q-.45)*3,0,1))+np.array((236,240,246))*np.clip((q-.45)*3,0,1)); r=surface('road',64,64,3); r[:,:]=r; r[28:36]=np.where((np.arange(64)%32<20)[None,:,None],(230,226,200),r[28:36]); flat('ROADX',r); flat('ROADY',np.swapaxes(r,0,1))
def board(n,lines):
    # the engine drops a dot where two cells of a wall meet: put gaps between letters there
    def ink(x,t):
        a=np.full((14,320,3),-1.); text(a,x,1,t,WH,1,None); m=(a[...,0]>=0).sum(0); return sum(m[b-2:b+2].sum() for b in(64,128,192,256))
    lines=[(min(range((320-len(t)*6)//2-9,(320-len(t)*6)//2+10),key=lambda x:(ink(x,t),abs(x-(320-len(t)*6)//2))),y,t,c,s) for _,y,t,c,s in lines]
    a,_=words(320,64,lines,np.tile(surface('metal',64,64,3)*.32,(1,5,1)))
    for i in range(5): F['textures/%s%d.png'%(n.lower(),i)]=png(index(a[:,i*64:i*64+64]))
board('TITLE',[(None,3,'FOUR SCENES OF ABOUT 10 SECONDS.',WH,1),(None,15,'NOTHING TO PRESS ANY MORE.',WH,1),(None,28,'TAKE THE TIME WITH A WATCH FROM',Y,1),(None,40,'THE FIRST SCENE (FLIGHT) TO THE',Y,1),(None,52,'PAGE WITH THE RESULTS.',Y,1)])
board('RESU',[(None,3,'AT FULL SPEED THE FOUR SCENES',WH,1),(None,15,'LAST 42.0 SECONDS.',WH,1),(None,28,'YOUR SPEED IN PER CENT =',Y,1),(None,40,'4200 / YOUR SECONDS BY WATCH.',Y,1),(None,52,'SAME RUN: SCORE HAS TO BE %d'%EXPECT,CY,1)])
# ---------------------------------------------------------------- figures: eight views each
def eight(n,fr,m,s,**k):
    for i in range(8): spr('%s%s%d'%(n,fr,i+1),m,-i*pi/4,s=s,**k)
for i in range(4):
    for c,n in(('red','WLKR'),('blue','WLKB')): eight(n,'ABCD'[i],walker(i/4,c),1.0)
    eight('BEAS','ABCD'[i],beast(i/4),.95); eight('ROBO','ABCD'[i],robot(i/4),.86)
for c,n in(('red','WLKR'),('blue','WLKB')):
    for i in range(4): spr('%s%s0'%(n,'EFGH'[i]),walker(.2,c,0,(i+1)/4),.9,s=1.)
for i in range(4): spr('BEAS%s0'%'EFGH'[i],beast(.2,'green',0,(i+1)/4),.9,s=.95)
eight('CARR','A',car('red'),.9); eight('CARB','A',car('blue'),.9); eight('CARG','A',car('gold'),.9)
up=lambda m,z:moved(m,t=(0,0,z))
eight('SHIP','A',up(ship('blue',1),30),.75); spr('SAUCA0',up(saucer(.1),32),0,s=.85); spr('SAUCB0',up(saucer(.6),32),0,s=.85)
spr('TREEA0',tree(0),0,s=.86); spr('TREEB0',tree(1),.7,s=.86); spr('LAMPA0',lamp(),0,s=.95); spr('CRYSA0',crystal(),.4,s=1.1); spr('DRUMA0',drum(),.4,s=.8)
for i in range(4): a,z=blast(i,4,64); F['sprites/BOOM%s0.png'%'ABCD'[i]]=png(index(a,skip=(0,)),z>.5,32,64)
for i in range(2): spr('BOLT%s0'%'AB'[i],[egg((0,0,30),(5+i,5+i,5+i),(120,230,255),g=1.),egg((0,0,30),(2.5,2.5,2.5),(255,255,255),g=1.)],0)
for i in range(2): spr('SPIT%s0'%'AB'[i],[egg((0,0,30),(5+i,5+i,5+i),(255,150,60),g=1.),egg((0,0,30),(2.5,2.5,2.5),(255,250,200),g=1.)],0)
gun=[box((0,0,20),(7,5,26),(120,128,146),g=.7),box((0,0,46),(4,3.4,8),(78,84,100),g=.6),box((5,0,30),(3,1.2,14),(230,140,50),g=.4),egg((0,0,55),(4,3.4,4),(120,230,255),g=1.)]
for i in range(2):
    a,z=pic(gun,64,80,.35,1.2,foot=78+i*5); F['sprites/GUNN%s0.png'%'AB'[i]]=png(index(a,skip=(0,)),z,-128,-68)
for k,n in enumerate(('FLIGHT','RACE','CROWD','BATTLE')):
    for j in range(2):
        a=np.full((160,320,3),-1.); text(a,(320-6*22)//2,8,'SCENE %d OF 4: %s'%(k+1,n),WH,1,(20,16,14)); m=a[...,0]>=0; q,z=pic(gun,64,80,.35,1.2,foot=78+j*5); a[80:,128:192]=np.where(z[...,None],q,a[80:,128:192]); m[80:,128:192]|=z; F['sprites/LAB%d%s0.png'%(k,'AB'[j])]=png(index(np.maximum(a,0),skip=(0,)),m,0,12)
# ---------------------------------------------------------------- the level: 64 x 64 cells
N=64; T=[[0]*N for _ in range(N)]; SEC=[[0]*N for _ in range(N)]; things=[]   # T: wall number or -1
tn=list(WALLS); W=lambda n:tn.index(n); secs=[('SLAB','PLATE'),('SEA','CLOUDS'),('SAND','CLOUDS'),('GRASS','CLOUDS'),('ROAD','CLOUDS'),('ROADX','CLOUDS'),('ROADY','CLOUDS'),('TILES','CLOUDS'),('SLAB','CLOUDS'),('PLANK','PLATE'),('TILES','PLATE')]
def put(x,y,c,a=0): things.append((x,y,c,a))
h=noise(32,32,8,24,3)
for y in range(1,29):
    for x in range(1,31):
        v=h[y,x]; T[y][x]=-1; SEC[y][x]=1 if v<.47 else 2 if v<.52 else 3
        if v>.50:
            for k in range(rnd.choice((0,0,1,2))): put(x+.1+.8*rnd.random(),y+.1+.8*rnd.random(),rnd.choice(('Tree','Tree','Tree2','Crystal')))
FP=lambda u:(15.8+10.5*cos(2*pi*u*1.1+.4),14.8+9.6*sin(2*pi*u*2.2+.3))        # way of the flight
RP=lambda u:(lambda a:(47.5+11.5*np.sign(cos(a))*abs(cos(a))**.7,15+10*np.sign(sin(a))*abs(sin(a))**.7))(2*pi*u)
for x,y in((5,5),(6,5),(15,14),(16,14),(15,15),(16,15),(26,6),(26,24),(5,23),(6,24),(27,14)): T[y][x]=W('ROCK'); 
clear={(int(FP(i/700)[0]),int(FP(i/700)[1])) for i in range(701)}
for x,y in clear: T[y][x]=-1
road=set()
for i in range(2000):
    x,y=RP(i/2000); 
    for dx in(-1,0,1):
        for dy in(-1,0,1): road.add((int(x+dx*.8),int(y+dy*.8)))
for y in range(1,29):
    for x in range(33,63):
        T[y][x]=-1; SEC[y][x]=4 if (x,y) in road else 3
        if (x,y) not in road:
            for k in range(rnd.choice((0,0,1,2))): put(x+.1+.8*rnd.random(),y+.1+.8*rnd.random(),rnd.choice(('Tree','Tree2','Lamp','Tree')))
for i in range(400): x,y=RP(i/400); d=RP((i+1)/400); SEC[int(y)][int(x)]=5 if abs(d[0]-x)>abs(d[1]-y)*2 else 6 if abs(d[1]-y)>abs(d[0]-x)*2 else SEC[int(y)][int(x)]
for x,y in((44,13),(45,13),(50,16),(51,16),(47,18)): T[y][x]=W('STONE')
for y in range(31,63):
    for x in range(1,31): T[y][x]=-1; SEC[y][x]=7 if (x//3+y//3)&1 else 8
for x in range(4,30,5):
    for y in(35,58): T[y][x]=W('MARBLE')
for y in(41,47,52):
    for x in(4,28): T[y][x]=W('MARBLE')
for x,y in((15,46),(16,46),(15,47),(16,47)): T[y][x]=W('BRICK')
k=0
for y in range(35,59):
    for x in range(3+(y%3),29,3):
        if T[y][x]==-1 and abs(x-15.5)+abs(y-46.5)>3 and k<110: put(x+.5,y+.5,('WalkRed','WalkBlue','Beast')[k%3],rnd.randrange(4)*90); k+=1
# maze
MX,MY,MW,MH=33,31,29,21; g=[[1]*MW for _ in range(MH)]; s=[(1,1)]; g[1][1]=0
while s:
    x,y=s[-1]; z=[(a,b) for a,b in((2,0),(-2,0),(0,2),(0,-2)) if 0<x+a<MW and 0<y+b<MH and g[y+b][x+a]]
    if not z: s.pop(); continue
    a,b=rnd.choice(z); g[y+b//2][x+a//2]=g[y+b][x+a]=0; s.append((x+a,y+b))
for _ in range(90):
    x,y=rnd.randrange(1,MW-1),rnd.randrange(1,MH-1)
    if (x+y)&1: g[y][x]=0
for a,b in((6,5),(15,5),(23,6),(6,15),(14,14),(23,15)):
    for j in(-1,0,1):
        for i in(-2,-1,0,1,2): g[b+j][a+i]=0
for y in range(MH):
    for x in range(MW): T[MY+y][MX+x]=W(('BRICK','TECH','METAL','WOOD','STONE')[(x//5+y//5*2)%5]) if g[y][x] else -1; SEC[MY+y][MX+x]=(0,9,10)[(x//7+y//6)%3]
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
for t in((6,5),(15,5),(23,6),(23,15),(14,14),(6,15)): way+=go(way[-1],t)[1:]
way=way[:44]; free=[(x,y) for y in range(MH) for x in range(MW) if not g[y][x] and (x,y) not in way[:4]]; rnd.shuffle(free)
for x,y in free[:52]: put(MX+x+.5,MY+y+.5,'Robot',rnd.randrange(4)*90)
for x,y in free[52:]:
    for k in range(1): put(MX+x+.15+.7*rnd.random(),MY+y+.15+.7*rnd.random(),rnd.choice(('Drum','Lamp','Crystal')))
# two rooms with boards
def room(x0,y0,n):
    for y in range(y0+1,y0+5):
        for x in range(x0-1,x0+6): T[y][x]=-1; SEC[y][x]=10
    for i in range(5): T[y0][x0+i]=100+i+(5 if n=='RESU' else 0)
room(35,56,'TITLE'); room(47,56,'RESU'); PIT=(61,61); HOME=(60,59); T[61][61]=-1; T[59][60]=-1
o=['namespace = "Wolf3D"; tilesize = 64; name = "ENGINE BENCHMARK"; width = %d; height = %d;'%(N,N)]; tl=list(range(len(tn)))+list(range(100,110))
for i in tl: n=tn[i] if i<100 else ('TITLE%d'%(i-100) if i<105 else 'RESU%d'%(i-105)); o.append('tile { texturenorth = "%s"; texturesouth = "%s"; texturewest = "%s"; textureeast = "%s"; }'%(n,n,n,n))
for f,c in secs: o.append('sector { texturefloor = "%s"; textureceiling = "%s"; }'%(f,c))
o.append('zone { } plane { depth = 64; }'); START=(37,58)
put(START[0]+.5,START[1]+.5,'$Player1Start',90)
for i in range(28): put(HOME[0]+.5,HOME[1]+.5,'Car%d'%i)
for i in range(32): put(HOME[0]+.5,HOME[1]+.5,'Ship%d'%i)
for x,y,c,an in things: o.append('thing { type = "%s"; x = %.1f; y = %.1f; z = 0.0; angle = %d; ambush = false; patrol = false; skill1 = true; skill2 = true; skill3 = true; skill4 = true; skill5 = true; }'%(c,x,y,an))
o.append('planemap {'+','.join('{%d,%d,%d%s}'%((tl.index(T[y][x]) if T[y][x]>=0 else -1) if (T[y][x]!=0 or (x,y)) else 0,SEC[y][x],0,',1' if (x,y)==PIT else '') for y in range(N) for x in range(N))+'}')
def wad(ls):
    d=b''; e=b''
    for n,b in ls: e+=struct.pack('<II8s',12+len(d) if b else 0,len(b),n.encode()); d+=b
    return b'PWAD'+struct.pack('<II',len(ls),12+len(d))+d+e
F['maps/map01.wad']=wad([('MAP01',b''),('TEXTMAP',re.sub(r'type = "(?=\w)','type = "Bench','\n'.join(o)).encode()),('ENDMAP',b'')])
# ---------------------------------------------------------------- program: every way is a chain of short states
ang=lambda dx,dy:int(round(atan2(-dy,dx)/2/pi*256))&255
RES=lambda p,x,y,t:'\t\t%s %s A_ResetPosition(%.3f, %.3f)'%(p,t,x,y)
def turn(p,a,home): return [RES(p,home[0]+.5,home[1]+.5,0),'\t\t%s 0 A_CallSpecial(13, 1, %d, 11)'%(p,a)]
def chain(p,pts,home,t,hold=1):
    r=[]; last=None
    for i,(x,y,a) in enumerate(pts):
        if a!=last and i%hold==0: r+=turn(p,a,home); last=a
        r.append(RES(p,x,y,t))
    return r
pl=[]; ST=735
def look(f,i,ahead,n,off=0.): u=i/n; x,y=f(u); X,Y_=f(u+ahead); return x,y,(ang(X-x,Y_-y)+int(off))&255
pl+=[(37.5,59.55,64)]*280
pl+=[look(FP,i,.02,ST) for i in range(ST)]
pl+=[look(lambda u:RP(u*1.05),i,.03,ST) for i in range(ST)]
for i in range(ST): u=i/ST; a=2*pi*u*.9+pi*.7; r=9.6-2*sin(u*9); x,y=15.9+r*1.15*cos(a),47+r*.86*sin(a); pl.append((x,y,ang(15.9-x+5*cos(u*11),47-y+5*sin(u*8))))
def wayp(u): v=max(0,min(len(way)-1.001,u*(len(way)-1))); i=int(v); f=v-i; return MX+way[i][0]+.5+(way[i+1][0]-way[i][0])*f,MY+way[i][1]+.5+(way[i+1][1]-way[i][1])*f
sm=lambda u:tuple(sum(wayp(u+d*.004)[k] for d in range(-3,4))/7 for k in(0,1))
pl+=[look(sm,i,.03,ST) for i in range(ST)]
if 'FIRST' in os.environ: k=280+ST*(int(os.environ['FIRST'])-1); pl=pl[:20]+pl[k:]   # for measuring: start with another scene
dec=['''actor BenchPlayer : PlayerPawn
{
	health 100
	radius 8
	player.movebob 0
	player.viewheight 32
	player.displayname "Benchmark"
	player.startitem "BenchGun"
	player.weaponslot 1, "BenchGun"
	-SHOOTABLE
	-SOLID
	-PICKUP
	states
	{
	Spawn:
		TNT1 A 0 A_PlaySound("bench/music", 5, 1.0, true, 0)''']
dec+=chain('TNT1 A',pl,START,'0.5')+['\tLast:']+turn('TNT1 A',64,START)+[RES('TNT1 A',49.5,59.55,1),'\t\tgoto Last\n\tSee:\n\t\tTNT1 A 1\n\t\tgoto Last\n\t}\n}']
G=['''actor BenchGun : Weapon
{
	weapon.ammouse1 0
	weapon.yadjust 0
	inventory.icon "PISTOL"
	+WEAPON.NOGRIN
	+WEAPON.DONTBOB
	states
	{
	Select:
		TNT1 A 0 A_Raise
		loop
	Deselect:
		TNT1 A 0 A_Lower
		loop
	Fire:
		TNT1 A 1
		goto Ready
	Ready:
		TNT1 A 140''']
for k in range(4):   # 367.5 tics a scene
    c=0; n=0
    while c<367:
        p='LAB%d'%k if c<70 else 'GUNN'; d=min(12,367-c)
        if d>4 and (k!=1 or n%3==0): G+=['\t\t%s B 3 A_FireCustomMissile("Shot", %d, false)'%(p,(0,354,6,3,357)[n%5]),'\t\t%s A %g'%(p,d-3+(.5 if d<12 else 0))]
        else: G.append('\t\t%s A %g'%(p,d+(.5 if d<12 else 0)))
        c+=d; n+=1
G+=['\tEnd:\n\t\tTNT1 A 1\n\t\tloop\n\t}\n}']; dec+=G
dec.append('''actor Shot
{
	radius 14
	speed 14
	damage 60
	seesound "bench/shot"
	deathsound "bench/boom"
	PROJECTILE
	states
	{
	Spawn:
		BOLT AB 2 bright
		loop
	Death:
		BOOM ABCD 2.5 bright
		stop
	}
}
actor Spit : Shot
{
	speed 9
	damage 0
	seesound ""
	deathsound ""
	states
	{
	Spawn:
		SPIT AB 2 bright
		loop
	Death:
		BOOM ABCD 2 bright
		stop
	}
}''')
for n,p,pts,sp in(('WalkRed','WLKR',100,1.3),('WalkBlue','WLKB',150,1.7),('Beast','BEAS',70,2.2),('Robot','ROBO',200,.8)):
    walk='\n'.join('\t\t%s %s 1 A_Wander'%(p,c) for c in 'AAAABBBBCCCCDDDD'); f='EFGH' if p!='ROBO' else None
    dec.append('actor %s\n{\n\tradius 20\n\theight 56\n\thealth 50\n\tspeed %g\n\tpoints %d\n\tdeathsound "bench/fall"\n\tMONSTER\n\tstates\n\t{\n\tSpawn:\n\t\t%s A 2\n\tSee:\n%s\n%s\t\tgoto See\n\tDeath:\n%s\n\t}\n}'%(n,sp,pts,p,walk,'\t\t%s A 3 A_CustomMissile("Spit", 32, 0, 0, 2)\n'%p if n in('Robot','WalkRed') else '',('\t\t%s E 4 A_Fall\n\t\t%s F 4 A_Scream\n\t\t%s G 4\n\t\t%s H -1\n\t\tstop'%(p,p,p,p)) if f else '\t\tBOOM A 3 bright A_Fall\n\t\tBOOM BCD 3 bright\n\t\tDRUM A -1\n\t\tstop'))
for n,s in(('Tree','TREE A'),('Tree2','TREE B'),('Lamp','LAMP A'),('Crystal','CRYS A'),('Drum','DRUM A')): dec.append('actor %s\n{\n\tstates\n\t{\n\tSpawn:\n\t\t%s -1\n\t\tstop\n\t}\n}'%(n,s))
def riders(cls,cnt,names,f,n,tt):
    pts=[look(f,i,.01,n) for i in range(n)]
    for k in range(cnt):
        off=int(n*k/cnt); q=pts[off:]+pts[:off]; lane=((k%3)-1)*.45; w=[]
        for x,y,a in q: b=a/128*pi; w.append((x+lane*sin(b)*1.2,y+lane*cos(b)*1.2,a))
        dec.append('actor %s%d\n{\n\tstates\n\t{\n\tSpawn:\n%s\n\t\tloop\n\t}\n}'%(cls,k,'\n'.join(chain(names[k%len(names)],w,HOME,tt,4))))
riders('Car',28,('CARR A','CARB A','CARG A'),RP,360,'1')
SP=lambda k:(lambda u:(15.8+(11-k*1.5)*cos(2*pi*u+k*2.1),14.8+(10-k)*sin(2*pi*u*(1 if k%2 else 2)+k)))
for k in range(32):
    f=SP(k%5); n=240; pts=[look(f,i,.01,n) for i in range(n)]; off=k*n//32; p='SHIP A' if k%3 else 'SAUC %s'%'AB'[k%2]
    dec.append('actor Ship%d\n{\n\tstates\n\t{\n\tSpawn:\n%s\n\t\tloop\n\t}\n}'%(k,'\n'.join(chain(p,pts[off:]+pts[:off],HOME,'1.5',4))))
NM=r'\b(Tree2|Tree|Lamp|Crystal|Drum|WalkRed|WalkBlue|Beast|Robot|Car|Ship|Shot|Spit)(\d*)\b(?=["\n]| : )'
F['decorate.txt']=re.sub(NM,r'Bench\1\2','\n'.join(dec)).encode()
F['mapinfo.txt']=b'''gameinfo
{
	gamepalette = "BENCHPAL"
	titlepage = "TITLEPIC"
	titletime = 300
	advisorypic = ""
	signon = "TITLEPIC"
	drawreadthis = false
	trackhighscores = false
	playerclasses = "BenchPlayer"
	menufade = "10 14 20"
	menucolors = "10 14 20", "40 60 80", "20 28 38", "28 38 50", "20 30 40", "00 00 00"
	menumusic = ""
	titlemusic = ""
}
clearepisodes
clearskills
skill normal
{
	name = "START THE BENCHMARK"
	picname = "M_NORMAL"
	spawnfilter = 3
}
episode "MAP01"
{
	name = "ENGINE BENCHMARK"
}
map "MAP01" "ENGINE BENCHMARK"
{
	next = "MAP01"
	secretnext = "MAP01"
	floornumber = 1
	music = ""
	nointermission
}
intermission DemoLoop
{
	Fader
	{
		Background = TitlePage
		Time = 15
		FadeType = FadeIn
	}
	Image
	{
		Time = -300
	}
}
'''
F['language.enu']=b''
F['sndinfo.txt']=b'bench/music { MUSICWAV NULL NULL }\nbench/shot { SNDSHOT NULL NULL }\nbench/zap { SNDZAP NULL NULL }\nbench/boom { SNDBOOM NULL NULL }\nbench/fall { SNDFALL NULL NULL }\n'
def wav(a,rate): d=(128+np.clip(a,-1,1)*120).astype(np.uint8).tobytes(); return b'RIFF'+struct.pack('<I',36+len(d))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,1,rate,rate,1,8)+b'data'+struct.pack('<I',len(d))+d
F['sounds/musicwav.wav']=wav(tu.wave(tu.tune(1,16),11025)*.7,11025)
for n in('shot','zap','boom','fall'): a=tu.sound(n,11025); F['sounds/snd%s.wav'%n]=wav(a/abs(a).max()*(.5 if n!='boom' else .7),11025)
def pack(f,F):
    z=zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=9)
    for n in sorted(F): i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,F[n])
    z.close()
d=sys.argv[1]; os.makedirs(d,exist_ok=True); note=b'Only this name is needed: ECWolf looks for it. No data of any other game is in this file.\n'
pack(d+'/wolf3d.bin',{'bjpic.txt':note,'visacard.txt':note}); O=d+'/Wolf Engine Benchmark.pk3'; pack(O,F)
print(len(F),'files',os.path.getsize(O),'bytes, states',sum(x.count('\n') for x in dec))
