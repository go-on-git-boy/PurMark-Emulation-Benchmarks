# s1c88.py: the processor of the Pokemon mini (Epson S1C88) for asm.py and mini.py
from asm import Err
import re,ast
CODES="""add a,a=00;add a,b=01;add a,#nn=02;add a,[hl]=03;add a,[n]=04;add a,[#nnnn]=05;add a,[x]=06;add a,[y]=07
adc a,a=08;adc a,b=09;adc a,#nn=0A;adc a,[hl]=0B;adc a,[n]=0C;adc a,[#nnnn]=0D;adc a,[x]=0E;adc a,[y]=0F
sub a,a=10;sub a,b=11;sub a,#nn=12;sub a,[hl]=13;sub a,[n]=14;sub a,[#nnnn]=15;sub a,[x]=16;sub a,[y]=17
sbc a,a=18;sbc a,b=19;sbc a,#nn=1A;sbc a,[hl]=1B;sbc a,[n]=1C;sbc a,[#nnnn]=1D;sbc a,[x]=1E;sbc a,[y]=1F
and a,a=20;and a,b=21;and a,#nn=22;and a,[hl]=23;and a,[n]=24;and a,[#nnnn]=25;and a,[x]=26;and a,[y]=27
or a,a=28;or a,b=29;or a,#nn=2A;or a,[hl]=2B;or a,[n]=2C;or a,[#nnnn]=2D;or a,[x]=2E;or a,[y]=2F
cmp a,a=30;cmp a,b=31;cmp a,#nn=32;cmp a,[hl]=33;cmp a,[n]=34;cmp a,[#nnnn]=35;cmp a,[x]=36;cmp a,[y]=37
xor a,a=38;xor a,b=39;xor a,#nn=3A;xor a,[hl]=3B;xor a,[n]=3C;xor a,[#nnnn]=3D;xor a,[x]=3E;xor a,[y]=3F
mov a,a=40;mov a,b=41;mov a,l=42;mov a,h=43;mov a,[n]=44;mov a,[hl]=45;mov a,[x]=46;mov a,[y]=47
mov b,a=48;mov b,b=49;mov b,l=4A;mov b,h=4B;mov b,[n]=4C;mov b,[hl]=4D;mov b,[x]=4E;mov b,[y]=4F
mov l,a=50;mov l,b=51;mov l,l=52;mov l,h=53;mov l,[n]=54;mov l,[hl]=55;mov l,[x]=56;mov l,[y]=57
mov h,a=58;mov h,b=59;mov h,l=5A;mov h,h=5B;mov h,[n]=5C;mov h,[hl]=5D;mov h,[x]=5E;mov h,[y]=5F
mov [x],a=60;mov [x],b=61;mov [x],l=62;mov [x],h=63;mov [x],[n]=64;mov [x],[hl]=65;mov [x],[x]=66;mov [x],[y]=67
mov [hl],a=68;mov [hl],b=69;mov [hl],l=6A;mov [hl],h=6B;mov [hl],[n]=6C;mov [hl],[hl]=6D;mov [hl],[x]=6E;mov [hl],[y]=6F
mov [y],a=70;mov [y],b=71;mov [y],l=72;mov [y],h=73;mov [y],[n]=74;mov [y],[hl]=75;mov [y],[x]=76;mov [y],[y]=77
mov [n],a=78;mov [n],b=79;mov [n],l=7A;mov [n],h=7B;mov [n],[hl]=7D;mov [n],[x]=7E;mov [n],[y]=7F;inc a=80
inc b=81;inc l=82;inc h=83;inc n=84;inc [n]=85;inc [hl]=86;inc sp=87;dec a=88
dec b=89;dec l=8A;dec h=8B;dec n=8C;dec [n]=8D;dec [hl]=8E;dec sp=8F;inc ba=90
inc hl=91;inc x=92;inc y=93;tst a,b=94;tst [hl],#nn=95;tst a,#nn=96;tst b,#nn=97;dec ba=98
dec hl=99;dec x=9A;dec y=9B;and f,#nn=9C;or f,#nn=9D;xor f,#nn=9E;mov f,#nn=9F;push ba=A0
push hl=A1;push x=A2;push y=A3;push n=A4;push i=A5;pushx=A6;push f=A7;pop ba=A8
pop hl=A9;pop x=AA;pop y=AB;pop n=AC;pop i=AD;popx=AE;pop f=AF;mov a,#nn=B0
mov b,#nn=B1;mov l,#nn=B2;mov h,#nn=B3;mov n,#nn=B4;mov [hl],#nn=B5;mov [x],#nn=B6;mov [y],#nn=B7;mov ba,[#nnnn]=B8
mov hl,[#nnnn]=B9;mov x,[#nnnn]=BA;mov y,[#nnnn]=BB;mov [#nnnn],ba=BC;mov [#nnnn],hl=BD;mov [#nnnn],x=BE;mov [#nnnn],y=BF;add ba,#nnnn=C0
add hl,#nnnn=C1;add x,#nnnn=C2;add y,#nnnn=C3;mov ba,#nnnn=C4;mov hl,#nnnn=C5;mov x,#nnnn=C6;mov y,#nnnn=C7;xchg ba,hl=C8
xchg ba,x=C9;xchg ba,y=CA;xchg ba,sp=CB;xchg a,b=CC;xchg a,[hl]=CD;sub ba,#nnnn=D0;sub hl,#nnnn=D1;sub x,#nnnn=D2
sub y,#nnnn=D3;cmp ba,#nnnn=D4;cmp hl,#nnnn=D5;cmp x,#nnnn=D6;cmp y,#nnnn=D7;and [n],#nn=D8;or [n],#nn=D9;xor [n],#nn=DA
cmp [n],#nn=DB;tst [n],#nn=DC;mov [n],#nn=DD;pack=DE;unpack=DF;callc #ss=E0;callnc #ss=E1;callz #ss=E2
callnz #ss=E3;jc #ss=E4;jnc #ss=E5;jz #ss=E6;jnz #ss=E7;callc #ssss=E8;callnc #ssss=E9;callz #ssss=EA
callnz #ssss=EB;jc #ssss=EC;jnc #ssss=ED;jz #ssss=EE;jnz #ssss=EF;call #ss=F0;jmp #ss=F1;call #ssss=F2
jmp #ssss=F3;jmp hl=F4;jdbnz #ss=F5;swap a=F6;swap [hl]=F7;ret=F8;reti=F9;retskip=FA
call [#nnnn]=FB;cint #nn=FC;jint #nn=FD;nop=FF;add a,[x+#ss]=CE00;add a,[y+#ss]=CE01;add a,[x+l]=CE02;add a,[y+l]=CE03
add [hl],a=CE04;add [hl],#nn=CE05;add [hl],[x]=CE06;add [hl],[y]=CE07;adc a,[x+#ss]=CE08;adc a,[y+#ss]=CE09;adc a,[x+l]=CE0A;adc a,[y+l]=CE0B
adc [hl],a=CE0C;adc [hl],#nn=CE0D;adc [hl],[x]=CE0E;adc [hl],[y]=CE0F;sub a,[x+#ss]=CE10;sub a,[y+#ss]=CE11;sub a,[x+l]=CE12;sub a,[y+l]=CE13
sub [hl],a=CE14;sub [hl],#nn=CE15;sub [hl],[x]=CE16;sub [hl],[y]=CE17;sbc a,[x+#ss]=CE18;sbc a,[y+#ss]=CE19;sbc a,[x+l]=CE1A;sbc a,[y+l]=CE1B
sbc [hl],a=CE1C;sbc [hl],#nn=CE1D;sbc [hl],[x]=CE1E;sbc [hl],[y]=CE1F;and a,[x+#ss]=CE20;and a,[y+#ss]=CE21;and a,[x+l]=CE22;and a,[y+l]=CE23
and [hl],a=CE24;and [hl],#nn=CE25;and [hl],[x]=CE26;and [hl],[y]=CE27;or a,[x+#ss]=CE28;or a,[y+#ss]=CE29;or a,[x+l]=CE2A;or a,[y+l]=CE2B
or [hl],a=CE2C;or [hl],#nn=CE2D;or [hl],[x]=CE2E;or [hl],[y]=CE2F;cmp a,[x+#ss]=CE30;cmp a,[y+#ss]=CE31;cmp a,[x+l]=CE32;cmp a,[y+l]=CE33
cmp [hl],a=CE34;cmp [hl],#nn=CE35;cmp [hl],[x]=CE36;cmp [hl],[y]=CE37;xor a,[x+#ss]=CE38;xor a,[y+#ss]=CE39;xor a,[x+l]=CE3A;xor a,[y+l]=CE3B
xor [hl],a=CE3C;xor [hl],#nn=CE3D;xor [hl],[x]=CE3E;xor [hl],[y]=CE3F;mov a,[x+#ss]=CE40;mov a,[y+#ss]=CE41;mov a,[x+l]=CE42;mov a,[y+l]=CE43
mov [x+#ss],a=CE44;mov [y+#ss],a=CE45;mov [x+l],a=CE46;mov [y+l],a=CE47;mov b,[x+#ss]=CE48;mov b,[y+#ss]=CE49;mov b,[x+l]=CE4A;mov b,[y+l]=CE4B
mov [x+#ss],b=CE4C;mov [y+#ss],b=CE4D;mov [x+l],b=CE4E;mov [y+l],b=CE4F;mov l,[x+#ss]=CE50;mov l,[y+#ss]=CE51;mov l,[x+l]=CE52;mov l,[y+l]=CE53
mov [x+#ss],l=CE54;mov [y+#ss],l=CE55;mov [x+l],l=CE56;mov [y+l],l=CE57;mov h,[x+#ss]=CE58;mov h,[y+#ss]=CE59;mov h,[x+l]=CE5A;mov h,[y+l]=CE5B
mov [x+#ss],h=CE5C;mov [y+#ss],h=CE5D;mov [x+l],h=CE5E;mov [y+l],h=CE5F;mov [hl],[x+#ss]=CE60;mov [hl],[y+#ss]=CE61;mov [hl],[x+l]=CE62;mov [hl],[y+l]=CE63
mov [x],[x+#ss]=CE68;mov [x],[y+#ss]=CE69;mov [x],[x+l]=CE6A;mov [x],[y+l]=CE6B;mov [y],[x+#ss]=CE78;mov [y],[y+#ss]=CE79;mov [y],[x+l]=CE7A;mov [y],[y+l]=CE7B
sal a=CE80;sal b=CE81;sal [n]=CE82;sal [hl]=CE83;shl a=CE84;shl b=CE85;shl [n]=CE86;shl [hl]=CE87
sar a=CE88;sar b=CE89;sar [n]=CE8A;sar [hl]=CE8B;shr a=CE8C;shr b=CE8D;shr [n]=CE8E;shr [hl]=CE8F
rolc a=CE90;rolc b=CE91;rolc [n]=CE92;rolc [hl]=CE93;rol a=CE94;rol b=CE95;rol [n]=CE96;rol [hl]=CE97
rorc a=CE98;rorc b=CE99;rorc [n]=CE9A;rorc [hl]=CE9B;ror a=CE9C;ror b=CE9D;ror [n]=CE9E;ror [hl]=CE9F
not a=CEA0;not b=CEA1;not [n]=CEA2;not [hl]=CEA3;neg a=CEA4;neg b=CEA5;neg [n]=CEA6;neg [hl]=CEA7
ex ba,a=CEA8;halt=CEAE;stop=CEAF;and b,#nn=CEB0;and l,#nn=CEB1;and h,#nn=CEB2;mov h,v=CEB3;or b,#nn=CEB4
or l,#nn=CEB5;or h,#nn=CEB6;xor b,#nn=CEB8;xor l,#nn=CEB9;xor h,#nn=CEBA;cmp b,#nn=CEBC;cmp l,#nn=CEBD;cmp h,#nn=CEBE
cmp n,#nn=CEBF;mov a,n=CEC0;mov a,f=CEC1;mov n,a=CEC2;mov f,a=CEC3;mov u,#nn=CEC4;mov i,#nn=CEC5;mov xi,#nn=CEC6
mov yi,#nn=CEC7;mov a,v=CEC8;mov a,i=CEC9;mov a,xi=CECA;mov a,yi=CECB;mov u,a=CECC;mov i,a=CECD;mov xi,a=CECE
mov yi,a=CECF;mov a,[#nnnn]=CED0;mov b,[#nnnn]=CED1;mov l,[#nnnn]=CED2;mov h,[#nnnn]=CED3;mov [#nnnn],a=CED4;mov [#nnnn],b=CED5;mov [#nnnn],l=CED6
mov [#nnnn],h=CED7;mul l,a=CED8;div hl,a=CED9;jl #ss=CEE0;jle #ss=CEE1;jg #ss=CEE2;jge #ss=CEE3;jo #ss=CEE4
jno #ss=CEE5;jp #ss=CEE6;jnp #ss=CEE7;jnx0 #ss=CEE8;jnx1 #ss=CEE9;jnx2 #ss=CEEA;jnx3 #ss=CEEB;jx0 #ss=CEEC
jx1 #ss=CEED;jx2 #ss=CEEE;jx3 #ss=CEEF;calll #ss=CEF0;callle #ss=CEF1;callg #ss=CEF2;callge #ss=CEF3;callo #ss=CEF4
callno #ss=CEF5;callns #ss=CEF6;calls #ss=CEF7;callnx0 #ss=CEF8;callnx1 #ss=CEF9;callnx2 #ss=CEFA;callnx3 #ss=CEFB;callx0 #ss=CEFC
callx1 #ss=CEFD;callx2 #ss=CEFE;callx3 #ss=CEFF;add ba,ba=CF00;add ba,hl=CF01;add ba,x=CF02;add ba,y=CF03;adc ba,ba=CF04
adc ba,hl=CF05;adc ba,x=CF06;adc ba,y=CF07;sub ba,ba=CF08;sub ba,hl=CF09;sub ba,x=CF0A;sub ba,y=CF0B;sbc ba,ba=CF0C
sbc ba,hl=CF0D;sbc ba,x=CF0E;sbc ba,y=CF0F;cmp ba,ba=CF18;cmp ba,hl=CF19;cmp ba,x=CF1A;cmp ba,y=CF1B;add hl,ba=CF20
add hl,hl=CF21;add hl,x=CF22;add hl,y=CF23;adc hl,ba=CF24;adc hl,hl=CF25;adc hl,x=CF26;adc hl,y=CF27;sub hl,ba=CF28
sub hl,hl=CF29;sub hl,x=CF2A;sub hl,y=CF2B;sbc hl,ba=CF2C;sbc hl,hl=CF2D;sbc hl,x=CF2E;sbc hl,y=CF2F;cmp hl,ba=CF38
cmp hl,hl=CF39;cmp hl,x=CF3A;cmp hl,y=CF3B;add x,ba=CF40;add x,hl=CF41;add y,ba=CF42;add y,hl=CF43;add sp,ba=CF44
add sp,hl=CF45;sub x,ba=CF48;sub x,hl=CF49;sub y,ba=CF4A;sub y,hl=CF4B;sub sp,ba=CF4C;sub sp,hl=CF4D;cmp sp,ba=CF5C
cmp sp,hl=CF5D;adc ba,#nnnn=CF60;adc hl,#nnnn=CF61;sbc ba,#nnnn=CF62;sbc hl,#nnnn=CF63;unstable=CF64;add sp,#nnnn=CF68;sub sp,#nnnn=CF6A
cmp sp,#nnnn=CF6C;mov sp,#nnnn=CF6E;mov ba,[sp+#ss]=CF70;mov hl,[sp+#ss]=CF71;mov x,[sp+#ss]=CF72;mov y,[sp+#ss]=CF73;mov [sp+#ss],ba=CF74;mov [sp+#ss],hl=CF75
mov [sp+#ss],x=CF76;mov [sp+#ss],y=CF77;mov sp,[#nnnn]=CF78;mov [#nnnn],sp=CF7C;push a=CFB0;push b=CFB1;push l=CFB2;push h=CFB3
pop a=CFB4;pop b=CFB5;pop l=CFB6;pop h=CFB7;pusha=CFB8;pushax=CFB9;popa=CFBC;popax=CFBD
mov ba,[hl]=CFC0;mov hl,[hl]=CFC1;mov x,[hl]=CFC2;mov y,[hl]=CFC3;mov [hl],ba=CFC4;mov [hl],hl=CFC5;mov [hl],x=CFC6;mov [hl],y=CFC7
mov b,v=CFCB;mov ba,[x]=CFD0;mov hl,[x]=CFD1;mov x,[x]=CFD2;mov y,[x]=CFD3;mov [x],ba=CFD4;mov [x],hl=CFD5;mov [x],x=CFD6
mov [x],y=CFD7;mov ba,[y]=CFD8;mov hl,[y]=CFD9;mov x,[y]=CFDA;mov y,[y]=CFDB;mov [y],ba=CFDC;mov [y],hl=CFDD;mov [y],x=CFDE
mov [y],y=CFDF;mov ba,ba=CFE0;mov ba,hl=CFE1;mov ba,x=CFE2;mov ba,y=CFE3;mov hl,ba=CFE4;mov hl,hl=CFE5;mov hl,x=CFE6
mov hl,y=CFE7;mov x,ba=CFE8;mov x,hl=CFE9;mov x,x=CFEA;mov x,y=CFEB;mov y,ba=CFEC;mov y,hl=CFED;mov y,x=CFEE
mov y,y=CFEF;mov sp,ba=CFF0;mov sp,hl=CFF1;mov sp,x=CFF2;mov sp,y=CFF3;mov hl,sp=CFF4;mov hl,pc=CFF5;mov ba,sp=CFF8
mov ba,pc=CFF9;mov x,sp=CFFA;mov a,e=CFFD;mov y,sp=CFFE"""

