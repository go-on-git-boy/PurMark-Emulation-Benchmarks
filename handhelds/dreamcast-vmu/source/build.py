# build.py OUT.vms : PurMark for the Dreamcast's VMU (Sanyo LC86K, 48 by 32 points of one bit, a beeper).
# art.py draws all 2760 pictures (60 a second); they are stored as the bytes that change from one picture to the next.
# The program puts them on the display, one for every picture of the console, adds up every byte it shows, and compares.
import sys,os,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)     # asm.py, lc86k.py: our assembler for this processor
import art,lc86k
from asm import assemble
VERSION=3
NOTES=np.load(os.environ.get("NOTES",H+"/../../../tools/show/notes.npz"))
TITLE,PICS=art.TITLE,art.PICS
assert art.RATE==1
FRAME=1666                  # the console's time: cycles in one picture (of 100000 a second)
PRR,LR=257-98,256-17        # the clock: 98 * 17 = 1666
BYTE,RUN,BUDGET=13,24,1400  # cycles for one changed byte, for one row of them, and at most for one picture
PAGETIME=150

# ------------------------------------------------------------------ where a byte of the picture lies in the display's memory
def place(i):
    y,x=i//6,i%6; l=y%16
    return y//16, 0x80+l*6+4*(l//2)+x
# ------------------------------------------------------------------ sound
CLOCK=100000.0; SR=32768
def tone(width,high):
    """T1LR and T1LC for a wave of so many samples, of which so many are on (that is how loud it is: the beeper has no volume)"""
    n=math.ceil(width*CLOCK/SR)
    while int(n*(SR/CLOCK))<width: n+=1
    assert n<=256 and int(n*(SR/CLOCK))==width,(width,n)
    lr=256-n; lc=lr+int((width-high)*n/width)
    got=width-math.ceil(abs((lc-lr)/(256-lr)*width))
    assert got==high,(width,high,got)
    return lr,min(255,lc)
def voice(t):
    """the note of the riff at second t: the loudest of its three voices, the low one first"""
    k=min(int(t*12),599); a=NOTES["a"]; j=min(int(t*60),2999)
    for v in (0,1,2):
        if a[v,max(0,j-2):j+3].mean()>.0035: return float(NOTES["f"][v,k])
    return None
