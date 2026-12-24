# disk.py OUT TOTAL : the program was linked for two addresses: where the two differ stands an address. Packs program and list, makes the start sectors
import struct,subprocess,sys
a=open("0.bin","rb").read(); b=open("65536.bin","rb").read(); assert len(a)==len(b); at=[i-1 for i in range(len(a)) if a[i]!=b[i]]
for i in at: assert struct.unpack(">I",b[i:i+4])[0]-struct.unpack(">I",a[i:i+4])[0]==65536,hex(i)
image=len(a); assert image%2==0; open("all.bin","wb").write(a+b"".join(struct.pack(">I",i) for i in at)+b"\xff"*4); print(subprocess.check_output([sys.executable,"pack.py","all.bin","packed"]).decode().strip(),"addresses",len(at),"memory",sys.argv[2])
p=open("packed","rb").read(); n=len(p); p+=bytes(-n%512); assert int(sys.argv[2])>image+4*len(at)+4; G="m68k-linux-gnu-"
subprocess.check_call([G+"as","-m68000","--defsym",f"SIZE={len(p)}","--defsym",f"PACKED={n}","--defsym",f"IMAGE={image}","--defsym",f"TOTAL={sys.argv[2]}","boot.s","-o","boot.o"]); subprocess.check_call([G+"objcopy","-O","binary","-j",".text","boot.o","boot.bin"])
k=bytearray(open("boot.bin","rb").read()); assert len(k)<=1024; k+=bytes(1024-len(k)); s=0
for (v,) in struct.iter_unpack(">I",bytes(k)):
    s+=v
    if s>0xFFFFFFFF: s-=0xFFFFFFFF
struct.pack_into(">I",k,4,s^0xFFFFFFFF); d=bytes(k)+p; assert len(d)<=901120,len(d); open(sys.argv[1],"wb").write(d+bytes(901120-len(d)))
