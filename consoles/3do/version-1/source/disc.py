# disc.py PROGRAM DATA DATAADDRESS OUT.iso : the disc: a label, a list of what is on it, and one part that is put into the memory and started
import sys,struct
prog,data=(open(f,"rb").read() for f in sys.argv[1:3]); at=int(sys.argv[3],0); pad=lambda b,n:b+bytes(-len(b)%n)
prog,data=pad(prog,4),pad(data,4)
part=bytes(8)+struct.pack(">II",0x10000,len(prog))+prog+struct.pack(">II",at,len(data))+data+bytes(4)
top=0xA0000+len(part); print("program",len(prog),"data",len(data),"waits up to",hex(top),"data ends",hex(at+len(data))); assert top<=at and at+len(data)<=0x1FFF00 and 0x10000+len(prog)<0xA0000
n=lambda s:s.encode().ljust(32,b"\0"); blocks=max(400,3+(len(part)+2047)//2048)
label=bytes([1])+b"\x5A"*5+bytes([1,0])+n("own work, plays by itself")+n("BENCHMARK")+struct.pack(">IIIIII",0x33444F42,2048,blocks,0x42454E43,1,2048)+struct.pack(">I",0)+struct.pack(">8I",*[blocks-1]*8); assert len(label)==132,len(label)
tag=lambda kind,off,size:struct.pack(">BBBBBBBBIIIIII",0x0F,kind,1,0,0,0,0,0,off,size,0,0,0,0)
tags=tag(0x07,1,len(part))+tag(0x0F,0,0)+bytes(32)
o=pad(label,2048)+pad(tags,2048)+pad(part,2048); o+=bytes(blocks*2048-len(o)); open(sys.argv[4],"wb").write(o)
