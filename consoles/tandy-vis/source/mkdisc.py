# mkdisc.py GAME DATA ISO : our own small writer for a disc with three files; the program has to begin at sector 20
import sys,struct
game,data,out=sys.argv[1:]; g=open(game,'rb').read(); d=open(data,'rb').read(); assert len(g)<=30*2048,len(g); g+=bytes(30*2048-len(g))
t=b"TANDY VIS BENCHMARK, VERSION 1\r\nThis disc starts by itself in an emulator that has our start file.\r\nLicense: PolyForm Noncommercial 1.0.0\r\n"
both=lambda v:struct.pack("<I",v)+struct.pack(">I",v); two=lambda v:struct.pack("<H",v)+struct.pack(">H",v)
def rec(name,at,size,dir_=0): r=b"\0"+both(at)+both(size)+bytes((126,12,24,0,0,0,0))+bytes((dir_*2,0,0))+two(1)+bytes((len(name),))+name; r+=bytes(len(r)+1&1); return bytes((len(r)+1,))+r
files=[(b"DATA.BIN;1",51,d),(b"GAME.BIN;1",20,g),(b"README.TXT;1",50,t)]; end=51+(len(d)+2047)//2048+150
root=rec(b"\0",19,2048,1)+rec(b"\1",19,2048,1)+b"".join(rec(n,a,len(b)) for n,a,b in files)
date=b"2026122400000000\0"; none=b"0"*16+b"\0"
def vd(): return b"\1CD001\1\0"+b" "*32+b"VIS_BENCHMARK".ljust(32)+bytes(8)+both(end)+bytes(32)+two(1)+two(1)+two(2048)+both(10)+struct.pack("<II",18,0)+struct.pack(">I",18)+bytes(4)+rec(b"\0",19,2048,1)+b" "*(128*4+37*3)+date+date+none+none+b"\1\0"
im=bytearray(end*2048)
def put(s,b): im[s*2048:s*2048+len(b)]=b
put(16,vd()); put(17,b"\xffCD001\1"); put(18,b"\1\0"+struct.pack("<I",19)+b"\1\0\0\0"); put(19,root)
for n,a,b in files: put(a,b)
open(out,'wb').write(im); print("disc",len(im))
