import sys
from asm import assemble,image
from i8021 import enc
ck=bytes.fromhex(sys.argv[2]) if len(sys.argv)>2 else bytes(4); w=0
for x in ck: w=((w<<1|w>>7)+x)&255
o,S=assemble("WANT = %d\n"%w+open(sys.path[0]+"/game.asm").read(),enc)
b=image(o,0,0x400,0); n=max(o)+1
if n>0x400: print("too long:",n); 
open(sys.argv[1],"wb").write(b); print(n,"bytes of 1024, really",len(o))
L=[l.split(';')[0].strip() for l in open(sys.path[0]+"/game.asm")]
for t,u in (("notes","show"),("font","glyph"),("word","getw"),("masks","plot"),("bends","bend"),("cara","bend"),("folk","getp"),("sint","sine"),("high","getp2"),("table","go")):
    m=[a for a,v in o.items() if v==(0xB3 if u=="go" else 0xA3) and a>=S[u]]; m=min(m)
    if m>>8!=S[t]>>8: print("table on another page:",t,hex(S[t]),hex(m))
