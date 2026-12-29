# build.py OUT.bin : PurMark for the TimeTop GameKing. Needs python3 with numpy and ca65/ld65 (package cc65).
# art.py draws every picture as a background and a list of figures and lines. The console puts each one together itself,
# 60 times a second. This packs the cartridge (backgrounds, figures, a list for every picture, the music) and works out
# the check number that the console has to find.
import os,sys,subprocess,tempfile
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.dont_write_bytecode=True
import art
from art import W,HT,TITLE,SLOT,SHOWN,STEPS,HEADLINE
VERSION=2
RATE=7500; PER=RATE//60
SIZE=0x100000
SOUND=os.environ.get("SOUND",H+"/music.bin")

def pack(g):
    """a picture as the console shows it: 12 bytes a line, four points in a byte, the lowest line first"""
    g=g[::-1].astype(np.uint8)
    return ((g[:,0::4]<<6)|(g[:,1::4]<<4)|(g[:,2::4]<<2)|g[:,3::4]).astype(np.uint8).tobytes()

class Cart:
    """the cartridge in pieces of 32 KB, which the console shows one at a time; nothing lies across two"""
    def __init__(s): s.b=bytearray(SIZE); s.free=[[0x4000,0x8000]]; s.seen={}
    def take(s,first,n):
        s.free+=[[k*0x8000,(k+1)*0x8000] for k in range(first,first+n)]
    def put(s,data):
        if data in s.seen: return s.seen[data]
        n=len(data)
        for f in s.free:
            if f[1]-f[0]>=n: a=f[0]; f[0]+=n; s.b[a:a+n]=data; s.seen[data]=a; return a
        raise SystemExit("the cartridge is full")
    def room(s,n):
        for f in s.free:
            if f[1]-f[0]>=n: a=f[0]; f[0]+=n; return a
        raise SystemExit("the cartridge is full")
def where(a):
    """(what the bank register takes, the address it then lies at)"""
    return 0x80+a//0x8000, 0x8000+a%0x8000
def p3(a): b,at=where(a); return bytes((b,at&255,at>>8))

def figure(cart,g,x,y):
    """a figure at x,y, cut to the picture: w h, place in the picture, where its mask and ink lie"""
    h,w=g.shape
    x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(HT,y+h)
    if x1<=x0 or y1<=y0: return None
    bx0,bx1=x0//4,(x1+3)//4
    full=np.full((y1-y0,(bx1-bx0)*4),-1,np.int8)
    full[:,x0-bx0*4:x1-bx0*4]=g[y0-y:y1-y,x0-x:x1-x]
    rows=np.flatnonzero((full>=0).any(1))
    if not len(rows): return None
    full=full[rows[0]:rows[-1]+1]; y0,y1=y0+rows[0],y0+rows[-1]+1
    full=full[::-1]                                      # the lowest line first
    keep=np.where(full<0,3,0).astype(np.uint8); ink=np.where(full<0,0,full).astype(np.uint8)
    def by4(a): return (a[:,0::4]<<6)|(a[:,1::4]<<4)|(a[:,2::4]<<2)|a[:,3::4]
    data=np.stack([by4(keep),by4(ink)],2).astype(np.uint8).tobytes()
    at=cart.put(data); off=(HT-y1)*12+bx0
    return bytes((bx1-bx0,y1-y0,off&255,off>>8))+p3(at)

def draw(p):
    """what the console's picture will hold"""
    g=p.bg.copy()
    for o in p.ops:
        if o[0]=="s": art.stamp(g,o[1],o[2],o[3])
        else: art.line(g,o[2],o[3],o[4],o[5],o[1])
    assert g.min()>=0 and g.max()<=3
    return g
def listed(cart,p):
    out=p3(cart.put(pack(p.bg)))
    for o in p.ops:
        if o[0]=="s":
            f=figure(cart,o[1],o[2],o[3])
            if f: out+=f
        else: out+=bytes((0xFF,o[2],o[3],o[4],o[5],o[1]*4))
    out+=b"\0"
    assert len(out)<=1024
    return len(out).to_bytes(2,"little")+out

def checksum(c,pic):
    a=0
    for v in pic:
        a=(a+v)&255; a=((a<<1)|(a>>7))&255
    c[0]=(c[0]+a)&255
    for k in (1,2,3): c[k]=(c[k]+c[k-1])&255

