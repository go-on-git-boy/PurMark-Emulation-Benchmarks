# pack.py ELF BIN OUT : a TOS program (with its list of addresses to correct) in the AUTO folder of a 720 KB disk
import subprocess,struct,sys
elf,b,out=sys.argv[1:]; b=open(b,"rb").read(); S=dict((l.split()[2],int(l.split()[0],16)) for l in subprocess.check_output(["m68k-linux-gnu-nm",elf],text=True).splitlines() if len(l.split())==3)
R=sorted({int(l.split()[0],16) for l in subprocess.check_output(["m68k-linux-gnu-readelf","-rW",elf],text=True).splitlines() if "R_68K_32 " in l}); R=[r for r in R if r<len(b)]
assert not any(r&1 for r in R)
f=bytearray(struct.pack(">I",R[0])); at=R[0]
for r in R[1:]:
    d=r-at; at=r
    while d>254: f.append(1); d-=254
    f.append(d)
f.append(0)
prg=struct.pack(">HIIIIIIH",0x601A,len(b),0,S["_bss_end"]-S["_bss_start"],0,0,0,0)+b+bytes(f)
# the disk: 2 sides, 80 tracks, 9 sectors, clusters of 2 sectors
CL=1024; FAT=5; DIR=7; img=bytearray(1440*512); img[0:2]=b"\x60\x1c"; img[8:11]=b"BEN"; struct.pack_into("<HBHBHHBHHHH",img,11,512,2,1,2,112,1440,0xF9,FAT,9,2,0)
fat=[0xFF9,0xFFF]; data=bytearray()
def put(d):
    n=-(-len(d)//CL); first=len(fat); fat.extend([first+i+1 for i in range(n-1)]+[0xFFF]); data.extend(d+bytes(n*CL-len(d))); return first
ent=lambda n,a,c,s: n.ljust(11).encode()+bytes([a])+bytes(10)+struct.pack("<HHHI",0,0x5821,c,s)
c=put(prg); d=put(ent(".",16,3,0)+ent("..",16,0,0)+ent("BENCH   PRG",0,c,len(prg)))
# '.' has to name its own cluster
data[(d-2)*CL+26:(d-2)*CL+28]=struct.pack("<H",d)
g=bytearray(FAT*512); 
for i,v in enumerate(fat):
    o=i*3//2
    if i&1: g[o]|=(v&15)<<4; g[o+1]=v>>4
    else: g[o]=v&255; g[o+1]|=v>>8
img[512:512+len(g)]=g; img[512+FAT*512:512+2*FAT*512]=g; o=(1+2*FAT)*512; e=ent("AUTO",16,d,0); img[o:o+32]=e; o+=DIR*512; img[o:o+len(data)]=data; open(out,"wb").write(img)
