# romset.py BUILDDIR OUT.zip : cuts the game into the chips of a board. Emulators know arcade boards only by the names of old games and their chips; this uses the place of
# "Mega Man: The Power Battle" (8 MB of picture chips, 12 MHz). Nothing of that game is in it, and the check sums are our own. Every chip lies under the names that FBNeo and MAME 2003-Plus ask for
import sys,zipfile
B,OUT=sys.argv[1:]; rd=lambda n:open(f"{B}/{n}","rb").read()
p=rd("game.bin"); assert len(p)<=0x180000; p=p.ljust(0x180000,b"\xff"); s=bytearray(p); s[0::2],s[1::2]=p[1::2],p[0::2]; p=bytes(s)
g=rd("gfx.bin"); assert len(g)==0x800000; z=rd("z80.bin"); assert len(z)<0x8000; z=z.ljust(0x20000,b"\0"); pcm=rd("samples.bin")
chips=[]
for b in range(4):
    for k in range(4):
        q=bytearray(0x80000); at=b*0x200000+k*2
        q[0::2]=g[at:(b+1)*0x200000:8]; q[1::2]=g[at+1:(b+1)*0x200000:8]; chips.append(bytes(q))
prog=[p[i*0x80000:(i+1)*0x80000] for i in range(3)]
fbneo=list(zip(("rcmu_23b.8f","rcmu_22b.7f","rcmu_21a.6f"),prog))+list(zip("01.3a 02.4a 03.5a 04.6a 05.7a 06.8a 07.9a 08.10a 10.3c 11.4c 12.5c 13.6c 14.7c 15.8c 16.9c 17.10c".split(),chips))
fbneo=fbneo[:3]+[("rcm_"+n,d) for n,d in fbneo[3:]]+[("rcm_09.11a",z[:0x10000]),("rcm_18.11c",pcm[:0x20000]),("rcm_19.12c",pcm[0x20000:])]
mame=list(zip(("rcma_23b.rom","rcma_22b.rom","rcma_21a.rom"),prog))+[(f"rcm_{n}.rom",chips[i]) for i,n in enumerate("01 02 03 04 05 06 07 08 10 11 12 13 14 15 16 17".split())]+[("rcm_09.rom",z),("rcm_18.rom",pcm[:0x20000]),("rcm_19.rom",pcm[0x20000:])]
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as Z:
    for n,d in fbneo+mame:
        i=zipfile.ZipInfo(n,(1995,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; Z.writestr(i,d)
print("program",len(rd("game.bin")),"sound",len(rd("z80.bin")))
