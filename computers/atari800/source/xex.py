import sys
r=open(sys.argv[1],'rb').read(); assert len(r)==32768; run=r[0x7FFE:0x8000]; n=len(r[:0x7FE8].rstrip(b'\0')); e=0x4000+n-1
# before the program: picture off and BASIC off, so that nothing stands where the last bytes go
init=bytes.fromhex('a9008d2f028d00d4ad01d309028d01d3a514186902c514d0fc60')
def seg(a,d): return bytes([a&255,a>>8,(a+len(d)-1)&255,(a+len(d)-1)>>8])+d
open(sys.argv[2],'wb').write(b'\xff\xff'+seg(0x600,init)+seg(0x2e2,bytes([0,6]))+seg(0x4000,r[:n])+seg(0x2e0,run))
