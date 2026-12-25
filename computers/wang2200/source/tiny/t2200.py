# t2200.py STEPS TICKS EXPECT OUT : the game for the Wang 2200MVP as a system disk of our own (it takes the place of the maker's BASIC). Turns the steps of tiny.py into the 24 bit code of the Wang processor
import sys
from tiny import C
TPAGE=0x20                      # tables from 2000 on
CL,CH,PL,PH,K,SH,SL,NO=10,11,8,9,14,13,12,15
class Asm:
    def __init__(s): s.a=[]
    def w(s,u): s.a.append(u)
    def lab(s,n): s.a.append(('L',n))
    def imm(s,op,n,b,c,dd=0): s.w((8+op)<<18|(n>>4&15)<<14|dd<<12|c<<8|(n&15)<<4|b)      # c = n op b;  ops: 0 or 1 xor 2 and 3 add (no carry)
    def ldi(s,n,c,dd=0): s.imm(0,n,NO,c,dd)
    def mv(s,b,c,dd=0): s.imm(0,0,b,c,dd)
    def rr(s,op,a,b,c,dd=0,cy=0): s.w(op<<18|cy<<14|dd<<12|c<<8|a<<4|b)                  # ops: 0 or 1 xor 2 and 3 sub 6 add; cy 2 = carry off first, 3 = on
    def x(s,op,a,b,c,cy=0): s.w(op<<18|1<<17|cy<<14|c<<8|a<<4|b)                          # the same with two registers at once
    def lpi(s,ad,dd=0): s.a.append(('P',ad,dd))
    def ld(s,v,c): s.lpi(v,1); s.mv(CH,c)
    def st(s,v,b=0): s.lpi(v); s.mv(b,NO,2)
    def call(s,n): s.a.append(('J',0x15,n))
    def jmp(s,n): s.a.append(('J',0x17,n))
    def ret(s): s.w(0x07800F)
    def skip(s,u): s.a.append(('S',u))              # branch over the next one
    def near(s,u,n): s.a.append(('N',u,n))          # branch in the same 1024 words
    def lt(s,a,b): return 0x10<<18|a<<4|b
    def le(s,a,b): return 0x12<<18|a<<4|b
    def eq(s,a,b): return 0x14<<18|a<<4|b
    def ne(s,a,b): return 0x16<<18|a<<4|b
    def ltx(s,a,b): return 0x11<<18|a<<4|b
    def build(s,org,mem):
        at={}; o=[]
        for final in (0,1):
            p=org; o=[]
            def put(u):
                nonlocal p
                u&=0x7FFFFF; o.append(u|(0 if bin(u).count('1')&1 else 0x800000)); p+=1
            A=lambda n: n if isinstance(n,int) else mem[n] if n in mem else at[n] if final else 0
            for x in s.a:
                if isinstance(x,int): put(x)
                elif x[0]=='L': at[x[1]]=p
                elif x[0]=='P': v=A(x[1]); put(0x190000|(v>>14&3)<<17|(v>>12&3)<<14|v&0xFFF|x[2]<<12)
                elif x[0]=='J': v=A(x[2]); put(x[1]<<18|(v&0x3FF)<<8|(v>>10)<<2)
                elif x[0]=='S':
                    while p&0x3FF>=0x3FE: put(0x200F0F)
                    put(x[1]|(p+2&0x3FF)<<8)
                elif x[0]=='N':
                    v=A(x[2]); 
                    if final and v>>10!=p>>10: raise Exception('far '+x[2])
                    put(x[1]|(v&0x3FF)<<8)
        s.at=at; return o
