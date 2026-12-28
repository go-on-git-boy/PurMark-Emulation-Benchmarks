# pack.py IN OUT : makes the program file of the console from the linked one
import struct,sys
d=open(sys.argv[1],'rb').read(); shoff,=struct.unpack_from('>Q',d,40); shn,shs=struct.unpack_from('>HH',d,60); entry,=struct.unpack_from('>Q',d,24)
S=[struct.unpack_from('>IIQQQQIIQQ',d,shoff+64*i) for i in range(shn)]; names=d[S[shs][4]:]; S={names[s[0]:names.index(b'\0',s[0])].decode():s for s in S if s[2]&2}
def img(ns,base): 
    end=max(S[n][3]+S[n][5] for n in ns); b=bytearray(end-base)
    for n in ns: b[S[n][3]-base:S[n][3]-base+S[n][5]]=d[S[n][4]:S[n][4]+S[n][5]]
    return b
T=['.text','.rodata','.param1','.param2']; D=['.data']; print({n:(hex(s[3]),s[5]) for n,s in S.items()})
for n in S: assert n in T+D+['.bss'],n
text=img(T,0x10000); data=img(D,0x10000000); bss=S['.bss'][3]+S['.bss'][5]-0x10000000 if '.bss' in S else len(data)
off2=(len(text)+0xFFFF)&~0xFFFF; ph=[(1,0x400005,0,0x10000,len(text),len(text),0x10000),(1,0x600006,off2,0x10000000,len(data),max(bss,len(data)),0x10000)]
for t,n in ((0x60000001,'.param1'),(0x60000002,'.param2')): s=S[n]; ph.append((t,0,s[3]-0x10000,s[3],s[5],s[5],8))
h=b'\x7fELF'+bytes([2,2,1,0x66])+bytes(8)+struct.pack('>HHIQQQIHHHHHH',2,21,1,entry,64,0,0,64,56,len(ph),64,0,0)
h+=b''.join(struct.pack('>IIQQQQQQ',p[0],p[1],p[2],p[3],p[3],p[4],p[5],p[6]) for p in ph); assert len(h)<=0x200; text[:len(h)]=h
open(sys.argv[2],'wb').write(bytes(text)+bytes(off2-len(text))+data)
