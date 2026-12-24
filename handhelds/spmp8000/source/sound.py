# sound.py : adds the two tunes (as notes) and the noise to data.bin, and says in assets.h where they lie
import re,struct,random
A=open("assets.h").read(); D=bytearray(open("data.bin","rb").read()); get=lambda n:[int(v) for v in re.search(n+r"\[\d+\]=\{([^}]*)\}",A)[1].split(",")]
T1,T2,BA=get("tune1"),get("tune2"),get("bassn"); note=lambda v:v+32 # 1 is A1, 33
def vlq(n):
    o=[n&127]; n>>=7
    while n: o.append(n&127|128); n>>=7
    return bytes(o[::-1])
def track(ev):
    o=bytearray(); t=0
    for at,b in sorted(ev,key=lambda e:(e[0],e[1][0]>>4!=8)): o+=vlq(at-t)+b; t=at
    o+=b"\0\xff\x2f\0"; return b"MTrk"+struct.pack(">I",len(o))+o
def tune(back): # a step is 7 sixtieths of a second = 24 ticks; three times 32 steps
    ev=[(0,bytes([0xff,0x51,3])+(466667).to_bytes(3,"big"))]+[(0,bytes([0xc0|c,p])) for c,p in ((0,80),(1,11),(2,33))]+[(0,bytes([0xb0|c,7,v])) for c,v in ((0,84),(1,96),(2,110),(9,100))]
    for s in range(96):
        i=s&31; j=31-i if back else i; at=s*24
        for c,v,vel,ln in ((0,T1[i],92,20),(1,T2[j],84,22),(2,BA[i>>1] if not i&1 else 0,104,44)):
            if v: ev+=[(at,bytes([0x90|c,note(v),vel])),(at+ln,bytes([0x80|c,note(v),0]))]
        d=36 if i%8==0 else 38 if i%8==4 else 42 if not i&1 else 0
        if d: ev+=[(at,bytes([0x99,d,100 if d!=42 else 60])),(at+12,bytes([0x89,d,0]))]
    return b"MThd"+struct.pack(">IHHH",6,0,1,96)+track(ev)
R=random.Random(3); w=bytearray(); v=0
for i in range(5500):
    if i%3==0: v=R.randrange(-9000,9000)
    w+=struct.pack("<h",int(v*(1-i/5500)**1.5))
wav=b"RIFF"+struct.pack("<I",36+len(w))+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,1,22050,44100,2,16)+b"data"+struct.pack("<I",len(w))+w; o=""
for n,b in (("TUNE1",tune(0)),("TUNE2",tune(1)),("NOISE",wav)): D+=bytes(-len(D)%4); o+=f"#define {n} {len(D)}\n"; D+=b
open("assets.h","a").write(o); open("data.bin","wb").write(D)
