# tables.py data.c OUT.s : the tables of gen.py for the assembler, the pictures from C000 on, the rest from B000 on
import re,sys
o=[]
for t,n,v in re.findall(r"CONST (\w+) (\w+)\[\w+\]=\{(.*?)\};",open(sys.argv[1]).read()):
    v=v.split(","); w=t in("u16","s16"); o+=["\tEXPORT _"+n,"\tSECTION "+("high" if n in("spr_data","ship","font8") else "low"),"_"+n]
    for i in range(0,len(v),16): o.append(("\tFDB " if w else "\tFCB ")+",".join(v[i:i+16]))
    o.append("\tENDSECTION")
open(sys.argv[2],"w").write("\n".join(o)+"\n")
