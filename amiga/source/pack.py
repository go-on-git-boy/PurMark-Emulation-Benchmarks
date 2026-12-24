# pack.py BIN OUT : the boot sectors (with their sum) and the program on an 880 KB disk
import subprocess,struct,sys
b=open(sys.argv[1],"rb").read(); b+=bytes(-len(b)%512); G="m68k-linux-gnu-"
subprocess.check_call([G+"as","-m68000",f"--defsym","SIZE=%d"%len(b),sys.argv[3],"-o","boot.o"]); subprocess.check_call([G+"objcopy","-O","binary","-j",".text","boot.o","boot.bin"])
k=bytearray(open("boot.bin","rb").read()); k+=bytes(1024-len(k)); s=0
for (v,) in struct.iter_unpack(">I",bytes(k)):
    s+=v
    if s>0xFFFFFFFF: s-=0xFFFFFFFF
struct.pack_into(">I",k,4,s^0xFFFFFFFF); d=bytes(k)+b; open(sys.argv[2],"wb").write(d+bytes(901120-len(d)))
