# tcapri.py STEPS MS EXPECT OUT : the game for the HP-85 (Hewlett-Packard's own processor "Capricorn", 613 kHz), as a plug-in ROM of 8 KB. Turns the steps of tiny.py into its code
import sys
from tiny import C
ORG=0x6000; NUM=0xF0            # address of plug-in ROMs, number of ours
BUF,OLD,LETR,RAMP,QUE,STACK=0x8000,0x8100,0x8200,0x8300,0x9000,0xA000
A,X,Q,T,U,W,S3,CN,C0,C1,C2=24,8,10,12,14,16,18,20,22,26,28; R4=32; TM=36    # pairs of registers, the upper one stays 0 (not in Q and W); TM = 4 for the time
GINTDIS,KEYSTS,CRTSAD,CRTBAD,CRTSTS,CRTDAT,CLKSTS,CLKDAT,RSEL=0xFF01,0xFF02,0xFF04,0xFF05,0xFF06,0xFF07,0xFF0A,0xFF0B,0xFF18
BR=dict(jmp=0xF0,z=0xF7,nz=0xF6,c=0xFB,nc=0xFA,ps=0xF5,ng=0xF4,od=0xF2,ev=0xF3); INV=dict(z='nz',nz='z',c='nc',nc='c',ps='ng',ng='ps',od='ev',ev='od')
class Asm:
    def __init__(s): s.a=[]; s.d=s.p=None
    def b(s,*v): s.a+=list(v)
    def lab(s,n): s.a.append(('L',n)); s.d=s.p=None
    def br(s,c,n): s.a.append(('B',c,n))
    def D(s,r):
        if s.d!=r: s.a.append(0x40|r); s.d=r
    def P(s,r):
        if s.p!=r: s.a.append(r); s.p=r
    def rr(s,op,d,a): s.D(d); s.P(a); s.b(op)                    # both in registers
    def im(s,op,d,*v): s.D(d); s.b(op,*v)                        # number, or nothing
    def di(s,op,d,n): s.D(d); s.b(op,('W',n))                    # a place in the memory
    def ix(s,op,d,a,n): s.D(d); s.P(a); s.b(op,('W',n))          # a place with an index
    def call(s,n): s.b(0xCE,('W',n)); s.d=s.p=None
    def ret(s): s.b(0x9E)
    def build(s,org,fix):
        far=set(); wd=lambda n,at: n if isinstance(n,int) else at[n] if isinstance(n,str) else at[n[0]]+n[1]
        while 1:
            at=dict(fix); p=org; pos=[]
            for i,x in enumerate(s.a):
                pos.append(p)
                if isinstance(x,int): p+=1
                elif x[0]=='L': at[x[1]]=p
                elif x[0]=='B': p+=2 if i not in far else 4 if x[1]=='jmp' else 6
                elif x[0]=='W': p+=2
                elif x[0]=='T': at[x[1]]=p; p+=len(x[2])
            new={i for i,x in enumerate(s.a) if not isinstance(x,int) and x[0]=='B' and i not in far and not -128<=at[x[2]]-pos[i]-2<=127}
            if not new: break
            far|=new
        o=bytearray(p-org)
        for i,x in enumerate(s.a):
            p=pos[i]-org; h=pos[i]
            if isinstance(x,int): o[p]=x&255
            elif x[0]=='W': v=wd(x[1],at); o[p]=v&255; o[p+1]=v>>8
            elif x[0]=='T': o[p:p+len(x[2])]=bytes(x[2])
            elif x[0]=='B':
                t=at[x[2]]
                if i not in far: o[p]=BR[x[1]]; o[p+1]=(t-h-2)&255
                else:       # far: the address goes straight into the counter of the program, minus one
                    q=[0x44,0xA9,t-1&255,t-1>>8]; o[p:p+(4 if x[1]=='jmp' else 6)]=bytes(q if x[1]=='jmp' else [BR[INV[x[1]]],4]+q)
        s.at=at; return bytes(o)
