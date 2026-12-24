# romset.py BUILDDIR OUT.zip : cuts the game into the 21 chips of the board. Emulators know arcade boards only by the names of old games and their chips, so every chip lies in the zip under the two names that emulators ask for. The check sums (CRC-32) are our own and differ from those of the old game, so nobody can take this zip for it
import sys,zipfile
B,OUT=sys.argv[1:]; rd=lambda n:open(f"{B}/{n}","rb").read()
p=rd("game.bin"); assert len(p)<=0x40000-8; p=p.ljust(0x40000,b"\0"); g=bytearray(rd("gfx.bin")); z=rd("z80.bin"); assert len(z)<0x8000; z=z.ljust(0x10000,b"\0"); s=bytearray(rd("samples.bin"))
for e in (0x100000,0x200000): assert set(g[e-32:e])=={255},"last picture cells are used"
f=[("36.12f",p[0::2]),("42.12h",p[1::2])]
for m,l in enumerate(("09.4b 01.4a 13.9b 05.9a 26.5e 18.5c 38.8h 32.8f","10.5b 02.5a 14.10b 06.10a 27.7e 19.7c 39.9h 33.9f")):
    for k,n in enumerate(l.split()): f.append((n,bytes(g[m*0x100000+k:(m+1)*0x100000:8])))
f+=[("17.13b",z),("24.12c",bytes(s[:0x20000])),("25.13c",bytes(s[0x20000:]))]
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as Z:
    for name in ("pnij_%s",None): # FBNeo's names, then the shorter ones of MAME 2003
        for n,b in f: i=zipfile.ZipInfo(name%n if name else f"pnij{n[:2]}.bin",(1994,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; Z.writestr(i,b)
print("program",len(rd("game.bin")),"sound",len(rd("z80.bin")))
