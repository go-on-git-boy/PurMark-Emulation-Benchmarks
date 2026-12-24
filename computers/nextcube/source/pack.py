# pack.py PROGRAM OUT : a hard disk image with the label of the NeXT computers and the game as the start program
import sys,struct
p=open(sys.argv[1],"rb").read(); p+=bytes(-len(p)%4); SEC=1024; N=1440; FRONT=160
p=struct.pack(">8I",0x00870107,len(p),0,0,0,0x04380000,0,0)+p	# the head of a program: mark, length, start address
assert len(p)<=(FRONT-8)*SEC,len(p)
s=lambda t,n: t.encode().ljust(n,b"\0")
l=struct.pack(">3I",0x646C5633,0,N)+s("BENCHMARK",24)+struct.pack(">2I",0,0x42454E43)+s("Benchmark",24)+s("fixed_rw_scsi",24)+struct.pack(">5I",SEC,2,18,40,3600)+struct.pack(">6H",FRONT,0,0,0,0,0)+struct.pack(">2I",8,8)+s("",24)+s("localhost",32)+b"ab"
for k in range(8): l+=struct.pack(">2i4x",0,N-FRONT)[:8]+struct.pack(">2H",8192,1024)+b"t\0"+struct.pack(">2h",16,4096)+bytes([10,0])+s("",16)+b"\0"+s("4.3BSD",8)+b"\0" if k==0 else struct.pack(">2i2h",-1,-1,-1,-1)+b"\0\0"+struct.pack(">2h",-1,-1)+b"\xff\0"+bytes(26)
assert len(l)==558
c=sum(struct.unpack(">279H",l)); c=(c+(c>>16))&0xFFFF; l+=struct.pack(">H",c)
b=bytearray(N*SEC); b[:len(l)]=l; b[8*SEC:8*SEC+len(p)]=p; b[-4:]=b"END."; open(sys.argv[2],"wb").write(b); print("program",len(p),"bytes")
