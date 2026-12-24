#!/usr/bin/env python3
# pack.py game.elf out.zip : the program with its list of addresses (benchmark.mod) and the system's page about it (900001.mif), in a zip
import sys,struct,zipfile
e=open(sys.argv[1],'rb').read(); u=lambda f,o: struct.unpack_from('<'+f,e,o)
sh=u('I',32)[0]; shs,shn,shx=u('HHH',46); S=[u('10I',sh+i*shs) for i in range(shn)]; end=max(s[3]+s[5] for s in S if s[2]&2); end=(end+7)&~7; img=bytearray(end); rel=set()
for s in S:
	if s[2]&2 and s[1]==1: img[s[3]:s[3]+s[5]]=e[s[4]:s[4]+s[5]]
for s in S:
	if s[1]!=9 or not S[s[7]][2]&2: continue
	syms=S[s[6]]
	for o in range(s[4],s[4]+s[5],8):
		at,i=u('II',o); t=i&255
		if t==2 and u('IIIBBH',syms[4]+(i>>8)*16)[5]!=0xfff1: rel.add(at)
		elif t in (43,44,47,48): raise SystemExit('an address inside an instruction')
got=[s for s in S if e[S[shx][4]+s[0]:].startswith(b'.data\0')][0]
gs=int(sys.argv[3],16); ge=int(sys.argv[4],16); rel|={a for a in range(gs,ge,4) if struct.unpack_from('<I',img,a)[0]}
text=[s for s in S if e[S[shx][4]+s[0]:].startswith(b'.text\0')][0]; assert all(r>=got[3] for r in rel if r!=-1), [hex(r) for r in rel if r<got[3]][:5]
mod=bytes(img)+struct.pack('<%dI'%len(rel),*sorted(rel))+b'\xff'*4
def resources(items): # (kind, number, bytes)
	head=struct.pack('<4HIIIIII',17,1,1,len(items),32,len(items)*8,32+len(items)*8,len(items),32+len(items)*8+4*(len(items)+1),sum(len(d) for _,_,d in items)); assert len(head)==32
	at=32+len(items)*8+4*(len(items)+1); off=[at]
	for _,_,d in items: at+=len(d); off.append(at)
	return head+b''.join(struct.pack('<4H',k,n,0,i) for i,(k,n,_) in enumerate(items))+struct.pack('<%dI'%len(off),*off)+b''.join(d for _,_,d in items)
mif=resources([(1,1000,b'BREW Benchmark\0'),(0x5000,2,struct.pack('<II6H',0x01EB0001,0,1000,0,0,0,0,0))])
with zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED) as z:
	for n,d in (('900001.mif',mif),('900001/benchmark.mod',mod)): i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.external_attr=0o644<<16; i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,d)
print(len(mod),'bytes,',len(rel),'addresses')
