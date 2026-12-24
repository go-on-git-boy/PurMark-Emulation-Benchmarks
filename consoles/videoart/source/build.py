# build.py CARTRIDGE.bin START.zip [CHECK]: puts the cartridge and the start file together
import sys,zipfile,re
from asm import assemble,image
from m6805 import enc
import data,game
C=bytes.fromhex(sys.argv[3]) if len(sys.argv)>3 else bytes(4)
c,pg,tx=data.cart(); s=game.source(C,pg,tx)
s=re.sub(r"jmp0 (\w+)",r"db $CC,hi(\1),lo(\1)",s)
s=s.replace("""  ldx SC
  lsl SC
  ldx SC
  lsr SC
""","""  lda SC
  lsla
  add SC
  tax
""")
if "-v" in sys.argv: s=s.replace("org $E00","org $2000").replace("org $FF8","org $3000")
o,S=assemble(s,enc)
assert S["codeend"]<=0xE00,hex(S["codeend"])
r=image(o,0,0x1000,0)
open(sys.argv[1],"wb").write(c)
z=zipfile.ZipFile(sys.argv[2],"w")
for n,v in (("ljd091.u6",r),("charset_ef9365.rom",data.charset())): z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),v)
z.close()
if len(sys.argv)>4: open(sys.argv[4],"w").write("".join(f"{v:x} {k}\n" for k,v in S.items() if v>=0x80 and k[0] not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
print("program up to",hex(S["codeend"]))