T={}
for l in CODES.split("\n"):
    for e in l.split(";"): k,v=e.rsplit("=",1); T[k]=list(bytes.fromhex(v))
REG="a b l h n f i u ba hl x y sp xi yi pc".split()
PAGE=0x14 # the 256 bytes that short addresses reach
def enc(op,a,pc,ev,long):
    if op in("jmp","jz","jnz","jc","jnc","call","callz","callnz","callc","callnc") and a[0]!="hl":
        d=ev(a[0])-(pc+1)
        if not long:
            if -128<=d<128: return T[op+" #ss"]+[d]
            raise Err("long")
        d=ev(a[0])-(pc+2); return T[op+" #ssss"]+[d&255,d>>8&255]
    if op=="jdbnz":
        d=ev(a[0])-(pc+1)
        if not -128<=d<128: raise Err("too far")
        return T["jdbnz #ss"]+[d]
    k=[]; v=[]; forms=[]
    for x in a: # every way in which each argument may be written
        y=x.lower().replace(" ","")
        if y in REG or y in("[hl]","[x]","[y]","[x+l]","[y+l]"): forms.append([(y,[])]); continue
        m=re.match(r"^\[([xy])([+-].*)\]$",y)
        if m: forms.append([(f"[{m.group(1)}+#ss]",[ev(m.group(2))&255])]); continue
        if y[0]=="[":
            w=ev(x[1:-1]); f=[]
            if w>>8==PAGE: f.append(("[n]",[w&255]))
            if w>>8==0x20 and False: pass
            forms.append(f+[("[#nnnn]",[w&255,w>>8&255])]); continue
        if y[0]=="{": forms.append([("[n]",[ev(x[1:-1])&255])]); continue # {n}: place n of the page that register N shows
        w=ev(x[1:] if y[0]=="#" else x); forms.append([("#nn",[w&255]),("#nnnn",[w&255,w>>8&255])])
    import itertools
    for c in itertools.product(*forms):
        key=op+(" "+",".join(f[0] for f in c) if c else "")
        if key in T: return T[key]+sum((f[1] for f in c),[])
    raise Err("unknown "+op+" "+str(a))
