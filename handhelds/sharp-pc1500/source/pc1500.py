# pc1500.py OUT.zip [CHECK] [ONLY] : the logic, the drawing and all tables as a start file for the Sharp PC-1500. ONLY 0 to 3 repeats one scene without an end, for measuring
import sys,os,zipfile,ast,math,random
from mini import Mini
import lh,game
OUT=sys.argv[1]; CHECK=int(sys.argv[2],16) if len(sys.argv)>2 else 0; ONLY=int(sys.argv[3]) if len(sys.argv)>3 else 9
W=156; RATE=eval(os.environ.get("RATE","[16,16,16,8]")); STEPS=[r*21//2 for r in RATE]; NR=26; CELLS=0x4200
A=dict(cloud=" ### |#...#",ufo0="  ###  | #.#.# |#######",ufo1="  ###  | ##.## |#######",ship="##     |.###   |########|.###   |##     ".replace(".","#"),shot="###",boom0="# # # |  # # | # #  |# # # ",boom1="  #   | # #  |#   # | # #  ",
 car0=".##.###.|.##.###.",car1=".#.######.|.#.######.",me=".###.#.##.|.###.#.##.",man0=" # |###| # |# #|# #",man1=" # |###| # | # | ##",man2="###| # | # |# #|   ",
 rob2=" ##### |##.#.##|#######|# ### #|# # # #| ## ## ",rob1=" ### |#.#.#|#####| # # ",rob0="###|#.#|# #")
A["ship"]="##     |####   |#######"
PN=list(A); F=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789. -",["25755","65656","34443","65556","74647","74644","34553","55755","72227","11152","55655","44447","57755","65555","25552","65644","25573","65655","34216","72222","55557","55552","55775","55255","55222","71247","25552","26227","61247","61216","55711","74616","34652","71222","25252","25316","00002","00000","00700"]))
LET="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ. -"
rom={}; sym={}; top=[0xE000]
def lay(n,v,page=False):
    a=top[0]; v=[int(x)&255 for x in v]
    if page or a//256!=(a+len(v)-1)//256: a=(a+255)//256*256
    sym[n]=a
    for i,x in enumerate(v): rom[a+i]=x
    top[0]=a+len(v)
col=lambda f: sum(1<<y for y in range(7) if f(y))
pict=[]; data=[]
for n in PN: # every picture at 8 heights: width-1, then for each column the points that stay and those that are set
    r=A[n].split("|"); w=max(map(len,r)); r=[l.ljust(w) for l in r]
    for y0 in range(8):
        pict.append(len(data)); data.append(w-1)
        for x in range(w): data+=[127&~col(lambda y: 0<=y-y0<len(r) and r[y-y0][x]!=" "),col(lambda y: 0<=y-y0<len(r) and r[y-y0][x]=="#")]
assert len(data)<8000
a=(top[0]+len(pict)*2+255)//256*256; lay("PICT",[b for o in pict for b in((a+o)>>8,(a+o)&255)],True); top[0]=a
for i,x in enumerate(data): rom[a+i]=x
top[0]=a+len(data)
hill=lambda x: 5.2+1.0*math.sin(2*math.pi*x/256*5)+.8*math.sin(2*math.pi*x/256*11+1)
lay("HILLS",[col(lambda y: y==round(hill(x)) or (y>hill(x) and (x+y)%2==0)) for x in range(256)],True)
lay("ROADS",[col(lambda y: (y in(0,6) and x%4==0) or (y==3 and x%16<4)) for x in range(256)],True)
lay("STREET",[col(lambda y: y==6 and x%4<2) for x in range(256)],True)
wall=[]
for how in(0,1):
    for h in range(8):
        for x in range(8): wall.append(col(lambda y: ((how==0 or (x+y)%2==0) if abs(y-3)<=h else y==6 and x%2==0) if h<4 else 0))
lay("WALL",wall,True); lay("FONT",[col(lambda y: 1<=y<=5 and int(F[c][y-1])>>(2-x)&1) for c in LET for x in range(3)],True)
def maze():
    r=random.Random(5); m=[[1]*16 for _ in range(16)]
    def dig(x,y):
        m[y][x]=0; d=[(2,0),(-2,0),(0,2),(0,-2)]; r.shuffle(d)
        for a,b in d:
            if 0<x+a<15 and 0<y+b<15 and m[y+b][x+a]: m[y+b//2][x+a//2]=0; dig(x+a,y+b)
    dig(1,1)
    for y in range(1,14):
        for x in range(1,14):
            if (x%4 in(1,2) and y%4 in(1,2)) or r.random()<.3: m[y][x]=0
    return [c for r in m for c in r]
MAZE=maze(); free=[i for i in range(256) if not MAZE[i]]; random.Random(3).shuffle(free); fl=math.floor
ang=[round(math.atan((c+.5-NR/2)/(NR/2)*math.tan(36*math.pi/128))*128/math.pi) for c in range(NR)]
tab=dict(MAZE=MAZE,COSH=[fl(512*math.cos(a*math.pi/128))>>8 for a in range(256)],COSL=[fl(512*math.cos(a*math.pi/128)) for a in range(256)],SINH=[fl(512*math.sin(a*math.pi/128))>>8 for a in range(256)],SINL=[fl(512*math.sin(a*math.pi/128)) for a in range(256)],
 FREE=free[:16],RAY=ang,TALL=[3 if n<9 else 2 if n<17 else 1 if n<32 else 0 for n in range(61)],SHX=[round(26+9*math.sin(2*math.pi*k/64)) for k in range(64)],SHY=[round(1.5+1.5*math.sin(2*math.pi*k/64*3)) for k in range(64)],
 SPEED=[2,3,1,2,3,1,2,3],BOB=[0,0,1,1,1,1,0,0],CARV=[1,2,3,1,2,2,3,2],HOP=[1,0,0,0,0,0,0,0],RATE=RATE,STEPS=STEPS,NAMED=[r*3//2 for r in RATE])
S={}; TX=[]
def say(s):
    if s not in S: S[s]=len(TX); TX.extend(LET.index(c) for c in s)
    return f"{len(s)},{S[s]}"
for n in("FLIGHT","RACE  ","CROWD ","BATTLE"): say(n)
T1="text(5,"+say("PC-1500 BENCHMARK   VERSION 1")+")"; T2="text(2,"+say("4 SCENES 42 SECONDS  PLAYS BY ITSELF")+")"
# V1 FPS 16 16 16 08 CHECK 12345678 RIGHT
RES="text(0,"+say("V1 FPS")+")\n    for k in range(4): two(lowest[k],7+(k<<1)+k)\n    text(19,"+say("CHECK")+"); hexa(25,c0); hexa(27,c1); hexa(29,c2); hexa(31,c3)\n    if c0==E0 and c1==E1 and c2==E2 and c3==E3: text(34,"+say("RIGHT")+")\n    else: text(34,"+say("WRONG")+")"
tab["TEXT"]=TX
EXT=dict(spr="xyp",land="p",road="p",street="p",wipe="n",text="xnp",hexa="xv",flip="",tact="",start="",halves="",pause="n",tone="v",marks="",ray="",walls="")
NU,NS,NCL,NC,NM,NB=8,4,3,7,14,4
C=dict(NU=NU,NS=NS,NCL=NCL,NC=NC,NM=NM,NB=NB,NR=NR,ONLY=ONLY,P_ufo=PN.index("ufo0"),P_boom=PN.index("boom0"),**{"P_"+n:i for i,n in enumerate(PN)},**{f"E{i}":CHECK>>(24-8*i)&255 for i in range(4)})
src=game.LOGIC.replace("TITLE1",T1).replace("TITLE2",T2).replace("RESULT",RES).replace("part*6","PARTP[part]"); tab["PARTP"]=[0,6,12,18]
names=set(C)|set(tab)|{"range","down","add2"}; t=ast.parse(src)
class Re(ast.NodeTransformer): # the logic's own names get a line behind them
    def visit_Name(s,n): n.id=n.id if n.id in names else n.id+"_"; return n
    def visit_arg(s,n): n.arg+="_"; return n
    def visit_FunctionDef(s,n): n.name+="_"; s.generic_visit(n); return n
m=Mini(None); m.c=lh.Sharp({k+"_":list(v) for k,v in EXT.items()})
m.array(**{k+"_":n for k,n in dict(ux=NU,uy=NU,boom=NU,sx=NS,sy=NS,clx=NCL,cx=NC,lane=NC,gap=NC,mx=NM,mv=NM,hop=NM,hh=NR,seen=NB,at_c=NB,rob=NB,hit=NB,hx=NB,lowest=4).items()})
for k,v in EXT.items(): m.var(*[f"{k}__{q}" for q in v])
m.const=C; m.tab=tab; m.code(ast.unparse(Re().visit(t)))
for n,v in tab.items(): lay(n,v,n in("TEXT","MAZE"))
a=0x4400
for n,l in m.vars:
    if a//256!=(a+l-1)//256: a=(a+255)//256*256
    sym[n]=a; a+=l
sym.update(DLY=0x4600,FRM=0x4601,LAST=0x4602,T=0x4603,T2=0x4604,SEEN=0x4605,HALVES=0x4606,WAS=0x4608,BUF=0x4300,CELLS=CELLS); assert a<0x4600
rays,s2=lh.assemble(game.RAYS,dict(sym,robots=0),0x4000)
sym.update({k:s2[k] for k in("ray_","DL","DH","EL","EH")}); sym["RAYLEN"]=len(rays); lay("RAYROM",rays)
code=game.text(NR,CELLS,NB)+game.robots(NB)+"\n".join(m.out)
out,sy=lh.assemble(code,sym,0xC000); rays,_=lh.assemble(game.RAYS,dict(sym,robots=sy["robots"]),0x4000)
for i,x in enumerate(rays): rom[sym["RAYROM"]+i]=x
assert 0xC000+len(out)<=0xE000 and max(rom)<0xFF00,(len(out),hex(max(rom)))
print("commands",len(out),"tables",max(rom)-0xE000,"variables",a-0x4400)
for i,x in enumerate(out): rom[0xC000+i]=x
for k in range(0xFFF8,0x10000,2): rom[k]=sy["start"]>>8; rom[k+1]=sy["start"]&255
img=bytes(rom.get(k,255) for k in range(0xC000,0x10000))
with zipfile.ZipFile(OUT,"w") as f:
    for n,d in(("sys1500.rom",img),("ce-150.rom",b"\xff"*8192)):
        z=zipfile.ZipInfo(n,(1980,1,1,0,0,0)); z.compress_type=zipfile.ZIP_DEFLATED; f.writestr(z,d)
if os.environ.get("SYM"): open(os.environ["SYM"],"w").write("\n".join(f"{v:04x} {k}" for k,v in sorted(sy.items(),key=lambda q:q[1])))
