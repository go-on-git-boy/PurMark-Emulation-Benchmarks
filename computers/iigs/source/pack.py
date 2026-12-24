# pack.py g.bin OUT : a disc of 800 KB that starts by itself, blocks one after the other. A name with .bin gives only the program
import sys,subprocess as s
b=open(sys.argv[1],"rb").read(); print("size",len(b),"end",hex(0xC00+len(b)))
s.check_call("ca65 boot.s -o boot.o && ld65 -t none -S 0x800 -o boot.bin boot.o",shell=True); k=bytearray(open("boot.bin","rb").read()); n=(len(b)+511)//512; k[-1]=n
open(sys.argv[2],"wb").write((bytes(k).ljust(512,b"\0")+b).ljust(800*1024,b"\0"))
