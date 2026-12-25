# t9845.py STEPS TICKS EXPECT OUT : the game for the HP 9845C (Hewlett-Packard's own 16 bit processor), as start files of our own: the game takes the place of the maker's program. Turns the steps of tiny.py into its code
import sys,os,struct
from tiny import C
BUF,OLD,TMP,VIDEO=0xC000,0xC100,0xFE00,0xE000            # picture, picture on the screen (words that hold a byte each), stack, list for the letters (not used)
A,B,R,R4,R5,R6,R7,PA=0,1,3,4,5,6,7,9
OP=dict(LDA=0,LDB=0x800,CPA=0x1000,CPB=0x1800,ADA=0x2000,ADB=0x2800,STA=0x3000,STB=0x3800,JSM=0x4000,ISZ=0x4800,AND=0x5000,DSZ=0x5800,IOR=0x6000,JMP=0x6800)
SK=dict(RZA=0x7400,SZA=0x7500,RZB=0x7C00,SZB=0x7D00,SAP=0xF400,SAM=0xF500,SBP=0xFC00,SBM=0xFD00,SFC=0x7580,SHC=0x7DC0,SHS=0x7CC0,SLA=0x7600,RLA=0x7700,SEC=0xFE00,SES=0xFF00)
class Asm:              # operands: number = register, 'name' = place or variable in the base page, ('#',n) = constant, ('i',x) = through x, ('@',label) = address of a label
    def __init__(s): s.a=[]; s.var={}; s.pool={}
    def lab(s,n): s.a.append(('L',n))
    def w(s,*v): s.a+=list(v)
    def __getattr__(s,n):
        if n in OP: return lambda x: s.a.append(('M',OP[n],x))
        if n in SK: return lambda x: s.a.append(('S',SK[n],x))
        raise AttributeError(n)
    def v(s,n,k=1): s.var.setdefault(n,(0xFE40+sum(q for _,q in s.var.values()),k)); return s.var[n][0]
    def go(s,op,n): s.a.append(('G',OP[op],n))      # jump or call as far as you like
    def sar(s,n): n and s.w(0xF140+n-1)
    def sal(s,n): n and s.w(0xF180+n-1)
    def ret(s): s.w(0xF081)
    def build(s,org):
        far=set(); pool={}; ptr=lambda k: pool.setdefault(k,0x40+len(pool))
        while 1:
            at={}; p=org; pos=[]
            for x in s.a:
                pos.append(p)
                if not isinstance(x,int) and x[0]=='L': at[x[1]]=p
                elif not isinstance(x,int) and x[0]=='T': at[x[1]]=p; p+=len(x[2])
                else: p+=1
            new={i for i,x in enumerate(s.a) if not isinstance(x,int) and x[0]=='G' and i not in far and abs(at[x[2]]-pos[i])>500}
            if not new: break
            far|=new
        rom=[0]*32768
        def base(x):
            if isinstance(x,int): return x
            if isinstance(x,str): return s.v(x)
            return ptr(x)
        for i,x in enumerate(s.a):
            h=pos[i]
            if isinstance(x,int): rom[h]=x&0xFFFF
            elif x[0]=='W': rom[h]=at[x[1]]
            elif x[0]=='T': rom[h:h+len(x[2])]=[at[v] if isinstance(v,str) else v&0xFFFF for v in x[2]]
            elif x[0]=='M':
                o=x[2]; ind=0
                if isinstance(o,tuple) and o[0]=='i': ind=0x8000; o=o[1]
                rom[h]=x[1]|ind|(base(o)&0x3FF)
            elif x[0]=='S': d=at[x[2]]-h; assert -32<=d<=31,(x,d); rom[h]=x[1]|(d&63)
            elif x[0]=='G':
                if i in far: rom[h]=x[1]|0x8000|ptr(('@',x[2]))
                else: rom[h]=x[1]|0x400|(at[x[2]]-h&0x3FF)
        assert len(pool)<=0x1B0,len(pool); s.at=at
        for k,h in pool.items(): rom[h]=at[k[1]]+(k[2] if len(k)>2 else 0) if k[0]=='@' else k[1]&0xFFFF
        rom[0x20]=0; rom[0x21]=0xE822; rom[0x22]=org;             # the first word after switching on comes from a place for a test ROM, reads as nothing
        return rom,p,len(pool)
