# build.py OUT.sv : PurMark for the Watara Supervision. Needs python3 with numpy and Pillow, and ca65/ld65 (package cc65).
# art.py draws every picture as a backdrop, figures and lines. Here they are packed into the cartridge (512 KB, the
# MAGNUM way of paging) with a list for every picture, the recording, and the check number worked out from the very
# pictures the console has to make. game.s is the console's program.
import os,sys,subprocess,tempfile,shutil
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.dont_write_bytecode=True
import art
from art import W,HT,EVERYS,TFRAMES,SFRAMES,TPICS,SPICS,BW
BUF=0x200; FIRSTBANK,LASTBANK=6,30; SNDEVERY=15; PERBANK=32
def near(n):
    for p in (H+"/../../../tools/show/"+n,H+"/../../../../tools/show/"+n,H+"/../tools/show/"+n,H+"/"+n):
        if os.path.exists(p): return p
    return os.environ[n.split(".")[0].upper()]
NOTES=np.load(near("notes.npz"))

class Banks:
    def __init__(s):
        s.b=[bytearray() for _ in range(31)]; s.seen={}; s.kind={}; s.own=set()

    def put(s,d,kind):
        d=bytes(d)
        if d not in s.seen:
            assert len(d)<=0x4000,len(d)
            for k in range(FIRSTBANK,LASTBANK+1):
                if k not in s.own and len(s.b[k])+len(d)<=0x4000: break
            else: raise SystemExit("cartridge full: "+str(s.kind))
            s.seen[d]=(k,0x8000+len(s.b[k])); s.b[k]+=d; s.kind[kind]=s.kind.get(kind,0)+len(d)
        return s.seen[d]
def w16(v): return bytes((v&255,v>>8&255))
def pack(g):
    """four points a byte, the left one lowest"""
    g=g.astype(np.uint8); return (g[:,0::4]|g[:,1::4]<<2|g[:,2::4]<<4|g[:,3::4]<<6).astype(np.uint8)

ROOM=Banks(); FIG={}
def variant(g,sh):
    k=(g.shape,g.tobytes(),sh)
    if k not in FIG:
        h,w=g.shape; wb=(w+sh+3)//4
        f=np.full((h,wb*4),-1,np.int8); f[:,sh:sh+w]=g
        solid=sh==0 and w%4==0 and (g>=0).all()
        ink=pack(np.where(f<0,0,f)); mask=pack(np.where(f<0,3,0))
        data=(b"" if solid else mask.tobytes())+ink.tobytes()
        k2=bytes((wb,h))+data
        if k2 not in ROOM.seen:
            assert len(data)+4<=0x4000
            for b in range(FIRSTBANK,LASTBANK+1):
                if b not in ROOM.own and len(ROOM.b[b])+len(data)+4<=0x4000: break
            else: raise SystemExit("cartridge full: "+str(ROOM.kind))
            a=0x8000+len(ROOM.b[b]); inkat=a+4+(0 if solid else wb*h)
            ROOM.b[b]+=bytes((wb,h))+w16(inkat)+data; ROOM.kind["figures"]=ROOM.kind.get("figures",0)+len(data)+4
            ROOM.seen[k2]=(b,a)
        b,a=ROOM.seen[k2]
        FIG[k]=(b,a,wb,h,solid)
    return FIG[k]
COST=[0]
def figure(g,x,y):
    """the entry that sets g at x,y, or nothing when none of it is on the screen"""
    h,w=g.shape
    if x>=W or y>=HT or x+w<=0 or y+h<=0: return b""
    bx,sh=x>>2,x&3
    b,a,wb,h,solid=variant(g,sh)
    left=max(0,-bx); cols=min(wb,40-bx)-left; top=max(0,-y); rows=min(h,HT-y)-top
    if cols<=0 or rows<=0: return b""
    COST[0]+=rows*(50+cols*(16 if solid else 24))+90
    dst=BUF+(y+top)*40+bx+left; t=b|(0x40 if solid else 0)
    if left==0 and top==0 and cols==wb and rows==h: return bytes((t,))+w16(a)+w16(dst)
    mask=a+4+top*wb+left; ink=a+4+(0 if solid else wb*h)+top*wb+left
    return bytes((t|0x20,))+w16(mask)+w16(ink)+w16(dst)+bytes((cols,rows,wb))
