# gen.py : writes t0.inc to t3.inc, the tables for the four banks, all made by the lines below
import math
from common import *
F3={' ':"00000",'0':"75557",'1':"26227",'2':"71747",'3':"71317",'4':"55711",'5':"74717",'6':"74757",'7':"71122",'8':"75757",'9':"75717",'.':"00002",'%':"51245",'=':"07070",':':"02020",
'A':"25755",'B':"65656",'C':"34443",'D':"65556",'E':"74647",'F':"74644",'G':"34553",'H':"55755",'I':"72227",'J':"11152",'K':"55655",'L':"44447",'M':"57755",'N':"65555",'O':"25552",'P':"65644",'Q':"25573",'R':"65655",'S':"34216",'T':"72222",'U':"55557",'V':"55552",'W':"55775",'X':"55255",'Y':"55222",'Z':"71247"}
def by(v): return "".join("\t.byte "+",".join(str(int(x)&255) for x in v[i:i+24])+"\n" for i in range(0,len(v),24))
def tab(n,v): return f"{n}:\n"+by(v)
def text(s): # 12 letters: 6 columns of 5 bytes, the lowest row first
    s=s.ljust(12); o=[]
    for c in range(6):
        for r in range(4,-1,-1): o.append(int(F3[s[c*2]][r],16)<<5|int(F3[s[c*2+1]][r],16)<<1)
    return o
BARS=[[],[],[]]
for p in range(21):
    b=[1 if i<p else 0 for i in range(20)]
    BARS[0].append(sum(b[i]<<(4+i) for i in range(4))); BARS[1].append(sum(b[4+i]<<(7-i) for i in range(8))); BARS[2].append(sum(b[12+i]<<i for i in range(8)))
def tia(f,kinds): return min(((abs(math.log(31440/k/(d+1)/f)),c,d) for c,k in kinds for d in range(32)))[1:]
t=[tia(hz(n),((4,2),(12,6),(6,31))) for n in TUNE]; bs=[tia(hz(n)/2,((6,31),))[1] for n in BASS]
com=lambda name: "\tali 32\n"+tab("name",text(name))+tab("bar0",BARS[0])+tab("bar1",BARS[1])+tab("bar2",BARS[2])+tab("tunec",[c for c,d in t])+tab("tunef",[d for c,d in t])+tab("bassf",bs)
def rows(a,on="#X"): return [sum(1<<(7-i) for i,c in enumerate(r[:8]) if c in on) for r in a]
# ---- bank 0: FLIGHT and the pages
UF=["..XXXX..",".XXXXXX.",".X....X.",".XXXXXX.","XXXXXXXX","X.XX.XX.","XXXXXXXX",".XXXXXX.","..X..X.."]
SHIP=["...XX...","...XX...","...XX...","..XXXX..","..XXXX..","..XXXX..",".XXXXXX.",".XXXXXX.","XXXXXXXX","XXXXXXXX","XX.XX.XX","X..XX..X","...XX...","..X..X.."]
o=com("FLIGHT")
o+="\tali 256\nufo:\n"+by([0]*12+rows(UF)[::-1]+[0]*20)
o+=tab("ship",[0]*4+rows(SHIP)[::-1]+[0]*4)
LZ=[min(255,round(1500/(y+4))) for y in range(56)][::-1]; o+=tab("landz",LZ)
PG=["ATARI 2600","BENCHMARK 1","","FOUR SCENES","10 SECONDS","EACH","","TIME IT FROM","FLIGHT TO","THE RESULTS",""]
RS=["ATARI 2600","BENCHMARK 1","","FLIGHT   60","RACE     60","CROWD    60","BATTLE    6","42 SEC=100%","SAME RUN:",None,""]
seen={}
def line(s):
    global o
    if s not in seen: seen[s]="txt%d"%len(seen); o+="\t.if (* .mod 256)>226\n\t.res 256-(* .mod 256)\n\t.endif\n"+tab(seen[s],text(s))
    return seen[s]
