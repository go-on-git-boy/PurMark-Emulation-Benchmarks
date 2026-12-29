# build.py OUT.pfi : PurMark for the P/ECE. Needs python3 with numpy and Pillow.
# art.py draws every picture as a list of figures and lines. The lists go on the cartridge packed, scene by scene; the console unpacks the list of
# the next picture, sets its figures and lines one after the other into the picture, 60 times a second, and takes every picture into the check number.
import os,sys,struct
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.dont_write_bytecode=True
import art,s1c33
from asm import assemble,image
from art import W,HT,TITLE,SLOT,SHOWN
RATEK=3          # the music: 32000/RATEK values a second
GAIN=800         # its loudness: the console's sound is +-375 around its middle
ROM=0x80000
MUSIC=open(os.environ.get("MUSIC") or H+"/music.adpcm","rb").read()
MUSIC=MUSIC[:len(MUSIC)//(240//RATEK//2)*(240//RATEK//2)]      # whole pieces only, so that nothing is read behind the end
STEP=[7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]

# ------------------------------------------------------------------ figures and backgrounds
SPR=[]; SID={}; BG=[]; BID={}
def pack(g):
    """a figure, one column of 8 points after the other, three bytes a line: which points it covers, their upper and lower bit"""
    h,w=g.shape; wb=(w+7)//8; q=np.full((h,wb*8),-1,np.int8); q[:,:w]=g
    bit=lambda m: (m.reshape(h,wb,8)*(1<<np.arange(8))).sum(2).astype(np.uint8)
    a=np.stack([bit(q>=0),bit((q>=0)&((q&2)>0)),bit((q>=0)&((q&1)>0))],2)     # lines, columns, 3
    return a.transpose(1,0,2).tobytes(),wb,h
def sprite(g):
    """number and offset of a figure, cut to what it covers"""
    k=(g.shape,g.tobytes())
    if k not in SID:
        ys,xs=np.nonzero(g>=0)
        if len(ys)==0: SID[k]=None
        else:
            c=g[ys.min():ys.max()+1,xs.min():xs.max()+1]; kc=("cut",c.shape,c.tobytes())
            if kc not in SID: SID[kc]=len(SPR); SPR.append(pack(c))
            SID[k]=(SID[kc],int(xs.min()),int(ys.min()))
    return SID[k]
def plane(g):
    """the whole picture as the display wants it: 16 columns of 8 points (the leftmost last), two bits a point"""
    a=g.reshape(88,16,8).astype(np.uint8); w=1<<np.arange(8)
    p=np.stack([(((a>>1)&1)*w).sum(2),((a&1)*w).sum(2)],2)                    # lines, columns, 2
    return p.transpose(1,0,2)[::-1].astype(np.uint8).tobytes()
def background(g):
    k=g.tobytes()
    if k not in BID: BID[k]=len(BG); BG.append(plane(g))
    return BID[k]

GROUPS=[]; GID={}
def encode(ops):
    out=bytearray()
    for o in ops:
        if o[0]=="s":
            _,g,x,y=o
            if g.shape==(HT,W) and x==0 and y==0 and (g>=0).all(): out+=bytes((0x80,background(g))); continue
            s=sprite(g)
            if s is None: continue
            i,dx,dy=s; x+=dx; y+=dy; wb,h=SPR[i][1],SPR[i][2]
            if x>=W or y>=HT or x+wb*8<=0 or y+h<=0: continue
            assert -64<=x and -64<=y and i<0x8000,(x,y,i)
            out+=bytes((i>>8,i&255,x+64,y+64))
        elif o[0]=="g":
            b=encode(o[1])+b"\x83"
            if b not in GID: GID[b]=len(GROUPS); GROUPS.append(b)
            out+=bytes((0x82,GID[b]&255,GID[b]>>8))
        else:
            c=art.clip(*o[2:])
            if c: out+=bytes((0x81,o[1])+c)
    return bytes(out)

# ------------------------------------------------------------------ packing: a byte n<128: n+1 bytes as they are; else (n&127)+3 bytes from "back" bytes before
def squeeze(frames):
    hist=bytearray(); out=bytearray(); table={}
    for f in frames:
        out+=struct.pack("<H",len(f)); base=len(hist); hist+=f; end=len(hist); i=base; lit=bytearray()
        def flush():
            for k in range(0,len(lit),128): q=lit[k:k+128]; out.append(len(q)-1); out.extend(q)
            lit.clear()
        while i<end:
            best=2; back=0
            if i+3<=end:
                key=bytes(hist[i:i+3]); chain=table.setdefault(key,[])
                top=min(130,end-i)
                for j in reversed(chain[-48:]):
                    if i-j>0xffff: break
                    if hist[j+best:j+best+1]!=hist[i+best:i+best+1]: continue
                    n=0
                    while n<top and hist[j+n]==hist[i+n]: n+=1
                    if n>best:
                        best=n; back=i-j
                        if n==top: break
                chain.append(i)
            if back:
                flush(); out.append(0x80|(best-3)); out+=struct.pack("<H",back)
                for k in range(i+1,i+best):
                    if k+3<=end: table.setdefault(bytes(hist[k:k+3]),[]).append(k)
                i+=best
            else: lit.append(hist[i]); i+=1
        flush()
    assert len(hist)<=0x30000,len(hist)
    return bytes(out),len(hist)

# ------------------------------------------------------------------ the result page and the whole show
def checksum(c,screen):
    """as the console does it: turned by 5 and the next word added, through every word of every picture"""
    for w in np.frombuffer(screen,"<u4").tolist(): c=(((c<<5)|(c>>27))+w)&0xffffffff
    return c
def chars():
    out=[]
    for ch in "0123456789ABCDEF":
        g=art.grid(3,5); art.text(g,0,0,ch,0); out.append(len(SPR)); SPR.append(pack(g))
    for word in ("RIGHT","WRONG"): out.append(len(SPR)); SPR.append(pack(art.word(word,0 if word=="RIGHT" else 1)))
    return out

def build(path,quiet=False):
    frames=[[] for _ in range(5)]; c=0; shots=[]; SCENE=None
    for n in range(SHOWN):
        p=art.picture(n); part=0 if n<TITLE else 1+(n-TITLE)//SLOT
        frames[part].append(encode(p.ops)+b"\x83")
        g=art.compose(p.ops); c=checksum(c,plane(g))
        if os.environ.get("SHOW_PICTURES"): shots.append(g.astype(np.uint8))
    ch=chars(); result=encode([("s",art.result_bg(),0,0)])+b"\x83"
    if not quiet: print("lists before packing",[sum(map(len,f)) for f in frames])
    packed=[squeeze(f) for f in frames]
    # where everything lies
    rom=bytearray(b"\xff"*ROM); at=[0x8000]; sym={}
    def put(name,data,align=4):
        a=(at[0]+align-1)//align*align; assert a+len(data)<=ROM,("cartridge full at",name,hex(a+len(data)))
        rom[a:a+len(data)]=data; at[0]=a+len(data); sym[name]=0xC00000+a; return 0xC00000+a
    put("BGS",b"".join(BG))
    addr=[put("s%d"%i,s[0],1) for i,s in enumerate(SPR)]
    put("SPRTAB",b"".join(struct.pack("<IBBH",a,s[1],s[2],0) for a,s in zip(addr,SPR)))
    ga=[put("g%d"%i,g,1) for i,g in enumerate(GROUPS)]
    put("GROUPS",b"".join(struct.pack("<I",a) for a in ga) or bytes(4))
    sa=[put("t%d"%i,p[0],1) for i,p in enumerate(packed)]
    put("STREAMS",struct.pack("<5I",*sa)); put("COUNTS",struct.pack("<5I",*[len(f) for f in frames]))
    put("RESULT",result)
    put("STEPS",struct.pack("<89H",*STEP))
    rev=lambda v:int(f"{v:08b}"[::-1],2)
    put("PAGES",bytes(rev(0xB0|(10+k&15)) for k in range(16)))
    put("MUSIC",MUSIC); sym["MUSICEND"]=sym["MUSIC"]+len(MUSIC)
    consts={k:v for k,v in sym.items() if k.isupper()}
    consts.update(BGSIZE=2816,EXPECT=c,PHASE=int(os.environ.get('PHASE',66000)),RATEK=RATEK,GAIN=GAIN,CHAR0=ch[0],RIGHT=ch[16],WRONG=ch[17],LOWX=art.LOWX,LOWY=art.LOWY,CHECKX=art.CHECKX,CHECKY=art.CHECKY,SAYX=art.SAYX,FASTCOPY=0xC00000+0x4000)
    parts=open(H+"/game.s").read().split("; ---- START")
    src="".join(f"{k} = {v}\n" for k,v in consts.items())+parts[0]+parts[1]+"\n"+parts[2]
    out,sy=assemble(src,s1c33.enc,big=False)
    fast=image(out,0x400,sy["FASTEND"]); assert sy["FASTEND"]<0x1e00,hex(sy["FASTEND"])
    slow=image(out,0xC00000,max(k for k in out if k>=0xC00000)+1)
    assert len(slow)<=0x4000,len(slow)
    rom[:len(slow)]=slow; rom[0x4000:0x4000+len(fast)]=fast; assert 0x4000+len(fast)<=0x8000
    head=struct.pack("<II",0x50464931,48)+struct.pack("<HHHHIHHIIII",32,0,0,0,24000000,0,0,0x100000,0x140000,0xC80000,0xC80000); head+=bytes(48-len(head))
    open(path,"wb").write(head+bytes(rom))
    if not quiet:
        print("figures",len(SPR),sum(len(s[0]) for s in SPR),"backgrounds",len(BG),len(BG)*2816,"groups",len(GROUPS),sum(map(len,GROUPS)))
        print("lists",[sum(map(len,f)) for f in frames],"packed",[len(p[0]) for p in packed],"music",len(MUSIC))
        print("fast code until",hex(sy["FASTEND"]),"all",hex(at[0]),"free",ROM-at[0],"check %08X"%c)
    return c,shots
if __name__=="__main__":
    c,shots=build(sys.argv[1])
    open(H+"/check.txt","w").write("%08X\n"%c)
    if shots: np.save(os.environ["SHOW_PICTURES"],np.array(shots))
