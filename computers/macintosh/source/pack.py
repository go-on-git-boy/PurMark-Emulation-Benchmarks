# pack.py BIN OUT BOOT.S : the boot blocks and the program on an 800 KB disk
import subprocess,sys
b=open(sys.argv[1],"rb").read(); b+=bytes(-len(b)%512); G="m68k-linux-gnu-"
subprocess.check_call([G+"as","-m68000","--defsym","SIZE=%d"%len(b),sys.argv[3],"-o","boot.o"]); subprocess.check_call([G+"objcopy","-O","binary","-j",".text","boot.o","boot.bin"])
k=open("boot.bin","rb").read(); d=k+bytes(1024-len(k))+b; open(sys.argv[2],"wb").write(d+bytes(819200-len(d)))