pg=[line(s) for s in PG]; rs=["buf" if s is None else line(s) for s in RS]; line("RIGHT"); line("WRONG"); line("LATE")
o+="pglo:\t.byte "+",".join("<"+s for s in pg+rs)+"\npghi:\t.byte "+",".join(">"+s for s in pg+rs)+"\n"
o+=f"T_RIGHT={seen['RIGHT']}\nT_WRONG={seen['WRONG']}\nT_LATE={seen['LATE']}\n"
o+=tab("hexrow",[int(F3[c][r],16)<<1 for c in "0123456789ABCDEF" for r in range(4,-1,-1)])
open("t0.inc","w").write(o)
# ---- bank 2: CROWD. 4 frames of 16 lines with 4 empty ones around
o=com("CROWD")+"\tali 256\nman:\n"+by(sum(([0]*4+[v for v in rows(m)[::-1] for _ in (0,1)]+[0]*4 for m in MAN),[]))
open("t2.inc","w").write(o)
# ---- bank 1: RACE. 60 rows of 2 lines, row 59 is the horizon. 9 bends
o=com("RACE"); N=60
def hm(d): d=max(-7,min(7,d)); return (-d)&15
wd=[2+(N-1-y)*1.15 for y in range(N)]
cen=[];lr=[];mm=[]; top=[]
for c in range(9):
    cv=[80+(c-4)*9*((y/(N-1))**2) for y in range(N)]
    L=[round(cv[y]-wd[y]) for y in range(N)]; R=[round(cv[y]+wd[y]) for y in range(N)]; M=[round(v) for v in cv]
    top+=[L[N-1],R[N-1],M[N-1]]
    d=lambda a: [hm(a[y]-a[y+1]) if y<N-1 else 0 for y in range(N)] # added when row y begins
    l,r,m=d(L),d(R),d(M); lr+=[l[y]<<4|r[y] for y in range(N)]+[0]*4; mm+=[v<<4 for v in m]+[0]*4; cen+=M+[0]*4
o+="\tali 64\n"+tab("lr",lr)+tab("mm",mm)+tab("cen",cen)+tab("topx",top)
for n in ("lr","mm","cen"): o+=f"{n}lo:\t.lobytes "+",".join(f"{n}+{c*64}" for c in range(9))+f"\n{n}hi:\t.hibytes "+",".join(f"{n}+{c*64}" for c in range(9))+"\n"
RZ=[min(255,round(1700/((N-1-y)+4)-22)) for y in range(N)]; o+=tab("roadz",RZ)
o+=tab("half",[round(v*.5) for v in wd])
C1=["..XXXX..",".X....X.",".XXXXXX.","XXXXXXXX","X.XXXX.X","XXXXXXXX","XX....XX","XX....XX"]
def cut(h): return rows(scale(C1,8,h))[::-1]
z=[0]*62; big=cut(10); mid=cut(7); far=[0x3C,0x7E,0x5A,0x3C]; tiny=[0x18,0x18]
o+="cars:\n"+by(z+big+z+mid+z+far+z+tiny+z)
off=[62,62+10+62,62*3+17,62*4+21]; o+=tab("carlo",[v&255 for v in off])+tab("carhi",[v>>8 for v in off])
hl=[max(0,min(11,round(5+3*math.sin(x*.9)+2*math.sin(x*2.3)))) for x in range(20)]
pf=[]
for y in range(12): 
    b=[1 if hl[i]>y else 0 for i in range(20)]; pf.append((sum(b[i]<<(4+i) for i in range(4)),sum(b[4+i]<<(7-i) for i in range(8)),sum(b[12+i]<<i for i in range(8))))
for k in range(3): o+=tab(f"hill{k}",[p[k] for p in pf])
open("t1.inc","w").write(o)
# ---- bank 3: BATTLE
o=com("BATTLE")
def dirs(f): return [round(2*f(a,k)) for a in range(32) for k in range(20)]
A=lambda a: a*math.pi/16
o+="rowlo:\t.lobytes "+",".join("raydx+"+str(a*20) for a in range(32))+"\nrowhi:\t.hibytes "+",".join("raydx+"+str(a*20) for a in range(32))+"\n"
o+=tab("sin32",[round(63*math.sin(A(a))) for a in range(40)])
o+=tab("tall",[max(1,min(12,round(12*6.5/(d+1.5)))) for d in range(64)])
o+=tab("raydx",dirs(lambda a,k: 32*(math.cos(A(a))-math.sin(A(a))*(k-9.5)/9.5*.72)))
def robot(h): 
    a=["..XXXX..",".XXXXXX.",".X.XX.X.",".XXXXXX.","...XX...","XXXXXXXX","X.XXXX.X","X.XXXX.X","X.XXXX.X","..XXXX..","..XXXX..","..X..X..","..X..X..",".XX..XX."]; return rows(scale(a,8,h))[::-1]
# 64 lines around the middle, line 0 is the lowest
def robs():
    r=""
    for n,h,foot in (("rob0",50,32-26),("rob1",32,32-17),("rob2",18,32-10)):
        v=[0]*foot+robot(h); r+="\tali 64\n"+tab(n,(v+[0]*64)[:64])
    return r+"none:\t.res 64,0\n"
o+=robs()+"\tali 256\n"+tab("maze",MAZE)
open("t3.inc","w").write(o)