def make(steps,ticks,expect):
    c=C("WANG 2200",steps,expect); a=Asm(); mem={}; ram=[]
    ld,st,ldi,mv,imm,rr,lpi,call,jmp,ret,skip,near,lab=a.ld,a.st,a.ldi,a.mv,a.imm,a.rr,a.lpi,a.call,a.jmp,a.ret,a.skip,a.near,a.lab
    # memory: pages of 256; tables first
    T=dict(c.T); let=T.pop('LET')
    for q in range(9): T[f'R{q}']=[v>>q for v in range(256)]; T[f'S{q}']=[v<<q&255 for v in range(256)]
    T['BIT']=[128>>i for i in range(8)]; T['ML']=[255>>i for i in range(8)]; T['MR']=[0xFF80>>i&255 for i in range(8)]
    T['TICKS']=ticks; T['BELL']=[int(q) for q in "1000100010001010"]
    T['SIGN']=[0xC0|(v&1)*3|(v>>1&1)*12|(v>>2&1)*48 for v in range(8)]
    ps=TPAGE*256; img={}
    for k in sorted(T,key=lambda k:(k[0] not in 'RS' or len(T[k])<256,k)):
        n=len(T[k]); assert n<=256,k
        if (ps&255)+n>256: ps=(ps|255)+1
        mem[k]=ps; img[ps]=[v&255 for v in T[k]]; ps+=n
    ps=(ps|255)+1; mem['LET']=ps; img[ps]=let; ps+=len(let)
    for k,n in c.RAM.items():
        if (ps&255)+n>256: ps=(ps|255)+1
        mem[k]=ps; ps+=n
    ps=(ps|255)+1; mem['buf']=ps; ps+=256; mem['OLD']=ps; ps+=768; mem['ROW']=ps; ps+=64; mem['VAR']=ps
    for k in sorted(set(c.V)|{'px','py','pb','ps','ph','pat','v','k','n'})+['NXH','NXL','T0H','T0L','row','cells']+[f'st{i}' for i in range(9)]: mem['.'+k]=ps; ps+=1
    assert ps&255 and ps<0xFF00
    V=lambda n:'.'+n; hi=lambda t: mem[t]>>8; lo=lambda t: mem[t]&255
    def tab(t,r=0,to=0):            # to = table[r]
        imm(3,lo(t),r,PL); ldi(hi(t),PH); rr(0,CH,CH,NO,1); mv(CH,to)
    def ptr(t,r): imm(3,lo(t),r,PL); ldi(hi(t),PH)
    B8=lambda m,b,h=0: 0x1A<<18|h<<18|m<<4|b         # branch when all bits of the mask are 0
    B1=lambda m,b,h=0: 0x18<<18|h<<18|m<<4|b         # branch when they are all 1
    for i in range(3): jmp('init')
    for i in range(11): a.w(0x200F0F)
    a.w(0x200F0F); a.w(0x000000)                      # the last one tells the start program that there is no check sum
    lab('init'); ldi(0,SL); ldi(2,SH); ldi(0,6); ldi(0,7); ldi(5,K); a.w(0x178C00); a.w(0x17800C)
    for ch in (2,13,12,3,15,6,2,2,2,15): ldi(ch,K); call('out')         # terminal: beginning, no cursor, signs for graphics
    lpi('OLD'); ldi(3,2); ldi(0xC0,1)
    lab('i1'); mv(1,NO,2); imm(3,1,PL,PL); ldi(0,3)
    mv(PL,4); near(a.ne(3,4),'i1'); imm(3,1,PH,PH); imm(3,255,2,2); near(a.ne(3,2),'i1')
    ldi(0,0); st(V('n')); st(V('k')); call('main'); lab('hang'); jmp('hang')
    # a byte to the terminal, when it is ready. The clock: a flip-flop of 27 thousandths of a second, started again each time
    lab('beat'); near(B1(1,SH,1),'b9'); a.w(0x17800C); rr(6,6,NO,6,0,3); rr(6,7,NO,7); lab('b9'); ret()
    lab('out'); near(B1(8,SH),'o2'); near(B1(1,SH,1),'out'); a.w(0x17800C); rr(6,6,NO,6,0,3); rr(6,7,NO,7); jmp('out'); lab('o2'); a.w(0x178200); a.ret()
    lab('clear'); lpi('buf'); ldi(0,3); lab('c1'); ldi(0,NO,2); imm(3,1,PL,PL); mv(PL,4); near(a.ne(3,4),'c1'); jmp('beat')
    # eleven lines of 64 signs, each sign 2 by 3 dots, only as far as something has changed
    lab('show'); ldi(1,K); call('out'); [ (ldi(10,K),call('out')) for _ in range(5)]; ldi(0,0); st(V('row'))
    lab('h1'); call('beat'); ldi(13,K); call('out'); ldi(10,K); call('out')
    # F1 F2 F3 = three bytes; F0 = row*24+x
    ld(V('row'),0); ldi(0,5)
    lab('h2'); rr(6,0,0,1,0,2); rr(6,1,1,1,0,2); rr(6,1,1,1,0,2); mv(1,2); rr(6,1,1,1,0,2); rr(6,1,2,1,0,2); rr(6,1,5,1,0,2)       # 8r, 16r + 8r, + x
    def rd(r,off): imm(3,off,1,PL); ldi(hi('buf'),PH); rr(0,CH,CH,NO,1); mv(CH,r)
    rd(2,0); rd(3,8); ldi(0,4); ldi(10,K); skip(a.eq(0,K)); jmp('h3'); jmp('h4'); lab('h3'); rd(4,16); lab('h4')
    rr(6,5,5,PL,0,2); rr(6,5,5,1,0,2); rr(6,1,1,1,0,2); rr(6,1,1,1,0,2); imm(3,lo('ROW'),1,PL); ldi(hi('ROW'),PH)          # ROW + 8 x
    for i in range(8):
        # bits 7 of F2 F3 F4 -> sign: shifting left puts them into the carry
        rr(6,2,2,2,0,2); ldi(0,1); rr(6,1,NO,1); rr(6,3,3,3,0,2); skip(B8(1,SH)); imm(0,2,1,1); rr(6,4,4,4,0,2); skip(B8(1,SH)); imm(0,4,1,1)
        mv(1,NO,2); imm(3,1,PL,PL)
    imm(3,1,5,5); ldi(8,K); skip(a.eq(5,K)); jmp('h2')
    # where is the last change? F5 = one behind it, F1 = place in OLD (row * 64)
    ld(V('row'),0); tab('S6',0,1); tab('R2',0,2); imm(3,hi('OLD'),2,2); ldi(0,3); ldi(0,5)
    lab('h5'); imm(3,lo('ROW'),3,PL); ldi(hi('ROW'),PH); rr(0,CH,CH,NO,1); mv(CH,0); rr(6,1,3,PL,0,2); mv(2,PH); rr(0,CH,CH,NO,1); near(a.eq(CH,0),'h6'); mv(3,5); imm(3,1,5,5)
    lab('h6'); imm(3,1,3,3); ldi(64,K); near(a.ne(3,K),'h5')
    ldi(0,K); skip(a.ne(5,K)); jmp('h9')
    for _ in range(8): ldi(9,K); call('out')
    ldi(0,3); lab('h7'); imm(3,lo('ROW'),3,PL); ldi(hi('ROW'),PH); rr(0,CH,CH,NO,1); mv(CH,0); rr(6,1,3,PL,0,2); mv(2,PH); rr(0,CH,CH,NO,1); ldi(9,K); near(a.eq(CH,0),'h8'); mv(0,NO,2); tab('SIGN',0,K)
    lab('h8'); call('out'); imm(3,1,3,3); skip(a.eq(3,5)); jmp('h7')
    lab('h9'); ld(V('row'),0); imm(3,1,0,0); st(V('row')); ldi(11,1); skip(a.eq(0,1)); jmp('h1'); ret()
    # F1 = place of px, py
    def place(v): ld(V('py'),1); [rr(6,1,1,1,0,2) for _ in range(3)]; ld(V(v),0); tab('R3',0,0); rr(6,1,0,1,0,2)
    def mask(v,t,to): lpi(V(v),1); imm(2,7,CH,0); tab(t,0,to)
    def put(r,p=1): mv(p,PL); ldi(hi('buf'),PH); rr(0,CH,CH,NO,1); rr(0,CH,r,NO,2)
    lab('dot'); place('px'); mask('px','BIT',0); put(0); ret()
    lab('hfill'); call('beat'); place('pb'); mv(1,2); place('px'); mask('px','ML',3); mask('pb','MR',4); ld(V('pat'),5)
    lab('f1'); near(a.eq(1,2),'f2'); rr(2,3,5,0); put(0); ldi(255,3); imm(3,1,1,1); jmp('f1'); lab('f2'); rr(2,3,5,0); rr(2,0,4,0); put(0); ret()
    # F1 left byte, F2 the one beside it, F3 = lines left, F4 = place in SPR, F5 = shift
    lab('sprite'); call('beat'); place('px'); mv(1,2); imm(2,0xF8,1,0); imm(3,1,1,1); imm(2,7,1,1); rr(0,0,1,1); a.w(0x200F0F)
    mv(2,0); mv(1,2); mv(0,1); ld(V('ph'),3); ld(V('ps'),4); lpi(V('px'),1); imm(2,7,CH,5); ldi(0,0); skip(a.ne(3,0)); ret()
    lab('p1'); tab('SPR',4,0); mv(0,PL); imm(3,hi('R0'),5,PH); rr(0,CH,CH,NO,1); mv(CH,K); put(K)
    # S(8 - F5)
    mv(0,PL); ldi(hi('S0')+8,0); rr(3,0,5,PH,0,3); rr(0,CH,CH,NO,1); mv(CH,K); put(K,2)
    imm(3,8,1,1); imm(3,8,2,2); imm(3,1,4,4); imm(3,255,3,3); ldi(0,0); skip(a.eq(3,0)); jmp('p1'); ret()
    lab('check'); call('beat'); ck=mem['CK']; ld(ck+3,3); ld(ck+2,2); lpi('buf'); ldi(0,4)
    lab('k1'); rr(0,CH,CH,NO,1); rr(6,CH,3,3,0,2); rr(6,2,3,2,0,2); imm(3,1,PL,PL); mv(PL,0); near(a.ne(0,4),'k1')
    st(ck+3,3); st(ck+2,2); lpi(ck+1,1); rr(6,CH,2,1,0,2); st(ck+1,1); lpi(ck,1); rr(6,CH,1,0,0,2); st(ck,0); jmp('beat')
    def pair(v): ld(V(v+'H'),1); ld(V(v+'L'),0)          # F1 F0
    lab('mark'); call('beat'); st(V('T0H'),7); st(V('T0L'),6); st(V('NXH'),7); st(V('NXL'),6); ret()
    lab('second'); call('mark'); pair('NX'); imm(3,0,0,0); ldi(148,2); rr(6,0,2,0,0,2); rr(6,1,NO,1); jmp('w1')
    lab('pace'); ld(V('n'),0); imm(2,15,0,0); tab('BELL',0,0); ldi(0,1); skip(a.ne(0,1)); jmp('a1'); ldi(7,K); call('out'); lab('a1')
    ld(V('k'),0); tab('TICKS',0,2); pair('NX'); rr(6,0,2,0,0,2); rr(6,1,NO,1); st(V('NXH'),1); st(V('NXL'),0)
    lab('w1'); call('beat'); near(a.ltx(6,0),'w1'); ret()
    # pictures a second times ten = steps * 370 / time (27 thousandths)
    lab('rate'); call('beat'); pair('T0'); mv(7,3); mv(6,2); a.x(3,2,0,2,3); ld(V('k'),0); tab('STEPS',0,4); ldi(0,5); ldi(0,0); ldi(0,1)
    lab('r1'); ldi(370&255,K); rr(6,0,K,0,0,2); ldi(1,K); rr(6,1,K,1)
    lab('r2'); near(a.ltx(0,2),'r3'); a.x(3,0,2,0,3); imm(3,1,5,5); jmp('r2')
    lab('r3'); imm(3,255,4,4); ldi(0,K); near(a.ne(4,K),'r1'); st(V('v'),5); jmp('mark')
    sd=0
    def alu(o,s,to=0):      # F0 = F0 o register s
        if o=='Add': rr(6,0,s,to,0,2)
        elif o=='Sub': rr(3,0,s,to,0,3)
        else: rr({'BitOr':0,'BitXor':1,'BitAnd':2}[o],0,s,to)
    I=c.ir
    for x in I:
        o=x[0]
        if o=='ldc': ldi(x[1],0)
        elif o=='ldv': ld(V(x[1]),0)
        elif o=='stv': st(V(x[1]))
        elif o=='opc':
            if x[1] in('LShift','RShift'): x[2] and tab(('S' if x[1]=='LShift' else 'R')+str(x[2]))
            elif x[1]=='Sub': imm(3,-x[2]&255,0,0)
            else: imm({'BitOr':0,'BitXor':1,'BitAnd':2,'Add':3}[x[1]],x[2],0,0)
        elif o=='opv': lpi(V(x[2]),1); alu(x[1],CH)
        elif o=='shv': ld(V(x[2]),1); mv(0,PL); imm(3,hi('S0' if x[1]=='LShift' else 'R0'),1,PH); rr(0,CH,CH,NO,1); mv(CH,0)
        elif o=='push': st(V(f'st{sd}')); sd+=1
        elif o=='pops': sd-=1; mv(0,1); ld(V(f'st{sd}'),0); alu(x[1],1)
        elif o=='tix': tab(x[1])
        elif o in('sta','ora'):
            sd-=1; ld(V(f'st{sd}'),1); ptr(x[1],1)
            if o=='ora': rr(0,CH,CH,NO,1); rr(0,0,CH,NO,2)
            else: mv(0,NO,2)
        elif o=='jump':
            if x[2]=='c': ldi(x[3],1)
            elif x[2]=='v': ld(V(x[3]),1)
            else: sd-=1; mv(0,1); ld(V(f'st{sd}'),0)
            skip({'eq':a.ne(0,1),'ne':a.eq(0,1),'ge':a.lt(0,1),'lt':a.le(1,0)}[x[1]]); jmp(x[4])
        elif o=='jmp': jmp(x[1])
        elif o in('label','func'): lab(x[1])
        elif o=='call': call(x[1])
        elif o=='ret': ret()
    code=a.build(0,mem); assert len(code)<0x8000
    return disk(code,img),len(code),ps,mem,a
