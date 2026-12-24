# pack.py BIN OUT FOLDER LZ : a cartridge of 16 KB
import subprocess as s,sys
b,o,h,z=sys.argv[1:]; g="m68k-linux-gnu-"
s.check_call("gcc -O2 -w -o lz %s/lz.c && ./lz %s p.lz && cp %s/unlz68.s . && %sas -m68000 %s/cart.s -o cart.o && %sobjcopy -O binary -j .text cart.o cart.bin"%(z,b,z,g,h,g),shell=True)
d=open("cart.bin","rb").read(); print("cartridge",len(d),"of 16384"); assert len(d)<=16384; open(o,"wb").write(d.ljust(16384,b"\xff"))
