# build.py OUT.bin : PurMark for the Microvision. Turns the pictures and riffs written below into data, lays program and data out in memory
# (game.asm, kernel.asm, scenes.asm) and assembles the cartridge. asm.py and i8021.py: our assembler for this processor
import sys,os,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from asm import assemble,image
from i8021 import enc
def bits(s): return int(s.replace(".","0").replace("X","1").ljust(8,"0"),2)
def db(label,v): return f"{label}: db "+",".join(f"${x:02X}" for x in v)+"\n"
# ---- the name, a column in each byte, top row in the highest bit: "Pur", three empty, "Mark"
GLYPH={"P":["XXX","X.X","XXX","X..","X.."],"u":["...","X.X","X.X","X.X","XXX"],"r":["..","XX","X.","X.","X."],
 "M":["X...X","XX.XX","X.X.X","X...X","X...X"],"a":["..","XX",".X","XX","XX"],"k":["X..","X.X","XX.","XX.","X.X"]}
def cols(word):
    o=[]
    for n,c in enumerate(word):
        g=GLYPH[c]
        if n: o.append(0)
        for x in range(len(g[0])): o.append(sum(128>>y for y in range(5) if g[y][x]=="X"))
    return o
NAME=cols("Pur")+[0,0,0]+cols("Mark")+[0]; assert len(NAME)==29
# ---- hex figures, five rows of three points: 15 bits in two bytes
HEX="75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 75755 65656 74447 65556 74747 74744".split()
FONT=sum(([v>>8,v&255] for v in (int("".join(f"{int(c):03b}" for c in g),2)<<1 for g in HEX)),[])
# ---- the riffs: 8 notes for the title and for each scene, in Hz (picked from tools/show/notes.npz)
RIFF=[[93,88,82,174,121,111,108,114],
 [71,138,99,92,88,82,103,89],
 [73,73,72,73,73,83,72,72],
 [89,73,81,73,108,80,89,73],
 [71,102,105,74,92,83,75,89]]
RATE=783.0    # turns of the sending loop a second (measured on the sound of the emulator)
def step(f): return int(round(f*2*256/RATE))
NOTES=[step(f) for r in RIFF for f in r]; assert len(NOTES)==40
# ---- FLIGHT: one link of the chain, repeats every 8 rows: the neck of the cat above goes down into the open mouth of this one
CHAIN=["X......X", "XXXXXXXX", "X.XXXX.X", "XXXXXXXX", "XX....XX", ".XXXXXX.", "...XX...", "...XX..."]
# ---- pictures of up to 8 points width
def half(rows): return [r[:8] for r in rows],[r[8:] for r in rows]
CAT=["..X.........X..",
     "..XX.......XX..",
     "..X.XXXXXXX.X..",
     "XXXXXXXXXXXXXXX",
     ".X.X.X.X.X.X.X.",
     "..X.XXX.XXX.X..",
     "..X..X...X..X..",
     "XXX....X....XXX",
     "..X..XX.XX..X.."]
