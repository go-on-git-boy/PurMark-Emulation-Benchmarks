# pack.py BIN OUT BOOT.S : the boot sector and the program from the second sector on, 77 tracks of 2 sides of 8 sectors of 1024 bytes (.hdm)
import subprocess,sys
b=open(sys.argv[1],"rb").read()
subprocess.check_call(["as","--32","--defsym","SECTORS=%d"%-(-len(b)//1024),sys.argv[3],"-o","boot.o"]); subprocess.check_call(["objcopy","-O","binary","-j",".text","boot.o","boot.bin"])
k=open("boot.bin","rb").read(); d=k+bytes(1024-len(k))+b; open(sys.argv[2],"wb").write(d+bytes(1261568-len(d)))
