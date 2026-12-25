# pack.py g.ihx OUT.o : the memory of a ZX80 from 4000 (hexadecimal) on as its tapes hold it, with a program of its BASIC: line 1 starts the game, the empty lines 2 to 22 keep it out of the listing
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
assert min(m)==0x4090 and max(a for a in m if a<0x7A00)<0x7700
e=0x7A12; print("program ends at %04X of 7700"%max(a for a in m if a<0x7A00))
b=b"\0\1\xEF\x3A\x38\x37\xDA"+bytes(28+int(c) for c in str(0x4090))+b"\xD9\x76"+b"".join(bytes([0,n,0xFE,0x76]) for n in range(2,23))
assert 0x4028+len(b)<=0x4090; b+=b"\0\x17\xFE"; assert 0x4028+len(b)<=0x4090
W=lambda v:v.to_bytes(2,"little"); s=bytearray(0x28)
def put(a,v): s[a:a+len(v)]=v
# what the system keeps there: no fault, line numbers, then where the variables, the line being typed, the picture and its end are
put(0,b"\xFF\x88\xFE\xFF"); put(4,W(e+2)); put(6,W(1)); put(8,W(e)); put(0xA,W(e+1)); put(0xC,W(e+3)); put(0xE,W(e+4)); put(0x10,W(e+4)); put(0x12,b"\2"); put(0x13,W(1)); put(0x1A,W(0x07B0)); put(0x1E,W(5000)); put(0x20,W(e+3)); put(0x24,b"\x21\x17"); put(0x26,W(e+2))
o=bytes(s)+b; o+=bytes(0x90-len(o))+bytes(m.get(i,0) for i in range(0x4090,e-1))+b"\x76"
open(sys.argv[2],"wb").write(o+b"\x80")