CL,CR=half(CAT)
SPR={
 "cat_l":CL, "cat_r":[r.ljust(8,".") for r in CR],
 "flag":["XX..XX..","..XX..XX"],
 "eye5":["XXXXX","X...X","X.X.X","X...X","XXXXX"],
 "string":["X","X","X","X"],
 "legs":["X......X","X......X","X......X"],
 "far":["..XXXX..","..X..X.."],
 "cars":["..XXXX..","..X..X..",".XXXXXX.","XX....XX","XXXXXXXX","XX....XX"],
 "mic":["..XXXX..",".X.XX.X.","XXXXXXXX",".X.XX.X.","..XXXX.."],
 "host":["...XX...",".X.XX.X.",".XXXXXX.",".X.XX.X.","..X..X.."],
 "stage":["XXXXXXXX"],
 "laugh":[".XX.","XXXX","X..X","XXXX",".XX.","X..X"],
 "neck":["XXX","X.X","XXX","X.X","XXX","X.X","XXX"],
 "body":[".XXX.","XX.XX","XXXXX"],
 "kit":["X.X","XXX","XXX"],
 "str":["X"],
 "up":[".X.","XXX","X.X"],
 "down":["...",".X.","XXX"],
}
def P(y,x): return y*16+x
LISTS={
 "title":[("cat_l",6,0),("cat_r",6,8)],
 "flight":[("string",0,12),("eye5",4,10)],
 "finish":[("eye5",0,0),("flag",0,6)],
 "crowd":[("mic",0,3),("host",5,3),("stage",10,3)],
 "battle":[("eye5",2,0),("eye5",2,10),("neck",1,6),("body",8,5),("str",7,2),("str",7,12)],
 "band1":[("kit",9,1),("kit",8,11),("up",12,0),("down",12,4),("up",12,8),("down",12,12)],
 "band2":[("kit",8,1),("kit",9,11),("down",12,0),("up",12,4),("down",12,8),("up",12,12)],
}
def data():
    s="        org $300\ngetb:   movp a,@a\n        ret\n"
    s+=db("masks",[255>>i for i in range(8)])
    for n,r in SPR.items(): s+=db("s_"+n,[len(r)]+[bits(x) for x in r])
    for n,l in LISTS.items():
        s+=f"l_{n}: db "+",".join(f"s_{a},${P(y,x):02X}" for a,y,x in l)+",0\n"
    return s
def source():
    r=lambda n:open(H+"/"+n).read()
    s=r("game.asm")+r("kernel.asm")+r("scenes.asm").replace("@NOTES@",db("notes",NOTES)).replace("@FONT@",db("font",FONT)).replace("@NAME@",db("name",NAME)).replace("@CHAIN@",db("chain",[bits(x) for x in CHAIN]))
    return s+data()
# the order in memory: program from 0, the pictures and what reads them from $300
LOW="start battle result font title get1 name flight chain dlist race show out8 crowd note notes gett".split(); HIGH=["getb","blit","cls"]
def program():
    s=re.sub(r"(?m)^\s*org .*\n","",source())
    heads=sorted(LOW+HIGH,key=lambda h:re.search(rf"(?m)^{h}:",s).start())
    pre=s[:re.search(r"(?m)^start:",s).start()]
    at={h:re.search(rf"(?m)^{h}:",s).start() for h in heads}; order=sorted(heads,key=at.get)
    B={h:s[at[h]:(at[order[i+1]] if i+1<len(order) else len(s))] for i,h in enumerate(order)}
    return pre+"        org 0\n"+"".join(B[h] for h in LOW)+"        org $300\n"+"".join(B[h] for h in HIGH)
# every table must lie in the page of the instruction that reads it
def pages(o,S):
    def movp(a,b): return [x for x,v in sorted(o.items()) if a<=x<b and v in(0xA3,0xB3)]
    for table,size,a,b in (("name",29,"get1","name"),("chain",8,"get1","name"),("notes",40,"note","notes"),("font",32,"result","font"),("masks",8,"getb","masks"),("table",6,"go","table"),("every",6,"main","every")):
        for m in movp(S[a],S[b]):
            if m>>8!=S[table]>>8 or m>>8!=(S[table]+size-1)>>8: raise SystemExit(f"table on another page: {table} {S[table]:x} read at {m:x}")
    if S["l_band2"]+20>0x400: raise SystemExit("data too long")
if __name__=="__main__":
    o,S=assemble(program(),enc)
    pages(o,S); n=len(o); top=max(o)+1
    if top>0x400: raise SystemExit(f"too long: ends at {top:x}")
    open(sys.argv[1],"wb").write(image(o,0,0x400,0)); print(n,"bytes used of 1024, ends at",hex(top))
    pages={}
    for a in o: pages[a>>8]=pages.get(a>>8,0)+1
    print("per page",pages)
