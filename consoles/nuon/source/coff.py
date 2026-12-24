# coff.py game.cof data.bin OUT PLACE : adds the pictures as a part of their own and leaves out names and line numbers
import sys,struct
b=open(sys.argv[1],"rb").read(); d=open(sys.argv[2],"rb").read(); d+=bytes(-len(d)%16); at=int(sys.argv[4],0)
magic,n,_,_,_,opt,fl=struct.unpack(">HHIIIHH",b[:20]); o=b[20:20+opt]; S=[]; end=0
for i in range(n):
    s=list(struct.unpack(">8s9I",b[20+opt+44*i:64+opt+44*i])); no=s[9]&0x282 or not s[3]; S.append((s,b"" if no else b[s[4]:s[4]+s[3]])); print(s[0].split(b"\0")[0].decode("latin1"),*map(hex,s[1:]))
    if s[1]>=0x80000000 and s[1]<0x807f0000: end=max(end,s[1]+s[3])
assert end<=at,hex(end)
S.append(([b"pictures",at,at,len(d),0,0,0,0,0,0x40],d)); p=20+opt+44*len(S); head=b""; body=b""
for s,t in S:
    pad=-(p+len(body))%16; body+=bytes(pad); s[4]=p+len(body) if t else 0; s[5:9]=[0]*4; head+=struct.pack(">8s9I",*s); body+=t
open(sys.argv[3],"wb").write(struct.pack(">HHIIIHH",magic,len(S),0,0,0,opt,fl)+o+head+body)
