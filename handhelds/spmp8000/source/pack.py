# pack.py game.raw OUT.bin : the head of an "NGame1.0" file; the first 1024 bytes behind it are scrambled as the console wants it (sixteen rounds of the public DES tables, counted from the lowest bit)
import sys,struct
IP=[(58,60,62,64,57,59,61,63)[i//8]-8*(i%8) for i in range(64)]; FP=[IP.index(i+1)+1 for i in range(64)]
E=[(4*(i//6)+i%6-1)%32+1 for i in range(48)]
P=[16,7,20,21,29,12,28,17,1,15,23,26,5,18,31,10,2,8,24,14,32,27,3,9,19,13,30,6,22,11,4,25]
P1=[57,49,41,33,25,17,9,1,58,50,42,34,26,18,10,2,59,51,43,35,27,19,11,3,60,52,44,36,63,55,47,39,31,23,15,7,62,54,46,38,30,22,14,6,61,53,45,37,29,21,13,5,28,20,12,4]
P2=[14,17,11,24,1,5,3,28,15,6,21,10,23,19,12,4,26,8,16,7,27,20,13,2,41,52,31,37,47,55,30,40,51,45,33,48,44,49,39,56,34,53,46,42,50,36,29,32]
S=[[int(c,16) for c in s] for s in ("e4d12fb83a6c59070f74e2d1a6cb953841e8d62bfc973a50fc8249175b3ea06d","f18e6b34972dc05a3d47f28ec01a69b50e7ba4d158c6932fd8a13f42b67c05e9","a09e63f51dc7b428d709346a285ecbf1d6498f30b12c5ae71ad069874fe3b52c","7de3069a1285bc4fd8b56f03472c1ae9a690cb7df13e52843f06a1d8945bc72e","2c417ab6853fd0e9eb2c47d150fa3986421bad78f9c5630eb8c71e2d6f09a453","c1af92680d34e75baf427c9561de0b389ef528c3704a1db6432c95fabe17608d","4b2ef08d3c975a61d0b7491ae35c2f8614bdc37eaf6805926bd814a7950fe23c","d2846fb1a93e50c71fd8a374c56b0e927b419ce206adf35821e74a8dfc90356b")]
T=lambda b,t:[b[i-1] for i in t]; bits=lambda B:[B[i>>3]>>(i&7)&1 for i in range(len(B)*8)]
KEY=bytes.fromhex("6e2d702a384b474d"); k=T(bits(KEY),P1); K=[]
for n in (1,1,2,2,2,2,2,2,1,2,2,2,2,2,2,1): k=k[n:28]+k[:n]+k[28+n:]+k[28:28+n]; K.append(T(k,P2))
def f(r,s):
    e=[a^b for a,b in zip(T(r,E),s)]; o=[]
    for i in range(8): c=e[i*6:i*6+6]; v=S[i][(c[0]*2+c[5])*16+c[1]*8+c[2]*4+c[3]*2+c[4]]; o+=[v>>j&1 for j in range(4)]
    return T(o,P)
def block(b):
    b=T(bits(b),IP); l,r=b[:32],b[32:]
    for s in K: l,r=r,[a^c for a,c in zip(l,f(r,s))]
    b=T(l+r,FP); return bytes(sum(b[i*8+j]<<j for j in range(8)) for i in range(8))
p=open(sys.argv[1],"rb").read(); p+=bytes(-len(p)%16)
h=bytearray(128); h[0:8]=b"NGame1.0"; h[8:12]=struct.pack("<I",0x80000000); h[12:19]=b"Sunplus"; h[0x1C:0x24]=b"SPMP8000"; h[0x2C:0x2C+18]=b"SPMP8000 Benchmark"; h[0x44:0x4C]=b"Sunmedia"; h[0x70:0x74]=b"1.00"; h[0x74:0x78]=struct.pack("<I",len(p)); h[0x78:0x7C]=struct.pack("<I",len(p))
open(sys.argv[2],"wb").write(bytes(h)+b"".join(block(p[i:i+8]) for i in range(0,1024,8))+p[1024:]); print("file",len(p)+128)
