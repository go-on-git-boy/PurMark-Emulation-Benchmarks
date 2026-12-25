# t7000.py STEPS TICKS EXPECT OUT : the game for the Exelvision EXL 100 (processor TMS7020, picture chip TMS3556), as a cartridge of 32 KB. Turns the steps of tiny.py into TMS7000 code
import sys
from tiny import C
BUF,LETR,RAMP=0xC000,0xC100,0xC200; NAME,PAT=0x0600,0x1000
OI=dict(Add=0x28,Sub=0x2A,BitAnd=0x23,BitOr=0x24,BitXor=0x25); OR_=dict(Add=0x18,Sub=0x1A,BitAnd=0x13,BitOr=0x14,BitXor=0x15)
BR=dict(jmp=0xE0,z=0xE2,nz=0xE6,c=0xE3,nc=0xE7,n=0xE1); INV=dict(z='nz',nz='z',c='nc',nc='c')
class Asm:
    def __init__(s): s.a=[]; s.n=0
    def b(s,*v): s.a+=list(v)
    def lab(s,n): s.a.append(('L',n))
    def br(s,c,n): s.a.append(('B',c,n))
    def dj(s,op,n): s.a+=op; s.a.append(('D',n))        # the distance of a counting loop
    def build(s,org,fix):
        far=set()
        while 1:
            at=dict(fix); p=org; pos=[]
            for i,x in enumerate(s.a):
                pos.append(p)
                if isinstance(x,int) or x[0]=='D': p+=1
                elif x[0]=='L': at[x[1]]=p
                elif x[0]=='B': p+=2 if i not in far else 3 if x[1]=='jmp' else 5
                elif x[0]=='W': p+=2
                elif x[0]=='T': at[x[1]]=p; p+=len(x[2])
            new={i for i,x in enumerate(s.a) if not isinstance(x,int) and x[0]=='B' and i not in far and not -128<=at[x[2]]-pos[i]-2<=127}
            if not new: break
            far|=new
        o=bytearray(p-org)
        for i,x in enumerate(s.a):
            p=pos[i]-org; h=pos[i]
            if isinstance(x,int): o[p]=x&255
            elif x[0]=='D': d=at[x[1]]-h-1; assert -128<=d<=127; o[p]=d&255
            elif x[0]=='W': v=at[x[1]]; o[p]=v>>8; o[p+1]=v&255
            elif x[0]=='T': o[p:p+len(x[2])]=bytes(x[2])
            elif x[0]=='B':
                t=at[x[2]]
                if i not in far: o[p]=BR[x[1]]; o[p+1]=(t-h-2)&255
                elif x[1]=='jmp': o[p:p+3]=bytes([0x8C,t>>8,t&255])
                else: o[p:p+5]=bytes([BR[INV[x[1]]],3,0x8C,t>>8,t&255])
        s.at=at; return bytes(o)