class Cpu:
    extern={}
    N={"+":"add","-":"sub","&":"and","|":"or","^":"xor"}
    def q(s,q): return f"#{q[1]}" if q[0]=="#" else f"[{q[1]}]"
    def ld(s,m,q): m.e("\txor a,a" if q==("#",0) else f"\tmov a,{s.q(q)}")
    def st(s,m,v): m.e(f"\tmov [{v}],a")
    def op(s,m,o,q): m.e(f"\t{s.N[o]} a,{s.q(q)}")
    def neg(s,m): m.e("\tneg a")
    def shift(s,m,k):
        for _ in range(abs(k)): m.e("\tshl a" if k>0 else "\tshr a")
    def asr(s,m,k):
        for _ in range(k): m.e("\tsar a")
    def at(s,m,n): m.e(f"\tmov l,a\n\tmov h,#0\n\tadd hl,#{n}")
    def lda(s,m,n): s.at(m,n); m.e("\tmov a,[hl]")
    ldt=lda
    def sta(s,m,n,k): s.at(m,n); m.e(f"\tmov a,[{k}]\n\tmov [hl],a")
    def br(s,m,k,q,l):
        m.e("\tor a,a" if q==("#",0) and k in("eq","ne") else f"\tcmp a,{s.q(q)}"); m.e(f"\t{dict(eq='jz',ne='jnz',lt='jc',ge='jnc')[k]} {l}")
    def brn(s,m,w,l): m.e(f"\ttst a,#128\n\t{'jnz' if w else 'jz'} {l}")
    def jmp(s,m,l): m.e(f"\tjmp {l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n): m.e(f"{n}:")
    def call(s,m,n): m.e(f"\tcall {n}")
    def ret(s,m): m.e("\tret")
    def inc(s,m,n,up): m.e(f"\t{'inc' if up else 'dec'} [{n}]")
    def loopdown(s,m,i,l): m.e(f"\tdec [{i}]\n\tmov a,[{i}]\n\tcmp a,#255\n\tjnz {l}")
    def add2(s,m,ah,al,bh,bl): m.e(f"\tmov a,[{al}]\n\tadd a,[{bl}]\n\tmov [{al}],a\n\tmov a,[{ah}]\n\tadc a,[{bh}]\n\tmov [{ah}],a")
    def ldi(s,m,n,q): m.e(f"\tmov l,{s.q(q)}\n\tmov h,#0\n\tadd hl,#{n}\n\tmov a,[hl]")
    def sti(s,m,n,q): m.e(f"\tmov l,{s.q(q)}\n\tmov h,#0\n\tadd hl,#{n}\n\tmov [hl],a")
    # what the drawing needs: X shows the place in the picture, Y the place in a table
    def two(s,m,a,b): # a in B, b in A
        q=m.simple(a); m.ex(b)
        if q: m.e(f"\tmov b,{s.q(q)}"); return
        t=m.temp(); m.c.st(m,t); m.ex(a); m.e("\tmov b,a"); m.c.ld(m,("v",t)); m.free()
    def do_at(s,m,x): s.two(m,x.args[1],x.args[0]); m.e("\tmov l,#ROW\n\tmul l,a\n\tmov a,b\n\tmov b,#0\n\tadd hl,ba\n\tadd hl,#BUF\n\tmov x,hl")
    def do_put(s,m,x): m.ex(x.args[0]); m.e("\tmov [x],a\n\tinc x")
    def do_orp(s,m,x): m.ex(x.args[0]); m.e("\tor a,[x]\n\tmov [x],a\n\tinc x")
    def do_andp(s,m,x): m.ex(x.args[0]); m.e("\tand a,[x]\n\tmov [x],a\n\tinc x")
    def do_skip(s,m,x): v=m.val(x.args[0]); m.e(f"\tadd x,#{v&65535}")
    def do_src(s,m,x): s.two(m,x.args[1],x.args[2]); m.e(f"\tmov y,ba\n\tadd y,#{x.args[0].id}")
    def do_get(s,m,x): m.e("\tmov a,[y]\n\tinc y")
    def do_mulh(s,m,x): s.two(m,x.args[0],x.args[1]); m.e("\tmov l,b\n\tmul l,a\n\tmov a,h")
