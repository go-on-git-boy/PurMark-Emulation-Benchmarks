# t1802.py STEPS TICKS EXPECT OUT : the game for the COSMAC VIP (processor 1802, 1.76 MHz, 4 KB). Turns the steps of tiny.py into 1802 code
import sys,re
from tiny import C,number
RAMP,BUF,DISP=0xD00,0xE00,0xF00
OP=dict(Add=0xF4,Sub=0xF5,BitAnd=0xF2,BitOr=0xF1,BitXor=0xF3); OI=dict(Add=0xFC,Sub=0xFF,BitAnd=0xFA,BitOr=0xF9,BitXor=0xFB)
BR=dict(jmp=0x30,z=0x32,nz=0x3A,c=0x33,nc=0x3B); INV=dict(z='nz',nz='z',c='nc',nc='c')
class Asm:
    def __init__(s): s.a=[]
    def b(s,*v): s.a+=list(v)
    def lab(s,n): s.a.append(('L',n))
    def br(s,c,n): s.a.append(('B',c,n))
    def build(s,end):
        far=set()
        while 1:
            at={}; p=0; pos=[]
            for i,x in enumerate(s.a):
                pos.append(p)
                if isinstance(x,int): p+=1
                elif x[0]=='L': at[x[1]]=p
                elif x[0]=='B': p+=2 if i not in far else 3 if x[1]=='jmp' else 5 if (p+1)>>8==(p+4)>>8 or 1 else 0
                elif x[0]=='A': p=(p+x[1]-1)//x[1]*x[1]
                elif x[0]=='T':     # a table that has to stay within a page
                    if (p&255)+len(x[2])>256: p=(p+255)&~255
                    at[x[1]]=p; p+=len(x[2])
                elif x[0] in('lo','hi'): p+=1
            new={i for i,x in enumerate(s.a) if not isinstance(x,int) and x[0]=='B' and i not in far and (pos[i]+1)>>8!=at[x[2]]>>8}
            # the short jump over a far one must stay in its page too: turned into "far" form with the jump written around
            if not new: break
            far|=new
        o=bytearray(end)
        for i,x in enumerate(s.a):
            p=pos[i]
            if isinstance(x,int): o[p]=x&255
            elif x[0]=='B':
                t=at[x[2]]
                if i not in far: o[p]=BR[x[1]]; o[p+1]=t&255
                elif x[1]=='jmp': o[p:p+3]=bytes([0xD7,t>>8,t&255])
                else:
                    if (p+1)>>8==(p+5)>>8: o[p]=BR[INV[x[1]]]; o[p+1]=(p+5)&255; o[p+2:p+5]=bytes([0xD7,t>>8,t&255])
                    else: raise Exception(('page',p))
            elif x[0]=='T': o[at[x[1]]:at[x[1]]+len(x[2])]=bytes(x[2])
            elif x[0]=='lo': o[p]=at[x[1]]&255
            elif x[0]=='hi': o[p]=at[x[1]]>>8
        s.at=at; return o,p+len(s.a[-1][2])
