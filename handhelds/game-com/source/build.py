# build.py OUT.tgc START.zip : PurMark for the Game.com.
# art.py draws every picture as a background, figures and lines. Here the figures are packed into the cartridge, every
# picture becomes a list for the console's drawing chip, the sound is made, and the check number is worked out from the
# very pictures the console has to make. play.s is the console's program; asm.py and sm8521.py assemble it.
import os,sys,math,zipfile,zlib
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.dont_write_bytecode=True
import art,sm8521
from asm import assemble,image
CLOCK=4915200
SIZE=0x100000                       # the cartridge: 1 MB
FIRST,END=0x48000,0x40000+SIZE      # where pictures and lists lie, in the cartridge's addresses
SOUND=os.environ.get("SOUND","all") # "music" or "farts" alone, only to measure how loud each is
NOTES=np.load(art.near("notes.npz"))

# ------------------------------------------------------------------ the cartridge's room
class Room:
    def __init__(s): s.rom=bytearray(b"\xff"*SIZE); s.at=FIRST; s.seen={}
    def take(s,n,align=1):
        a=(s.at+align-1)//align*align; s.at=a+n; assert s.at<=END,"cartridge full"; return a
    def set(s,a,d):
        """the cartridge comes round again after 1 MB: what lies past its end is at the start of the file"""
        p=a%SIZE; n=min(len(d),SIZE-p); s.rom[p:p+n]=d[:n]; s.rom[0:len(d)-n]=d[n:]
    def put(s,d):
        if d not in s.seen:
            a=s.take(len(d)); s.set(a,d); s.seen[d]=a
        return s.seen[d]
def where(a): return bytes((a>>13,(a&0x1fff)>>8,a&255))

# ------------------------------------------------------------------ figures into squares of 256 by 256 points (the console keeps columns)
class Atlas:
    def __init__(s): s.banks=[]; s.free=[]
    def place(s,w,h):
        """w columns, h points down; the free piece that fits best"""
        best=None
        for i,(b,x,y,fw,fh) in enumerate(s.free):
            if w<=fw and h<=fh:
                k=(min(fw-w,fh-h),b)
                if best is None or k<best[0]: best=(k,i)
        if best is None:
            s.banks.append(np.zeros((256,256),np.uint8)); s.free.append((len(s.banks)-1,0,0,256,256)); return s.place(w,h)
        b,x,y,fw,fh=s.free.pop(best[1])
        if fw-w<fh-h: s.free+= [(b,x+w,y,fw-w,h),(b,x,y+h,fw,fh-h)]
        else: s.free+= [(b,x+w,y,fw-w,fh),(b,x,y+h,w,fh-h)]
        s.free=[f for f in s.free if f[3]>0 and f[4]>0]
        return b,x,y
FIG={}   # picture of a figure -> its layers, each [mode, points, colours, bank, column, line]
def layers(g,solid=False):
    k=(g.shape,g.tobytes(),solid)
    if k in FIG: return FIG[k]
    out=[]
    if solid: out.append([0x83,g.astype(np.uint8),0xE4,None,None,None])
    else:
        shades=sorted(int(v) for v in np.unique(g) if v>=0)
        for n in range(0,len(shades),3):
            src=np.zeros(g.shape,np.uint8); pal=0
            for code,v in enumerate(shades[n:n+3],1): src[g==v]=code; pal|=v<<(2*code)
            out.append([0x82,src,pal,None,None,None])
    FIG[k]=out; return out
def pack():
    """the largest first"""
    all_=[l for v in FIG.values() for l in v]
    for l in sorted(all_,key=lambda l:(-l[1].size,-l[1].shape[0])):
        h,w=l[1].shape; b,x,y=ATLAS.place(w,h); ATLAS.banks[b][x:x+w,y:y+h]=l[1].T; l[3:]=b,x,y
ATLAS=Atlas()
BANK0=FIRST>>14
def blit(layer,x,y,w,h):
    """the nine bytes that set the part of a figure that is on the screen, or None"""
    mode,_,pal,b,col,line=layer
    x0,y0,x1,y1=max(0,x),max(0,y),min(art.W,x+w),min(art.HT,y+h)
    if x1<=x0 or y1<=y0: return None
    # mode; source column (of the chip: down the screen), source line (across), height-1, width-1, place down, place across, colours, bank
    return bytes((mode,line+y0-y,col+x0-x,y1-y0-1,x1-x0-1,y0,x0,pal,BANK0+b))
def ops_of(p):
    """the picture's list, the figures not yet placed"""
    out=[]
    for n,o in enumerate(p.ops):
        if o[0]=="s":
            _,g,x,y=o; h,w=g.shape
            if x>=art.W or y>=art.HT or x+w<=0 or y+h<=0: continue
            for l in layers(g,n==0): out.append((l,x,y,w,h))
        else:
            c=art.clip(*o[2:])
            if not c: continue
            x0,y0,x1,y1=c; dx,dy=abs(x1-x0),abs(y1-y0)
            f=(1 if dx>=dy else 0)|(2 if x1<x0 else 0)|(4 if y1<y0 else 0)
            out.append(("line",o[1],x0,y0,max(dx,dy),min(dx,dy),f))
    return out
