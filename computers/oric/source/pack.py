# pack.py g.bin OUT.tap : a tape file; the program starts itself after CLOAD""
import sys
b=open(sys.argv[1],"rb").read(); a=0x500; e=a+len(b); print("size",len(b),"end",hex(e)); assert e<0x9E00
open(sys.argv[2],"wb").write(b"\x16"*8+b"\x24\0\0\x80\xC7"+(e-1).to_bytes(2,"big")+a.to_bytes(2,"big")+b"\0BENCHMARK\0"+b)