def make(steps,ticks,expect,pad=0):
    c=C("VIP",steps,expect); a=Asm(); V=c.V; mem={}; ram={}; p=0x90
    for k,n in list(c.RAM.items())+[('T0',2),('NXT',2),('LET4',4)]:
        ram[k]=p; p+=n
    regs=['px','py']+[k for k in sorted(V,key=lambda k:-V[k]) if k not in('px','py')][:4]
    R=dict(zip(regs,[(0x89,0xA9),(0x99,0xB9),(0x8A,0xAA),(0x9A,0xBA),(0x8B,0xAB),(0x9B,0xBB)]))
    for k in list(V)+['pat','v','k','ps','ph','pb']:
        if k not in R and k not in mem: mem[k]=p; p+=1
    assert p<0xE8,p; top=p
    B=a.b
    def ref(h,n): a.a.append((h,n))
    def ldv(v): B(R[v][0]) if v in R else B(0xF8,mem[v],0xAD,0x0D)
    def stv(v): B(R[v][1]) if v in R else B(0x52,0xF8,mem[v],0xAD,0x02,0x5D)
    def ptr(t):     # RF to the place with the number D of the table t. Clobbers D
        if t=='buf': B(0xAF,0xF8,BUF>>8,0xBF)
        elif t in ram: B(0xFC,ram[t],0xAF,0xF8,RAMP>>8,0xBF)
        else: B(0xFC); ref('lo',t); B(0xAF,0xF8); ref('hi',t); B(0xBF)
    # beginning
    B(0xE0,0x71,0x00)
    for r,l in ((1,'INT'),(3,'START'),(4,'CALL'),(5,'RETN'),(7,'FAR')): B(0xF8); ref('hi',l); B(0xB0|r,0xF8); ref('lo',l); B(0xA0|r)
    B(0xF8,RAMP>>8,0xB2,0xBD,0xF8,0xFF,0xA2,0xD3)
    a.lab('XI'); B(0x72,0x70)
    a.lab('INT'); B(0x22,0x78,0x22,0x52,0x18,0xF8,DISP>>8,0xB0,0xF8,0,0xA0,0xE2,0xE2,0xC4)
    a.lab('REF'); B(0x80,0xE2,0xE2,0x20,0xA0,0xE2,0x20,0xA0,0xE2,0x20,0xA0,0x3C); ref('lo','REF'); B(0x30); ref('lo','XI')
    a.lab('XC'); B(0xD3); a.lab('CALL'); B(0x96,0x73,0x86,0x73,0x93,0xB6,0x83,0xA6,0x46,0xB3,0x46,0xA3,0x30); ref('lo','XC')
    a.lab('XR'); B(0xD3); a.lab('RETN'); B(0x96,0xB3,0x86,0xA3,0x12,0x42,0xA6,0x02,0xB6,0x30); ref('lo','XR')
    a.lab('XF'); B(0xD3); a.lab('FAR'); B(0x43,0x52,0x03,0xA3,0x02,0xB3,0x30); ref('lo','XF')
    a.lab('START'); B(0xE2,0xF8,0,0xAE,0xF8,DISP>>8,0xBE); a.lab('s0'); B(0xF8,0,0x5E,0x1E,0x8E); a.br('nz','s0')
    B(0xF8,0,0xA8,0xB8,0xF8,0x90,0xAE,0xF8,RAMP>>8,0xBE); a.lab('s1'); B(0xF8,0,0x5E,0x1E,0x8E,0xFF,top); a.br('nz','s1')
    B(0x69,0xE3,0x70,0x23,0xD4); ref('hi','main'); ref('lo','main')
    # words of the computer
    def pagep(t): B(0xF8); ref('hi',t); B(0xBD)
    back=lambda: B(0xF8,RAMP>>8,0xBD)
    def mask(v,t): ldv(v); B(0xFA,7,0xFC); ref('lo',t); B(0xAD); pagep(t); B(0x0D,0x52); back()     # to the stack place and D
    def place(v,r): ldv('py'); B(0xFE,0xFE,0xFE,0x52); ldv(v); B(0xF6,0xF6,0xF6,0xF4,0xA0|r)
    ret=lambda: B(0xD5)
    a.lab('clear'); B(0xF8,BUF>>8,0xBE,0xF8,0,0xAE); a.lab('c1'); B(0xF8,0,*[0x5E,0x1E]*4,0x8E); a.br('nz','c1'); ret()
    a.lab('show'); B(0xF8,BUF>>8,0xBE,0xF8,DISP>>8,0xBF,0xF8,0,0xAE,0xAF); a.lab('h1'); B(*[0x4E,0x5F,0x1F]*4,0x8E); a.br('nz','h1'); ret()
    a.lab('AT'); place('px',0xE); B(0xF8,BUF>>8,0xBE); ret()
    call=lambda n: (B(0xD4),ref('hi',n),ref('lo',n))
    a.lab('dot'); call('AT'); mask('px','BIT'); B(0x02,0xEE,0xF1,0x5E,0xE2); ret()
    a.lab('hfill'); call('AT'); place('pb',0xF); mask('px','ML'); ldv('pat') if 'pat' in R else B(0xF8,mem['pat'],0xAD,0x0D); B(0xF2,0xBF)
    a.lab('f1'); B(0x8E,0x52,0x8F,0xF3); a.br('z','f2'); B(0x9F,0xEE,0xF1,0x5E,0xE2,0x1E); ldv('pat'); B(0xBF); a.br('jmp','f1')
    a.lab('f2'); mask('pb','MR'); B(0x9F,0xF2,0xEE,0xF1,0x5E,0xE2); ret()
    a.lab('sprite'); call('AT'); ldv('ph'); B(0xAF); ldv('ps'); B(0xFC); ref('lo','SPR'); B(0xAD); pagep('SPR')
    a.lab('p1'); B(0x4D,0xBC,0xF8,0,0xAC); ldv('px'); B(0xFA,7); a.lab('p2'); a.br('z','p3'); B(0xBF,0x9C,0xF6,0xBC,0x8C,0x76,0xAC,0x9F,0xFF,1); a.br('jmp','p2')
    a.lab('p3'); B(0x8E,0x52,0x9C,0xEE,0xF1,0x5E,0xE2,0x8E,0xFA,7,0xFB,7); a.br('z','p4'); B(0x1E); a.br('jmp','p5'); a.lab('p4'); B(0x8E,0xFF,7,0xAE)
    a.lab('p5'); B(0x8C,0xEE,0xF1,0x5E,0xE2,0x02,0xFC,8,0xAE,0x2F,0x8F); a.br('nz','p1'); back(); ret()
    ldm=lambda x: B(0xF8,x,0xAD,0x0D); stm=lambda x: B(0x52,0xF8,x,0xAD,0x02,0x5D); ck=ram['CK']
    a.lab('check'); B(0x7B); ldm(ck+3); B(0xAC); ldm(ck+2); B(0xBC,0xF8,BUF>>8,0xBF,0xF8,0,0xAF)
    a.lab('k1'); B(*[0x4F,0x52,0x8C,0xF4,0xAC,0x52,0x9C,0xF4,0xBC]*2,0x8F); a.br('nz','k1')
    B(0x8C); stm(ck+3); B(0x9C); stm(ck+2); ldm(ck+1); B(0x52,0x9C,0xF4); stm(ck+1); B(0x52); ldm(ck); B(0xF4); stm(ck); B(0x7A); ret()
    t0,nx=ram['T0'],ram['NXT']
    a.lab('clock'); a.lab('q1'); B(0x98,0xBC,0x88,0xAC,0x9C,0x52,0x98,0xF3); a.br('nz','q1'); ret()        # RC = the beats, 60 a second
    call=lambda n: (B(0xD4),ref('hi',n),ref('lo',n))
    a.lab('mark'); call('clock')
    for x in (t0,nx): B(0x8C); stm(x); B(0x9C); stm(x+1)
    ret()
    a.lab('second'); call('mark'); a.lab('o1'); call('clock'); ldm(t0); B(0x52,0x8C,0xF7,0xFF,240); a.br('nc','o1'); ret()
    a.lab('pace'); ldv('k'); ptr('TICKS'); ldm(nx); B(0x52,0x0F,0xF4); stm(nx); ldm(nx+1); B(0x7C,0); stm(nx+1)
    a.lab('w1'); call('clock'); ldm(nx); B(0x52,0x8C,0xF7); ldm(nx+1); B(0x52,0x9C,0x77,0xFE); a.br('c','w1'); ret()
    a.lab('rate'); call('clock'); ldm(t0); B(0x52,0x8C,0xF7); stm(nx); ldm(t0+1); B(0x52,0x9C,0x77); stm(nx+1); ldv('k'); ptr('STEPS'); B(0x0F,0xAF,0xF8,0,0xAC,0xBC,0xBF)   # NXT = the time, RF.1 = the result
    a.lab('r1'); B(0x8C,0xFC,600&255,0xAC,0x9C,0x7C,600>>8,0xBC)
    a.lab('r2'); ldm(nx); B(0x52,0x8C,0xF7,0xAE); ldm(nx+1); B(0x52,0x9C,0x77); a.br('nc','r3'); B(0xBC,0x8E,0xAC,0x9F,0xFC,1,0xBF); a.br('jmp','r2')
    a.lab('r3'); B(0x2F,0x8F); a.br('nz','r1'); B(0x9F); stv('v'); ret()
    # the game
    skip=0; I=c.ir
    for n_,x in enumerate(I):
        o=x[0]
        if skip: skip=0; continue
        if o=='ldc' and I[n_+1][0]=='stv' and I[n_+1][1] not in R:       # a number straight to its place, also twice
            B(0xF8,mem[I[n_+1][1]],0xAD,0xF8,x[1],0x5D); skip=1
        elif o=='ldc': B(0xF8,x[1])
        elif o=='ldv': ldv(x[1])
        elif o=='stv': stv(x[1])
        elif o=='opc':
            if x[1]=='LShift': B(*[0xFE]*x[2])
            elif x[1]=='RShift': B(*[0xF6]*x[2])
            else: B(OI[x[1]],x[2])
        elif o=='shv':
            B(0xBF); ldv(x[2]); B(0xAF); n=c.L(); m=c.L(); a.lab(n); B(0x8F); a.br('z',m); B(0x2F,0x9F,0xFE if x[1]=='LShift' else 0xF6,0xBF); a.br('jmp',n); a.lab(m); B(0x9F)
        elif o=='opv': B(0x52); ldv(x[2]); B(OP[x[1]])
        elif o=='push': B(0x73)
        elif o=='pops': B(0x60,OP[x[1]])
        elif o=='tix': ptr(x[1]); B(0x0F)
        elif o in('sta','ora'): B(0xAE,0x60,0xF0); ptr(x[1]); B(0x8E,*((0x5F,) if o=='sta' else (0xEF,0xF1,0x5F,0xE2)))
        elif o=='jump':
            if x[2]=='c':
                if x[3] or x[1] in('ge','lt'): B(0xFF,x[3])
            elif x[2]=='v': B(0x52); ldv(x[3]); B(0xF5)
            else: B(0x60,0xF5)
            a.br(dict(eq='z',ne='nz',ge='c',lt='nc')[x[1]],x[4])
        elif o=='jmp': a.br('jmp',x[1])
        elif o in('label','func'): a.lab(x[1])
        elif o=='call': call(x[1])
        elif o=='ret': ret()
    # LET begins with four places that change, so it lies in the memory anyway
    T=dict(c.T); T['TICKS']=ticks; T['BIT']=[128>>i for i in range(8)]; T['ML']=[255>>i for i in range(8)]; T['MR']=[0xFF80>>i&255 for i in range(8)]
    for k in sorted(T,key=lambda k:-len(T[k])): a.a.append(('T',k,T[k]))
    o,p=a.build(0x1000); return bytes(o[:p]),p,regs
if __name__=='__main__':
    st,tk,ex,out=sys.argv[1:5]; l=lambda t:[int(x) for x in t.split(',')]
    b,p,r=make(l(st),l(tk),int(ex,16)); print("program",p,"of",RAMP+0x90,"in registers",r); assert p<=RAMP+0x90; open(out,"wb").write(b)
