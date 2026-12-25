# visart.py : the pictures for the Tandy VIS. Every scene is a piece of the disc that fills the memory from 0x20000 on: its 256 colours,
# the lines of the picture behind (640 points each, they repeat after 320), and the things in front as small programs of the 286 that
# write their own points; the same things as plain points too, for those that stand half outside of the picture.
from art import *
import struct
import numpy as np
from letters import L as LETTERS
F=[[int(v,16) for v in LETTERS[chr(32+i)].split()] for i in range(64)]
ORDER=(0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5)
mix=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*t for i in range(3))
STATUS=[(0,0,0),(255,255,255),(8,10,30),(255,200,64)]
def scenes(g):
    S=g["S"]; H,LAND,LH,arr,define=(g[k] for k in ("H","LAND","LH","arr","define")); X=320; V=H-8; Bs=g["Bs"]; packs=[]
    class Pack:
        def __init__(s): s.d=bytearray(768)
        def add(s,b): s.d.extend(bytes(-len(s.d)%16)); a=len(s.d)//16; s.d.extend(bytes(b)); return a
        def colours(s,p): s.d[:768]=bytes(min(63,int(v)*63//255) for c in (list(p)+[(0,0,0)]*256)[:256] for v in c)
    def reduce(a,n): # n colours out of a picture (height, width, 3)
        q=Image.fromarray(a.clip(0,255).astype(np.uint8).reshape(-1,1,3) if 0 else a.clip(0,255).astype(np.uint8)).quantize(n,Image.MEDIANCUT,kmeans=2); c=q.getpalette()[:n*3]; return [tuple(c[i:i+3]) for i in range(0,len(c),3)]
    def match(a,cols,first,rough=10): # nearest colour, with a fine pattern of dots
        c=np.array(cols,int); h,w=a.shape[:2]; o=np.array(ORDER).reshape(4,4); t=(np.tile(o,(h//4+1,w//4+1))[:h,:w]+.5)/16-.5; b=np.clip(a+t[:,:,None]*rough,0,255).astype(int); r=np.empty((h,w),np.uint8)
        for y in range(h): r[y]=((b[y][:,None]-c[None])**2).sum(2).argmin(1)+first
        return r
    def program(p,wide=320): # points (0 = nothing) as orders for the processor: ds:di is where the thing stands
        o=bytearray(); hh,ww=p.shape
        for y in range(hh):
            x=0
            while x<ww:
                if not p[y,x]: x+=1; continue
                at=y*wide+x
                if x+1<ww and p[y,x+1]: o+=b"\xC7\x85"+struct.pack("<HBB",at,p[y,x],p[y,x+1]); x+=2
                else: o+=b"\xC6\x85"+struct.pack("<HB",at,p[y,x]); x+=1
        return bytes(o+b"\xCB")
    P,far=backs(X*2,H*2,LAND*2,LH*2,[b*2 for b in Bs],[f*2+1 for f in g["floors"]],lambda l:2+l*X*2*.42/(LH*2),X*2,1)
    info=[]; nid=0
    for n in range(4):
        k=Pack(); pal=list(STATUS)
        if n<3:
            px=np.array(list(dots(P[n])),int).reshape(H*2,X*2); base={i:rgb(v) for i,v in COL[n][0].items()}; alt=dict(base); base.setdefault(13,(0,0,0)); alt.setdefault(13,(0,0,0))
            if COL[n][1]: alt.update({i+1:rgb(c) for i,c in enumerate(COL[n][1])})
            hz=np.array(((206,226,248),(255,226,180),(24,28,70))[n],float)
            def rows(cols,y0,y1):
                t=np.zeros((256,3)); 
                for i,c in cols.items(): t[i]=c
                a=t[px[y0*2:y1*2]].reshape(y1-y0,2,X,2,3).mean((1,3))
                for y in range(y0,y1): f=(y/LAND)**2.4*.55 if n<2 and y<LAND else max(0,.62*(1-(y-LAND)/LH*2.1)) if n<2 else .45*(1-y/Bs[0]) if y<Bs[0] else 0; a[y-y0]+=(hz-a[y-y0])*f
                return a
            a=rows(base,0,V)
            # near by, in front of the picture but standing still in it: clouds, wires, grass
            Z=4; im=Image.new("RGBA",(X*Z,H*Z)); d=ImageDraw.Draw(im); R=random.Random(9+n)
            def blob(x,y,w,c1,c2):
                for q,(o,r) in enumerate(((0,.5),(.22,.8),(.45,1),(.7,.75),(.9,.45))): h=w*.17*r; d.ellipse(((x+o*w-w*.16*(1+r)/2)*Z,(y-h)*Z,(x+o*w+w*.16*(1+r)/2)*Z,(y+h*.7)*Z),fill=c2 if q&1 else c1)
            if n==0: [blob(x,y,w,(255,255,255,255),(222,236,255,255)) for x,y,w in ((24,16,54),(150,9,40),(236,20,60))]
            elif n==2:
                for f in [f+3 for f in g["floors"][1:]]+[V+1]:
                    for x in range(4,X-4,6):
                        h=R.randint(4,9); d.polygon([((x-3)*Z,f*Z),((x+R.randint(-3,3))*Z,(f-h)*Z),((x+3)*Z,f*Z)],fill=((30,96,50),(44,124,62))[x//6%2]+(255,))
                        if R.random()<.15: d.ellipse(((x-2)*Z,(f-h-3)*Z,(x+3)*Z,(f-h+1)*Z),fill=(240,130,150,255))
            f=np.asarray(im.resize((X,H),Image.BOX)).astype(float)[:V]; al=f[:,:,3:]/255; f=f[:,:,:3]*al+a*(1-al) if 0 else np.where(al>.5,f[:,:,:3],a); a=f
            if n<2: a=np.concatenate([a,rows(alt,LAND,V)])
            c=reduce(a,152); m=match(a,c,4,14 if n<2 else 10); pal+=c+[(0,0,0)]*(152-len(c)); at=k.add(np.concatenate([m,m],1).tobytes()); assert at==48
            first,nc=156,100
        else:
            # walls: three kinds, four shades each, 16 tones
            PAIR=(((224,112,84),(34,12,14)),((112,190,120),(12,28,20)),((124,156,224),(14,18,42))); pal+=[(0,0,0)]*12
            for hi,lo in PAIR:
                for dark in range(4): pal+=[mix(lo,hi,max(0,v-dark*2.4)/15) for v in range(16)]
            R=random.Random(4); tex=bytearray()
            for q in range(3):
                bh,bw=((16,16),(32,32),(16,32))[q]; tone={}; t=np.zeros((64,64),int)
                for y in range(64):
                    for x in range(64):
                        rw=y//bh; z=(x+(rw%2)*bw//2)%64; c=z//bw; yy=y%bh; xx=z%bw; v=9+tone.setdefault((rw,c),R.randrange(-2,3))+R.choice((-1,0,0,0,1))
                        if yy<2: v+=3
                        if xx<2: v+=2
                        if yy>=bh-2 or xx>=bw-2: v=3
                        if q==2 and 16<=y<48 and 16<=x<48: v=2 if y in (16,47) or x in (16,47) else 15 if y//4%2 and R.random()<.45 else 5
                        t[y,x]=min(15,max(1,v))
                for dark in range(4): tex+=(t.T+16+(q*4+dark)*16).astype(np.uint8).tobytes()
            define("TEXTURES",k.add(tex))
            # the room: ceiling and floor
            M=V//2; room=np.array([mix((14,16,34),(66,82,140),abs(y+.5-M)/M) if y<M else mix((16,14,12),(150,124,92),min(1,abs(y+.5-M)/M)) for y in range(V)]); c=[tuple(room[int(i*(M-1)/7)]) for i in range(8)]+[tuple(room[M+int(i*(M-1)/11)]) for i in range(12)]
            pal+=c; rm=np.concatenate([match(np.repeat(room[:M,None],4,1),c[:8],208,14),match(np.repeat(room[M:,None],4,1),c[8:],216,14)])
            # a wall of a height: a program for a column of 4 points from the top of the picture to its foot; es:si is a column of the picture on the wall
            HS=[]; h=4.
            while h<900: HS.append(round(h)); h+=max(2,h*.075)
            seg=[]
            for h in HS:
                o=bytearray(); top=M-h/2; last=-1
                for y in range(V):
                    v=int((y+.5-top)*64//h)
                    for i in (0,2):
                        if 0<=v<64:
                            if v!=last: o+=b"\x26\x8A\x44"+bytes((v,))+b"\x8A\xE0"; last=v
                            o+=b"\x89\x85"+struct.pack("<H",y*320+i)
                        else: o+=b"\xC7\x85"+struct.pack("<HBB",y*320+i,rm[y,i],rm[y,i+1])
                seg.append(k.add(o+b"\xCB"))
            arr("wallseg","u16",seg); arr("wallh","u8",[min(range(len(HS)),key=lambda i:abs(HS[i]-52850/(q*4+2))) for q in range(1024)])
            first,nc=228,28
        # things in front: a point is 1.2 times as high as it is wide
        L=[]
        for nm,Q in g["OB"][n]:
            define(nm,nid+len(L)//1); kinds=[(SIZES[q],None) for q in range(6)] if len(Q)==len(SIZES) else [(s,None) for s in (8,16,24)] if nm in ("FOE","UFO") else [(dict(SHIP=32,FLAKE=5,CRIT=16,CRYS=11,SPARK=7)[nm],q) for q in range(len(Q))]
            f=dict(SHIP=lambda q:ship((24,12,0,-12,-24)[q]),FOE=lambda q:foe(),UFO=lambda q:ufo(),FLAKE=lambda q:flake(),CAR=lambda q:car(),TREE=lambda q:tree(),CRIT=critter,CRYS=crystal,ROBOT=lambda q:robot(),SPARK=lambda q:spark())[nm]
            for size,q in kinds: e=(nm=="CRIT")*4; L.append((nm,size,round(size*1.25)+e,round(size*1.05)+(nm=="CRIT")*3,f(q or 0)))
        L=[(nm,size,w,h,im.resize((w,h),Image.BOX)) for nm,size,w,h,im in L]
        a=np.concatenate([np.asarray(im).reshape(-1,4) for *_,im in L]); a=a[a[:,3]>127][:,:3]; c=reduce(a.reshape(1,-1,3),nc); pal+=c; ca=np.array(c)
        for nm,size,w,h,im in L:
            a=np.asarray(im).astype(int); o=((((a[:,:,None,:3]-ca[None,None])**2).sum(3).argmin(2)+first)*(a[:,:,3]>127)).astype(np.uint8); bx=box(size) if nm!="CRYS" else 8; r=[]
            for q in ((o,o[:,::-1]) if nm in ("FOE","UFO","CRIT") else (o,)): r+=[k.add(program(q)),k.add(q.tobytes())]
            info+=(r*2)[:4]+[w,h,(bx//2)*5//4-(w>>1),(12 if nm=="CRYS" else bx)-h]; nid+=1
        k.colours(pal); packs.append(k)
    arr("thing_","s16",info)
    # the pages: letters of 10 by 14 points with a shadow
    def sheet(texts,extra=0):
        k=Pack(); a=np.array([[mix((14,22,54),(6,8,20),y/H) if (y//2+x//2)%16 else (24,36,76) for x in range(X)] for y in range(H)],float); c=reduce(a,40); m=match(a,c,4,6); k.colours(STATUS+c)
        for t,x0,y0,z in texts:
            for sh,col in ((1,2),(0,1)):
                for n,ch in enumerate(t):
                    for j in range(7):
                        for i in range(5):
                            if F[ord(ch)-32][j]&(16>>i): m[y0+j*z+sh:y0+j*z+z+sh,x0+(n*6+i)*z+sh:x0+(n*6+i)*z+z+sh]=col
        assert k.add(m.tobytes())==48
        if extra:
            o=bytearray()
            for f in F:
                b=np.zeros((16,12),np.uint8)
                for sh,col in ((1,2),(0,1)):
                    for j in range(7):
                        for i in range(5):
                            if f[j]&(16>>i): b[j*2+sh:j*2+2+sh,i*2+sh:i*2+2+sh]=col
                o+=b.tobytes()
            define("LETTERS_",k.add(o))
        return k
    mid=lambda t,y,z=2:(t,(320-len(t)*z*6)//2,y,z); E=22; define("PAGEX",E)
    packs.append(sheet([mid(S["name"],10,3),mid("BENCHMARK",36,3),mid("FOUR SCENES, EACH",72),mid("10 SECONDS. IT PLAYS",88),mid("BY ITSELF. TAKE THE",104),mid("TIME FROM THE FIRST",120),mid("SCENE TO THE RESULTS",136),mid("VERSION 1",168)]))
    packs.append(sheet([(S["name"],E,8,2),("V 1",E+20*12,8,2),("SCENE  GAME FPS  LOWEST",E,30,2)]+[(w,E,48+n*16,2) for n,w in enumerate(SCENES)]+[("FULL SPEED SHOWS",E,120,2),("CHECK",E,158,2)],1))
    # the line at the bottom: the names, and all things of the disc one after the other
    arr("small_","u8",[f[j] for f in F[33:59] for j in range(7)])
    at=0; tab=[]; out=bytearray()
    for k in packs: b=bytes(k.d); print("piece",len(b)); assert len(b)<=0x80000-0x1000; b+=bytes(-len(b)%2048); tab+=[at,len(b)//2048]; at+=len(b)//2048; out+=b
    arr("piece_","u16",tab); g["DATA"].extend(out)