TUNE=[60,48,40,48,54,45,36,45,60,48,40,30,32,36,40,45]
bcd4=lambda v: list(bytes.fromhex('%08d'%v)[::-1])
def make(steps,ms,expect):
    c=C("HP-85",steps,expect); a=Asm(); ram={}; p=0
    for k,n in c.RAM.items(): ram[k]=RAMP+p; p+=n
    names=sorted(set(c.V)|{'px','py','pb','ps','ph','pat','v','k','n'}); R={k:40+i for i,k in enumerate(names)}; assert len(R)<=24
    LD,ST,OR,XR,AD,SB,CM,ANM=0xA0,0xA2,0x94,0x96,0xC2,0xC4,0xC0,0xC7        # with a register
    LI,AI,SI,CI,ANI=0xA8,0xCA,0xCC,0xC8,0xCF                               # with a number
    LX,SX=0xB4,0xB6; LA,SA=0xB0,0xB2; OI=dict(Add=AI,Sub=SI); RO=dict(Add=AD,Sub=SB,BitAnd=ANM,BitOr=OR,BitXor=XR)
    rr,im,di,ix,call,ret,lab,br,b=a.rr,a.im,a.di,a.ix,a.call,a.ret,a.lab,a.br,a.b
    ldv=lambda v: rr(LD,A,R[v]); andi=lambda r,n: im(ANI,r,n,0)
    out=lambda n,v: (im(LI,A,v),di(SA,A,n))
    lab('init'); b(0x98); im(0xA9,6); b(('W',STACK)); out(GINTDIS,0)
    for r in (A,X,Q,T,U,W,S3,CN,C0,C1,C2): im(0x93,r)
    for r in range(32,64,8): im(0x93,r)
    out(CRTSTS,0x82); im(0xA9,Q,0,0); di(0xB3,Q,CRTSAD); di(0xB3,Q,CRTBAD); im(0xA9,Q,0,32)          # graphics, dark while the 8 KB of the screen are cleared
    lab('i1'); im(0x92,A); di(SA,A,CRTDAT); lab('i2'); di(LA,A,CRTSTS); br('ng','i2'); im(0x8B,Q); br('nz','i1')
    im(0xA9,Q); b(('W',BUF)); im(LI,CN,128); lab('i3'); a.D(R4); a.P(Q); b(0xE5); im(0x8A,CN); br('nz','i3')
    L=len(c.T['LET']); im(LI,X,L); lab('i4'); im(0x8A,X); ix(LX,A,X,'LETC'); ix(SX,A,X,LETR); im(0x90,X); br('nz','i4')
    out(CRTSTS,0x80); out(CLKSTS,0x35); im(0xA9,TM,0x99,0x99,0x99,0x99); di(0xB3,TM,CLKDAT); out(CLKSTS,0x09)
    call('main'); lab('hang'); br('jmp','hang')
    # the clock: the computer's own counter of thousandths of a second, eight decimal digits
    lab('clock'); di(LA,T,CLKSTS); br('ps','clock'); di(0xB1,TM,CLKDAT); ret()
    lab('clear'); im(0xA9,Q); b(('W',BUF)); im(LI,CN,32); im(0x93,R4); lab('c1'); a.D(R4); a.P(Q); b(0xE5); im(0x8A,CN); br('nz','c1'); ret()
    # only what has changed goes to the screen. First the list, then, whenever the beam is away, eight entries of it
    lab('show'); im(0xA9,Q); b(('W',QUE)); im(0x92,X); im(0x92,S3)
    lab('h2'); ix(LX,A,X,BUF); ix(LX,T,X,OLD); rr(CM,A,T); br('z','h3'); ix(SX,A,X,OLD)
    rr(LD,U,A); im(0x92,U+1); im(0x85,U); im(0x85,U); ix(0xB5,TM,U,'WIDE'); im(0x92,U+1)       # 4 bytes for 8 points
    rr(LD,U,X); andi(U,7); im(0x84,U); im(0x84,U); im(0x84,U); rr(LD,34,U); rr(LD,U,X); im(0x86,U); im(0x86,U); im(0x86,U); im(AI,U,8); rr(LD,35,U)
    a.D(34); a.P(Q); b(0xE5); im(0x88,S3)
    lab('h3'); im(0x88,X); br('nz','h2')
    im(0xA9,Q); b(('W',QUE)); im(0x90,S3); br('z','h9')
    lab('h4'); di(LA,T,CRTSTS); andi(T,2); br('z','h4')                    # wait for the picture, then for its end
    lab('h5'); di(LA,T,CRTSTS); andi(T,2); br('nz','h5'); im(LI,CN,8)
    lab('h6'); a.D(34); a.P(Q); b(0xE1)
    for l in range(4):
        di(0xB3,34,CRTBAD)
        for i in range(4): di(SA,TM+i,CRTDAT); im(0x90,TM+i)       # the second one only gives the screen its time
        if l<3: im(AI,34,64)
    im(0x8A,S3); br('z','h9'); im(0x8A,CN); br('nz','h6'); br('jmp','h4')
    lab('h9'); di(LA,T,CRTSTS); br('ng','h9'); ret()
    lab('AT'); ldv('py'); [im(0x84,A) for _ in range(3)]; rr(LD,X,A); ldv('px'); [im(0x86,A) for _ in range(3)]; rr(AD,X,A); ret()
    def mask(v,t,to): ldv(v); andi(A,7); ix(LX,to,A,t)
    def put(r): ix(LX,A,X,BUF); rr(OR,A,r); ix(SX,A,X,BUF)
    lab('dot'); mask('px','BIT',T); call('AT'); put(T); ret()
    lab('hfill'); mask('px','ML',T); call('AT'); ldv('py'); [im(0x84,A) for _ in range(3)]; rr(LD,S3,A); ldv('pb'); [im(0x86,A) for _ in range(3)]; rr(AD,S3,A); mask('pb','MR',CN)
    lab('f1'); rr(CM,X,S3); br('z','f2'); rr(ANM,T,R['pat']); im(0x92,T+1); put(T); im(LI,T,255); im(0x88,X); br('jmp','f1')
    lab('f2'); rr(ANM,T,R['pat']); rr(ANM,T,CN); im(0x92,T+1); put(T); ret()
    lab('sprite'); call('AT'); rr(LD,S3,X); rr(LD,CN,R['ph']); rr(LD,U,R['ps']); ldv('px'); andi(A,7); rr(LD,C0,A)
    lab('p1'); ix(LX,W+1,U,'SPR'); im(0x88,U); im(0x92,W); rr(LD,T,C0); br('z','p3'); lab('p2'); im(0x87,W+1); im(0x8A,T); br('nz','p2')
    lab('p3'); rr(LD,X,S3); put(W+1); rr(LD,A,X); andi(A,7); im(CI,A,7); br('z','p4'); im(0x88,X); br('jmp','p5'); lab('p4'); im(SI,X,7); lab('p5'); put(W)
    im(AI,S3,8); im(0x8A,CN); br('nz','p1'); ret()
    ck=ram['CK']; lab('check'); di(LA,C2,ck+3); di(LA,C1,ck+2); im(0xA9,Q); b(('W',BUF)); im(LI,CN,32)
    lab('k1'); a.D(R4); a.P(Q); b(0xE1)
    for i in range(8): rr(AD,C2,R4+i); rr(AD,C1,C2)
    im(0x8A,CN); br('nz','k1'); di(SA,C2,ck+3); di(SA,C1,ck+2); di(LA,A,ck+1); rr(AD,A,C1); di(SA,A,ck+1); di(LA,T,ck); rr(AD,T,A); di(SA,T,ck); ret()
    T0,NX=RAMP+60,RAMP+64
    lab('mark'); call('clock'); di(0xB3,TM,T0); di(0xB3,TM,NX); ret()
    lab('second'); call('mark'); lab('o1'); call('clock'); b(0x99); di(0xD5,TM,T0); im(0xC9,TM,0,0x40,0,0); b(0x98); br('nc','o1'); ret()
    lab('pace'); ldv('n'); andi(A,15); ix(LX,T,A,'TUNE'); im(LI,CN,12); im(0x92,U)          # a short tone, then wait for the time
    lab('s1'); im(LI,A,32); rr(XR,U,A); di(SA,U,KEYSTS); rr(LD,A,T); lab('s2'); im(0x8A,A); br('nz','s2'); im(0x8A,CN); br('nz','s1')
    ldv('k'); im(0x84,A); im(0x84,A); ix(0xB5,TM,A,'TICKS'); b(0x99); di(0xD3,TM,NX); di(0xB3,TM,NX); b(0x98)
    lab('w1'); call('clock'); b(0x99); di(0xD1,TM,NX); b(0x98); br('nc','w1'); ret()
    lab('rate'); call('clock'); b(0x99); di(0xD5,TM,T0); di(0xB3,TM,T0); b(0x98); ldv('k'); im(0x84,A); im(0x84,A); ix(0xB5,TM,A,'WORK'); im(0x92,R['v'])
    lab('r1'); b(0x99); di(0xD5,TM,T0); b(0x98); br('nc','r2'); im(0x88,R['v']); br('jmp','r1'); lab('r2'); ret()
    I=c.ir
    for n_,x in enumerate(I):
        o=x[0]
        if o=='ldc': im(LI,A,x[1])
        elif o=='ldv': ldv(x[1])
        elif o=='stv': rr(ST,A,R[x[1]])
        elif o=='opc':
            if x[1]=='LShift': [im(0x84,A) for _ in range(x[2])]
            elif x[1]=='RShift': [im(0x86,A) for _ in range(x[2])]
            elif x[1]=='BitAnd': andi(A,x[2])
            elif x[1] in OI: im(OI[x[1]],A,x[2])
            else: im(LI,T,x[2]); rr(RO[x[1]],A,T)
        elif o=='shv': n=c.L(); m=c.L(); rr(LD,T,R[x[2]]); br('z',m); lab(n); im(0x84 if x[1]=='LShift' else 0x86,A); im(0x8A,T); br('nz',n); lab(m)
        elif o=='opv':
            rr(RO[x[1]],A,R[x[2]])
        elif o=='push': a.D(A); a.P(6); b(0xE4)
        elif o=='pops': rr(LD,T,A); a.D(A); a.P(6); b(0xE2); rr(RO[x[1]],A,T)
        elif o=='tix': ix(LX,A,A,x[1])
        elif o=='sta': a.D(X); a.P(6); b(0xE2); ix(SX,A,X,x[1])
        elif o=='ora': a.D(X); a.P(6); b(0xE2); ix(LX,T,X,x[1]); rr(OR,A,T); ix(SX,A,X,x[1])
        elif o=='jump':
            if x[2]=='c': im(CI,A,x[3])
            elif x[2]=='v': rr(CM,A,R[x[3]])
            else: rr(LD,T,A); a.D(A); a.P(6); b(0xE2); rr(CM,A,T)
            br(dict(eq='z',ne='nz',ge='c',lt='nc')[x[1]],x[4]); 
        elif o=='jmp': br('jmp',x[1])
        elif o in('label','func'): lab(x[1])
        elif o=='call': call(x[1])
        elif o=='ret': ret()
    TB=dict(c.T); TB['LETC']=TB.pop('LET'); TB['BIT']=[128>>i for i in range(8)]; TB['ML']=[255>>i for i in range(8)]; TB['MR']=[0xFF80>>i&255 for i in range(8)]; TB['TUNE']=TUNE
    TB['TICKS']=sum((bcd4(m) for m in ms),[]); TB['WORK']=sum((bcd4(s*10000) for s in steps),[]); TB['WIDE']=[(0xF0*(z>>1&1)|0x0F*(z&1)) for v in range(256) for z in (v>>6,v>>4&3,v>>2&3,v&3)]
    # the head of a plug-in ROM: number, its complement, five addresses (work, words, reading, errors, beginning), and empty lists for them
    a.b(('L','NONE'),0,0,0xFF,0xFF)
    head=[NUM,NUM^255,('W','NONE'),('W',('NONE',2)),('W','NONE'),('W',('NONE',2)),('W','init')]
    for k in TB: a.a.append(('T',k,TB[k]))
    a.a=head+a.a; o=a.build(ORG,{'buf':BUF,'LET':LETR,**ram}); assert len(o)<=8190,len(o)
    return o.ljust(8192,b'\xff'),len(o),R,a.at
if __name__=='__main__':
    st,tk,ex,out=sys.argv[1:5]; l=lambda t:[int(x) for x in t.split(',')]
    o,p,R,at=make(l(st),l(tk),int(ex,16)); print("program",p,"registers",len(R)); open(out,"wb").write(o)
