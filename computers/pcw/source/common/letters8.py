# letters8.py > letters.h : our letters from ! to Z as signs of 8 by 8 points
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from letters import L
print("static const unsigned char FONT[]={"+",".join(str(v) for c in range(33,91) for v in [0]+[int(h,16)<<2 for h in L[chr(c)].split()])+"};")
