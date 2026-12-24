# card.py GAME.elf OUT.zip OUT.arcadedef : the game as the one file of a memory card (8 MB with check bytes, as a System 246 start card is read out)
import sys,struct,zipfile,json
elf=open(sys.argv[1],"rb").read(); C=1024; card=bytearray(b"\xff"*(8192*C)); FREE=0x7fffffff; END=0xffffffff; OFF=41
def put(n,d): card[n*C:n*C+len(d)]=d
sup=bytearray(b"\xff"*C); sup[:0x152]=bytes(0x152); sup[0:28]=b"Sony PS2 Memory Card Format "; sup[28:40]=b"1.2.0.0".ljust(12,b"\0")
struct.pack_into("<4H6I",sup,0x28,512,2,16,0xff00,8192,OFF,8135,0,1023,1022); struct.pack_into("<I",sup,0x50,8); struct.pack_into("<32I",sup,0xd0,*[END]*32); sup[0x150]=2; sup[0x151]=0x52; put(0,sup)
put(8,struct.pack("<32I",*range(9,41)))
n=(len(elf)+C-1)//C; fat=[FREE]*8192; fat[0]=0x80000001; fat[1]=END
for i in range(n): fat[2+i]=0x80000000|(3+i) if i<n-1 else END
put(9,struct.pack("<8192I",*fat))
T=struct.pack("<BBBBBBH",0,0,0,0,24,12,2026)
def entry(mode,length,cluster,name): return (struct.pack("<HHI",mode,0,length)+T+struct.pack("<II",cluster,0)+T).ljust(64,b"\0")+name.encode().ljust(448,b"\0")
put(OFF,entry(0x8427,3,0,".")+entry(0x8427,0,0,"..")+entry(0x8497,len(elf),2,"BENCH")); put(OFF+2,elf)
par=[bin(b).count("1")&1 for b in range(256)]; col=[sum(par[b&m]<<i for i,m in enumerate((0x55,0x33,0x0f,0,0xaa,0xcc,0xf0))) for b in range(256)]
def ecc(d):
    a,b,c=0x77,0x7f,0x7f
    for i,x in enumerate(d):
        a^=col[x]
        if par[x]: b^=~i; c^=i
    return bytes((a&255,b&127,c&127))
out=bytearray(); empty=b"\xff"*512
for p in range(16384):
    d=bytes(card[p*512:p*512+512]); out+=d+(b"\xff"*16 if d==empty and p else b"".join(ecc(d[k:k+128]) for k in range(0,512,128))+bytes(4))
z=zipfile.ZipFile(sys.argv[2],"w",zipfile.ZIP_DEFLATED); i=zipfile.ZipInfo("bench246.bin",(2026,12,24,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,bytes(out),compresslevel=9); z.close()
json.dump({"id":"bench246","name":"System 246 Benchmark","driver":"sys246","dongle":{"name":"bench246.bin"},"boot":"ac0:BENCH"},open(sys.argv[3],"w"),indent=1)
