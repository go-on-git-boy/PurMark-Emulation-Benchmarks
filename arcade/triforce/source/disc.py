#!/usr/bin/env python3
"""disc.py GAME.dol OUT.gcm [FOLDER FOR SCRATCH FILES] : a Triforce disc image with our own start program and the file boot.id"""
import struct,subprocess,sys,os
T=sys.argv[3] if len(sys.argv)>3 else '/tmp'; here=os.path.dirname(os.path.abspath(__file__)); dol=open(sys.argv[1],'rb').read(); DOL=0x10000
h=struct.unpack('>57I',dol[:0xe4]); segs=[]
for i in range(18):
    if h[36+i]: segs.append((h[18+i],(h[36+i]+31)&~31,DOL+h[i]))
c='const struct { unsigned a,b,c; } segs[32]={'+','.join('{%#xu,%#xu,%#xu}'%s for s in segs)+'}; const unsigned entry[1]={%#xu};\n'%h[56]
open(T+'/segs.c','w').write(c)
subprocess.run('powerpc-eabi-gcc -mcpu=750 -meabi -msoft-float -G0 -msdata=none -O2 -ffreestanding -nostdlib -Wl,-Ttext=0x81200000 -Wl,-e,start -Wl,--build-id=none -T %s/loader.ld %s/loader.c %s/segs.c -o %s/loader.elf && powerpc-eabi-objcopy -O binary %s/loader.elf %s/loader.bin'%(here,here,T,T,T,T),shell=True,check=True)
ap=open(T+'/loader.bin','rb').read(); ap+=bytes(-len(ap)%32); assert len(ap)<0xd000
b=bytearray(0x1e0); b[0:4]=b'BTID'; b[0x20:0x24]=b'GCAM'; struct.pack_into('>HBB',b,0x28,2026,12,24); b[0x30:0x34]=b'SBZZ'; b[0x38]=0x0e
def put(o,s): b[o:o+len(s)]=s
put(0x60,b'FREEWARE'); put(0x80,b'TRIFORCE BENCHMARK'); put(0xa0,b'game.dol')
dol+=bytes(-len(dol)%32); BID=(DOL+len(dol)+0x7ff)&~0x7ff; FST=(BID+len(b)+0x7ff)&~0x7ff
names=b'boot.id\0game.dol\0'; fst=struct.pack('>III',0x01000000,0,3)+struct.pack('>III',0,BID,len(b))+struct.pack('>III',8,DOL,len(dol))+names
d=bytearray((FST+len(fst)+0x7fff)&~0x7fff)
d[0:6]=b'GZZE00'; struct.pack_into('>I',d,0x1c,0xC2339F3D); t=b'TRIFORCE BENCHMARK'; d[0x20:0x20+len(t)]=t
struct.pack_into('>IIII',d,0x420,DOL,FST,len(fst),len(fst)); struct.pack_into('>I',d,0x440+0x18,1)
d[0x2440:0x244a]=b'2026/12/24'; struct.pack_into('>III',d,0x2450,0x81200000,len(ap),0); d[0x2460:0x2460+len(ap)]=ap
d[DOL:DOL+len(dol)]=dol; d[BID:BID+len(b)]=b; d[FST:FST+len(fst)]=fst; open(sys.argv[2],'wb').write(d); print(len(d),'bytes')
