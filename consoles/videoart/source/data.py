# data.py: letters, small pictures, tables and the cartridge of the VideoArt benchmark
import math
from letters import L
# 32 small pictures of 5 by 8 points behind the 64 letters. Their names are used in game.py
PICS={
"ship0":"#.... ##... ###.. ##### .#### ..### ..... .....", "ship1":"..... ..... ##... ##.## ##### ##### .###. .....", "ship2":"..... ..... ..... ##... ####. ###.. ..... .....",
"foe":"..##. .###. ##.## ##### .#### ..##. .#... .....", "shot":"..... ..... ..... ##### ..... ..... ..... .....",
"cl0":"..... ...## ..### .#### ##### ##### .#### .....", "cl1":"##... ###.. ####. ##### ##### ##### ####. .....",
"bird0":"..... #...# ##.## .###. ..#.. ..... ..... .....", "bird1":"..... ..... ..#.. .###. ##.## #...# ..... .....",
"car0":"..... ..### .#... .#... ##### #.### ##### ##...", "car1":"..... ###.. ...#. ...#. ##### ###.# ##### ...##",
"bush":"..... .###. ##.## ##### #.### ##### .###. ..#..", "post":"..##. ..##. ..##. ..##. ..##. ..##. ..##. ..##.",
"robot":".###. #.#.# ##### ..#.. ##### #.#.# .#.#. ##.##", "gun":"..#.. ..#.. .###. .###. ##### ##### ##### #####",
"w0a":".##.. .##.. ..#.. .###. ..#.. ..##. .#.#. #...#", "w0b":".##.. .##.. ..#.. .##.. ..#.. ..#.. ..##. ..#..",
"w1a":".###. .#.#. ..#.. ##### ..#.. .###. .#.#. .#..#", "w1b":".###. .#.#. ..#.. .###. #.#.# .###. ..#.. ..#..",
"w2a":"..#.. .###. ..#.. .###. .###. ##### .#.#. #...#", "w2b":"..#.. .###. ..#.. .###. .###. ##### ..#.. ..#..",
"w3a":".#.#. .###. .###. ##.## ..#.. ..#.. .#.#. ##.##", "w3b":".#.#. .###. .###. .###. #.#.# ..#.. ..#.. .##.."}
NUM={k:96+i for i,k in enumerate(PICS)}
def charset():
    o=bytearray()
    for i in range(96):
        if i<64:
            v=[int(h,16) for h in L[chr(32+i)].split()]+[0]
        else:
            k=list(PICS)[i-64] if i-64<len(PICS) else None
            v=[int(r.replace(".","0").replace("#","1"),2) for r in PICS[k].split()] if k else [0]*8
            assert len(v)==8,k
        n=0
        for r in v: n=n<<5|r
        o+=n.to_bytes(5,"big")
    return bytes(o)
def wave(parts,base): # adds up to a smooth line that joins itself after 256
    return [round(base+sum(a*math.sin(2*math.pi*(k*x/256+p)) for a,k,p in parts)) for x in range(256)]
HILL=wave([(13,2,.1),(9,5,.4),(6,7,.8),(3,13,.2)],36)
SIN=[round(16*math.sin(2*math.pi*i/64))&255 for i in range(64)]
HOR=120
def wide(y): return round(4+(HOR-1-y)*.42)
WIDE=[wide(y) for y in range(HOR)]
def bendline(k): return [round(64+(k-16)*2.3*(y/(HOR-1))**2.2) for y in range(HOR)]+[0]*(256-HOR)
PSP=[] # how far a thing has come -> its row
for p in range(128): z=8-7*p/127; PSP.append(max(0,round(HOR-28-(HOR-28)*(1/z-1/8)/(1-1/8))))
BEND=[max(0,min(31,round(16+9*math.sin(2*math.pi*t/126*2)+6*math.sin(2*math.pi*t/126*3+1)))) for t in range(128)]
# the town of BATTLE, 16 by 16 fields
TOWN="""
################
#....#.....2..2#
#.2..#.22..2..2#
#.2............#
#.2..22..#..##.#
#........#..##.#
###..2...#.....#
#....2.....22..#
#.#..222.......#
#.#.......#.##.#
#....#.#..#.##.#
#.22.#.#..#....#
#.22.......2.2.#
#....##.##.2.2.#
#.2......#.....#
################""".split()
MAP=[{".":0,"#":1,"2":2}[c] for r in TOWN for c in r]
WAY=[(3.5,3.5),(9.5,3.4),(10.5,6.5),(9.4,8.5),(9,11.6),(4,8.8),(3.6,5.5)]
for a,b in zip(WAY,WAY[1:]+WAY[:1]): # the way itself stays free
    for i in range(101): MAP[int(a[1]+(b[1]-a[1])*i/100)*16+int(a[0]+(b[0]-a[0])*i/100)]=0