def make(steps,ticks,expect):
    c=C("HP 9845C",steps,expect); a=Asm(); lab,w,go,ret,sar,sal,v=a.lab,a.w,a.go,a.ret,a.sar,a.sal,a.v
    K=lambda n:('#',n&0xFFFF); I=lambda x:('i',x); T_=lambda n,d=0:('@',n,d)
    lab('init'); a.LDA(K(5)); a.STA(0x1B); a.STA(0x1D); a.LDA(K(1)); a.STA(0x1A); a.STA(0x1C); a.STA(0x1E); a.STA(0x1F); w(0x7118)       # blocks of memory: 5 program, 1 working memory. No interrupts
    a.LDA(K(0)); a.STA(I(K(VIDEO))); a.LDA(K(TMP-1)); a.STA(R); a.LDA(K(13)); a.STA(PA)
    def cmd(n): a.LDA(K(0x120|n)); a.STA(R5)
    def rdy(): n=c.L(); lab(n); a.SFC(n)
    a.LDA(K(0x120)); a.STA(R5)
    def par(n,val): cmd(n); a.LDA(K(val)); a.STA(R4); a.STA(R7); rdy()
    par(10,0x3F); par(12,0x111); par(14,0); par(15,0xFFC2); par(8,-1); par(9,-1)
    cmd(0); a.LDB(K(-35*455*3)); lab('i1'); a.LDA(K(0)); a.STA(R4); rdy(); a.ADB(K(1)); a.RZB('i1')         # black
    a.LDA(K(0x8000)); a.STA(I(K(VIDEO)))          # graphics on, letters off
    a.LDA(K(0x403)); a.STA(R5); a.LDA(K(0xFFC1)); a.STA(R4); a.LDA(K((~400&0x1FF)<<6|0x30)); a.STA(R4)      # light pen: no cross, but a sign at the end of each picture
    a.LDA(K(OLD)); a.LDB(K(-16)); a.STB('n0'); lab('i3'); w(0x738F); a.ADA(K(16)); a.ISZ('n0'); go('JMP','i3')
    L=len(c.T['LET']); a.LDA(K(-L)); a.STA('n0'); a.LDA(T_('LETC')); a.STA('p0'); a.LDA(K(0xC400)); a.STA('p1')
    lab('i4'); a.LDA(I('p0')); a.STA(I('p1')); a.ISZ('p0'); a.ISZ('p1'); a.ISZ('n0'); go('JMP','i4')
    a.LDA(K(0)); a.STA('page'); a.STA('n')
    # with a light pen at the top there are two signs a picture: count them for eight pictures
    a.LDA(K(99)); a.STA('per'); a.STA('time'); a.LDA(K(-8)); a.STA('n0'); a.LDA(K(0)); a.STA('half')
    lab('i5'); lab('i6'); go('JSM','beat'); a.SHC('i6'); lab('i7'); go('JSM','beat'); a.SHS('i7'); a.ISZ('n0'); go('JMP','i5')
    a.LDB(K(1)); a.LDA('half'); a.ADA(K(-12)); a.SAM('i8'); a.LDB(K(2)); lab('i8'); a.STB('per'); a.LDA(K(0)); a.STA('half'); a.STA('time')
    go('JSM','main'); lab('hang'); go('JMP','hang')
    # the clock: 60 pictures a second, counted whenever the game comes by
    lab('beat'); a.LDA(K(0x404)); a.STA(R5); a.LDA(R5); a.SLA('b9'); a.LDA(R4); a.ISZ('half'); a.LDA('half'); a.CPA('per'); go('JMP','b8'); ret(); lab('b8'); a.LDA(K(0)); a.STA('half'); a.ISZ('time'); lab('b9'); ret()
    lab('clear'); go('JSM','beat'); a.LDA(K(BUF)); 
    for i in range(16): w(0x738F); i<15 and a.ADA(K(16))
    ret()
    # only what has changed goes to the screen. A byte is four words in each of three colours, eight lines high
    lab('show'); go('JSM','beat'); a.LDA('k'); a.CPA(K(4)); go('JMP','h0'); sal(4); a.STA(B); go('JMP','h1b'); lab('h0'); a.LDB(K(64)); a.LDA('n'); a.RZA('h1b'); a.LDB(K(80)); lab('h1b')
    a.CPB('page'); go('JMP','h2'); a.STB('page'); a.LDA(K(OLD)); a.STA('p0'); a.LDB(K(-256)); a.LDA(K(-1)); lab('h1c'); a.STA(I('p0')); a.ISZ('p0'); a.ADB(K(1)); a.RZB('h1c')         # other colours: all of it anew
    lab('h2'); a.LDA(K(BUF)); a.STA('p0'); a.LDA(K(OLD)); a.STA('p1'); a.LDA(K(-32)); a.STA('row'); a.LDA('page'); a.ADA(T_('COLOR')); a.STA('pc'); a.LDA(K(~100)); a.STA('y')
    lab('h3'); a.LDA(K(-8)); a.STA('cx'); a.LDA(I('pc')); a.STA('wide'); a.LDA(K(~1)); a.STA('x')
    lab('h4'); a.LDA(I('p0')); a.CPA(I('p1')); go('JMP','h7'); a.STA(I('p1'))
    a.STA('t0'); sar(4); a.ADA(T_('SIX')); a.LDA(I(A)); a.ADA('wide'); a.LDB(K(v('w0',12))); w(0x7305); a.LDA('t0'); a.AND(K(15)); a.ADA(T_('SIX')); a.LDA(I(A)); a.ADA('wide'); a.LDB(K(v('w0')+6)); w(0x7305)
    a.LDA('y'); a.STA('yy'); a.LDA(K(-8)); a.STA('n1')
    lab('h5'); cmd(9); a.LDA('yy'); a.STA(R4); a.STA(R7); cmd(8); a.LDA('x'); a.STA(R4); cmd(0)
    for i in range(12): a.LDA(v('w0')+i); a.STA(R4); rdy()
    a.LDA('yy'); a.ADA(K(-1)); a.STA('yy'); a.ISZ('n1'); go('JMP','h5'); go('JSM','beat')
    lab('h7'); a.ISZ('p0'); a.ISZ('p1'); a.LDA('x'); a.ADA(K(-4)); a.STA('x'); a.ISZ('cx'); go('JMP','h4')
    a.LDA('y'); a.ADA(K(-8)); a.STA('y'); a.LDA('row'); a.AND(K(1)); a.SZA('h8'); a.ISZ('pc'); lab('h8'); a.ISZ('row'); go('JMP','h3'); ret()
    def place(var,to): a.LDA('py'); sal(3); a.STA('t0'); a.LDA(var); sar(3); a.ADA('t0'); a.AND(K(255)); a.IOR(K(BUF)); a.STA(to)
    def mask(var,t): a.LDA(var); a.AND(K(7)); a.ADA(T_(t)); a.LDA(I(A))
    def put(p): a.IOR(I(p)); a.STA(I(p))
    lab('dot'); place('px','p0'); mask('px','BIT'); put('p0'); ret()
    lab('hfill'); go('JSM','beat'); place('px','p0'); place('pb','p1'); mask('px','ML'); a.STA('t1')
    lab('f1'); a.LDA('p0'); a.CPA('p1'); go('JMP','f2'); a.LDA('t1'); a.AND('pat'); put('p0'); a.LDA(K(255)); a.STA('t1'); a.ISZ('p0'); go('JMP','f1')
    lab('f2'); mask('pb','MR'); a.AND('t1'); a.AND('pat'); put('p0'); ret()
    lab('sprite'); go('JSM','beat'); a.LDA('ph'); a.SZA('p9'); w(0xF020); a.STA('n1'); a.LDA('py'); sal(3); a.AND(K(255)); a.STA('t0'); a.LDA('px'); sar(3); a.STA('t1'); a.ADA('t0'); a.IOR(K(BUF)); a.STA('p0'); a.LDA('t1'); a.ADA(K(1)); a.AND(K(7)); a.ADA('t0'); a.IOR(K(BUF)); a.STA('p1')
    a.LDA('ps'); a.ADA(T_('SPR')); a.STA('p2'); a.LDA('px'); a.AND(K(7)); a.ADA(T_('SHIFT')); a.LDA(I(A)); a.STA('t2')
    lab('p3'); a.LDA(I('p2')); sal(8); a.JMP(I('t2')); go('JMP','p9'); lab('p9'); ret()
    for i in range(8): lab(f's{i}'); sar(i); go('JMP','p4') if i<7 else None
    lab('p4'); a.STA(B); sar(8); put('p0'); a.LDA(B); a.AND(K(255)); put('p1')
    for p in('p0','p1'): a.LDA(p); a.ADA(K(8)); a.AND(K(BUF|255)); a.STA(p)
    a.ISZ('p2'); a.ISZ('n1'); go('JMP','p3'); ret()
    CK=0xC400+L+12+32+4; ram={'buf':BUF,'LET':0xC400,'XS':0xC400+L,'MID':0xC400+L+12,'FPS':0xC400+L+44,'CK':CK}
    lab('check'); go('JSM','beat'); a.LDA(K(BUF)); a.STA('p0'); a.LDA(K(-32)); a.STA('n1'); a.LDA(I(K(CK+3))); a.STA('t1'); a.LDA(I(K(CK+2))); a.STA('t2'); a.LDB(I(K(CK+3)))
    lab('k1'); a.LDA('t2')
    for i in range(8): a.ADB(I('p0')); a.ADA(B); a.ISZ('p0')
    a.STA('t2'); a.ISZ('n1'); go('JMP','k1'); a.LDA(B); a.AND(K(255)); a.STA(I(K(CK+3))); a.LDA('t2'); a.AND(K(255)); a.STA(I(K(CK+2)))
    a.ADA(I(K(CK+1))); a.AND(K(255)); a.STA(I(K(CK+1))); a.ADA(I(K(CK))); a.AND(K(255)); a.STA(I(K(CK))); go('JMP','beat')
    lab('mark'); go('JSM','beat'); a.LDA('time'); a.STA('t_0'); a.STA('next'); ret()
    lab('second'); go('JSM','mark'); lab('o1'); go('JSM','beat'); a.LDA('t_0'); w(0xF020); a.ADA('time'); a.ADA(K(-240)); a.SAM('o1'); ret()
    lab('pace'); a.LDA('n'); a.AND(K(15)); a.ADA(T_('TUNE')); a.LDA(I(A)); a.SZA('a1'); a.LDB(K(0)); a.STB(PA); a.STA(R7); a.LDB(K(13)); a.STB(PA); lab('a1')      # the bell, a tenth of a second
    a.LDA('k'); a.ADA(T_('TICKS')); a.LDA(I(A)); a.ADA('next'); a.STA('next'); lab('a2'); go('JSM','beat'); a.LDA('next'); w(0xF020); a.ADA('time'); a.SAM('a2'); ret()
    lab('rate'); go('JSM','beat'); a.LDA('t_0'); w(0xF020); a.ADA('time'); w(0xF020); a.STA('t1'); a.LDA('k'); a.ADA(T_('STEPS')); a.LDA(I(A)); w(0xF020); a.STA('n1'); a.LDB(K(0)); a.STB('v'); a.LDA(K(0))     # steps * 600 / time
    lab('r1'); a.ADA(K(600)); lab('r2'); a.STA('t0'); a.ADA('t1'); a.SAM('r3'); a.ISZ('v'); go('JMP','r2'); lab('r3'); a.LDA('t0'); a.ISZ('n1'); go('JMP','r1'); a.LDA('time'); a.STA('t_0'); a.STA('next'); ret()
    st=0; top=0; AD=lambda t: K(ram[t]) if t in ram else T_(t)
    def cp(kind,o,x3,x4):       # A against a number, a variable or the remembered one; jump to x4
        s=c.L()
        if kind in('eq','ne'):
            if o=='c' and x3==0: (a.RZA if kind=='eq' else a.SZA)(s); go('JMP',x4); lab(s); return
            a.CPA(K(x3) if o=='c' else x3)
            if kind=='eq': go('JMP',x4)
            else: g=c.L(); go('JMP',g); go('JMP',x4); lab(g)
        elif o=='c': a.ADA(K(-x3)); (a.SAM if kind=='ge' else a.SAP)(s); go('JMP',x4); lab(s)
        elif o=='v': w(0xF060); a.ADA(x3); (a.SAP if kind=='ge' else a.SAM)(s); go('JMP',x4); lab(s)
        else: w(0xF020); a.ADA(x3); (a.SAM if kind=='ge' else a.SAP)(s); go('JMP',x4); lab(s)
    def do(o,m,swap=0):         # A = A o m, or A = m o A
        if o=='Add': a.ADA(m); a.AND(K(255))
        elif o=='Sub':
            if swap: w(0xF020); a.ADA(m)
            else: a.STA('t0'); a.LDA(m); w(0xF020); a.ADA('t0')
            a.AND(K(255))
        elif o=='BitAnd': a.AND(m)
        elif o=='BitOr': a.IOR(m)
        elif o=='BitXor': a.STA('t0'); a.AND(m); w(0xF060); a.STA('t1'); a.LDA('t0'); a.IOR(m); a.AND('t1')
        else: raise Exception(o)
    for x in c.ir:
        o=x[0]
        if o=='ldc': a.LDA(K(x[1]))
        elif o=='ldv': a.LDA(x[1])
        elif o=='stv': a.STA(x[1])
        elif o=='opc':
            if x[1]=='LShift':
                if x[2]: sal(x[2]); a.AND(K(255))
            elif x[1]=='RShift': sar(x[2])
            elif x[1]=='Sub': a.ADA(K(-x[2])); a.AND(K(255))
            else: do(x[1],K(x[2]))
        elif o=='opv': do(x[1],x[2])
        elif o=='shv': n,m=c.L(),c.L(); a.LDB(x[2]); a.SZB(m); lab(n); (sal if x[1]=='LShift' else sar)(1); a.ADB(K(-1)); a.RZB(n); lab(m); x[1]=='LShift' and a.AND(K(255))
        elif o=='push': a.STA(f'st{st}'); st+=1
        elif o=='pops': st-=1; do(x[1],f'st{st}',1)
        elif o=='tix': a.ADA(AD(x[1])); a.LDA(I(A))
        elif o in('sta','ora'): st-=1; a.STA(B); a.LDA(f'st{st}'); a.ADA(AD(x[1])); a.STA('p0'); a.LDA(B); o=='ora' and a.IOR(I('p0')); a.STA(I('p0'))
        elif o=='jump':
            if x[2]=='s': st-=1; cp(x[1],'s',f'st{st}',x[4])
            else: cp(x[1],x[2],x[3],x[4])
        elif o=='jmp': go('JMP',x[1])
        elif o in('label','func'): lab(x[1])
        elif o=='call': go('JSM',x[1])
        elif o=='ret': ret()
    assert st==0
    T=dict(c.T); T['LETC']=T.pop('LET'); T['BIT']=[128>>i for i in range(8)]; T['ML']=[255>>i for i in range(8)]; T['MR']=[0xFF80>>i&255 for i in range(8)]; T['SHIFT']=[f's{i}' for i in range(8)]; T['SIX']=[6*i for i in range(16)]
    T['TICKS']=ticks; T['TUNE']=[0x8000*int(x) for x in "1001001010010100"]
    from t7000 import COLOR
    cs=sorted(set(COLOR)); T['COLOR']=['WIDE%d'%q for q in COLOR]
    for q in cs:
        f,g=q>>5,q&7; T['WIDE%d'%q]=[sum(0xFF<<s for s,b in((8,p>>1&1),(0,p&1)) if (f if b else g)>>pl&1) for z in range(16) for p in(z>>2,z&3) for pl in range(3)]
    for k in T: a.a.append(('T',k,T[k]))
    rom,end,np=a.build(0x200); a.ram=ram
    return struct.pack('>32768H',*rom),end,np,a
if __name__=='__main__':
    l=lambda t:[int(x) for x in t.split(',')]; o,e,p,a=make(l(sys.argv[1]),l(sys.argv[2]),int(sys.argv[3],16)); f=sys.argv[4]; os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(o)
    if os.path.basename(f).startswith('9845-ppu'):        # the other files are empty: nothing in them is used, MAME only wants to find them
        for n,b in(("9845-lpu-standard-processor.bin",65536),("chrgen.bin",2048),("optional_chrgen.bin",2048),("1818-2687.bin",2048)): open(os.path.dirname(f)+'/'+n,'wb').write(bytes(b))
    print("words",e,"constants",p,"CK %X"%(0x10000+(a.ram['CK']&0x7FFF)),"FPS %X"%(0x10000+(a.ram['FPS']&0x7FFF)))
