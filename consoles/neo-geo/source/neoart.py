# neoart.py : the pictures of the Neo Geo CD: spr.bin (squares of 16 by 16), stat.bin (letters of the line at the bottom), tables and colours in assets.h
from art import *
from systems import neoc
def square(px): # 256 numbers 0 to 15
    o=bytearray(128)
    for y in range(16):
        for half,at in ((0,64),(8,0)):
            r=px[y*16+half:y*16+half+8]
            for plane,k in ((0,1),(1,0),(2,3),(3,2)): o[at+y*4+k]=sum((v>>plane&1)<<x for x,v in enumerate(r))
    return bytes(o)
def scenes(g):
    W,H,LAND,LH,arr,define,near=(g[k] for k in ("W","H","LAND","LH","arr","define","near")); Bs=g["Bs"]; X=320
    P,far=backs(X,H,LAND,LH,Bs,g["floors"],lambda l:2+l*X*.42/LH,512,1); S=bytearray(128); stat=bytearray(); th=[]; nid=0
    def words(n,cols): arr(n,"u16",[neoc(c) for c in cols])
    new=lambda:len(S)//128
    for n in range(4):
        cols=[rgb(COL[n][0].get(c,"000000")) for c in range(16)]
        if n<3:
            b=cols[:]; b[1:5]=[rgb(c) for c in COL[n][1]] if COL[n][1] else b[1:5]; words(f"cola{n}",cols); words(f"colb{n}",b)
            define(f"BACK{n}",new()); p=list(dots(P[n]))
            for ty in range(14):
                for tx in range(32): S.extend(square([p[(ty*16+y)*512+tx*16+x] for y in range(16) for x in range(16)]))
        else: # walls: 32 columns of a wall, 256 points high and 128 high, three kinds. A column of a picture has one colour from left to right
            pal=[]; R=random.Random(4); define("WALLS_AT",new())
            for k,(hi,lo) in enumerate((((214,104,76),(58,24,22)),((104,176,112),(24,50,34)),((116,146,214),(26,36,72)))):
                bh,bw=((32,16),(64,32),(32,32))[k]; t=[[0]*32 for _ in range(256)]; tone={}
                for y in range(256):
                    for x in range(32):
                        row=y//bh; q=(x+(row%2)*bw//2)%32; col=q//bw; yy=y%bh; xx=q%bw
                        v=8+tone.setdefault((row,col),R.randrange(-2,3))+R.choice((-1,0,0,0,1))
                        if yy<3: v+=3
                        if xx==0: v+=2
                        if yy>=bh-3 or xx==bw-1: v=2
                        if k==2 and 72<=y<184 and 8<=x<24: v=1 if y<76 or y>=180 or x in (8,23) else 15 if (y//8)%2 and R.random()<.45 else 4
                        t[y][x]=min(15,max(1,v))
                half=[[(t[2*y][x]+t[2*y+1][x]+1)//2 for x in range(32)] for y in range(128)]; t[255]=[0]*32
                for q in range(32):
                    for T in (t,half):
                        for r in range(len(T)//16): S.extend(square([T[r*16+y][q] for y in range(16) for x in range(16)]))
                for dark in range(2): # side, then four distances
                    for f in range(4):
                        m=(1,.72)[dark]*(1,.8,.6,.42)[f]; fog=(.0,.05,.1,.16)[f]
                        pal+=[0]+[neoc(tuple(int((lo[c]+(hi[c]-lo[c])*i/14)*m+fog*(40,48,80)[c]) for c in range(3))) for i in range(15)]
            arr("wallcol","u16",pal)
            v=[neoc((24,30,56))]+[neoc(tuple(int(c*(.30+.70*(i/12)**1.1)) for c in (116,96,74))) for i in range(14)]; arr("floorcol","u16",v)
        st=[[0]*64,[14]*64]+[[15 if v else 14 for v in glyph(c)] for c in SCENES[n].ljust(6)]+[[14 if y in (0,7) else 15 if x<k or y in (1,6) else 14 for y in range(8) for x in range(8)] for k in range(9)]
        arr(f"stat{n}","u16",[0x1000|(512+len(stat)//32+i) for i in range(len(st))])
        for t in st: stat+=g["EN"]["tile"](t)
        cl=[]
        for nm,L in g["OB"][n]:
            define(nm,nid); near_far=len(L)==len(SIZES)
            kinds=[(SIZES[k],None) for k in range(6)] if near_far else [(s,None) for s in (8,16,24)] if nm in ("FOE","UFO") else [(dict(SHIP=32,FLAKE=5,CRIT=16,CRYS=11,SPARK=7)[nm],k) for k in range(len(L))]
            f=dict(SHIP=lambda k:ship((24,12,0,-12,-24)[k]),FOE=lambda k:foe(),UFO=lambda k:ufo(),FLAKE=lambda k:flake(),CAR=lambda k:car(),TREE=lambda k:tree(),CRIT=critter,CRYS=crystal,ROBOT=lambda k:robot(),SPARK=lambda k:spark())[nm]
            pics={}; made=[]
            for size,k in kinds:
                p=round(size*1.25); c=3 if p>32 else 2 if p>16 else 1; zx=round(p/c)-1; p=(zx+1)*c
                if (c,k) not in pics: im=small(f(k or 0),c*16); pics[c,k]=len(made); made.append(im)
                th.append([nm,pics[c,k],c,zx,min(255,round(p*16/c)-1),p,-(-p//16),16+len(cl)//16,box(size) if nm!="CRYS" else 8]); nid+=1
            px=[q[:3] for im in made[:2] for q in dots(im) if q[3]>127]; im=Image.new("RGB",(len(px),1)); im.putdata(px); im=im.quantize(15,Image.MEDIANCUT,kmeans=3); p=im.getpalette()[:45]; p+=[0]*(45-len(p)); pal=[tuple(p[i:i+3]) for i in range(0,45,3)]; at=[]
            for im in made:
                w=im.size[0]; d=[0 if q[3]<128 else 1+near(q[:3],pal) for q in dots(im)]; at.append(new())
                for tx in range(w//16):
                    for ty in range(w//16): S.extend(square([d[(ty*16+y)*w+tx*16+x] for y in range(16) for x in range(16)]))
            for t in th:
                if t[0]==nm: t[1]=at[t[1]]
            cl+=[(0,0,0)]+pal
        # colours of the things: one list of 16 for each kind, from list 16 on
        words(f"colt{n}",cl)
    arr("things","s16",[v for t in th for v in (t[1],t[2],t[3]<<8|t[4],t[5],t[6],t[7]<<8,(t[8]>>1),12 if t[0]=="CRYS" else t[8])])
    freq=lambda i:55*2**((i-1)/12); fm=[0]
    for i in range(1,64):
        b=1
        while freq(i)*144*2**20/8e6/2**(b-1)>1300 and b<7: b+=1
        fm.append(b<<11|round(freq(i)*144*2**20/8e6/2**(b-1)))
    arr("fmtone","u16",fm); open("spr.bin","wb").write(S); open("stat.bin","wb").write(stat); print("squares",new())
