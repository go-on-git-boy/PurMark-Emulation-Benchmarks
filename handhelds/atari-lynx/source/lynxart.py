# lynxart.py : the pictures of the Atari Lynx. Each scene has 16 colours. Pictures behind are lines of 256 points as they are, the numbers of art.py's colours in
# them; the chip exchanges the numbers while copying. Things in front are packed the way the chip reads it, large ones drawn smaller by the chip
from art import *
def packed(rows): # rows of numbers 0 to 15
    o=bytearray()
    for r in rows:
        r=list(r)
        while r and not r[-1]: r.pop()
        bits=""; i=0
        while i<len(r):
            n=1
            while i+n<len(r) and r[i+n]==r[i] and n<16: n+=1
            if n>2 or i+n==len(r): bits+=f"0{n-1:04b}{r[i]:04b}" if n>1 else f"10000{r[i]:04b}"; i+=n; continue
            j=i
            while j<len(r) and j-i<16 and not (j+2<len(r) and r[j]==r[j+1]==r[j+2]): j+=1
            bits+=f"1{j-i-1:04b}"+"".join(f"{v:04b}" for v in r[i:j]); i=j
        bits+="0"*5; bits+="0"*(-len(bits)%8); b=bytes(int(bits[k:k+8],2) for k in range(0,len(bits),8))+b"\0"; o+=bytes((len(b)+1,))+b
    return bytes(o)+b"\0"
def scenes(g):
    W,H,LAND,arr,define,data,near=(g[k] for k in ("W","H","LAND","arr","define","data","near")); OB=g["OB"]; O=[]; nid=0; V=H-8
    for n in range(4):
        cols={k:rgb(v) for k,v in COL[n][0].items()}; alt=[rgb(c) for c in COL[n][1] or []]
        # the 16 colours: from how much of each is to be seen
        px=[]
        if n<3:
            P=list(dots(g["PICT"][n]))[:256*V]
            for c in set(P): px+=[cols[c]]*(P.count(c)//24+1)
            for i,c in enumerate(alt): px+=[c]*(P.count(i+1)//24+1)
        else:
            for c in cols: px+=[cols[c]]*(100 if c<5 else 40)
        for nm,L in OB[n]:
            q=[p[:3] for im in L[:2] for p in dots(im) if p[3]>127]; px+=q*max(1,round(500/len(q)))
        im=Image.new("RGB",(len(px),1)); im.putdata(px); im=im.quantize(14,Image.MEDIANCUT,kmeans=4); p=im.getpalette()[:42]
        pal=[(0,0,0)]+[tuple(p[i:i+3]) for i in range(0,42,3)]+[(255,255,255)]; pal=[tuple((v+8)//17*17 for v in c) for c in pal]
        A=[near(cols.get(c,(0,0,0)),pal) for c in range(16)]; B=[near(alt[c-1],pal) if alt and 1<=c<=4 else A[c] for c in range(16)]
        nib=lambda t:[t[i]<<4|t[i+1] for i in range(0,16,2)]; arr(f"pen{n}","u8",nib(A)+nib(B)); data(f"PAL{n}",bytes(c[1]//17 for c in pal)+bytes(c[2]//17<<4|c[0]//17 for c in pal))
        if n<3:
            o=bytearray(); at=[]; ends={0:(LAND,),1:(LAND,),2:g["Bs"]}[n]
            for y in range(V):
                at.append(len(o)); r=P[y*256:y*256+256]; r=r+r[:2]; o+=bytes((130,))+bytes(r[i]<<4|r[i+1] for i in range(0,258,2))
                if y>=ends[-1] or y+1 in ends: o+=b"\0"
            data(f"BG{n}",o); arr(f"lineat{n}","u16",at); print(SCENES[n],"behind",len(o))
        else: # walls: 16 columns of 64 points and two wide, three kinds; the dark side has other numbers
            T=[]; R=random.Random(4)
            for k,(hi,mid,lo) in enumerate(((7,5,6),(10,8,9),(12,11,13))):
                bh,bw=((8,16),(16,8),(16,16))[k]; tx=[[lo if y%bh==0 or (x+(y//bh%2)*bw//2)%bw==0 else hi if y%bh==1 else mid if R.random()<.9 else lo for x in range(16)] for y in range(64)]
                if k==2:
                    for y in range(20,44):
                        for x in range(4,12): tx[y][x]=14 if y in (20,43) or x in (4,11) else 15 if (y//3)%2 and R.random()<.5 else 11
                for x in range(16): T.append(b"".join(bytes((3,tx[y][x]<<4|tx[y][(x+1)%16],0)) for y in range(64))+b"\0")
            data("BG3",b"".join(T)); C,D=([0]+[1+near(tuple(int(v*f) for v in cols[c]),pal[1:]) for c in range(1,16)] for f in (1,.67))
            arr("wallpen","u8",nib(C)+nib(D)); arr("landpen","u8",[A[c] for c in range(5)])
        o=bytearray()
        for nm,L in OB[n]:
            define(nm,nid); mips=len(L)==len(SIZES); at={}
            for k,im in enumerate(L):
                size=SIZES[k] if mips else 0; src=(32 if size>16 else 16) if mips else 0
                if mips: im=L[SIZES.index(src)] if src in SIZES else im
                w,h=im.size; ox=oy=0; s=256
                if mips: ox=(box(size)-size)//2; oy=box(size)-size; s=round(256*size/src); w2=size
                else: w2=w
                key=src if mips else k
                if key not in at:
                    px=list(dots(im)); at[key]=len(o); o+=packed([[0 if p[3]<128 else 1+near(p[:3],pal[1:]) for p in px[y*w:y*w+w]] for y in range(h)])
                O.append((at[key]&255,at[key]>>8,s&255,s>>8,ox,oy,w2-1)); nid+=1
        data(f"FG{n}",o); print("   things",len(o),"bytes")
    arr("things","u8",[v for t in O for v in t])
    data("FONT",b"".join(b"".join(bytes((2,sum(v<<(7-x) for x,v in enumerate(glyph(chr(32+i))[y*8:y*8+8])))) for y in range(8))+b"\0" for i in range(64)))
