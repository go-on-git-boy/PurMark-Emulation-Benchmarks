# pack.py p.bin OUT : the cartridge, 16 KB at 8000
import sys
p=open(sys.argv[1],"rb").read(); print("program",len(p),"of 16384"); assert len(p)<=16384 and p[:2]==b"UU"; open(sys.argv[2],"wb").write(p.ljust(16384,b"\xff"))