def path():
    n=126; pts=WAY+[WAY[0]]; d=[math.dist(a,b) for a,b in zip(pts,pts[1:])]; tot=sum(d)*.8; o=[]
    def at(s):
        for a,b,l in zip(pts,pts[1:],d):
            if s<=l: return a[0]+(b[0]-a[0])*s/l,a[1]+(b[1]-a[1])*s/l
            s-=l
        return pts[-1]
    ang=None
    for i in range(n):
        s=tot*i/n; x,y=at(s); u,v=at(s+1.3); w=math.atan2(v-y,u-x)
        if ang is None: ang=w
        ang+=((w-ang+math.pi)%(2*math.pi)-math.pi)*.22
        assert MAP[int(y)*16+int(x)]==0,(i,x,y)
        o.append((int(x*16),int(y*16),round(ang/(2*math.pi)*256)&255))
    return o
DEL=[min(255,round(32/max(1e-9,abs(math.cos(2*math.pi*(a+.5)/256))))) for a in range(256)]
def half(k): # k: how far the ray is from the middle, 0 to 15
    c=math.cos(2*math.pi*(2*k+1)/256); return [min(52,max(1,round(104*32/(max(d,1)*c)/2))) for d in range(256)]
TEXT={
"title":[(168,10,0x82,14,"VIDEOART"),(140,10,0x82,3,"BENCHMARK"),(104,4,0x42,9,"PLAYS BY ITSELF"),(84,4,0x42,9,"NO BUTTONS NEEDED"),(56,4,0x42,11,"FOUR SCENES,"),(36,4,0x42,11,"THEN THE RESULT"),(8,4,0x42,8,"VERSION 1")],
"result":[(188,4,0x42,14,"VIDEOART BENCHMARK"),(166,4,0x42,3,"FLIGHT"),(148,4,0x42,3,"RACE"),(130,4,0x42,3,"CROWD"),(112,4,0x42,3,"BATTLE"),(166,102,0x42,8,"FPS"),(148,102,0x42,8,"FPS"),(130,102,0x42,8,"FPS"),(112,102,0x42,8,"FPS"),
  (88,4,0x42,9,"CHECK"),(42,4,0x42,11,"SPEED IN PER CENT"),(24,4,0x42,11,"= 4200 / SECONDS"),(4,4,0x42,8,"VERSION 1")],
"ok":[(70,4,0x42,10,"AS IT SHOULD BE")],"bad":[(70,4,0x42,12,"NOT AS IT SHOULD BE")],
"names":[(12,8,0x84,3,"FLIGHT")]}
def cart():
    b=bytearray(16384); at={}; o=bytearray()
    for k,v in TEXT.items():
        at[k]=len(o)
        for y,x,s,c,t in v: o+=bytes([y,x,s,c])+t.encode()+b"\0"
        o+=b"\xff"
    pg={"TEXTP":0}; assert len(o)<=512,len(o); b[0:len(o)]=o; n=2
    def put(name,lists):
        nonlocal n; pg[name]=n
        for l in lists: b[n*256:n*256+len(l)]=bytes(l); n+=1
    put("TABP",[DEL,BEND+PSP]); put("PATHP",list(zip(*path()))); put("HALFP",[half(k) for k in range(16)]); put("ROADP",[bendline(k) for k in range(32)]); assert n<=64
    return bytes(b),pg,at
