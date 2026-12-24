# pack.py game.bin OUTDIR : the archive MAME looks for (names of an existing set, all the content is ours; the program is in it twice, as older versions want other file names)
import sys,zipfile,struct
R=lambda n:open(n,"rb").read()
game,out=R(sys.argv[1]),sys.argv[2]; assert len(game)<=0x80000
prog=(game.ljust(0x80000,b"\xff")+R("data.bin")).ljust(1<<22,b"\xff"); M=1<<21; Z=bytes(M)
# the small processor (M37710): puts what the game leaves in the shared memory into the sound chip. Pairs of register and value in a ring, the game says how far it has written
W=lambda v:bytes((v&255,v>>8))
sub=b"\x78"+b"".join(b"\xA9"+W(v)+b"\x8F"+W(a)+b"\x30" for c in range(4) for a,v in ((0x8002,4|c),(0x8000,0x3F)))+b"\xA2"+W(0) # no interrupts; the four outputs at full strength (MB87078); X = 0
loop=b"\xEC"+W(0x4000)+b"\xF0\xFB"                             # wait until X isn't the writer's place
loop+=b"\xBC"+W(0x4100)+b"\xBD"+W(0x4102)+b"\x99"+W(0x2000)    # Y = register, A = value, store
loop+=b"\x8A\x18\x69"+W(4)+b"\x29"+W(0x0FFF)+b"\xAA"           # next place in the ring
loop+=b"\x80"+bytes((256-len(loop)-2,)); sub+=loop
mcu=bytearray(1<<19); mcu[0xC000:0xC000+len(sub)]=sub; mcu[0xFFFE:0x10000]=W(0xC000)
# the signal processor (TMS320C25): counts, and when it is told to, starts the 3D chip
O=[0xFF80,0x0020]+[0]*0x1E+[0xCE01,0xC800,0xCA00,0x6060,0xED60,0xC9FF, # no interrupts; the low halves of the 3D memory, its last page
   0x207D,0xCC01,0x607D,0x207E,0xF680,0x0026,0x827E,0xFF80,0x0026]      # 26: add one to the counter; told to? then read port 2, which starts it and gives 0
dsp=struct.pack(">%dH"%len(O),*O).ljust(0x2000,b"\0")
files=[("tw2ver%sa.%d"%(d,4-k),prog[k::4]) for d in ("","-") for k in range(4)]+[("tw1data.8k",bytes(mcu)),("c71.bin",dsp),("tokyowar_defaults.nv",bytes(0x2000))]
sp=R("sprites.bin").ljust(M,b"\xff"); T=R("tiles.bin").ljust(M*8,b"\0"); F=b"\xff"*M
for k,n in enumerate(("0.12","1.10","2.8","3.7")): files+=[("tw1scg"+n+c,sp if k==0 else F) for c in "fl"]
for k,(a,b) in enumerate((("8d","12b"),("10d","13b"),("12d","14b"),("13d","16b"),("14d","18b"),("16d","19b"),("18d","18a"),("19d","15a"))): files+=[("tw1cg%d.%s"%(k,n),T[k*M:k*M+M]) for n in (a,b)]
files+=[(n,R("map.bin")) for n in ("tw1ccrl.3d","tw1ccrl.7b")]+[(n,bytes(1<<19)) for n in ("tw1ccrh.1d","tw1ccrh.5b")]
files+=[("tw1ptr%s%d.%s%s"%(c,k,("18","16","15","14")[k],{"l":"k","m":"j","u":"f"}[c]),R("p%s%d.bin"%(c,k))) for c in "lmu" for k in range(4)]+[("tw1wavea.2l",R("wave.bin").ljust(1<<22,b"\0"))]
with zipfile.ZipFile(out+"/tokyowar.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n,b in files: i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b)
