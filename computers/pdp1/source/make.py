# make.py OUT.rim [MAP] : compiles game.c for the PDP-1 and writes the paper tape: a short loader for the read-in switch, then the program
import sys,os,tempfile
H=os.path.dirname(os.path.abspath(__file__)); K=[p for p in (H+"/commonvm",H+"/../commonvm") if os.path.exists(p)][0]; sys.path[:0]=[H,K]
import c16,gen1,tables,settings
T=tempfile.mkdtemp(); tables.write(T+"/tables.h",settings.TEXT)
c=c16.dead(c16.compile([H+"/game.c"],inc=[T,H],wordsize=1)); used=" ".join(str(x) for x in c.code)
o=["\tJMP\tSTART",open(H+"/start.asm").read(),gen1.gen(c.code),"PICS:\tDW\t"+",".join(map(str,tables.PICS))]
for a,v in c.data:
    if f"'{a}'" in used: o.append(f"v.{a}:\tDW\t"+",".join(str(x) for _,x in v))
for a,z in c.bss:
    if f"'{a}'" in used or a in("mulf.0","mulf.1","mull.0","mull.1","at_.0"): o.append(f"v.{a}:\tDS\t{z}")
for n in ("line_x","line_y","line_a","line_b","line_n","show_x","show_y","show_p","show_s"): o.append(f"v.{n}:\tDS\t1")
TOP=0o7760; M,S=gen1.assemble("\n".join(o),4,TOP); print("program",len(M),"words, with its numbers up to",S["END"],"of",TOP)
if len(sys.argv)>2: open(sys.argv[2],"w").write("".join(f"{v:05o} {k}\n" for k,v in sorted(S.items(),key=lambda x:x[1])))
word=lambda w: bytes(0x80|w>>s&63 for s in (12,6,0))
a0,a1=min(M),max(M)+1; L=TOP; loader=[0o720002,0o720033,0o662001,0o652000,0o600000|L+1,0o720030,0o330000|L+12,0o440000|L+12,0o520000|L+11,0o600000|L,0o600000|S["START"],a1,a0]	# rpb, cks, ril 1, spi i, jmp back, rrb, dio i, idx, sas, jmp. Asks the status, because MAME doesn't wait a second time
t=b"".join(word(0o320000|L+i)+word(w) for i,w in enumerate(loader))+word(0o600000|L)+b"".join(word(M.get(a,0)) for a in range(a0,a1))
open(sys.argv[1],"wb").write(bytes(40)+t+bytes(40))