def point(shade): return layers(art.grid(1,1,shade))[0]
def encoded(ops):
    out=[]
    for o in ops:
        if o[0]=="line":
            _,v,x0,y0,major,minor,f=o; mode,_,pal,b,col,line=point(v)
            out.append(bytes((1,line,col,pal,BANK0+b,x0,y0,major,minor,f)))
        else: out.append(blit(*o))
    return out
def segments(ops):
    """a picture's list in pieces, cut where the content says so: pieces that come again are kept once"""
    out=[]; cur=[]
    for o in ops:
        cur.append(o)
        if zlib.crc32(o)%7==0 or len(cur)>=32: out.append(b"".join(cur)+b"\0"); cur=[]
    if cur: out.append(b"".join(cur)+b"\0")
    return out

# ------------------------------------------------------------------ sound: two voices of the riff, the drum on the noise, the farts
GUITAR=[7,7,6,6,5,7,6,4,3,5,4,2,-7,-8,-7,-6,-8,-7,-6,-5,-6,-4,-3,-5,7,6,-8,-7,3,2,-3,-4]
RASP=[int(round(v*.72)) for v in [7,7,-8,-8,7,-8,2,-2,7,6,-8,-7,0,0,0,0,7,-8,7,-8,0,0,0,0,6,6,-6,-6,0,0,0,0]]
def wave(v): return [(v[2*i]&15)|(v[2*i+1]&15)<<4 for i in range(16)]
MUSIC=float(os.environ.get("MUSIC",4.3)); DRUM=float(os.environ.get("DRUM",4.3)); FART=float(os.environ.get("FART",2.0))
def period(f): return max(2,min(4095,int(round(CLOCK/(32*f)))-1))
def sound(n):
    """the ten bytes of one picture"""
    flag=0; t=[[0,0,0],[0,0,0],[0,0,0]]
    if n<art.SHOWN:
        j=min(2999,n*60//art.RATE); k=min(599,n*12//art.RATE)
        part=-1 if n<art.TITLE else (n-art.TITLE)//art.SLOT
        env=1.0
        if part>=0:                                             # every scene fades in and out
            q=(n-art.TITLE)%art.SLOT; env=min(1.0,(q+2)/16,(art.SLOT-q)/16)
        a,f,no=NOTES["a"],NOTES["f"],NOTES["noise"]
        music=SOUND!="farts"
        for ch,v in ((0,0),(1,2)):
            x=float(a[v,j:j+2].mean())
            if music and x>.003:
                p=period(float(f[v,k])*2); l=int(round(min(1.6,(x/.035)**.5)*MUSIC*env*(1.0 if ch==0 else .8)))
                t[ch]=[p>>8,p&255,min(31,l)]
        x=float(no[j:j+2].max())
        if music and x>.009:
            l=int(round(min(1.5,x/.022)*DRUM*env)); p=700 if x>.02 else 300
            t[2]=[p>>8,p&255,min(31,l)]
        if part==2 and float(NOTES["va"][j])>.02:               # CROWD: a fart takes the second voice, far under the riff
            flag=1; p=period(max(40.0,min(150.0,float(NOTES["vf"][j]) or 60.0))); l=max(1,int(round(FART*env*min(1.0,float(NOTES["va"][j])/.15))))
            t[1]=[p>>8,p&255,0 if SOUND=="music" else min(31,l)]
    return bytes([flag]+t[0]+t[1]+t[2])

# ------------------------------------------------------------------ the check number, as play.s makes it
def checksum(c,ops):
    """every value that goes to the drawing chip, and every point of every line"""
    a=0
    def turn(a): return (a<<1|a>>7)&255
    for o in ops:
        if o[0]==1:
            _,_,_,_,_,x,y,major,minor,f=o; e=major//2
            for i in range(major+1):
                a=(turn((a+x)&255)+y)&255
                if i==major: break
                e-=minor; side=e<0
                if side: e+=major
                sx=-1 if f&2 else 1; sy=-1 if f&4 else 1
                if f&1: x+=sx; y+=sy if side else 0
                else: y+=sy; x+=sx if side else 0
        else:
            for k in range(1,9,2): a=(turn((a+o[k])&255)+o[k+1])&255
    c[0]=(c[0]+a)&255
    for k in (1,2,3): c[k]=(c[k]+c[k-1])&255

# ------------------------------------------------------------------ everything
def build(path,start,save=None):
    va=NOTES["va"]; c=[0,0,0,0]; pics=[]; screen=art.grid(art.W,art.HT,0); shown=[]
    for n in range(art.SHOWN):
        p=art.picture(n,va)
        art.compose(p,screen)
        if save is not None: shown.append(screen.copy())
        pics.append(ops_of(p))
    res=art.result_bg(); layers(res,True)
    for d in "0123456789ABCDEF": layers(art.word(d,0))
    for words in ("AS IT SHOULD BE","NOT AS IT SHOULD BE"): layers(art.word(words,0))
    for v in range(4): point(v)
    pack()
    rops=[blit(layers(res,True)[0],0,0,art.W,art.HT)]
    figs=[]                                            # every figure the last page can show, at each of its places
    places=[(art.LOWX+6*(k&1),art.LOWY+11*(k//2)) for k in range(8)]+[(art.CHECKX+6*k,art.CHECKY) for k in range(8)]
    for x,y in places:
        for d in "0123456789ABCDEF":
            g=art.word(d,0); h,w=g.shape
            rec=blit(layers(g)[0],x,y,w,h)+b"\0"; assert len(rec)==10; figs.append(rec)
    say={}
    for key,words,shade in (("SAYYES","AS IT SHOULD BE",0),("SAYNO","NOT AS IT SHOULD BE",0)):
        g=art.word(words,shade); h,w=g.shape
        say[key]=blit(layers(g)[0],(art.W-w)//2,art.SAYY,w,h)+b"\0"
    assert len(ATLAS.banks)+BANK0<=0x100
    room=Room(); base=room.take(len(ATLAS.banks)*0x4000,0x4000); assert base==FIRST
    for i,b in enumerate(ATLAS.banks):
        q=b.reshape(256,64,4); room.set(base+i*0x4000,(q[...,0]<<6|q[...,1]<<4|q[...,2]<<2|q[...,3]).astype(np.uint8).tobytes())
    table=room.take(3*art.SHOWN,0x2000)
    figat=room.take(len(figs)*10,0x2000); room.set(figat,b"".join(figs))
    rrec=room.put(b"".join(rops)+b"\0"); yes=room.put(say["SAYYES"]); no=room.put(say["SAYNO"])
    most=0; heads=bytearray()
    for n,ops in enumerate(pics):
        codes=encoded(ops); checksum(c,codes)
        segs=segments(codes); most=max(most,len(segs))
        rec=sound(n)+bytes([len(segs)])+b"".join(where(room.put(q)) for q in segs)
        heads+=where(room.put(rec))
    room.set(table,bytes(heads))
    assert most<=90,most
    src=open(H+"/play.s").read()
    full=lambda a:(a>>13)<<16|(a&0x1fff)
    consts=dict(TITLE=art.TITLE,SLOT=art.SLOT,PICS=full(table),FIGS=full(figat),RESREC=full(rrec),SAYYES=full(yes),SAYNO=full(no),E0=c[0],E1=c[1],E2=c[2],E3=c[3])
    waves="WAVES: db "+",".join(str(v) for v in wave(GUITAR)+wave(GUITAR[::2]*2)+wave(RASP))
    out,sym=assemble("".join(f"{k} = {v}\n" for k,v in consts.items())+src+"\n"+waves+"\nCODE_END:\n",sm8521.enc)
    assert sym["CODE_END"]<=0x5600,hex(sym["CODE_END"])
    room.rom[0x40000:0x40000+sym["CODE_END"]-0x4000]=image(out,0x4000,sym["CODE_END"])
    rom=room.rom
    rom[0x45673]=(0x5A-rom[0x408A7]-rom[0x46B41])&255      # three places that the console adds up
    assert len(rom)==SIZE
    open(path,"wb").write(bytes(rom))
    start_program(start)
    print("pictures",art.SHOWN,"figures",len(FIG),"figure banks",len(ATLAS.banks),"end",hex(room.at),"of",hex(END),"most pieces",most,"program ends",hex(sym["CODE_END"]),"check %02X%02X%02X%02X"%tuple(c))
    open(H+"/check.txt","w").write("%02X%02X%02X%02X\n"%tuple(c))
    if save is not None: np.save(save,np.array(shown,np.int8))

# the start program: takes the place of the console's own one, starts the cartridge and nothing else
def start_program(path):
    B="""
    org $1000
    dw stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop,stop
    org $1020
    di
    db $2E,0
    mov [$19],#$40
    movw [$1C],#$0400
    clr [$10]
    clr [$11]
    mov [$31],#$07
    mov [$32],#$27
    mov [$30],#$B0
    mov [$17],#$40
    mov [$26],#$20
    mov r2,#0
    jmp $4020
stop: db $F9
"""
    bo,_=assemble(B,sm8521.enc); z=zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED)
    for n,d in (("internal.bin",image(bo,0x1000,0x2000)),("external.bin",b"\xff"*0x40000)): z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),d,zipfile.ZIP_DEFLATED)
    z.close()
if __name__=="__main__":
    build(sys.argv[1],sys.argv[2],os.environ.get("SHOW_PICTURES"))
