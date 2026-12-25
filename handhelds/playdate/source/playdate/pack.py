#!/usr/bin/env python3
# pack.py game.elf out.pdx.zip : makes the game's folder, packed as Cranked wants it (the files at the top, not in a folder): pdxinfo and pdex.bin (head, sum, sizes, then the program and the places that hold addresses, packed)
import sys,struct,zlib,hashlib,zipfile
e=open(sys.argv[1],'rb').read(); u=lambda f,o: struct.unpack_from('<'+f,e,o)
entry,ph,sh=u('III',24); shs,shn,shx=u('HHH',46); S=[u('10I',sh+i*shs) for i in range(shn)]
seg=[u('8I',ph+i*32) for i in range(u('H',44)[0]) if u('I',ph+i*32)[0]==1]; fs=max(p[2]+p[4] for p in seg); ms=max(p[2]+p[5] for p in seg); img=bytearray(fs)
for p in seg: img[p[2]:p[2]+p[4]]=e[p[1]:p[1]+p[4]]
rel=[]
for s in S:
	if s[1]!=9 or not S[s[7]][2]&2: continue
	for o in range(s[4],s[4]+s[5],8):
		at,i=u('II',o); t=i&255
		if t==2: rel.append(at)
		elif t in (47,48): raise SystemExit('an address inside an instruction')
rel.sort(); assert all(r%4==0 for r in rel)
body=bytes(img); x=b'Playdate PDX'+bytes(4)+hashlib.md5(body).digest()+struct.pack('<4I',fs,ms,entry,len(rel))+zlib.compress(body+struct.pack('<%dI'%len(rel),*rel),9)
info='name=Playdate Benchmark\nauthor=Emulator benchmark ROMs\ndescription=Four scenes that play by themselves and end on a result page.\nbundleID=org.emulatorbenchmark.playdate\nversion=1.0\nbuildNumber=1\npdxversion=20000\nbuildtime=0\n'
with zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED) as z:
	for n,d in (('pdxinfo',info.encode()),('pdex.bin',x)):
		i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.external_attr=0o644<<16; i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,d)
print(fs,'bytes,',ms,'in memory,',len(rel),'addresses')