# colours for the 16 rows of the picture: signs * 32 + ground, blue 4, green 2, red 1
def col(*r): return [f*32+b+8 for f,b,n in r for _ in range(n)]
COLOR=col((7,4,3),(7,4,3),(2,4,2),(3,2,8)) + col((7,4,3),(2,4,3),(2,0,10)) + col((7,0,3),(6,0,6),(3,0,5),(2,0,2)) + col((7,0,3),(6,4,10),(7,4,3)) + col((7,4,3),(3,0,3),(6,0,3),(7,0,4),(2,0,3)) + col((7,4,3),(7,0,1),(3,0,4),(6,0,4),(2,0,4))      # flight, race, crowd, battle, result page, title page
TUNE=[60,48,40,48,54,45,36,45,60,48,40,30,32,36,40,45]
def make(steps,ticks,expect):
    c=C("EXL 100",steps,expect); a=Asm(); B=a.b; mem={}; ram={}; p=0
    for k,n in c.RAM.items(): ram[k]=RAMP+p; p+=n
    R={k:16+i for i,k in enumerate(sorted(set(c.V)|{'px','py','pb','ps','ph','pat','v','k','n'}))}; XH,XL=16+len(R),17+len(R); assert XL<0x58
    t,u,w,x3,cnt,TH,TL,NH,NL,SH,SL,c0,c1,c2=range(2,16)
    W=lambda n: a.a.append(('W',n))
    def lda(n): B(0xAA); W(n)        # with B as the place
    def sta(n): B(0xAB); W(n)
    def call(n): B(0x8E); W(n)
    ret=lambda: B(0x0A)
    ldv=lambda v: B(0x12,R[v]); stv=lambda v: B(0xD0,R[v])
    def vdp(*v):
        for z in v: B(0xA2,z,0x2D)
    def adr(v): vdp(1,v&255,2,v>>8)
    a.lab('start'); B(0x06,0x52,0x58,0x0D, 0x80,0x28,0x80,0x24,0x80,0x28,0x80,0x24)
    vdp(4,0x10,5,0xC8,6,0x08,7,0x00)
    adr(PAT-2); vdp(0x0D,0,0); adr(NAME-1); vdp(0x0A,0,0); adr(0x7FFE); vdp(0x0F,0,0)
    # the signs: 16 with two by two blocks, line 9 is the top one, 128 signs a line
    B(0x80,0x28); adr(PAT); B(0x52,0); a.lab('g0'); B(0x72,128,t); a.lab('g1')     # B line, t signs left
    B(0x12,t,0xD4,0x00,0xB3)                    # A = 128 - t = the sign (minus t)
    B(0x23,127,0x5D,5); a.br('nc','g2'); B(0xBC,0xBC); a.lab('g2')       # the upper half has bits 3 and 2
    B(0x23,3,0xD0,u,0x22,0, 0x77,2,u,2, 0x24,0xF0, 0x77,1,u,2, 0x24,0x0F, 0x82,0x2E); a.dj([0xDA,t],'g1'); B(0xC3,0x5D,10); a.br('nz','g0')
    B(0x80,0x28); adr(NAME); B(0x72,4,t,0x52,250); a.lab('n1'); B(0xA2,0x08,0x2E,0xA2,0,0x2E); a.dj([0xCA],'n1'); a.dj([0xDA,t],'n1')
    vdp(6,0x48)
    L=len(c.T['LET']); B(0x52,L); a.lab('l1'); B(0xAA); a.a.append(('W','LET0')); sta('LETR1'); a.dj([0xCA],'l1')
    B(0xB5,0x52,64); a.lab('l2'); sta('RAM1'); a.dj([0xCA],'l2')
    for r in range(2,18+len(R)): B(0xD5,r)
    B(0xA2,255,2,0xA2,0x80+19,3,0xA4,8,0); call('main'); a.lab('hang'); a.br('jmp','hang')
    # the clock: 60 beats a second, counted whenever the game comes by
    a.lab('beat'); B(0xA7,8,0,9,0xA4,8,0,0x78,1,TL,0x79,0,TH); ret()
    # words of the computer
    a.lab('clear'); call('beat'); B(0xB5,0xC5); a.lab('c1'); sta('buf'); a.dj([0xCA],'c1'); ret()
    a.lab('show'); ldv('k'); B(0x2D,4); a.br('nz','h0'); B(0x32,R['n']); a.br('nz','h0'); B(0xB3); a.lab('h0'); B(0xB7,0xD0,x3, 0xD5,w, 0x72,(NAME+328)&255,NL,0x72,(NAME+328)>>8,NH)          # NH NL picture memory, w place in the picture, x3 colour
    a.lab('h1'); call('beat'); B(0x32,x3); lda('COLOR'); B(0xD0,cnt,0xD3,x3, 0xA2,1,0x2D,0x12,NL,0x82,0x2D,0xA2,2,0x2D,0x12,NH,0x82,0x2D, 0x78,80,NL,0x79,0,NH)
    a.lab('h2'); B(0x32,w); lda('buf'); B(0xD0,t); lda('buf8'); B(0xD0,u)
    for _ in range(4): B(0x12,cnt,0x82,0x2E, 0xB5, 0xDF,t,0xBF,0xDF,t,0xBF, 0xDF,u,0xBF,0xDF,u,0xBF, 0x82,0x2E)
    B(0xD3,w); a.dj([0x76,7,w],'h2'); B(0x78,8,w); a.br('nc','h1'); ret()
    a.lab('AT'); B(0x12,R['py'],0xBE,0xBE,0xBE,0x23,0xF8,0xD0,u,0x12,R['px'],0xBC,0xBC,0xBC,0x23,31,0x18,u,0xC0); ret()
    def mask(v,n): B(0x12,R[v],0x23,7,0xC0); lda(n)
    def put(r): lda('buf'); B(0x14,r); sta('buf')
    a.lab('dot'); mask('px','BIT'); B(0xD0,t); call('AT'); put(t); ret()
    a.lab('hfill'); call('beat'); mask('px','ML'); B(0xD0,t); call('AT'); B(0xD1,w,0x12,R['pb'],0xBC,0xBC,0xBC,0x23,31,0x18,u,0xD0,x3); mask('pb','MR'); B(0xD0,cnt,0x32,w)
    a.lab('f1'); B(0x3D,x3); a.br('z','f2'); B(0x12,t,0x13,R['pat'],0xD0,t); put(t); B(0x72,255,t,0xC3); a.br('jmp','f1')
    a.lab('f2'); B(0x12,t,0x13,cnt,0x13,R['pat'],0xD0,t); put(t); ret()
    a.lab('sprite'); call('beat'); call('AT'); B(0xD1,x3,0x12,R['ph'],0xD0,cnt,0x12,R['ps'],0xD0,w,0x12,R['px'],0x23,7,0xD0,c0)
    a.lab('p1'); B(0x32,w,0xD3,w); lda('SPR'); B(0xD5,u,0x32,c0); a.br('z','p3'); a.lab('p2'); B(0xB0,0xBD,0xDD,u); a.dj([0xCA],'p2')
    a.lab('p3'); B(0xD0,t,0x32,x3); put(t); B(0x62,0x23,7,0x2D,7); a.br('z','p4'); B(0xC3); a.br('jmp','p5'); a.lab('p4'); B(0x5A,7); a.lab('p5'); put(u); B(0x78,8,x3,0xDA,cnt); a.a.append(('D','p1')); ret()
    ck=ram['CK']; lm=lambda q: B(0x8A,q>>8,q&255); sm=lambda q: B(0x8B,q>>8,q&255)
    a.lab('check'); call('beat'); lm(ck+3); B(0xD0,c2); lm(ck+2); B(0xD0,c1,0xC5)
    a.lab('k1'); lda('buf'); B(0x18,c2,0xD0,c2,0x18,c1,0xD0,c1,0xC3); a.br('nz','k1')
    B(0x12,c2); sm(ck+3); B(0x12,c1); sm(ck+2); lm(ck+1); B(0x18,c1); sm(ck+1); B(0xD0,t); lm(ck); B(0x18,t); sm(ck); ret()
    a.lab('mark'); B(0x42,TH,SH,0x42,TL,SL,0x42,TH,XH,0x42,TL,XL); ret()
    a.lab('second'); call('mark'); a.lab('o1'); call('beat'); B(0x12,TL,0x1A,SL,0x2D,240); a.br('nc','o1'); ret()
    a.lab('pace'); B(0x12,R['n'],0x23,15,0xC0); lda('TUNE'); B(0xD0,w,0x72,30,t)          # a short tone, then wait for the beat
    a.lab('s1'); B(0xA5,8,6,0x32,w); a.lab('s2'); a.dj([0xCA],'s2'); a.dj([0xDA,t],'s1')
    B(0x32,R['k']); lda('TICKS'); B(0xD0,t,0x48,t,XL,0x79,0,XH)
    a.lab('w1'); call('beat'); B(0x42,TL,t,0x42,TH,u,0x4A,XL,t,0x4B,XH,u); a.br('n','w1'); ret()       # MOV clears the carry, so the bytes are copied first
    a.lab('rate'); call('beat'); B(0x4A,SL,TL,0x4B,SH,TH,0x32,R['k']); lda('STEPS'); B(0xD0,cnt,0xD5,c1,0xD5,c2,0xD5,x3)        # TH TL the time from here on
    a.lab('r1'); B(0x78,600&255,c2,0x79,600>>8,c1); a.lab('r2'); B(0x42,c2,t,0x42,c1,u,0x4A,TL,t,0x4B,TH,u); a.br('nc','r3'); B(0x42,u,c1,0x42,t,c2,0xD3,x3); a.br('jmp','r2')
    a.lab('r3'); a.dj([0xDA,cnt],'r1'); B(0x42,x3,R['v'],0xD5,TH,0xD5,TL); ret()
    seen=set()
    for x in c.ir:
        o=x[0]
        if o=='ldc': B(0x22,x[1])
        elif o=='ldv': ldv(x[1])
        elif o=='stv': stv(x[1])
        elif o=='opc':
            if x[1]=='LShift': B(*[0xBE]*x[2],0x23,255<<x[2]&255)
            elif x[1]=='RShift': B(*[0xBC]*x[2],0x23,255>>x[2])
            else: B(OI[x[1]],x[2])
        elif o=='shv': n=c.L(); m=c.L(); B(0x32,R[x[2]]); a.br('z',m); a.lab(n); B(0xB0,0xBF if x[1]=='LShift' else 0xBD); a.dj([0xCA],n); a.lab(m)
        elif o=='opv': B(OR_[x[1]],R[x[2]])
        elif o=='push': B(0xB8)
        elif o=='pops': B(0xD0,t,0xB9,OR_[x[1]],t)
        elif o=='tix': B(0xC0); lda(x[1])
        elif o=='sta': B(0xC9); sta(x[1])
        elif o=='ora': B(0xC9,0xD0,t); lda(x[1]); B(0x14,t); sta(x[1])
        elif o in('jump','jmp'):
            to=x[-1]
            if to in seen: call_beat=True
            if o=='jump':
                if x[2]=='c': cmp_=(0x2D,x[3])
                elif x[2]=='v': cmp_=(0x1D,R[x[3]])
                else: cmp_=(0xD0,t,0xB9,0x1D,t)
                if to in seen: call('beat')      # does not touch A
                B(*cmp_); a.br(dict(eq='z',ne='nz',ge='c',lt='nc')[x[1]],to)
            else:
                if to in seen: call('beat')
                a.br('jmp',to)
        elif o in('label','func'): a.lab(x[1]); seen.add(x[1])
        elif o=='call': call(x[1])
        elif o=='ret': ret()
    T=dict(c.T); let=T.pop('LET'); T['TICKS']=ticks; T['BIT']=[128>>i for i in range(8)]; T['ML']=[255>>i for i in range(8)]; T['MR']=[0xFF80>>i&255 for i in range(8)]; T['COLOR']=COLOR; T['TUNE']=TUNE; T['LETC']=let
    fix={'buf':BUF,'buf8':BUF+8,'LET':LETR,'LETR1':LETR-1,'RAM1':RAMP-1,**ram}
    for k in T: a.a.append(('T',k,T[k]))
    a.build(0x1000,dict(fix,LET0=0)); o=a.build(0x1000,dict(fix,LET0=a.at['LETC']-1)); s=a.at['start']
    r=bytearray(b'\xff'*32768); r[0x1000:0x1000+len(o)]=o; r[0x7FFC:]=bytes([0x55,0x8C,s>>8,s&255]); return bytes(r),len(o),R,a.at
if __name__=='__main__':
    st,tk,ex,out=sys.argv[1:5]; l=lambda t:[int(x) for x in t.split(',')]
    b,p,R,at=make(l(st),l(tk),int(ex,16)); print("program",p,"registers",len(R)); open(out,"wb").write(b)
