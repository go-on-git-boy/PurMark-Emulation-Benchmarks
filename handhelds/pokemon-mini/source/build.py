# build.py OUT.min : PurMark for the Pokemon mini. Needs python3 with numpy.
# art.py draws every picture as a background and a list of figures and lines. The console puts each one together itself,
# 36 times a second, into its picture memory: it copies the background, sets the figures and draws the lines. Grey is
# a point that is dark in every other picture. The check number is made from every byte of every picture.
import os,sys,math
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.dont_write_bytecode=True
import art,s1c88
from asm import assemble
from art import W,HT,RATE,TITLE,SLOT,SHOWN
VERSION=3
ROMSIZE=0x80000
def _near(n):
    for p in (H+"/../../../tools/show/"+n,H+"/../tools/show/"+n):
        if os.path.exists(p): return p
    return os.environ[n.split(".")[0].upper()]
NOTES=np.load(_near("notes.npz"))

# ------------------------------------------------------------------ the pictures as bytes
def dark(g,n,x0=0,y0=0):
    """which points are dark in picture n (g holds 0 light, 1 dark, 2 grey)"""
    yy,xx=np.indices(g.shape)
    return (g==1)|((g==2)&(((xx+x0+yy+y0+n)&1)==1))
def pages(bits):
    """8 points of a column in a byte, the upper one lowest"""
    b=bits.reshape(bits.shape[0]//8,8,bits.shape[1])
    return sum(b[:,k].astype(np.uint16)<<k for k in range(8)).astype(np.uint8).reshape(-1)
def variant(g,s,ph):
    """a figure moved down s lines, for one of the two turns of its grey: mask and ink for every byte"""
    h,w=g.shape; n=(h+s+7)//8
    full=np.full((n*8,w),-1,np.int8); full[s:s+h]=g
    yy,xx=np.indices(full.shape)
    ink=(full==1)|((full==2)&(((xx+yy+ph)&1)==1))
    out=np.empty((n,w,2),np.uint8)
    out[:,:,0]=pages(full<0).reshape(n,w); out[:,:,1]=pages(ink).reshape(n,w)
    return out.tobytes()

# ------------------------------------------------------------------ sound
CLOCK=2000000
def voice(t):
    j=int(t*60); k=min(599,int(t*12)); a=NOTES["a"]
    for v in (0,1,2):
        if a[v,max(0,j-2):j+3].mean()>.0035: return float(NOTES["f"][v,k])
def tone(f,duty,vol):
    p=int(round(CLOCK/f))-1; piv=max(1,int(p*duty))
    return [p&255,p>>8,piv&255,piv>>8,vol]
QUIET=[0,0,0,0,0]
MUSIC_DUTY,MUSIC_VOL=.01,1                    # very short pulses on the half volume: about -20 LUFS from the emulator
FART_DUTY,FART_VOL,FART_NOTE=1/1500,1,36      # the shortest click there is, at 65 to 78 Hz: far under the riff
def sound(n,nofarts=False):
    """one note for every picture: the beeper has one voice"""
    if n>=SHOWN: return QUIET
    t=n/RATE; j=min(2999,int(t*60))
    part=-1 if n<TITLE else (n-TITLE)//SLOT
    duty,vol=MUSIC_DUTY,MUSIC_VOL
    if part>=0:                                  # every scene fades in and out: shorter pulses
        q=(n-TITLE)%SLOT; edge=min(q,SLOT-1-q)
        if edge<4: duty/=8
        elif edge<9: duty/=3
    if part==2 and n%3==2:
        va=float(NOTES["va"][j])
        if va>.02:                               # CROWD: a fart, a low short rattle much quieter than the riff
            return QUIET if nofarts else tone(FART_NOTE+int(float(NOTES["vf"][j]))%4,FART_DUTY,FART_VOL)
    no=NOTES["noise"]
    if float(no[j])>.014 and float(no[j])>1.4*float(no[max(0,j-4)]): return tone(110,duty,vol)      # the drum
    f=voice(t)
    return tone(f*4,duty,vol) if f else QUIET

# ------------------------------------------------------------------ everything that goes on the cartridge
class Rom:
    """data from 64 KB on; nothing lies across the border of 64 KB, because the processor's pointers don't count past it"""
    def __init__(s): s.b=bytearray(b"\xff"*ROMSIZE); s.at=0x10000; s.seen={}
    def put(s,data):
        if data in s.seen: return s.seen[data]
        if (s.at&0xffff)+len(data)>0x10000: s.at=(s.at|0xffff)+1
        a=s.at; assert a+len(data)<=ROMSIZE,"cartridge full"
        s.b[a:a+len(data)]=data; s.at+=len(data); s.seen[data]=a; return a
    def room(s,n):
        if (s.at&0xffff)+n>0x10000: s.at=(s.at|0xffff)+1
        a=s.at; s.at+=n; assert s.at<=ROMSIZE; return a
def p3(a): return bytes((a&255,a>>8&255,a>>16))

SPRITES=[]; IDS={}
def sid(g):
    k=(g.shape,g.tobytes())
    if k not in IDS: IDS[k]=len(SPRITES); SPRITES.append([g,{}])
    return IDS[k]
def chars():
    """the figures and words that only the result page needs"""
    out={}
    for c in "0123456789ABCDEF":
        g=art.grid(3,5); art.text(g,0,0,c,1); out[c]=sid(g)
    for w in ("RIGHT","WRONG"):
        g=art.grid(art.width(w),5); art.text(g,0,0,w,1); out[w]=sid(g)
    return out
def result_bg():
    g=art.mouth_bg()
    art.centre(g,5,"YOU HAVE BEEN MEASURED")
    art.text(g,6,12,"SCENE"); art.text(g,51,12,"LOWEST FPS"); art.line(g,4,18,91,18,2)
    for k,n in enumerate(("FLIGHT","RACE","CROWD","BATTLE")): art.text(g,6,20+k*6,n)
    art.text(g,6,45,"CHECK")
    art.centre(g,52,"THAT IS ALL OF YOU.")
    return g
LOWX,LOWY=83,20; CHECKX,CHECKY,RIGHTX=30,45,70

UNROLL,STEP=16,7          # game.s: so many columns in a row, and so many bytes of program for each
def place(i,x,y,n):
    """a figure at x,y, cut to the screen: which variant, where in it, where on the screen, how wide, how many pages"""
    g,v=SPRITES[i]; h,w=g.shape; s=y&7; ph=(x+n)&1; top=y>>3
    left=max(0,-x); cnt=min(w,W-x)-left; first=max(0,-top); last=min((h+s+7)//8,8-top)
    if cnt<=0 or last<=first: return None
    v[s*2+ph]=None
    it=(cnt+UNROLL-1)//UNROLL
    return ("s",i,s*2+ph,first*w*2+left*2,0x1000+(top+first)*96+x+left,(it*UNROLL-cnt)*STEP,it,last-first,w*2)
def pictures(nofarts=False):
    """the shown pictures: (sound, background bytes, draw list, what the screen will hold)"""
    out=[]
    for n in range(SHOWN):
        p=art.picture(n,NOTES)
        g=art.compose(p)
        ops=[]
        for o in p.ops:
            if o[0]=="s":
                _,spr,x,y=o
                q=place(sid(spr),x,y,n)
                if q: ops.append(q)
            else: ops.append((0xFE,)+o[1:])
        out.append((sound(n,nofarts),pages(dark(p.bg,n)).tobytes(),ops,pages(dark(g,n))))
    return out

def checksum(c,screen,n):
    """as the console does it: a running byte over one half of the picture (the halves take turns), turned after
    every 8 bytes, then into four bytes"""
    a=0
    for i in range(384*(n&1),384*(n&1)+384,8):
        for k in range(8): a=(a+int(screen[i+k]))&255
        a=(a<<1|a>>7)&255
    c[0]=(c[0]+a)&255
    for k in (1,2,3): c[k]=(c[k]+c[k-1])&255

def data(nofarts=False):
    pics=pictures(nofarts); ch=chars()
    c=[0,0,0,0]
    for n,p in enumerate(pics): checksum(c,p[3],n)
    rom=Rom()
    table=rom.room(3*SHOWN)                                        # where each picture's list is
    where={}
    def variant_at(i,k):
        if (i,k) not in where: where[i,k]=rom.put(variant(SPRITES[i][0],k>>1,k&1))
        return where[i,k]
    def entry(o):
        if o[0]==0xFE: return bytes(o)
        _,i,k,off,dst,skip,it,pg,stride=o
        a=variant_at(i,k)+off; assert dst>=0x1000 and dst<0x1300
        return bytes((a>>16,a&255,a>>8&255,dst&255,dst>>8,skip,it,pg,stride))
    for n,(snd,bg,ops,_) in enumerate(pics):
        a=rom.put(bg)
        rec=bytes(snd)+p3(a)+b"".join(entry(o) for o in ops)+b"\xff"
        rom.b[table+3*n:table+3*n+3]=p3(rom.put(rec))
    # every figure that the result page can show, at each of its places
    figs=[]
    for k in range(16):
        x,y=(LOWX+4*(k%2),LOWY+6*(k//2)) if k<8 else (CHECKX+4*(k-8),CHECKY)
        figs+=[entry(place(ch[c],x,y,0)) for c in "0123456789ABCDEF"]
    words=[entry(place(ch[w],RIGHTX,CHECKY,0)) for w in ("RIGHT","WRONG")]
    both=rom.put(b"".join(figs)+b"".join(words))
    res=[rom.put(pages(dark(result_bg(),k)).tobytes()) for k in (0,1)]
    return rom,table,both,res,c,pics

# ------------------------------------------------------------------ the program
def program(table,both,res,check):
    src=open(H+"/game.s").read()
    consts=dict(SHOWN_L=SHOWN&255,SHOWN_H=SHOWN>>8,SLOT_L=SLOT&255,SLOT_H=SLOT>>8,FIRST=TITLE,
        TABLE=table&0xffff,TABLEB=table>>16,FIGS=both&0xffff,WORDS=(both&0xffff)+256*9,RESB=both>>16,
        RES0=res[0]&0xffff,RES0B=res[0]>>16,RES1=res[1]&0xffff,RES1B=res[1]>>16,E0=check[0],E1=check[1],E2=check[2],E3=check[3])
    out,sy=assemble("".join(f"{k} = {v}\n" for k,v in consts.items())+src,s1c88.enc,big=False)
    assert max(out)<0x10000
    return out,sy
def build(path,nofarts=False,quiet=False):
    rom,table,both,res,check,pics=data(nofarts)
    out,sy=program(table,both,res,check)
    b=rom.b
    b[:0x2100]=bytes(0x2100)
    for k,v in out.items(): b[k]=v
    open(path,"wb").write(bytes(b))
    if not quiet: print("pictures",len(pics),"figures",len(SPRITES),"data ends at",hex(rom.at),"check %02X%02X%02X%02X"%tuple(check))
    return pics,check,sy
if __name__=="__main__":
    pics,check,sy=build(sys.argv[1],os.environ.get("NOFARTS") is not None)
    open(H+"/check.txt","w").write("%02X%02X%02X%02X\n"%tuple(check))
    if os.environ.get("SHOW_PICTURES"):
        np.save(os.environ["SHOW_PICTURES"],np.array([p[3] for p in pics]))
