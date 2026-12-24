# letters6.py > letters.h : our letters from ! to Z, six columns of 8 points, the lowest bit on top
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from letters import L
o=[]
for c in range(33,91):
    r=[int(h,16) for h in L[chr(c)].split()]
    o+=[sum(1<<y for y in range(7) if r[y]>>(4-x)&1) for x in range(5)]+[0]
print("static const unsigned char FONT[]={"+",".join(map(str,o))+"};")
