# paint.py : the drawing in colours, the clock and the sound, in the language of sgs.py: whole numbers of 32 bits. The logic counts in points of its own, 120 x 148; each is 2 x 2 points of the screen.
# lib(n, ...) is function n of the phone's own library, ask(n, ...) one that gives a result, image(x,y,n) draws a picture
PAINT='''
def ink(c): lib(39,c>>16,c>>8&255,c&255)
def box(c,x,y,w,h):
    if w>0 and h>0: ink(c); lib(70,x,y,x+w-1,y+h-1)
def mixed(a,b,t,n):
    r=(a>>16)+((b>>16)-(a>>16))*t//n; g=(a>>8&255)+((b>>8&255)-(a>>8&255))*t//n; return r<<16|g<<8|(a&255)+((b&255)-(a&255))*t//n
def letter(x,y,k):
    if k!=36: image(x*2,y*2,LETTER+k)
def word(x,y,n,p):
    for i in range(n): letter(x+i*4,y,TEXTN[p+i])
def text_(x,y,n,p): word(x*8,y,n,p)
def hexa_(x,y,v): letter(x*8,y,v>>4); letter(x*8+4,y,v&15)
def fill_(y,n,v): box(DARK,0,y*2,240,n*2+1)
def page_(): fill_(0,H,0)
def name_():
    box(DARK,0,H*2-16,240,17); word(2,H-6,6,PARTP[part_]); box(0x405070,136,H*2-10,96,6)
    if gone_>0: box(0xffd040,136,H*2-10,16*gone_,6)
def spr_(x,y,p):
    if p<NSMALL: image((x-40)*2,(y-47)*2,p)
    else: image((x-48)*2,(y-63)*2,p)
def sky():
    for i in range(8): box(SKYC[i],0,(HZ-HILL)*2*i//8,240,(HZ-HILL)*2*(i+1)//8-(HZ-HILL)*2*i//8)
    box(SKYC[7],0,(HZ-HILL)*2,240,HILL*2); x=0-(hx_&31)*16; image(x,(HZ-HILL)*2,HILLS)
    if x+512<240: image(x+512,(HZ-HILL)*2,HILLS)
def land_():
    # fields in perspective: every line takes its two colours in turns
    sky(); ph=cam_>>1&7
    for d in range(GROUND):
        a=FIELDA[d]; b=FIELDB[d]
        if FAR[d]+pos_&8: a=FIELDB[d]; b=FIELDA[d]
        y=(HZ+d)*2; per=(d+3)*24//7; ink(a); lib(70,0,y,239,y+1)
        if per>=8:
            h=per>>1; x=120-ph*per//8; ink(b); x-=(x//per)*per+per
            while x<240: lib(70,x,y,x+h-1,y+1); x+=per
def road__():
    sky(); d=0
    while d<GROUND:
        f=FAR[d]+pos_&8; e=d+1
        while e<GROUND and FAR[e]+pos_&8==f: e+=1
        if f: way=0x686c78; edge=0xd03828; box(0x70b850,0,(HZ+d)*2,240,(e-d)*2)
        else: way=0x606470; edge=0xf0f0f0; box(0x58a048,0,(HZ+d)*2,240,(e-d)*2)
        while d<e:
            m=(mid_[d]-32)*2; w=WIDE[d]*2; s=1+w//12; y=(HZ+d)*2; box(edge,m-w-s,y,2*(w+s),2); box(way,m-w,y,2*w,2)
            if f: box(0xf0f0f0,m-s//2,y,s,2)
            d+=1
def floor__():
    up=(pos_&31)*2; r=0
    while r<H*2+64:
        odd=(r>>6)&1; x=0-32*odd
        while x<240:
            image(x,r-up,SLAB+((x+32*odd>>6)+odd&1)); x+=64
        r+=64
def maze__():
    for i in range(5): box(CEIL[i],0,MID*i//5*2,240,34); box(GRND[i],0,(MID+MID*i//5)*2,240,34)
    c=0
    while c<NR:
        h=hh_[c]; w=how_[c]; e=c+1
        while e<NR and hh_[e]==h and how_[e]==w: e+=1
        k=mixed(WALL0[w],WALL1[w],h,MID); x=c*8; n=(e-c)*8; box(k,x,(MID-h)*2,n,4*h); ink(DARK); lib(70,x,(MID-h)*2,x+n-1,(MID-h)*2+1); lib(70,x,(MID+h)*2-2,x+n-1,(MID+h)*2-1)
        if h>16: ink(mixed(k,DARK,1,3)); lib(70,x,MID*2-h,x+n-1,MID*2-h+1); lib(70,x,MID*2,x+n-1,MID*2+1); lib(70,x,MID*2+h,x+n-1,MID*2+h+1)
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
        a=a+da&65535; b=b+db&65535; m=b>>8&0xf0|a>>12
        if cells[m]:
            if cells[m]==1: break
            for i in range(NB):
                if rob_[i]==m and seen_[i]==255: seen_[i]=n; at_c_[i]=c_
        n+=1
        if n>=DEEP: break
    n_=n; gh_=a>>8; o_=a-da>>8&0xf0
def clear_(): pass
def ready_(): pass
def flip_(): lib(95)
def beats(): return ask(155,0)*4//125
def start_(): lib(156,0); seenb=0; tick=0; sc_=0; lib(130,TUNES+part_)
def ticks_():
    n=beats(); tick+=n-seenb; seenb=n
    if tick>255: tick=255
    return tick
def tick0_(): tick=0
def halt_():
    while beats()==seenb: pass
def tone_(v): pass
def quiet_(): lib(131)
'''
