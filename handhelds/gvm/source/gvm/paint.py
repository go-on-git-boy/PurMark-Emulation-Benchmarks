# paint.py : the drawing in colours, the clock and the sound, in the language of sgs.py: whole numbers of 16 bits. The logic counts in points of its own, 128 x 128; each is a point of the screen.
# lib(n, ...) is function n of the phone's own library, ask(n, ...) one that gives a result, image(x,y,n) draws a picture
PAINT='''
def box(c,x,y,w,h):
    if w>0 and h>0: lib(13,c); lib(18,x,y,x+w-1,y+h-1)
def letter(x,y,k):
    if k!=36: image(x,y,LETTER+k)
def word(x,y,n,p):
    for i in range(n): letter(x+i*4,y,TEXTN[p+i])
def text_(x,y,n,p): word(x*8,y,n,p)
def hexa_(x,y,v): letter(x*8,y,v>>4); letter(x*8+4,y,v&15)
def fill_(y,n,v): box(DARK,0,y,W,n)
def page_(): fill_(0,H,0)
def name_():
    box(DARK,0,H-8,W,8); word(2,H-6,6,PARTP[part_]); box(BARE,W-52,H-5,48,3)
    if gone_>0: box(BARF,W-52,H-5,8*gone_,3)
def spr_(x,y,p):
    if p<NSMALL: image(x-40,y-47,p)
    else: image(x-48,y-63,p)
def sky():
    for i in range(8): box(SKYC[i],0,(HZ-HILL)*i//8,W,(HZ-HILL)*(i+1)//8-(HZ-HILL)*i//8)
    box(SKYC[7],0,HZ-HILL,W,HILL); x=0-(hx_&31)*8; i=0
    while x<W:
        if x>0-W: image(x,HZ-HILL,HILLS+i)
        x+=128; i=1-i
def land_():
    # fields in perspective: every line takes its two colours in turns
    sky(); ph=cam_>>1&7
    for d in range(GROUND):
        a=FIELDA[d]; b=FIELDB[d]
        if FAR[d]+pos_&8: a=FIELDB[d]; b=FIELDA[d]
        y=HZ+d; per=(d+3)*W//70; lib(13,a); lib(18,0,y,W-1,y)
        if per>=8:
            h=per>>1; x=W//2-ph*per//8; lib(13,b); x-=(x//per)*per+per
            while x<W: lib(18,x,y,x+h-1,y); x+=per
def road__():
    sky(); d=0
    while d<GROUND:
        f=FAR[d]+pos_&8; e=d+1
        while e<GROUND and FAR[e]+pos_&8==f: e+=1
        if f: way=WAYB; edge=RED; box(GRASSB,0,HZ+d,W,e-d)
        else: way=WAYA; edge=WHITE; box(GRASSA,0,HZ+d,W,e-d)
        while d<e:
            m=mid_[d]-32; w=WIDE[d]; s=1+w//12; y=HZ+d; box(edge,m-w-s,y,2*(w+s),1); box(way,m-w,y,2*w,1)
            if f: box(WHITE,m-s//2,y,s,1)
            d+=1
def floor__():
    up=pos_&31; r=0
    while r<H+32:
        odd=(r>>5)&1; x=0-16*odd
        while x<W:
            image(x,r-up,SLAB+((x+16*odd>>5)+odd&1)); x+=32
        r+=32
def maze__():
    for i in range(5): box(CEIL[i],0,MID*i//5,W,14); box(GRND[i],0,MID+MID*i//5,W,14)
    c=0
    while c<NR:
        h=hh_[c]; w=how_[c]; e=c+1
        while e<NR and hh_[e]==h and how_[e]==w: e+=1
        k=WALL0[h]; j=WALL0[h//2]
        if w: k=WALL1[h]; j=WALL1[h//2]
        x=c*4; n=(e-c)*4; box(k,x,MID-h,n,2*h); lib(13,DARK); lib(18,x,MID-h,x+n-1,MID-h); lib(18,x,MID+h-1,x+n-1,MID+h-1)
        if h>16: lib(13,j); lib(18,x,MID-h//2,x+n-1,MID-h//2); lib(18,x,MID,x+n-1,MID); lib(18,x,MID+h//2,x+n-1,MID+h//2)
        c=e
def marks_():
    # a copy of the maze that also knows where the robots stand
    if step_==0:
        for i in range(256): cells[i]=MAZE[i]
    else:
        for i in range(NB): cells[was[i]]=MAZE[was[i]]
    for i in range(NB): was[i]=rob_[i]; cells[was[i]]=2
def ray_():
    a=gh_<<8|gl_; b=ih_<<8|il_; da=dh_<<8|dl_; db=eh_<<8|el_; n=0
    while 1:
        a=a+da; b=b+db; m=b>>8&0xf0|a>>12&15
        if cells[m]:
            if cells[m]==1: break
            for i in range(NB):
                if rob_[i]==m and seen_[i]==255: seen_[i]=n; at_c_[i]=c_
        n+=1
        if n>=DEEP: break
    n_=n; gh_=a>>8&255; o_=a-da>>8&0xf0
def clear_(): pass
def ready_(): pass
def flip_(): lib(39)
def beats():
    # seconds and thousandths from the phone's clock; the minute begins again at 0
    lib(104,at(clock)); return clock[2]*32+clock[3]*4//125
def start_(): seenb=beats(); tick=0; sc_=0; lib(63,TUNES+part_)
def ticks_():
    n=beats(); d=n-seenb; seenb=n
    if d<0: d+=1920
    tick+=d
    if tick>255: tick=255
    return tick
def tick0_(): tick=0
def halt_():
    while beats()==seenb: pass
def tone_(v): pass
def quiet_(): lib(64)
'''