def result_figures(cart):
    """for each of 25 places on the result page, 16 figures of 7 bytes: digits 0 to F, at place 24 OK and NO"""
    places=[]
    for k in range(4):
        y=art.ROWY[k]
        places+=[(art.FPSX,y),(art.FPSX+4,y),(art.LOWX,y),(art.LOWX+4,y)]
    places+=[(3+4*k,art.CHECKY) for k in range(8)]
    out=b""
    for x,y in places:
        for c in "0123456789ABCDEF": out+=figure(cart,art.glyph(c),x,y)
    for word in ("OK","NO"): out+=figure(cart,art.glyph(word),art.OKX,art.CHECKY)
    return out

def build(path,quiet=False):
    sound=open(SOUND,"rb").read()
    assert len(sound)==SHOWN*PER
    cart=Cart()
    # the music: from the second 32 KB on, and silence behind it
    first=1; blocks=(len(sound)+512+0x7fff)//0x8000
    a0=first*0x8000; cart.b[a0:a0+len(sound)]=sound
    silent=(a0+len(sound)+255)//256*256
    cart.take(first+blocks,SIZE//0x8000-first-blocks)
    cart.free.insert(1,[silent+256,a0+blocks*0x8000])
    # the lists
    chk=[0,0,0,0]; records=[]; frames=[]
    for n in range(SHOWN):
        p=art.picture(n); g=draw(p); frames.append(g)
        checksum(chk,pack(g))
        records.append(listed(cart,p))
    heads=[listed(cart,art.Pic(art.result_head(1+min(3,i//30)))) for i in range(HEADLINE)]
    records+=heads+[listed(cart,art.Pic(art.result_table()))]
    figs=cart.put(result_figures(cart))
    lists=[cart.put(r) for r in records]
    # the table of lists, at the start of a 32 KB piece of its own so that it only ever steps on to the next
    table=b"".join(p3(a) for a in lists)
    assert len(table)<=0x8000
    for f in cart.free:
        if f[1]-f[0]==0x8000: break
    else: raise SystemExit("the cartridge is full")
    tab=f[0]; f[0]+=len(table); cart.b[tab:tab+len(table)]=table
    # the program
    tb,ta=where(tab); fb,fa=where(figs); mb,_=where(a0); sb,sa=where(silent)
    eb,ea=where(a0+(len(sound)+255)//256*256)
    k=dict(TITLE=TITLE,SLOT=SLOT,HEADLINE=HEADLINE,TABLE_A=ta,TABLE_B=tb,FIGS_A=fa,FIGS_B=fb,MUSIC_B=mb,SILENT_B=sb,SILENT_A=sa,
           END_B=eb,END_H=ea>>8,E0=chk[0],E1=chk[1],E2=chk[2],E3=chk[3])
    for s in range(4):
        b,at=where(a0+(TITLE+s*SLOT)*PER); k["AT%d_B"%s]=b; k["AT%d_A"%s]=at
    with tempfile.TemporaryDirectory() as T:
        open(T+"/game.s","w").write("".join(f"{n} = {v}\n" for n,v in k.items())+open(H+"/game.s").read())
        open(T+"/g.cfg","w").write("MEMORY { ZP: start=$80, size=$80, type=rw; ROM: start=$4000, size=$3FE0, type=ro, fill=yes, fillval=$00, file=%O; V: start=$7FE0, size=$20, type=ro, fill=yes, file=%O; }\nSEGMENTS { ZEROPAGE: load=ZP, type=zp; CODE: load=ROM, type=ro; VECTORS: load=V, type=ro; }\n")
        subprocess.run(["ca65",T+"/game.s","-o",T+"/game.o"],check=True)
        subprocess.run(["ld65","-C",T+"/g.cfg","-o",T+"/game.bin",T+"/game.o"],check=True)
        code=open(T+"/game.bin","rb").read()
    assert len(code)==0x4000
    cart.b[:0x4000]=code
    open(path,"wb").write(bytes(cart.b))
    used=SIZE-sum(f[1]-f[0] for f in cart.free)
    if not quiet: print("pictures",len(frames),"different pieces",len(cart.seen),"bytes used",used,"longest list",max(map(len,records)),"check %02X%02X%02X%02X"%tuple(chk))
    return frames,chk
if __name__=="__main__":
    frames,chk=build(sys.argv[1])
    open(H+"/check.txt","w").write("%02X%02X%02X%02X\n"%tuple(chk))
    if os.environ.get("SHOW_PICTURES"): np.save(os.environ["SHOW_PICTURES"],np.array(frames))
