# gen.py OUTDIR : the letters and the four arrow signs as pictures (PNG with see-through ground), own work
import sys,zlib,struct,importlib.util,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    s=importlib.util.spec_from_file_location("letters","letters.py"); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
def png(name,w,h,on):
    raw=b"".join(b"\0"+b"".join(b"\xff\xff\xff\xff" if on(x,y) else b"\0\0\0\0" for x in range(w)) for y in range(h))
    def c(t,d): return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d))
    open(f"{sys.argv[1]}/{name}.png","wb").write(b"\x89PNG\r\n\x1a\n"+c(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+c(b"IDAT",zlib.compress(raw,9))+c(b"IEND",b""))
R=[m.rows(chr(32+i)) for i in range(64)]
png("font",128,80,lambda x,y: True if y>=64 else bool(y%16<12 and R[y//16*16+x//8][y%16]>>(x%8)&1))
def arrow(x,y): return (4<=y<18 and abs(x-15.5)<=(y-3)) or (18<=y<28 and abs(x-15.5)<5)
def sign(x,y):
    k,x=x//32,x%32
    if k==1: y=31-y
    if k==2: x,y=y,x
    if k==3: x,y=y,31-x
    return arrow(x,y)
png("signs",128,32,sign)