def disk(code,img):
    S=[]
    def rec(t,ad,n,b):
        r=bytearray(256); r[0]=0x81; r[4]=t; r[6]=ad>>8; r[7]=ad&255; r[8]=n; p=10
        for i in range(0,len(b),60): r[p:p+len(b[i:i+60])]=b[i:i+60]; p+=61        # after 60 bytes one is left out
        S.append(r)
    for t in ("WANG 2200 BENCHMARK, LOADING",):
        r=bytearray(256); r[0]=0x81; r[10:10+len(t)]=t.encode(); r[10+len(t):0x48]=b' '*(0x48-10-len(t)); S.append(r)
    for i in range(0,len(code),80): w=code[i:i+80]; rec(3,i,len(w),b''.join(u.to_bytes(3,'big') for u in w))
    m=bytearray(0x10000); used=set()
    for p,v in img.items(): m[p:p+len(v)]=bytes(v); used|=set(range(p,p+len(v)))
    p=min(used)
    while p<=max(used): rec(1,p,min(240,max(used)+1-p),m[p:p+240]); p+=240
    r=bytearray(256); r[0]=0xA1; S.append(r); r=bytearray(256); r[0]=0xA0; r[1]=len(S)+1; S.append(r)
    N=1280; ix=bytearray(256); st=2; en=st+len(S)-1; ix[1]=1; ix[2:4]=(en+1).to_bytes(2,'big'); ix[4:6]=(N-1).to_bytes(2,'big')
    ix[16:32]=bytes([0x10,0])+st.to_bytes(2,'big')+en.to_bytes(2,'big')+bytes(2)+b'@@      '
    h=bytearray(256); h[:5]=b'WANG\0'; h[8]=N&255; h[9]=N>>8; h[10]=0; h[16:16+19]=b"WANG 2200 BENCHMARK"
    return (bytes(h)+bytes(ix)+bytes(256)+b''.join(bytes(q) for q in S)).ljust(256*(N+1),b'\0')
if __name__=='__main__':
    l=lambda t:[int(x) for x in t.split(',')]; o,n,m,mem,a=make(l(sys.argv[1]),l(sys.argv[2]),int(sys.argv[3],16)); open(sys.argv[4],'wb').write(o)
    print("words of code",n,"memory up to %X"%m,"CK %X"%mem['CK'],"FPS %X"%mem['FPS'])
