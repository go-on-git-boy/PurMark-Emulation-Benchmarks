# pack.py game.elf OUT.vxp : the program with the page about it that a .vxp file has at its end
import sys,struct
b=open(sys.argv[1],'rb').read(); b+=bytes(-len(b)%4); at=len(b); w=lambda s:(s+'\0').encode('utf-16-le')
for k,v in((1,w('Emulator Benchmark ROMs')),(4,w('MRE Phone Benchmark')),(5,bytes([0,0,0,1])),(15,struct.pack('<I',1024)),(0,b'')): b+=struct.pack('<II',k,len(v))+v
open(sys.argv[2],'wb').write(b+struct.pack('<III',at,0,0))
