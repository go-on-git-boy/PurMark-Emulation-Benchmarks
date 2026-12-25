# tables.py : figures made of letters, the maze and all other lists. Letters below: r g y b m c w k = colour of the sign; a second picture gives the colour behind it, "." = leave it as it is
import math
COL=dict(k=0,r=1,g=2,y=3,b=4,m=5,c=6,w=7)
def fig(sign,front,back):
    W=max(map(len,sign)); o=[W,len(sign)]
    for a,f,b in zip(sign,front,back):
        a=a.ljust(W,'`'); f=f.ljust(W,'w'); b=b.ljust(W,'.')
        for x,y,z in zip(a,f,b): o+=[0,0] if x=='`' else [ord(x),COL[y]+64 if z=='.' else COL[y]+8*COL[z]]
    return o
FIG=[
 ("S_FOE",["v"],["m"],["."]),
 ("",["\\v/"],["mwm"],[".m."]),
 ("",["\\```/"," \\o/ ".replace(" ","`"),"`/v\\`"],["m```m","`mwm`","`mym`"],[".....","..m..","....."]),
 ("S_UFO",["-"],["k"],["."]),
 ("",["(=)"],["kkk"],[".w."]),
 ("",["`_^_`","(ooo)","`\"\"\"`"],["`kkk`","kykyk","`rrr`"],[".www.","wwwww","....."]),
 ("S_SHIP",["```A```","``/#\\``","<==H==>","``W`W``"],["```w```","``www``","rwwbwwr","``y`y``"],[".......","...b...",".bbwbb.","..r.r.."]),
 ("S_TREE",["|"],["k"],["g"]),("",["^","|"],["k","k"],["g","."]),("",["`^`","^^^","`|`"],["`w`","www","`k`"],[".g.","ggg","..."]),
 ("",["``^``","`/^\\`","/^^^\\","``#``"],["``w``","`www`","wwwww","``r``"],["..g..",".ggg.","ggggg","..k.."]),
 ("S_CAR",["#"],["r"],["w"]),("",["[]"],["ww"],["rr"]),("",["`__`","[==]"],["`cc`","yrry"],[".rr.","rwwr"]),
 ("",["`____`","/____\\","[o==o]"],["`cccc`","wccccw","yywwyy"],[".rrrr.","rrrrrr","rrrrrr"]),
 ("",["`_____`","/_____\\","|O===O|","\"\"```\"\""],["`ccccc`","wcccccw","kywwwyk","kk```kk"],[".bbbbb.","bbbbbbb","bbbbbbb","ww...ww"]),
]
for body in "yrm":
    for legs in ("/ \\","| |","\\ /"): FIG.append(("S_MAN" if body=="y" and legs=="/ \\" else "",["`o`","/#\\",legs.replace(" ","`")],["`w`",body*3,body*3],["...",".%s."%body,"..."]))
FIG+=[("S_BOT",["o"],["w"],["c"]),("",["o","#"],["r","k"],["w","w"]),("",["`_`","[o]","/#\\"],["`r`","krk","wkw"],["...","www",".w."]),
 ("",["``_|_``","`[o-o]`","/|###|\\","|[===]|","`/```\\`"],["``www``","`krkrk`","wkyyykw","wkkkkkw","`w```w`"],[".......",".wwwww.",".wwwww.",".wwwww.","......."])]
def tables():
    T={}; D={}; so=[]; sp=[]
    for n,a,b,c in FIG:
        if n: D[n]=len(so)
        so.append(len(sp)); sp+=fig(a,b,c)
    T["SO"]=so; T["SP"]=sp
    T["SN"]=[round(128*math.sin(i*math.tau/256)) for i in range(256)]
    cl=[[0]*64 for _ in range(5)]
    for x,y,w,h in ((6,1,6,2),(22,2,8,2),(38,1,5,1),(51,3,7,2)):
        for yy in range(5):
            for xx in range(-w,w+1):
                r=(xx/w)**2+((yy-y)/h)**2*.9
                if r<1: cl[yy][(x+xx)%64]=max(cl[yy][(x+xx)%64],1 if r<.72 else 2)
    T["CLOUD"]=sum(cl,[])
    T["HILL"]=[max(0,round(1.6+1.3*math.sin(x*math.tau/32+1)+.9*math.sin(x*math.tau/64*5)+.5*math.sin(x*math.tau/64*11))) for x in range(64)]
    T["GR"]=[ord(c) for c in " , '  \"  .  ; , "[:16]]; T["KR"]=[ord(c) for c in "oO0O"]
    m=["111111111111","1..........1","1.22.33.22.1","1.2......3.1","1....44....1","1.33.44.22.1","1.3......2.1","1...4..4...1","1.2.4..4.3.1","1.2......3.1","1..........1","111111111111"]
    T["MAP"]=[{'.':0,'1':4,'2':1,'3':2,'4':6}[c] for r in m for c in r]
    w=[(1,1),(4,1),(4,3),(8,3),(8,4),(10,4),(10,10),(5,10),(5,6),(3,6),(3,7),(1,7)]; T["WAY"]=[v for p in w for v in p]; D["N_WAY"]=len(w)
    return T,D
