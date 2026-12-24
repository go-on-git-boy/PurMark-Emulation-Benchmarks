# disc.py PROG OUT : writes OUT.bin and OUT.cue, a disc of one track: the name of the system, a page about the program, the program
import sys,os,struct
p=open(sys.argv[1],'rb').read(); n=(len(p)+2047)//2048; o=sys.argv[2]
s0=b"PC-FX:Hu_CD-ROM ".ljust(2048,b"\0")
s1=(b"PC-FX BENCHMARK".ljust(32,b"\0")+struct.pack("<IIII",2,n,0x8000,0x8000)+b"BEN\0"+b"OWN WORK, NOT FOR SALE".ljust(60,b"\0")+struct.pack("<IHH",0,0x100,1)+b"20261224").ljust(2048,b"\0")
d=s0+s1+p; d=d.ljust(max(2048*300,(len(d)+2047)//2048*2048),b"\0"); open(o+".bin","wb").write(d)
open(o+".cue","w").write('FILE "%s.bin" BINARY\n  TRACK 01 MODE1/2048\n    INDEX 01 00:00:00\n'%os.path.basename(o))
