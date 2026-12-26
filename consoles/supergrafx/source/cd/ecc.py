# ecc.py : a raw sector of a data track (mode 1), with its check and repair bytes
import struct
ET=[]
for i in range(256):
    c=i
    for _ in range(8): c=c>>1^(0xD8018001 if c&1 else 0)
    ET.append(c)
F=[(i<<1)^(0x11D if i&128 else 0) for i in range(256)]; B=[0]*256
for i in range(256): B[i^F[i]]=i
def edc(d):
    c=0
    for x in d: c=c>>8^ET[(c^x)&255]
    return struct.pack("<I",c)
def ecc(d,ma,mi,mu,inc):
    a=bytearray(ma); b=bytearray(ma); size=ma*mi
    for j in range(ma):
        k=(j>>1)*mu+(j&1); x=y=0
        for _ in range(mi):
            t=d[k]; k+=inc
            if k>=size: k-=size
            x=F[x^t]; y^=t
        x=B[F[x]^y]; a[j]=x; b[j]=x^y
    return bytes(a+b)
bcd=lambda v:v//10<<4|v%10
def raw(lba,d):
    m=lba+150; s=b"\0"+b"\xff"*10+b"\0"+bytes((bcd(m//4500),bcd(m//75%60),bcd(m%75),1))+d.ljust(2048,b"\0"); s+=edc(s)+bytes(8); s+=ecc(s[12:],86,24,2,86); return s+ecc(s[12:],52,43,86,88)
