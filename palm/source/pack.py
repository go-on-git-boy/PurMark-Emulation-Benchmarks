# pack.py ELF BIN LOADER OUT : a program file for Palm OS (.prc)
import subprocess,struct,sys
elf,b,l,out=sys.argv[1:]; b=open(b,"rb").read(); b+=bytes(len(b)&1); l=open(l,"rb").read(); assert not len(l)&1
S=dict((x.split()[2],int(x.split()[0],16)) for x in subprocess.check_output(["m68k-linux-gnu-nm",elf],text=True).splitlines() if len(x.split())==3)
R=sorted({int(x.split()[0],16) for x in subprocess.check_output(["m68k-linux-gnu-readelf","-rW",elf],text=True).splitlines() if "R_68K_32 " in x}); R=[r for r in R if r<len(b)]
assert not any(r&1 for r in R) and len(b)<65000
size=(S["_bss_end"]+3)&~3; assert size<64000,size
code=l+struct.pack(">IIH",len(b),size,len(R))+b"".join(struct.pack(">H",r) for r in R)+b; assert len(code)<64000,len(code)
name=b"Palm Benchmark"
res=[(b"code",0,struct.pack(">IIIIHHHH",0x28,0,8,0x20,0,0x3F3C,1,0xA9F0)),(b"code",1,code),(b"data",0,struct.pack(">I",19)+bytes(15)+bytes(24)),(b"pref",0,struct.pack(">HII",30,8192,4096)),(b"tAIN",1000,b"Benchmark\0"),(b"tver",1000,b"1\0")]
h=name.ljust(32,b"\0")+struct.pack(">HHIIIIII4s4sIIH",1,1,0xBF000000,0xBF000000,0,0,0,0,b"appl",b"PBmk",0,0,len(res)); at=len(h)+10*len(res)+2; d=b""
for t,i,x in res: h+=struct.pack(">4sHI",t,i,at+len(d)); d+=x+bytes(len(x)&1)
open(out,"wb").write(h+bytes(2)+d); print("prc",len(h)+2+len(d),"memory",size)
