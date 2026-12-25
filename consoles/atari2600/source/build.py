# build.py OUT.a26 : puts the 256 banks of 2 KB together. Needs ca65, ld65 (cc65), sound.bin (made by sound.py)
import subprocess,sys,re,os
def sh(*a): subprocess.run(a,check=True)
open("b.cfg","w").write("MEMORY { Z: start=0, size=$100; R: file=%O, start=$0000, size=$10000; } SEGMENTS { CODE: load=R, type=ro; ZEROPAGE: load=Z, type=zp; }\n")
def asm(n,*d):
    sh("ca65","-g",*d,"-l",n+".lst",n+".s","-o",n+".o"); sh("ld65","-C","b.cfg","-Ln",n+".lbl",n+".o","-o",n+".bin"); return open(n+".bin","rb").read()
def syms(n,only=None): return {m[1]:int(m[0],16) for m in re.findall(r"al ([0-9A-F]+) \.(\w+)",open(n+".lbl").read())}
import gen
CK=open("check.txt").read().split()[0] if os.path.exists("check.txt") else "0"
D=("-D","EXPECT=$"+CK,"-D","START="+os.environ.get("START","0"))
fx=asm("fixed",*D); assert len(fx)==2048,len(fx)
zp=set(syms("fixed")); S=syms("fixed")
com=open("com.inc").read(); own={k for k in S if re.search(rf"^{k}(:|=)",com,re.M)}
open("fixed.sym","w").write("".join(f"{k}=${v:04X}\n" for k,v in S.items() if k not in own and v>=0xF800))
snd=open("sound.bin","rb").read(); FR=len(snd)//131
banks=[bytes([255])*2048]*256; banks[255]=fx
K8=("Z: start=0, size=$100; A: start=$F000, size=$C0, fill=yes, file=%O; H0: start=$F0C0, size=$40, fill=yes, file=%O; B: start=$F100, size=$C0, fill=yes, file=%O; H1: start=$F1C0, size=$40, fill=yes, file=%O; T: start=$F200, size=$8C, fill=yes, file=%O; G: start=$F28C, size=$74, fill=yes, file=%O; P3: start=$F300, size=$100, fill=yes, file=%O; P4: start=$F400, size=$100, fill=yes, file=%O; R: start=$F500, size=$300, fill=yes, file=%O;")
open("k8.cfg","w").write("MEMORY { "+K8+" } SEGMENTS { H0: load=H0, type=ro; H1: load=H1, type=ro; G: load=G, type=ro; P3: load=P3, type=ro; P4: load=P4, type=ro; CODE: load=R, type=ro; ZEROPAGE: load=Z, type=zp; }\n")
open("k.cfg","w").write("MEMORY { Z: start=0, size=$100;"+"".join(f" S{p}: start=$F{p}00, size=$C0, fill=yes, file=%O; H{p}: start=$F{p}C0, size=$40, fill=yes, file=%O;" for p in range(4))+" T: start=$F400, size=$118, fill=yes, file=%O; R: start=$F518, size=$2E8, fill=yes, file=%O; } SEGMENTS { "+"".join(f"H{p}: load=H{p}, type=ro, optional=yes; " for p in range(4))+"CODE: load=R, type=ro; ZEROPAGE: load=Z, type=zp; }\n")
def kernel(n,cfg='k.cfg',say=True):
    sh("ca65","-g",*D,"-l",n+".lst",n+".s","-o",n+".o"); sh("ld65","-C",cfg,"-m",n+".map","-Ln",n+".lbl",n+".o","-o",n+".bin"); b=open(n+".bin","rb").read(); assert len(b)==2048,len(b)
    m=re.search(r"^CODE +(\w+) +(\w+) +(\w+)",open(n+".map").read(),re.M); 
    if say: print(n,"code and tables: %d bytes"%int(m[3],16))
    return b
def pictures(b,f,n=8): # 2*n pictures of sound into a copy of the drawing code
    b=bytearray(b)
    for g in range(n):
        lo,hi=snd[(f+g)*131:(f+g+1)*131],snd[(f+g+n)*131:(f+g+n+1)*131]
        v=[(a&15)|(c&15)<<4 for a,c in zip(lo.ljust(131,b"\x08"),hi.ljust(131,b"\x08"))]
        o=g//2*256+g%2*96
        for y in range(96): b[o+y]=v[35+95-y]
        for t in range(35): b[(1024 if n==8 else 512)+g*35+t]=v[t]
    return bytes(b)
PARTS=[("title",0,240,0),("flight",240,630,15),("race",870,630,94),("crowd",1500,630,134),("battle",2130,630,174),("results",2760,240,214),("results",9999,16,229)]
only=os.environ.get("ONLY","").split(",") if os.environ.get("ONLY") else None
for i,(n,f,c,b0) in enumerate(PARTS):
    if only and n not in only: continue
    if n=="flight":
        for j in range(79):
            gen.W("flight_k.inc",gen.flight_bank(j)); banks[b0+j]=pictures(kernel("k_flight","k8.cfg",j==0),f+j*8,4)
        D=D[:4]+("-D","SHAPE=$%04X"%syms("k_flight")["shape"])
    elif n=="crowd":
        for j in range((c+15)//16):
            gen.W("crowd_k.inc",gen.crowd_k(j)); banks[b0+j]=pictures(kernel("k_crowd",say=j==0),f+j*16)
        s=syms("k_crowd"); D=D[:4]+sum((("-D","%s=$%04X"%(q,s[q])) for q in ("shp","hp0","hp1","hp2","hac","eyn","eyo")),())
    elif n=="battle":
        for j in range((c+15)//16): gen.W("battle_k.inc",gen.battle_k(j)); banks[b0+j]=pictures(kernel("k_battle",say=j==0),f+j*16)
    elif n=="race":
        for j in range((c+15)//16): gen.W("race_k.inc",gen.race_k(j)); banks[b0+j]=pictures(kernel("k_race",say=j==0),f+j*16)
    else:
        k=kernel("k_"+n)
        for j in range((c+15)//16): banks[b0+j]=pictures(k,f+j*16)
    l=asm("l_"+n,*D); assert len(l)<=2048,(n,len(l)); print("l_"+n,len(l)); banks[240+i]=l.ljust(2048,b"\xff")
open(sys.argv[1],"wb").write(b"".join(banks))