def line_entry(o):
    c=art.clip(*o[2:])
    if not c: return b""
    x0,y0,x1,y1=c; dx,dy=abs(x1-x0),abs(y1-y0)
    COST[0]+=max(dx,dy)*55+200
    return bytes((0x80|o[1],x0,y0,max(dx,dy),min(dx,dy),(1 if dx>=dy else 0)|(2 if x1<x0 else 0)|(4 if y1<y0 else 0)))
# backdrops are kept in pieces of 16 by 8 points, each only once, with a map of where which one goes
TILES={}; TBANK=[None,0]
def tile(d):
    if d not in TILES:
        if TBANK[0] is None or len(ROOM.b[TBANK[0]])+32>0x4000:     # a bank of its own: a piece's address ends in five zeros
            for k in range(LASTBANK,FIRSTBANK-1,-1):
                if not ROOM.b[k]: break
            else: raise SystemExit("cartridge full (tiles) "+str(ROOM.kind))
            TBANK[0]=k; ROOM.own.add(k)
        k=TBANK[0]; a=0x8000+len(ROOM.b[k]); assert a%32==0; ROOM.b[k]+=d; ROOM.kind["tiles"]=ROOM.kind.get("tiles",0)+32
        TILES[d]=w16(a|k)
    return TILES[d]
