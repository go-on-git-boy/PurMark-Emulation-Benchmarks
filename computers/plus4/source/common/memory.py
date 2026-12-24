# memory.py g.map size.inc plat.h : stops the build if the variables, the picture or the tables made at the start lie over each other or over the program
import re,sys
m=open(sys.argv[1]).read(); z={k:int(v,0) for k,v in re.findall(r"^(\w+)\s*=\s*(\w+)",open(sys.argv[2]).read(),re.M)}; h=open(sys.argv[3]).read()
A=[(n,int(a,16),int(s,16)) for n,a,s in dict((x[0],x) for x in re.findall(r"^(_CODE|_DATA|_INITIALIZED|_BSS)\s+([0-9A-F]{4,8})\s+([0-9A-F]{4,8})",m,re.M)).values()]
if z.get("SQ"): A.append(("squares",z["SQ"]<<8,1024))
if z.get("SHIFT"): A.append(("shifts",z["SHIFT"]<<8,14*256))
b=re.search(r"([0-9A-F]{4})\s+_buf\b",m); d=lambda n,e:int((re.search(rf"#define {n} (\d+)",h) or [0,e])[1])
if b and z.get("STRIDE")==32: A.append(("picture",int(b[1],16),32*(d("PH",160)+d("HUDH",12))))
A=sorted((a,a+s,n) for n,a,s in A if s); bad=[f"{x[2]} {x[0]:04X}-{x[1]:04X} and {y[2]} {y[0]:04X}-{y[1]:04X}" for i,x in enumerate(A) for y in A[i+1:] if y[0]<x[1] and not (x[2]=="_DATA" and y[2]=="picture" and 0)]
if bad: sys.exit("OVERLAP: "+"; ".join(bad))
