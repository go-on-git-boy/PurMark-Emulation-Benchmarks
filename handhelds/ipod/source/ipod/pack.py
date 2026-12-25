#!/usr/bin/env python3
# pack.py game.bin out.bin : the firmware file: a free text of 256 bytes, the head, the list of programs at 4200h, the program at 4600h
import sys,struct
g=open(sys.argv[1],'rb').read(); g+=bytes(-len(g)%512); o=bytearray(0x4600)
t=b'IPOD BENCHMARK, A PROGRAM OF ITS OWN FOR EMULATORS. NOT MADE BY APPLE.'; o[:len(t)]=t
o[0x100:0x10c]=b']ih['+struct.pack('<IHH',0x4000,0,3); o[0x4200:0x4228]=b'!ATAsoso'+struct.pack('<8I',0,0x4400,len(g),0x10000000,0,sum(g)&0xffffffff,1,0xffffffff)
open(sys.argv[2],'wb').write(bytes(o)+g); print(len(g),'bytes')
