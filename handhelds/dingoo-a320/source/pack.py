# pack.py ELF OUT.app : the console's file: a list of system calls, a list of own names, the program
import sys,struct,subprocess
elf,out=sys.argv[1:]; S={l.split()[2]:int(l.split()[0],16)&0xFFFFFFFF for l in subprocess.run(["mipsel-linux-gnu-nm",elf],capture_output=True,text=True).stdout.splitlines() if len(l.split())==3}
subprocess.run(["mipsel-linux-gnu-objcopy","-O","binary","-j",".text",elf,"build/game.bin"],check=True); raw=open("build/game.bin","rb").read(); raw+=bytes(-len(raw)%16)
def table(names):
    s=b""; e=b""
    for n in names: e+=struct.pack("<IIII",len(s),0,0x20000 if n!="AppMain" else 0,S[n]); s+=n.encode()+b"\0"
    return (struct.pack("<IIII",len(names),0,0,0)+e+s).ljust((16+len(e)+len(s)+15)//16*16,b"\0")
I=table(["lcd_get_frame","lcd_set_frame","GetTickCount","udelay","waveout_open","waveout_can_write","waveout_write","fsys_fopen","fsys_fread","fsys_fwrite","fsys_fclose"]); X=table(["AppMain"]); a=0x100; b=a+len(I); c=b+len(X)
h=bytearray(0x100); base=0x80A00000
def chunk(at,*v): h[at:at+4]=v[0]; h[at+4:at+4*len(v)]=struct.pack("<%dI"%(len(v)-1),*v[1:])
chunk(0,b"CCDL",0x10000,0x10001,0); chunk(0x20,b"IMPT",8,a,len(I)); chunk(0x40,b"EXPT",9,b,len(X)); chunk(0x60,b"RAWD",1,c,len(raw),0,S["_start"],base,S["end_"]-base)
open(out,"wb").write(bytes(h)+I+X+raw); print("program",len(raw),"in memory",S["end_"]-base)
