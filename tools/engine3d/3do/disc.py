# disc.py PROGRAM MUSIC OUT.iso : the disc: a label, a list of what is on it, and two parts that the console puts into its memory:
# the music (to the top of the memory) and then the program, which is started.
import sys,struct
prog,music=(open(f,"rb").read() for f in sys.argv[1:3]); pad=lambda b,n:b+bytes(-len(b)%n)
prog,music=pad(prog,4),pad(music,4); at=(0x200000-len(music))&~0xFFF
def part(a,d): return bytes(8)+struct.pack(">II",a,len(d))+d+bytes(4)
os_,misc=part(0x10000,prog),part(at,music)
print("program",len(prog),"music",len(music),"at",hex(at))
assert 0x10000+len(prog)<=0xA0000 and 0xA0000+len(misc)+2048<=at and 0xA0000+len(os_)+2048<=at
n=lambda s:s.encode().ljust(32,b"\0"); nm=(len(misc)+2047)//2048; no=(len(os_)+2047)//2048; blocks=max(600,2+nm+no)
label=bytes([1])+b"\x5A"*5+bytes([1,0])+n("own work, plays by itself")+n("BENCHMARK")+struct.pack(">IIIIII",0x33444F42,2048,blocks,0x42454E43,1,2048)+struct.pack(">I",0)+struct.pack(">8I",*[blocks-1]*8); assert len(label)==132,len(label)
tag=lambda kind,off,size:struct.pack(">BBBBBBBBIIIIII",0x0F,kind,1,0,0,0,0,0,off,size,0,0,0,0)
tags=tag(0x07,1+nm,len(os_))+tag(0x10,1,len(misc))+bytes(32)
o=pad(label,2048)+pad(tags,2048)+pad(misc,2048)+pad(os_,2048); o+=bytes(blocks*2048-len(o)); open(sys.argv[3],"wb").write(o)
