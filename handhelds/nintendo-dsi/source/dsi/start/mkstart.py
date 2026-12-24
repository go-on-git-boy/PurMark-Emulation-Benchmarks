# mkstart.py MELONDS_SOURCE OUT_FOLDER BIG.bin SMALL.bin : makes the start files that the melonDS DS core asks for in DSi mode. Nothing in them is the
# maker's: two small programs (bios.s), a settings memory with only our own settings, and an empty storage with four small files of our own.
# The storage has to be scrambled the way the emulator reads it. How that is done is read from the emulator's own source, so no key stands here.
import sys,re,struct,hashlib,os
from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes
src,out,big,small=sys.argv[1:5]; os.makedirs(out,exist_ok=True); big=open(big,"rb").read(); small=open(small,"rb").read()
W=lambda n,b: open(os.path.join(out,n),"wb").write(b)
W("dsi_bios9.bin",big.ljust(0x10000,b"\0")); W("dsi_bios7.bin",small.ljust(0x10000,b"\0")); W("bios9.bin",big.ljust(0x1000,b"\0")); W("bios7.bin",small.ljust(0x4000,b"\0"))
def crc(b,c=0xffff):
    for x in b:
        c^=x
        for _ in range(8): c=c>>1^(0xA001 if c&1 else 0)
    return c
# ---- settings memory, 256 KB
f=bytearray(b"\xff"*0x40000); f[:0x200]=bytes(0x200); f[8:12]=b"OWN1"; f[0x1D]=0x57; f[0x1E]=f[0x1F]=0xff; struct.pack_into("<H",f,0x20,0x3FE00>>3); struct.pack_into("<H",f,0x2C,0x138); f[0x36:0x3C]=bytes([2,0,0,0,0,1])
struct.pack_into("<H",f,0x3C,0x3FFE); struct.pack_into("<H",f,0x2A,crc(f[0x2C:0x2C+0x138],0))
u=bytearray(256); u[0]=5; u[3]=u[4]=1; u[6:16]="BENCH".encode("utf-16le"); u[0x1A]=5; struct.pack_into("<H",u,0x64,0x31); u[0x62]=255; u[0x63]=191; struct.pack_into("<HH",u,0x5E,255<<4,191<<4)
u[0x74]=1; u[0x75]=1; struct.pack_into("<H",u,0x76,0x7F); struct.pack_into("<H",u,0x72,crc(u[:0x70])); struct.pack_into("<H",u,0xFE,crc(u[0x74:0xFE])); f[0x3FE00:0x3FF00]=u; f[0x3FF00:]=u; W("dsi_firmware.bin",f)
# ---- storage: files in a FAT16 volume
hs=bytearray(0x4000); struct.pack_into("<I",hs,0x88,0x7F); hs[0x90]=1; hs[0x91:0x9C]=b"BENCHMARK\0\0"
cfg=bytearray(0x1B0); cfg[0x80]=1; cfg[0x81]=1; struct.pack_into("<I",cfg,0x84,0x128); struct.pack_into("<I",cfg,0x88,0x0100000F); cfg[0x8D]=49; cfg[0x8E]=1; cfg[0xCE]=cfg[0xCF]=1; cfg[0:20]=hashlib.sha1(bytes(cfg[0x88:0x1B0])).digest(); cfg=bytes(cfg).ljust(0x4000,b"\xff")
files=[("SYS",[("HWINFO_S","DAT",bytes(hs)),("HWINFO_N","DAT",bytes(0x9C))]),("SHARED1",[("TWLCFG0","DAT",cfg),("TWLCFG1","DAT",cfg)])]
SPC=32; CL=SPC*512; NCL=8000; FATS=32; ROOT=32; fat=[0xFFF8,0xFFFF]; data=b""
def add(b):
    global data
    if not b: return 0
    n=-(-len(b)//CL); c=len(fat); fat.extend([c+i+1 for i in range(n-1)]+[0xFFFF]); data+=b.ljust(n*CL,b"\0"); return c
def entry(name,ext,attr,c,size): return name.ljust(8).encode()+ext.ljust(3).encode()+bytes([attr])+bytes(10)+struct.pack("<HHHI",0,0x5A21,c,size) # 1 January 2025
root=b""
for d,fs in files:
    es=b"".join(entry(n,e,32,add(b),len(b)) for n,e,b in fs); me=len(fat); add((entry(".","",16,me,0)+entry("..","",16,0,0)+es).ljust(CL,b"\0")); root+=entry(d,"",16,me,0)
total=1+2*FATS+ROOT+NCL*SPC
boot=bytearray(512); boot[0:3]=b"\xeb\x3c\x90"; boot[3:11]=b"BENCHMRK"; struct.pack_into("<HBHBHHBHHHII",boot,11,512,SPC,1,2,ROOT*16,0,0xF8,FATS,32,16,0,total); boot[36]=0x80; boot[38]=0x29; boot[43:54]=b"BENCHMARK  "; boot[54:62]=b"FAT16   "; boot[510:512]=b"\x55\xaa"
ft=struct.pack("<%dH"%len(fat),*fat).ljust(FATS*512,b"\0"); vol=bytes(boot)+ft+ft+root.ljust(ROOT*512,b"\0")+data
# ---- scrambled as the emulator does it
nand=open(src+"/src/DSi_NAND.cpp").read(); aes=open(src+"/src/DSi_AES.cpp").read(); nums=lambda s:[int(x,16) for x in re.findall(r"0x([0-9A-Fa-f]+)",s)]
base=int(re.search(r"baseaddr = 0x([0-9A-F]+)",nand)[1],16); block=nand[nand.index("keyX[0] = (u32)ConsoleID"):nand.index("FATKey.data(), tmp")]; xs=[int(re.search(r"keyX\[%d\] = [^;]*\^ 0x([0-9A-F]+)"%i,block)[1],16) for i in (4,8)]; ys=[int(re.search(r"keyY\[%d\] = 0x([0-9A-F]+)"%i,block)[1],16) for i in (0,4,8,12)]
k=nums(re.search(r"key_const\[16\] = \{([^}]*)\}",aes)[1]); rot=int(re.search(r"ROL16\(tmp, (\d+)\)",aes)[1])
cid=b"OWN START FILES\0"; con=0x0123456789ABCDEF; lo,hi=con&0xffffffff,con>>32
x=int.from_bytes(struct.pack("<4I",lo,lo^xs[0],hi^xs[1],hi),"little"); y=int.from_bytes(struct.pack("<4I",*ys),"little"); M=(1<<128)-1; n=((x^y)+int.from_bytes(bytes(k),"big"))&M; n=((n<<rot)|(n>>(128-rot)))&M; key=n.to_bytes(16,"big")
iv=(int.from_bytes(hashlib.sha1(cid).digest()[:16],"little")+(base>>4))&M; ks=Cipher(algorithms.AES(key),modes.CTR(iv.to_bytes(16,"big"))).encryptor().update(bytes(len(vol)))
enc=b"".join(bytes(a^b for a,b in zip(vol[i:i+16],ks[i:i+16][::-1])) for i in range(0,len(vol),16)); foot=b"DSi eMMC CID/CPU"+cid+struct.pack("<Q",con)
with open(os.path.join(out,"dsi_nand.bin"),"wb") as o: o.truncate(0xF000000+0x40); o.seek(base); o.write(enc); o.seek(0xF000000); o.write(foot.ljust(0x40,b"\0"))
