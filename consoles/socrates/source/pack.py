# pack.py CARTRIDGE STARTFILE g0.ihx .. g4.ihx start.ihx
import sys,zipfile
def ihx(f,base,n):
    b=bytearray(b"\xff"*n)
    for l in open(f):
        d=bytes.fromhex(l.strip()[1:])
        if d[3]==0:
            a=d[1]*256+d[2]-base; assert 0<=a and a+d[0]<=n,(f,hex(a+base)); b[a:a+d[0]]=d[4:4+d[0]]
    return b
o=b""
for i in range(5):
    p=ihx(sys.argv[3+i],0x4000,0x4000); print("page",i,"used",len(bytes(p).rstrip(b"\xff")))
    assert set(p[0x3FF0:])=={0xff}
    if i==0: p[0x3FF0:0x3FF4]=b"\xaa\x55\xe7\x18"       # the sign the console looks for
    o+=p
o+=b"\xff"*(0x20000-len(o)); open(sys.argv[1],"wb").write(o)
z=zipfile.ZipFile(sys.argv[2],"w",zipfile.ZIP_DEFLATED); z.writestr(zipfile.ZipInfo("27-00817-000-000.u1",(1980,1,1,0,0,0)),bytes(ihx(sys.argv[8],0,0x40000)),zipfile.ZIP_DEFLATED)
