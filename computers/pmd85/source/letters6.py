# letters6.py > letters.h : our letters from ! to Z, 8 lines of 6 points, the lowest bit is on the left
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from letters import L
print("static const unsigned char FONT[]={"+",".join(str(v) for c in range(33,91) for v in [0]+[sum(1<<i for i in range(5) if int(h,16)>>(4-i)&1) for h in L[chr(c)].split()])+"};")
