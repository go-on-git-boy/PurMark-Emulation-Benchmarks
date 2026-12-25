# paint.py : the drawing in colours, the clock and the sound, in the language of nexe.py: whole numbers of 32 bits. The logic counts in points of its own, 136 x 176; the screen shows all but the 2 outermost on each side.
# rect(colour,x,y,w,h) and image(x,y,n) draw, show() brings the picture to the screen, ms() is the phone's clock, play(n) and hush() are the sound
PAINT='''
def box(c,x,y,w,h):
    if w>0 and h>0: rect(c,x-2,y,w,h)
def letter(x,y,k):
    if k!=36: image(x-2,y,LETTER+k)
def word(x,y,n,p):
    for i in range(n): letter(x+i*4,y,TEXTN[p+i])
def text_(x,y,n,p): word(x*8,y,n,p)
def hexa_(x,y,v): letter(x*8,y,v>>4); letter(x*8+4,y,v&15)
def page_(): box(DARK,0,0,W,H)
def name_():
    box(DARK,0,H-9,W,9); word(5,H-7,6,PARTP[part_]); box(BARE,W-55,H-6,48,3)
    if gone_>0: box(BARF,W-55,H-6,8*gone_,3)
def spr_(x,y,p):
    if p<NSMALL: image(x-42,y-47,p)
    else: image(x-50,y-63,p)
def sky():
    image(0,0,SKY); x=0-(hx_&31)*8
    while x<W:
        if x>0-256: image(x-2,HZ-HILL,HILLS)
        x+=256
def land_():
    # fields in perspective: every line takes its two colours in turns
    sky(); ph=cam_>>1&7
    for d in range(GROUND):
        a=FIELDA[d]; b=FIELDB[d]
        if FAR[d]+pos_&8: a=FIELDB[d]; b=FIELDA[d]
        y=HZ+d; per=(d+3)*2; box(a,0,y,W,1)
        if per>=8:
            h=per>>1; x=W//2-ph*per//8; x-=(x//per)*per+per
            while x<W: box(b,x,y,h,1); x+=per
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
            image(x-2,r-up,SLAB+((x+16*odd>>5)+odd&1)); x+=32
        r+=32
def maze__():
    for i in range(5): box(CEIL[i],0,MID*i//5,W,19); box(GRND[i],0,MID+MID*i//5,W,19)
    c=0
    while c<NR:
        h=hh_[c]; w=how_[c]; e=c+1
        while e<NR and hh_[e]==h and how_[e]==w: e+=1
        k=WALL0[h]; j=WALL0[h//2]
        if w: k=WALL1[h]; j=WALL1[h//2]
        x=c*4; n=(e-c)*4; box(k,x,MID-h,n,2*h); box(DARK,x,MID-h,n,1); box(DARK,x,MID+h-1,n,1)
        if h>16: box(j,x,MID-h//2,n,1); box(j,x,MID,n,1); box(j,x,MID+h//2,n,1)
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
def flip_(): show()
def beats(): return ms()*4//125
def start_(): seenb=beats(); tick=0; sc_=0; play(TUNES+part_)
def ticks_():
    n=beats(); tick+=n-seenb; seenb=n
    if tick>255: tick=255
    return tick
def tick0_(): tick=0
def halt_(): pass
def tone_(v): pass
def quiet_(): hush()
'''
# the phone calls the program for a moment and wants it back: the run is one step for each call, the waiting happens outside
EVENTS='''def frame():
    count+=1
def begin():
BEGIN
    step=0; work()
def work():
WORK
def main():
    c0=0; c1=0; c2=0; c3=0; part=0; state=0; quiet(); clear(); page(); TITLE; flip(); ticks(); tick0()
def tock():
    if state==0:
        if ticks()>=PAUSE:
            tick0(); state=1
            if ONLY<4: part=ONLY
            begin()
    elif state==1:
        if ticks()>=PACE[part]:
            wait(PACE[part]); flip(); step+=1
            if step<STEPS[part]: work()
            else:
                lowest[part]=low
                if ONLY>3: part+=1
                if part<4: begin()
                else: state=2; quiet(); clear(); page(); RESULT; flip()
'''
def evented(src,title,result):
    a=src.index('def scene():'); b=src.index('\ndef ',a+5); s=src[a:b].split('\n'); k=next(i for i,l in enumerate(s) if l.startswith('    for step in')); e=next(i for i,l in enumerate(s) if l.startswith('    lowest['))
    src=src[:a]+src[b+1:]
    for f in('def frame():','def main():'): a=src.index(f); b=src.find('\ndef ',a+5); src=src[:a]+(src[b+1:] if b>0 else '')
    body='\n'.join(l[4:] for l in s[k+1:e]); one=lambda t: '\n'.join(x if i==0 else ' '*16+x for i,x in enumerate(t.replace('\n    ','\n').split('\n')))
    return src+'\n'+EVENTS.replace('BEGIN','\n'.join(s[1:k])).replace('WORK',body).replace('TITLE',title).replace('RESULT',one(result))
