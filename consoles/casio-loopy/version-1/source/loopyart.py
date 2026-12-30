# loopyart.py : the pictures of the Casio Loopy. Behind: one byte a point, put together by the program line by line; every line is kept in four places, so that whole words can be copied.
# In front: things of up to 32 by 32 points in 16 colours, and one more layer of squares (gen.py makes that one)
from art import *
rgb15=lambda c:(int(c[0]*31/255+.5)<<10|int(c[1]*31/255+.5)<<5|int(c[2]*31/255+.5))
def nib(t): return bytes(t[i]<<4|t[i+1] for i in range(0,64,2))
def scenes(g):
    W,H,LAND,LH,arr,define,near,D=(g[k] for k in ("W","H","LAND","LH","arr","define","near","DATA")); OB=g["OB"]; V=H-8; Bs=g["Bs"]; nid=0; codes=[]; sizes=[]; wide=[]; high=[]
    def put(name,b): D.extend(bytes(-len(D)%4)); define(name,len(D)); D.extend(b)
    mix=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*t for i in range(3))
    for n in range(4):
        if n<3: # with haze: the sky grows light towards the horizon, the land fades into it
            px=list(dots(g["PICT"][n])); base={k:rgb(v) for k,v in COL[n][0].items()}; alt=dict(base)
            if COL[n][1]: alt.update({i+1:rgb(c) for i,c in enumerate(COL[n][1])})
            hz=((206,226,248),(255,226,180),(24,28,70))[n]; rows=[]
            def line(y,cols):
                t=(y/LAND)**2.4*.55 if n<2 and y<LAND else max(0,.62*(1-(y-LAND)/LH*2.1)) if n<2 else .45*(1-y/Bs[0]) if y<Bs[0] else 0
                return [tuple(int(v) for v in mix(cols[c],hz,t)) if c not in (14,15) else cols[c] for c in px[y*256:y*256+256]]
            rows=[line(y,base) for y in range(V)]+([line(y,alt) for y in range(LAND,V)] if n<2 else [])
            q=Image.new("RGB",(256,len(rows))); q.putdata([c for r in rows for c in r]); q=q.quantize(110,Image.MEDIANCUT,kmeans=2,dither=Image.NONE); pal=(q.getpalette()+[0]*330)[:330]; q=list(dots(q)); arr(f"palb{n}","u16",[0,0]+[rgb15(pal[i:i+3]) for i in range(0,330,3)])
            b=bytearray()
            for y in range(len(rows)):
                r=bytes(v+2 for v in q[y*256:y*256+256])*3
                for s in range(4): b+=r[s:s+512]
            put(f"BACK{n}",b)
        else: # walls: three kinds, four distances; four points of a line at once, for three sizes
            R=random.Random(4); T=[]
            for k in range(3):
                bh,bw=((16,16),(32,32),(16,32))[k]; tone={}; t=[[0]*64 for _ in range(64)]
                for y in range(64):
                    for x in range(64):
                        row=y//bh; q=(x+(row%2)*bw//2)%64; col=q//bw; yy=y%bh; xx=q%bw
                        v=9+tone.setdefault((row,col),R.randrange(-2,3))+R.choice((-1,0,0,0,1))
                        if yy<2: v+=3
                        if xx<2: v+=2
                        if yy>=bh-2 or xx>=bw-2: v=3
                        if k==2 and 16<=y<48 and 16<=x<48: v=2 if y in (16,47) or x in (16,47) else 15 if y//4%2 and R.random()<.45 else 5
                        t[y][x]=min(15,max(1,v))
                T.append(t)
            b=bytearray()
            for k in range(3):
                for dark in range(5):
                    for step in (.2,.6,1.5):
                        for x in range(64):
                            for y in range(64): b+=bytes(16+k*16+max(0,T[k][y][int(x+i*step)%64]-dark*2) for i in range(4))
            put("WALLTEX",b); pal=[0]*16
            for hi,lo in (((224,112,84),(34,12,14)),((112,190,120),(12,28,20)),((124,156,224),(14,18,42))): pal+=[rgb15(mix(lo,hi,i/15)) for i in range(16)]
            pal+=[rgb15(mix((14,16,34),(66,82,140),i/15)) for i in range(16)]+[rgb15(mix((16,14,12),(150,124,92),i/15)) for i in range(16)]; pal+=[0]*(112-len(pal)); arr("palb3","u16",pal)
            M=V//2; b=bytearray() # ceiling and floor: lines that get lighter towards the eye, in dots of two shades
            for y in range(V):
                d=abs(y+.5-M)/M; v=d**.8*14.9; row=bytes((64 if y<M else 80)+min(15,int(v+((x*2+y*3)%4+.5)/4)) for x in range(4)); b+=row
            put("ROOM",b)
        # things: squares lie eight in a row
        used=set(); cells={}; pals=[]
        def place(cw,ch):
            for c in range(1 if cw==1 else 0,256):
                if c%8+cw>8 or (cw==4 and c%4) or c//8+ch>32: continue
                s={c+x+y*8 for x in range(cw) for y in range(ch)}
                if not s&used and 0 not in s: used.update(s); return c
            raise SystemExit("no room for things")
        for ci,(nm,L) in enumerate(OB[n]):
            define(nm,nid); p=[c[:3] for im in L for c in dots(im) if c[3]>127]; q=Image.new("RGB",(len(p),1)); q.putdata(p); q=q.quantize(15,Image.MEDIANCUT,kmeans=3); pal=(q.getpalette()+[0]*45)[:45]; pal=[tuple(pal[i:i+3]) for i in range(0,45,3)]; pals+=[0]+[rgb15(c) for c in pal]
            for im in sorted(L,key=lambda i:0):
                w,h=im.size; s=0 if h<=8 else 1 if h<=16 else 3; c=(1,2,2,4)[s]; at=place(c,c); o=[[0]*(c*8) for _ in range(c*8)]; px=list(dots(im)); m={}
                for y in range(h):
                    for x in range(w):
                        k=px[y*w+x]
                        if k[3]>127: o[c*8-h+y][x]=m.setdefault(k,1+near(k[:3],pal))
                for y in range(c):
                    for x in range(c): cells[at+x+y*8]=nib([o[y*8+j][x*8+i] for j in range(8) for i in range(8)])
                codes.append(at); sizes.append(0x1000*ci|s<<10); wide.append(w-c*8); high.append(c*8-h); nid+=1
        pals+=[0]*(64-len(pals)); arr(f"palt{n}","u16",pals); put(f"THINGS{n}",b"".join(cells.get(i,bytes(32)) for i in range(256)))
    arr("ob_c","u8",codes); arr("ob_s","u16",sizes); arr("ob_w","s8",wide); arr("ob_y","u8",high)