def sounds():
    """for every picture of title and scenes: which tone (0: none)"""
    table=[(255,255)]; index={}
    def code(t):
        if t not in index: index[t]=len(table); table.append(t)
        return index[t]
    out=[]; farts=0
    for p in range(TITLE+4*PICS):
        t=(p//3*3)/60                                    # a note lasts three pictures
        f=voice(t); c=0
        part=-1 if p<TITLE else (p-TITLE)//PICS
        if f is not None:
            width=int(round(SR/(8*f)))                   # the riff three octaves up: the beeper can't go below 394 Hz
            high=max(1,round(width/4))
            if part>=0:                                  # every scene fades in and out: shorter pulses
                q=(p-TITLE)%PICS; edge=min(q,PICS-1-q)
                if edge<6: high=max(1,high//4)
                elif edge<12: high=max(1,high//2)
            c=code(tone(width,high))
        # CROWD: the farts. The beeper has one voice, so they take every third picture and the riff the other two
        va=float(NOTES["va"][min(2999,p)]); vf=float(NOTES["vf"][min(2999,p)])
        if part==2 and va>.02 and p%3==2:
            c=code(tone(83-int(vf)%8,1)); farts+=1
        out.append(c)
    return table,out,farts
# ------------------------------------------------------------------ the pictures
def pictures():
    T=[art.title(s) for s in range(TITLE)]
    S=[[art.scene(k,i) for i in range(PICS)] for k in range(4)]
    return [np.packbits(f,axis=1).reshape(-1) for f in T+[f for s in S for f in s]]
def encode(pics,codes):
    """the stream, the check number and the pictures as the display will really show them.
    A picture that changes too much for one picture's time keeps some bytes for the next one (that is 1/60 second later)."""
    screen=np.zeros(192,np.uint8); age=np.zeros(192,int); out=[]; shown=[]; c=[0,0,0,0]; put_off=0; worst=0
    addr=[place(i) for i in range(192)]
    for p,t in enumerate(pics):
        diff=[i for i in range(192) if t[i]!=screen[i]]
        take=set(); cost=0
        for i in sorted(diff,key=lambda i:(-age[i],i)):
            near=(i-1 in take and i%6) or (i+1 in take and i%6!=5)
            x=BYTE+(0 if near else RUN)
            if cost+x>BUDGET: break
            take.add(i); cost+=x
        worst=max(worst,cost)
        for i in range(192):
            if i in diff and i not in take: age[i]+=1
            else: age[i]=0
        if len(take)<len(diff): put_off+=1
        b=[codes[p]]; bank=None
        order=sorted(take); k=0
        while k<len(order):
            a=order[k]; n=1
            while k+n<len(order):
                j=order[k+n]; prev=order[k+n-1]
                if j==prev+1 and addr[j][0]==addr[prev][0] and addr[j][1]==addr[prev][1]+1: n+=1
                else: break
            bk,ad=addr[a]
            if bk!=bank: b.append(1+bk); bank=bk
            b+=[ad,n]
            for i in order[k:k+n]:
                b.append(int(t[i]^screen[i])); screen[i]=t[i]
                c[0]=(c[0]+int(t[i]))&255; c[1]=(c[1]+c[0])&255
            c[2]=(c[2]+c[1])&255; c[3]=(c[3]+c[2])&255
            k+=n
        b.append(0); out+=b; shown.append(screen.copy())
    return out,c,shown,put_off,worst
# ------------------------------------------------------------------ the result pages
def teeth(f):
    for x in range(0,48,6):
        art.put(f,x,0,"XXXXX./.XXX../..X...")
        art.put(f,x+1,29,"..X.../.XXX../XXXXX.")
def pages():
    def new():
        f=art.blank(); teeth(f); return f
    a=new()
    for y,s in ((7,"YOU HAVE"),(14,"BEEN"),(21,"MEASURED")): art.centre(a,y,s)
    b=new()
    for y,s in zip((5,11,17,23),("FLIGHT","RACE","CROWD","BATTLE")): art.text(b,0,y,s)
    def c(word):
        f=new(); art.centre(f,5,"SAME RUN"); art.centre(f,17,word); art.centre(f,23,f"VERSION {VERSION}"); return f
    return [a,b,c("RIGHT"),c("WRONG")]
def xram(f):
    """the 192 bytes of a page: first bank, then second bank, in the order the program writes them"""
    return [int(v) for v in np.packbits(f,axis=1).reshape(-1)]
# ------------------------------------------------------------------ the program
VARS="""r0 r1 ptr r3 tick late_lo late_hi el_lo el_hi ofs left_lo left_hi n cur c0 c1 c2 c3 part i j tmp tmp2 tmp3 page wait_
st0 st1 el0_lo el0_hi sc0 sc1 sc2 sc3 sc4 sc5 sc6 sc7 d0 d1 d2 d3 v0 v1 v2 q_lo q_hi""".split()
def program(stream,table,check):
    V="".join(f"{n} = {i}\n" for i,n in enumerate(VARS))
    A="""
    org 0
    jmp go
    org 3
    reti
    org $0B
    reti
    org $13
    reti
    org $1B
    clr1 BTCR,1
    clr1 BTCR,3
    reti
    org $23                 ; the clock of the game, once a picture
    jmp tickint
    org $2B
    clr1 T1CNT,1
    clr1 T1CNT,3
    reti
    org $33
    reti
    org $3B
    reti
    org $43
    reti
    org $4B
    clr1 $14E,1
    reti
tickint: clr1 T0CNT,1
    clr1 T0CNT,3
    inc tick
    inc el_lo
    push ACC
    ld el_lo
    bnz @n
    inc el_hi
@n: pop ACC
    reti
    org $1F0                ; the way back to the menu of the console
    not1 EXT,0
    jmp $1F0
    org $200
HEAD
go: mov #$80,IE
    mov #2,PSW
    mov #$7F,SP
    mov #$81,OCR
    mov #$10,VSEL
    mov #0,VRMAD2
    mov #0,STAD
    mov #9,MCR
    mov #$10,r0
@a: mov #0,@r0
    inc r0
    ld r0
    bnz @a
    mov #0,T0CNT            ; both clocks stand still first, whatever was in there
    mov #0,T1CNT
    mov #0,BTCR
    mov #0,PCON
    mov #0,VRMAD1
    mov #1,XBNK
    call clear
    mov #0,XBNK
    call clear
    mov #0,P1
    mov #$80,P1FCR
    mov #$80,P1DDR
    mov #255,T1LR
    mov #255,T1LC
    mov #DELAY/8+1,tmp      ; the pictures of the game begin just after those of the console
@d: nop
    nop
    nop
    nop
    nop
    nop
    nop
    dbnz tmp,@d
    mov #PRR,T0PRR
    mov #LR,T0LR
    mov #255,T0HR
    mov #$E4,T0CNT
    mov #lo(STREAM),TRL
    mov #hi(STREAM),TRH
    mov #0,ofs
; the title
    mov #lo(TITLE),left_lo
    mov #hi(TITLE),left_hi
    call run
; the four scenes. Their time: pictures of the console from the first one to the last
    ld el_lo
    st st0
    ld el_hi
    st st1
    mov #0,part
@s: ld el_lo
    st el0_lo
    ld el_hi
    st el0_hi
    mov #lo(PICS),left_lo
    mov #hi(PICS),left_hi
    call run
    ld part                 ; keep the time of this scene
    rol
    add #sc0
    st r0
    ld el_lo
    sub el0_lo
    st @r0
    inc r0
    ld el_hi
    subc el0_hi
    st @r0
    inc part
    ld part
    bne #4,@s
    jmp results
clear: mov #$80,ptr
@a: mov #0,@r2
    inc ptr
    ld ptr
    bne #$FC,@a
    ret
; left_hi:left_lo pictures, one for every tick of the clock
run:
frame:
@w: ld tick
    bz @w
    dec tick
    ld tick
    bz @ok
    inc late_lo             ; we are behind
    ld late_lo
    bnz @ok
    inc late_hi
@ok:
    ld ofs                  ; the tone of this picture
    ldc
    inc ofs
    be cur,@nt
    st cur
    bz @q
    rol
    st tmp
    mov #lo(TONES),tmp2
    mov #hi(TONES),tmp3
    ld TRL
    push ACC
    ld TRH
    push ACC
    ld tmp2
    st TRL
    ld tmp3
    st TRH
    ld tmp
    ldc
    st T1LR
    ld tmp
    inc ACC
    ldc
    st T1LC
    pop ACC
    st TRH
    pop ACC
    st TRL
    mov #$10,T1CNT          ; the emulator takes a new tone only when the clock starts again
    nop
    mov #$50,T1CNT
    jmp @nt
@q: mov #0,T1CNT
@nt:
    ld ofs
    bnz next
    inc TRH
; rows of changed bytes: 0 ends the picture, 1 and 2 take a bank of the display, else the place, how many, and the changes
next:
    ld ofs
    ldc
    inc ofs
    st tmp
    ld ofs
    bnz @a
    inc TRH
@a: ld tmp
    bz done
    bp ACC,7,row
    dec ACC
    st XBNK
    jmp next
row: st ptr
    ld ofs
    ldc
    st n
    inc ofs
    ld ofs
    bnz byte
    inc TRH
byte:
    ld ofs
    ldc
    xor @r2
    st @r2
    add c0                  ; the check number: of every byte as the memory of the display gives it back
    st c0
    add c1
    st c1
    inc ptr
    inc ofs
    ld ofs
    bnz @a
    inc TRH
@a: dbnz n,byte
    ld c2
    add c1
    st c2
    ld c3
    add c2
    st c3
    jmp next
done:
    ld left_lo
    bnz @a
    dec left_hi
@a: dec left_lo
    ld left_lo
    or left_hi
    bnz again
    ret
again: jmp frame

results:
@w: ld tick                 ; the result page comes when the next picture would
    bz @w
    mov #0,T1CNT
    mov #0,cur
    mov #lo(PAGE0),TRL      ; the first page at once, the sums for the second one after it
    mov #hi(PAGE0),TRH
    call copy
; pictures a second of each scene, times ten: PICS * 600 / its time. Counted down, the numbers are small
    mov #0,part
@s: ld part
    rol
    add #sc0
    st r0
    ld @r0
    st st0
    inc r0
    ld @r0
    st st1
    mov #lo(PICS*600),v0
    mov #hi(PICS*600),v1
    mov #(PICS*600)/65536,v2
    mov #0,q_lo
    mov #0,q_hi
@d: ld v0
    sub st0
    st v0
    ld v1
    subc st1
    st v1
    ld v2
    subc #0
    st v2
    bn PSW,7,@e
    jmp @f
@e: inc q_lo
    ld q_lo
    bnz @d
    inc q_hi
    jmp @d
@f: ld part                 ; three figures: hundreds, tens, ones
    rol
    add part
    add #d0_
    st r0
    mov #0,tmp
@h: ld q_lo
    sub #100
    st tmp2
    ld q_hi
    subc #0
    bp PSW,7,@t
    st q_hi
    ld tmp2
    st q_lo
    inc tmp
    jmp @h
@t: ld tmp
    st @r0
    inc r0
    mov #0,tmp
@u: ld q_lo
    sub #10
    bp PSW,7,@v
    st q_lo
    inc tmp
    jmp @u
@v: ld tmp
    st @r0
    inc r0
    ld q_lo
    st @r0
    inc part
    ld part
    bne #4,@s
    mov #0,page
    jmp wait
show:
@w: ld tick
    bz @w
    mov #0,tick
    ld page
    bnz @n1
    mov #lo(PAGE0),TRL
    mov #hi(PAGE0),TRH
    call copy
    jmp wait
@n1: ld page
    bne #1,@n2
    mov #lo(PAGE1),TRL
    mov #hi(PAGE1),TRH
    call copy
    call numbers
    jmp wait
@n2: ld c0
    bne #E0,@bad
    ld c1
    bne #E1,@bad
    ld c2
    bne #E2,@bad
    ld c3
    bne #E3,@bad
    mov #lo(PAGE2),TRL
    mov #hi(PAGE2),TRH
    jmp @c
@bad: mov #lo(PAGE3),TRL
    mov #hi(PAGE3),TRH
@c: call copy
    call hex
wait:
    mov #PAGETIME,wait_
@t: ld tick
    bz @t
    mov #0,tick
    dbnz wait_,@t
    inc page
    ld page
    bne #3,@again
    mov #0,page
@again: jmp show
copy:                       ; 96 bytes for each bank
    mov #0,XBNK
    mov #0,i
    call half
    mov #1,XBNK
    call half
    mov #0,XBNK
    ret
half: mov #$80,ptr
@a: mov #12,j
@b: ld i
    ldc
    st @r2
    inc ptr
    inc i
    dbnz j,@b
    ld ptr
    add #4
    st ptr
    ld ptr
    bne #$00,@a
    ret
; a byte of two characters on a line of text: its figures in d0 and d1. tmp: line, tmp2: byte of the line
pair:
    mov #0,i                ; the row of the letters
@r: ld d0
    rol
    rol
    add d0
    add i                   ; d0*5 + row
    st tmp3
    mov #lo(LEFT),TRL
    mov #hi(LEFT),TRH
    ld tmp3
    ldc
    st d2
    ld d1
    rol
    rol
    add d1
    add i
    st tmp3
    mov #lo(RIGHT),TRL
    mov #hi(RIGHT),TRH
    ld tmp3
    ldc
    or d2
    st d2
    ld tmp                  ; line*5 + row
    rol
    rol
    add tmp
    add i
    rol
    st tmp3
    mov #lo(ROWS),TRL
    mov #hi(ROWS),TRH
    ld tmp3
    ldc
    st XBNK
    ld tmp3
    inc ACC
    ldc
    add tmp2
    st ptr
    ld d2
    st @r2
    inc i
    ld i
    bne #5,@r
    mov #0,XBNK
    ret
numbers:                    ; "60.0" at the right of each line
    mov #0,part
@s: ld part
    rol
    add part
    add #d0_
    st r1
    ld @r1
    bnz @h
    ld #10                  ; no hundreds: empty
@h: st d0
    inc r1
    ld @r1
    st d1
    ld part
    st tmp
    mov #4,tmp2
    call pair
    ld part
    rol
    add part
    add #d0_+2
    st r1
    mov #11,d0              ; the point
    ld @r1
    st d1
    mov #5,tmp2
    call pair
    inc part
    ld part
    bne #4,@s
    ret
hex:                        ; the check number, on the second line, bytes 1 to 4
    mov #0,part
@s: ld part
    add #c0
    st r1
    ld @r1
    st tmp3
    and #15
    add #12                 ; the figures of the check number follow the 12 others in the tables
    st d1
    ld tmp3
    ror
    ror
    ror
    ror
    and #15
    add #12
    st d0
    mov #1,tmp              ; line 1
    ld part
    inc ACC
    st tmp2
    call pair
    inc part
    ld part
    bne #4,@s
    ret
"""
    # where the four figures of each scene are kept: 3 places a scene
    V+=f"d0_ = {len(VARS)}\n"
    head=list(b"PURMARK         ")+list(f"PURMARK BENCHMARK VERSION {VERSION}".encode().ljust(32))+list(b"PURMARK".ljust(16,b"\0"))+[1,0]+[10,0]+[0,0]+[0,0]+[0]*4+[0]*20
    pal=[0xF,0xF0]+[0xFF,0xFF]+[0,0]*14
    icon=ICON.split("/"); ic=[]
    for y in range(16):
        row=[2 if icon[y][x]=="X" else 0 for x in range(16)]
        line=[v*17 for v in row]
        ic+=line+line
    A=A.replace("HEAD","    db "+",".join(map(str,head+pal+ic)))
    # the letters of the numbers: 0 to 9, the empty place, the point, then 0 to F for the check number
    order=[art.FONT[c] for c in "0123456789 ."+"0123456789ABCDEF"]
    lf=[v<<5 for g in order for v in g]; rt=[v<<1 for g in order for v in g]
    pg=pages()
    R=[]
    for y0 in (5,11,17,23):                    # where each row of each line of text lies
        for k in range(5):
            bank,ad=place((y0+k)*6); R+=[bank,ad]
    def db(name,v): return f"{name}: db "+",".join(map(str,v))+"\n"
    data=""
    data+="    align 256\n"+db("LEFT",lf)+"    align 256\n"+db("RIGHT",rt)+db("ROWS",R)
    data+="    align 256\n"+db("TONES",[v for t in table for v in t])
    for k,f in enumerate(pg): data+=db(f"PAGE{k}",xram(f))
    data+="    align 256\nSTREAM:\n"
    for i in range(0,len(stream),64): data+="    db "+",".join(map(str,stream[i:i+64]))+"\n"
    data+="endofgame:\n"
    consts=f"PRR = {PRR}\nLR = {LR}\nTITLE = {TITLE}\nPICS = {PICS}\nDELAY = {DELAY}\nPAGETIME = {PAGETIME}\n"+"".join(f"E{i} = {v}\n" for i,v in enumerate(check))
    return V+consts+A+data
ICON="/".join(["................","..X..........X..","..XX........XX..","..XXX......XXX..","..XXXXXXXXXXXX..","..X..........X..","..X.XXX..XXX.X..","..X..XX..XX..X..",
               "XXX..........XXX","..X....XX....X..","XXX..........XXX","..X..X.XX.X..X..","XXX...X..X...XXX","...X........X...","....XXXXXXXX....","................"])
DELAY=1475                  # the clock starts so late that no picture is changed while the console shows it (found with host.c)
def build(out):
    table,codes,farts=sounds()
    pics=pictures()
    stream,check,shown,put_off,worst=encode(pics,codes)
    assert len(table)<128
    A=program(stream,table,check)
    o,sy=assemble(A,lc86k.enc,syms=lc86k.SFR)
    n=max(o)+1; size=(n+511)//512*512
    print("stream",len(stream),"end",hex(sy["endofgame"]),"size",size,"tones",len(table),"fart pictures",farts,"pictures with bytes put off",put_off,"of",len(pics),"most cycles",worst,"check","%02X%02X%02X%02X"%tuple(check))
    assert size<=0x10000,"too long"
    open(out,"wb").write(bytes(o.get(k,0) for k in range(size)))
    if os.environ.get("SYM"):
        open(os.environ["SYM"],"w").write("".join(f"{v:04x} {k}\n" for k,v in sorted(sy.items(),key=lambda t:t[1])))
        np.save(os.environ["SYM"]+".shown.npy",np.array(shown+[np.packbits(f,axis=1).reshape(-1) for f in pages()]))
        np.save(os.environ["SYM"]+".want.npy",np.array(pics))
    open(os.path.join(H,"check.txt"),"w").write("%02X%02X%02X%02X\n"%tuple(check))
if __name__=="__main__": build(sys.argv[1])
