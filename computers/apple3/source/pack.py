# pack.py g.bin OUT.po : a disk of 140 KB, blocks one after the other
import sys,subprocess as s
b=open(sys.argv[1],"rb").read(); n=-(-len(b)//4096); print("program",len(b),"bytes of 32768,",n,"tracks"); assert n<=8
open("tracks.inc","w").write("TRACKS = %d\n"%n); open("boot.cfg","w").write("MEMORY { A: start=$A000,size=$200,file=%O; } SEGMENTS { CODE: load=A,type=ro; }")
s.check_call("ca65 boot.s -o boot.o && ld65 -C boot.cfg -o boot.bin boot.o",shell=True); a=open("boot.bin","rb").read(); assert len(a)<=512
open(sys.argv[2],"wb").write((a.ljust(4096,b"\0")+b).ljust(143360,b"\0"))
