# pack.py g.bin OUT : Motorola S records: 32 bytes a line for the memory from 4440 to 9FFF, and the first address to run
import struct,sys
d=open(sys.argv[1],"rb").read(); i=0; P=[]
while d[i]==0:
    n,a=struct.unpack(">HH",d[i+1:i+5])
    if n and a<0xA000: P.append((a,d[i+5:i+5+n])); assert a+n<=0xA000
    elif n: assert not any(d[i+5:i+5+n]) and a+n<0xDF00
    i+=5+n
print("program",sum(len(b) for a,b in P))
def rec(k,a,d): r=bytes([len(d)+3])+a.to_bytes(2,"big")+d; return f"S{k}{r.hex().upper()}{~sum(r)&255:02X}\n"
open(sys.argv[2],"w",newline="").write(rec(0,0,b"BENCH")+"".join(rec(1,a+i,b[i:i+32]) for a,b in P for i in range(0,len(b),32))+rec(9,0x4440,b""))