PREV=[np.zeros((HT,W),np.int8)]
def dirty(y0,y1,img,off):
    """two bytes a row of pieces: where the last picture is not the new backdrop"""
    d=PREV[0][y0:y1]!=img[y0:y1,off:off+W]; sk=off//4
    d=pack_bool(d); out=b""
    for y in range(0,y1-y0,8):
        m=0
        for x in range(40):
            if d[y:y+8,x].any(): m|=1<<((x+sk)//4)
        out+=w16(m); n=bin(m).count("1"); COST[0]+=(1100+n*520 if m else 80)
    return out
def pack_bool(d): return d.reshape(d.shape[0],40,4).any(2)
def backdrop(y0,y1,img,off):
    assert img.shape[1]==BW and off%4==0 and 0<=off<=BW-W and (y1-y0)%8==0 and y0%8==0,(y0,y1,off)
    a_=pack(img[y0:y1]); nx=BW//16
    m=b"".join(tile(a_[y:y+8,x*4:x*4+4].tobytes()) for y in range(0,y1-y0,8) for x in range(nx))
    b,a=ROOM.put(m,"maps")
    return bytes(((y1-y0)//8,off//4,b))+w16(a)+dirty(y0,y1,img,off)
def record(p):
    COST[0]=0
    body=bytearray((len(p.bands),))
    at=0
    for y0,y1,img,off in p.bands:
        assert y0==at; at=y1; body+=backdrop(y0,y1,img,off)
    assert at==HT
    for o in p.ops:
        body+=figure(o[1],o[2],o[3]) if o[0]=="s" else line_entry(o)
    body.append(0xff); assert len(body)<0x400,len(body)
    return w16(len(body))+bytes(body),COST[0]

def checksum(c,g,n):
    a=0
    for row in pack(g)[n&7::8].tolist():
        for i in range(0,40,8):
            a=(a+sum(row[i:i+8]))&255; a=(a<<1|a>>7)&255
    c[0]=(c[0]+a)&255
    for k in (1,2,3): c[k]=(c[k]+c[k-1])&255

def pictures():
    va=NOTES["va"]
    for i in range(TPICS): yield -1,i,art.picture(-1,i,va)
    for k in range(4):
        for i in range(SPICS[k]): yield k,i,art.picture(k,i,va)

def build(path,music,save=None):
    c=[0,0,0,0]; recs=[]; shown=[]; costs={}
    for n,(k,i,p) in enumerate(pictures()):
        g=art.compose(p); checksum(c,g,n)
        if save is not None: shown.append(g.copy())
        r,cost=record(p); PREV[0]=g; recs.append(r); costs.setdefault(k,[]).append(cost)
    res=art.Pic((0,HT,art.wide(art.result_bg()),art.M))
    respic=len(recs); recs.append(record(res)[0])
    if save is not None: shown.append(art.compose(res))
    where=[ROOM.put(r,"lists") for r in recs]
    # the result page's figures
    def single(g,x,y):
        e=figure(g,x,y); assert len(e)==5,len(e); return e
    places=[]
    for y in art.ROWY: places+=[(art.FPSX,y),(art.FPSX+6,y),(art.FPSX+18,y),(art.LOWX,y),(art.LOWX+6,y)]
    places+=[(art.CHECKX+6*k,art.CHECKY) for k in range(8)]
    digits=b"".join(single(art.word(d,0),x,y) for x,y in places for d in "0123456789ABCDEF")
    say=b""
    for words in ("AS IT SHOULD BE","NOT AS IT SHOULD BE"):
        g=art.word(words,0); say+=single(g,(W-g.shape[1])//2,art.SAYY)
    # the recording
    snd=open(music,"rb").read(); n=-(-(TFRAMES+4*SFRAMES)//SNDEVERY); sndbank=[bytearray() for _ in range(6)]; table=[]
    for i in range(n):
        at=int(i*SNDEVERY*65.1041666/2+.5); piece=snd[at:at+512]; piece+=b"\x88"*(512-len(piece))
        b=i//PERBANK; table.append((0x8000+len(sndbank[b]),0x0e|b<<4)); sndbank[b]+=piece
    def bytes_(name,d): return name+":\n"+"".join(" .byte "+",".join(map(str,d[i:i+24]))+"\n" for i in range(0,len(d),24))
    inc=bytes_("rowl",[(BUF+40*y)&255 for y in range(HT)])+bytes_("rowh",[(BUF+40*y)>>8 for y in range(HT)])
    inc+=bytes_("vrowl",[(0x4000+48*y)&255 for y in range(HT)])+bytes_("vrowh",[(0x4000+48*y)>>8 for y in range(HT)])
    inc+=bytes_("pictab",b"".join(bytes((b,))+w16(a) for b,a in where))
    inc+=bytes_("sndlo",[a&255 for a,_ in table])+bytes_("sndhi",[a>>8 for a,_ in table])+bytes_("sndctl",[v for _,v in table])
    inc+=bytes_("everys",[EVERYS[k] for k in range(4)])+bytes_("spics",[SPICS[k] for k in range(4)])+bytes_("fpsd",b"".join(((SPICS[k]-1)*600).to_bytes(3,"little") for k in range(4)))
    inc+=bytes_("digits",digits)+bytes_("say",say)+bytes_("expect",c)
    consts=dict(TFRAMES=TFRAMES,SFRAMES=SFRAMES,TPICS=TPICS,RESPIC=respic,SNDN=n,SNDEVERY=SNDEVERY,SNDSIZE=32)
    T=tempfile.mkdtemp(); pass
    shutil.copy(H+"/game.s",T); open(T+"/tables.inc","w").write(inc); open(T+"/consts.inc","w").write("".join(f"{k} = {v}\n" for k,v in consts.items()))
    open(T+"/sv.cfg","w").write("""MEMORY { ZP: start=$0000, size=$0100, type=rw; ROM: start=$C000, size=$4000, type=ro, fill=yes, fillval=$FF, file=%O; }
SEGMENTS { ZEROPAGE: load=ZP, type=zp; CODE: load=ROM, type=ro; VECTORS: load=ROM, type=ro, start=$FFFA; }
""")
    subprocess.run(["ca65","game.s","-o","game.o"],cwd=T,check=True); subprocess.run(["ld65","-C","sv.cfg","-o","game.bin","game.o"],cwd=T,check=True)
    fixed=open(T+"/game.bin","rb").read(); shutil.rmtree(T); assert len(fixed)==0x4000
    rom=bytearray()
    for k in range(31):
        d=sndbank[k] if k<6 else ROOM.b[k]
        rom+=bytes(d)+b"\xff"*(0x4000-len(d))
    rom+=fixed
    open(path,"wb").write(bytes(rom))
    open(H+"/check.txt","w").write("%02X%02X%02X%02X\n"%tuple(c))
    for k,v in costs.items(): print("part",k,"about cycles a picture: mean %d, most %d of %d"%(sum(v)/len(v),max(v),EVERYS[k]*65536))
    print("pictures",len(recs),"figures",len(FIG),"room used",ROOM.kind,"check %02X%02X%02X%02X"%tuple(c))
    if save is not None: np.save(save,np.array(shown,np.int8))
if __name__=="__main__":
    build(sys.argv[1],os.environ.get("MUSICBIN") or H+"/music.bin",os.environ.get("SHOW_PICTURES"))
