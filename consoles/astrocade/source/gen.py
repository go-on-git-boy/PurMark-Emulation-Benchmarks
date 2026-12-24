# gen.py [CHECK] : tables, pictures and the logic (logic.py) as C, into tables-*.h and logic-*.h
import sys,math,ast
import cgen
from common import *
from logic import LOGIC
CHECK=int(sys.argv[1],16) if len(sys.argv)>1 else 0
FN,NC,CN,NR,NRAY=18,6,21,6,40
STEPS=[118,147,118,74]
fn={f.name:ast.unparse(f) for f in ast.parse(LOGIC).body}
WANT=["seed","rnd","sum","fly_start","fly_step","race_start","race_step","crowd_start","crowd_step","wall","go","battle_start","battle_step","seen"]
src="\n".join(fn[n] for n in WANT)
# walls are kept 4 fields in a byte; robots begin inside the maze
src=src.replace("step + (g << 4) & 63 == 0","step + (g << 3) & 31 == 0"); src=src.replace("1 + (g << 1) + g","1 + g + (g >> 1)")
m=cgen.C()
O=["/* made by gen.py */"]; 
def arr(n,v,t="u8"): v=list(v); O.append(f"static const {t} {n}[{len(v)}]={{{','.join(str(int(x)&(255 if t=='u8' else 65535)) for x in v)}}};")
def define(k,v): O.append(f"#define {k} {v}")
for k,v in dict(FN=FN,CN=CN,NC=NC,NR=NR,XL=1,XH=143,XR=127,YH=56,YR=31,HX=14,HY=8,FL=3,CWID=152,SLOW=0,MEET=8,STEP=56).items(): define(k,v)
for i in range(4): define(f"E{i}",CHECK>>(24-8*i)&255); define(f"STEPS{i}",STEPS[i])
# pictures: two bits a point. The chip in front of the memory moves them sideways by 0 to 3 points and turns points over (XOR)
def pack(rows,k): # k: which letter is which number
    w=len(rows[0]); assert w%4==0,(w,rows); o=[w//4,len(rows)]
    for r in rows:
        assert len(r)==w,r
        for x in range(0,w,4): o.append(sum(k[c]<<(6-2*i) for i,c in enumerate(r[x:x+4])))
    return o
def sprite(n,rows,k): arr(n,pack(rows,k))
N={".":0," ":0,"a":1,"b":2,"c":3}
sprite("P_ufo",["......cccc......","....ccccccc.....","....cbbccbbc....","..aaaaaaaaaaaa..","abbabbabbabbabba","aaaaaaaaaaaaaaaa","..aa...aa...aa..","...b...bb...b..."],N)
sprite("P_foe",["c......b........","cc....bbb.......","ccc.aaaaaaaa....","ccccccccccccccc.","..caaaaaaaabbbcc",".....cccccccc...","....ccc........."],N)
sprite("P_hit",["...c....c....c..","....c..bb..c....","..c..bbccbb..c..","....bccaaccb....","....bccaaccb....","..c..bbccbb..c..","....c..bb..c....","...c....c....c.."],N)
sprite("P_ship",[".......cc.......",".......cc.......","......caac......","......caac......",".....cbbbbc.....",".b...ccaacc...b.",".c..cccaaccc..c.",".cccccccccccccc.","ccccccccccccccccc"[:16],"cc.ccccbbcccc.cc","b....cc..cc....b",".....aa..aa....."],N)
sprite("P_cloud",["......cccc..............","....cccccccc..ccc.......","..ccccccccccccccccc.....","cccccccccccccccccccccc..","..cccccccccccccccc......"],N)
# on the road everything is turned over once more: the road itself is 1
R={".":0,"c":3,"a":0,"b":2}
sprite("P_car0",["....cccccccc....","...cc......cc...","..cc........cc..",".cccccccccccccc.","cccccccccccccccc","cc.cccccccccc.cc","cccccccccccccccc","cccc........cccc","ccc..........ccc"],R)
sprite("P_car1",["..cccccccc..",".cc......cc.","cccccccccccc","c.cccccccc.c","cccccccccccc","ccc......ccc"],R)
sprite("P_car2",[".cccccc.","cc....cc","cccccccc","cc....cc"],R)
sprite("P_car3",[".cc.","cccc","c..c"],R)
sprite("P_me",["....cccccccc....","...cc......cc...","..cc........cc..",".cccccccccccccc.","cccccccccccccccc","c..cccccccccc..c","cccccccccccccccc","cccc.cccccc.cccc","cccc........cccc","ccc..........ccc"],R)
G={".":0,"c":3,"a":1}
sprite("P_tree0",["....cccc....","..cccaaccc..",".ccacccacccc","ccccccccaccc","caccaccccccc",".cccccaccac.","..cccccccc..",".....cc.....",".....cc.....","....cccc...."],G)
sprite("P_tree1",["..cccc..",".ccacccc","ccccaccc",".cccccc.","...cc...","...cc..."],G)
sprite("P_tree2",[".cc.","cccc",".cc."],G)
for i,k in enumerate((0,1)): sprite(f"P_man{i}",[r.replace("X","bbbaaacc"[y]) for y,r in enumerate(MAN[(0,2)[k]])],N)
sprite("P_fan",["..aa....",".aaaa...","..aa....",".aaaa.a.","a.aa.a..","..aa....",".a..a..."],N)
B={".":0,"r":1,"w":3,"g":2}
sprite("P_rob0",["....wwwwwwww....","...wwwwwwwwww...","...wrrwwwwrrw...","...wwwwwwwwww...",".....wwwwww.....","..wwwwwwwwwwww..",".wwwwggggggwwww.","ww.wwggggggww.ww","ww.wwwwwwwwww.ww","rr..wwwwwwww..rr","....www..www....","....www..www....","...wwww..wwww..."],B)
sprite("P_rob1",["..wwwwww....",".wrwwwwrw...",".wwwwwwww...","wwwggggwww..","w.wwwwww.w..","..ww..ww....",".www..www..."],B)
sprite("P_rob2",[".wwww...","wrwwrw..","wwwwww..","w.ww.w..",".w..w..."],B)
FNT=sorted(set("ASTROCADE BENCHMARK 0123456789 FLIGHT TO RESULTS FROM FULL SPEED IS SAME RUN WRONG RIGHT FPS CROWD BATTLE"))
arr("FONT",[b<<2 for c in FNT for b in glyph(c)]); 
def text(s): return ",".join(str(FNT.index(c)) for c in s)+",255"
for k,s in dict(T_NAME="ASTROCADE",T_BENCH="BENCHMARK 1",T_A="42 SECONDS FROM",T_B="FLIGHT TO RESULTS",T_RES="RESULTS",T_FULL="FULL SPEED IS",T_42="42 SECONDS",T_FPS="FPS",T_SAME="SAME RUN",T_OK="RIGHT",T_NO="WRONG",T_0="FLIGHT",T_1="RACE",T_2="CROWD",T_3="BATTLE").items(): O.append(f"static const u8 {k}[]={{{text(s)}}};")
arr("HEXD",[FNT.index(c) for c in "0123456789ABCDEF"])
# the land: 40 lines, how far away each one is
Z=[320/(l+3) for l in range(40)]
arr("FARL",[min(255,z*2.4) for z in Z]); arr("SIN",[63*math.sin(a*math.pi/16) for a in range(40)])
yy=lambda i:(1-i/64)**1.8
arr("RY",[round(39*yy(i)) for i in range(64)]); hw=lambda l:4+l*1.55; arr("RW",[round(hw(39*yy(i))) for i in range(64)]); arr("RWL",[round(hw(l)) for l in range(40)]); arr("RB",[round(127*((39-l)/39)**2) for l in range(40)]); arr("LANE",[-26,0,26,-26])
arr("HOPT",[0,2,4,6,7,8,9,9,9,9,8,7,6,4,2,1]); arr("FLY",[14,34,54]); pass
# rays: ways in 256ths of a field for a quarter of a field, a quarter of the circle (8 directions), NRAY looks
DX=[];DY=[]
for a in range(8):
    for k in range(NRAY):
        s=(k-(NRAY-1)/2)/(NRAY/2)*.8; c_,s_=math.cos(a*math.pi/16),math.sin(a*math.pi/16); DX.append(round(64*(c_-s_*s))); DY.append(round(64*(s_+c_*s)))
arr("dirx",DX); arr("diry",DY); arr("TALL",[min(40,max(2,round(40*4.4*4/(d+3)))) for d in range(208)])
# sound: the first divider is set so that these numbers give the notes
CLK=1789772.5; MO=31; per=lambda f:round(CLK/2/(MO+1)/f-1)
arr("NOTE",[0]+[per(hz(n)) for n in range(-5,16)]); arr("TUN",[n+6 for n in TUNE]); arr("BAS",[min(255,per(hz(n-0))) for n in BASS])
O.append(f"#define MASTER {MO}")
# hills behind the road
arr("HILL",[max(0,round(5+4*math.sin(i/13)+3*math.sin(i/5.3+1)+1.5*math.sin(i/2.1))) for i in range(160)])
# each part of the program gets only the tables and functions it uses (0-3: the scenes, 4: pages, f: always in reach)
USE={"f":"FONT HEXD NOTE TUN BAS FARL","0":"P_ufo P_foe P_hit P_cloud P_ship T_0","1":"P_car0 P_car1 P_car2 P_car3 P_me P_tree0 P_tree1 P_tree2 P_cloud RWL RY LANE HILL T_1","2":"HOPT P_man0 P_man1 P_fan T_2","3":"dirx diry TALL SIN P_rob0 P_rob1 P_rob2 T_3","4":"HEXD P_ufo P_foe P_cloud P_car0 P_man0 P_man1 P_ship T_0 T_1 T_2 T_3 T_NAME T_BENCH T_A T_B T_RES T_FULL T_42 T_FPS T_OK T_NO"}
FUN={"f":"seed rnd sum","0":"fly_start fly_step","1":"race_start race_step","2":"crowd_start crowd_step","3":"wall go battle_start battle_step seen","4":""}
m.glob=["a","b"]; m.code(src); name=lambda o: o.split("[")[0].split()[-1]
for p in USE:
    want=USE[p].split(); open(f"tables-{p}.h","w").write("\n".join(o for o in O if o[0]!="s" or name(o) in want)+"\n"); assert set(want)<={name(o) for o in O if o[0]=="s"},set(want)-{name(o) for o in O if o[0]=="s"}
    st="" if p=="f" else "static "; f=FUN[p].split()
    open(f"logic-{p}.h","w").write("/* made by gen.py out of logic.py */\n"+"".join(f"{st}u8 {k}({', '.join('u8' for _ in m.fun[k]) or 'void'});\n" for k in f)+"\n".join(st+q for q in m.out if q.split("(")[0].split()[1] in f))
open("maze.s","w").write("\t.area _MAZE\n_maze::\n"+"".join("\t.db "+",".join(map(str,MAZE[i:i+16]))+"\n" for i in range(0,256,16)))
