# (sign A0 hex is a space that the machine may not leave out)
# t3.py : writes a TADS 3 program file (.t3) straight from the tree that cc.py makes. No TADS compiler and no TADS library is in it
import struct
u2=lambda v:struct.pack('<H',v&65535); u4=lambda v:struct.pack('<I',v&0xffffffff)
IO=dict(say=0,flush=16,inputkey=5,timedelay=9,banner_create=19,banner_clear=21,banner_say=22,banner_flush=23,banner_goto=25,banner_set_text_color=26,banner_set_screen_color=27,banner_get_info=28)
GEN=dict(gettime=8)
BIN={"+":0x22,"-":0x23,"*":0x24,"/":0x2A,"%":0x2B,"==":0x40,"!=":0x41,"<":0x42,"<=":0x43,">":0x44,">=":0x45}
NOTJ={"==":0x95,"!=":0x94,"<":0x97,"<=":0x96,">":0x99,">=":0x98} # jump if the comparison is wrong
INT=lambda v:b'\x07'+struct.pack('<i',v)
class T3:
    def __init__(s,p,start):
        s.p=p; s.const=bytearray(); s.obj=[]; s.vec={}; s.lst={}
        s.glob={n:i+1 for i,n in enumerate(p.glob)}; s.vector("*",[0]*len(p.glob))
        for n,l in p.zero.items(): s.vector(n,[0]*l)
        for n,l in p.arrays().items(): s.lst[n]=s.list([INT(v) for v in l])
        s.lst["*ch"]=s.list([b'\x08'+u4(s.string(chr(c) if c>32 else "\xa0")) for c in range(127)])
        s.code=bytearray(); s.at={}; s.fix=[]
        for f in p.fun: s.function(*f)
        s.entry=len(s.code); s.code+=bytes([1,0])+u2(0)+u2(40)+u2(0)+u2(0)+b'\x58\x00'; s.fix.append((len(s.code),start)); s.code+=u4(0)+b'\x51'
        for a,n in s.fix: s.code[a:a+4]=u4(s.at[n])
    def string(s,t): o=len(s.const); t=t.encode(); s.const+=u2(len(t))+t; return o
    def list(s,v): o=len(s.const); s.const+=u2(len(v))+b''.join(v); return o
    def vector(s,n,v): s.vec[n]=len(s.obj)+1; s.obj.append(u2(len(v))+u2(len(v))+b''.join(map(INT,v)))
    def b(s,*v): s.code+=bytes(v)
    def num(s,v):
        if v in(0,1): s.b(1+v)
        elif -128<=v<128: s.b(3,v&255)
        else: s.b(4); s.code+=u4(v)
    def jump(s,op,to=None):
        s.b(op); a=len(s.code); s.code+=u2(0)
        if to is not None: s.code[a:a+2]=struct.pack('<h',to-a)
        return a
    def here(s,l):
        for a in l: s.code[a:a+2]=struct.pack('<h',len(s.code)-a)
    def box(s,n): s.b(7); s.code+=u4(s.vec[n])
    def index(s,e):
        if e[0]=="num": s.num(e[1]+1)
        else: s.e(e); s.b(0x2E)
    def e(s,x):
        k=x[0]
        if k=="num": s.num(x[1])
        elif k=="var":
            n=x[1]
            if n in s.a: s.b(0x82,s.a.index(n))
            elif n in s.l: s.b(0x80,s.l.index(n))
            else: s.box("*"); s.b(0xBC,s.glob[n])
        elif k=="idx":
            if x[1] in s.vec: s.box(x[1])
            else: s.b(6); s.code+=u4(s.lst[x[1]])
            s.index(x[2]); s.b(0xBA)
        elif k=="neg": s.e(x[1]); s.b(0x20)
        elif k=="call": s.call(x); s.special or s.b(0x8B)
        elif x[1] in("&&","||"): s.e(x[2]); a=s.jump(0x9B if x[1]=="&&" else 0x9A); s.e(x[3]); s.here([a])
        else: s.e(x[2]); s.e(x[3]); s.b(BIN[x[1]])
    def call(s,x):
        n,a=x[1:]; s.special=1
        if n=="lit": # a word in the program text as a real word of the machine
            o=a[0][1]; t=s.p.txt[o:s.p.txt.index(0,o)]; s.b(5); s.code+=u4(s.string("".join(map(chr,t)))); return
        if n=="nil": s.b(8); return
        if n=="ch": s.b(6); s.code+=u4(s.lst["*ch"]); s.index(a[0]); s.b(0xBA); s.special=1; return
        if n=="gen_get": s.e(a[0]); s.e(a[1]); s.b(0xBA); s.special=1; return
        for v in reversed(a): s.e(v)
        if n.startswith("io_"): s.b(0xB2,len(a),IO[n[3:]])
        elif n.startswith("gen_"): s.b(0xB1,len(a),GEN[n[4:]])
        else: s.b(0x58,len(a)); s.fix.append((len(s.code),n)); s.code+=u4(0)
        s.special=0
    def false(s,c): # jumps that are taken when c is wrong
        if c[0]=="op" and c[1]=="&&": return s.false(c[2])+s.false(c[3])
        if c[0]=="op" and c[1] in NOTJ: s.e(c[2]); s.e(c[3]); return [s.jump(NOTJ[c[1]])]
        s.e(c); return [s.jump(0x93)]
    def st(s,b):
        for x in b:
            k=x[0]
            if k=="set":
                s.e(x[2]); t=x[1]
                if t[0]=="idx": s.box(t[1]); s.index(t[2]); s.b(0xE4,0x89)
                elif t[1] in s.a: s.b(0xE2,s.a.index(t[1]))
                elif t[1] in s.l: s.b(0xE0,s.l.index(t[1]))
                else: s.box("*"); s.num(s.glob[t[1]]); s.b(0xE4,0x89)
            elif k=="do": s.call(x[1]); s.special and s.b(0x89)
            elif k=="ret": s.e(x[1]); s.b(0x50)
            elif k=="while": o=len(s.code); f=s.false(x[1]); s.st(x[2]); s.jump(0x91,o); s.here(f)
            else:
                f=s.false(x[1]); s.st(x[2])
                if x[3]: g=s.jump(0x91); s.here(f); s.st(x[3]); s.here([g])
                else: s.here(f)
    def function(s,n,a,l,b): s.at[n]=len(s.code); s.a,s.l=a,l; s.b(len(a),0); s.code+=u2(len(l))+u2(len(l)+60)+u2(0)+u2(0); s.st(b); s.b(0x51)
    def image(s,res=()):
        o=b'T3-image\r\n\x1a'+u2(1)+bytes(32)+b'Fri Dec 25 00:00:00 2026'; blk=lambda t,d:t+u4(len(d))+u2(1)+d
        o+=blk(b'ENTP',u4(s.entry)+u2(10)+u2(10)+u2(10)+u2(2)+u2(6)+u2(2)+u2(4))
        f=[b"tads-gen/030000",b"tads-io/030007"]; o+=blk(b'FNSD',u2(len(f))+b''.join(bytes([len(x)])+x for x in f))
        m=[b"root-object/030000",b"vector/030000",b"list/030000",b"string/030000"]; o+=blk(b'MCLD',u2(len(m))+b''.join(u2(2+1+len(x)+4)+bytes([len(x)])+x+u2(0)+u2(2) for x in m))
        for i,d in ((1,s.code),(2,s.const)):
            n=1<<max(12,len(d).bit_length()); o+=blk(b'CPDF',u2(i)+u4(1)+u4(n))+blk(b'CPPG',u2(i)+u4(0)+b'\0'+bytes(d))
        o+=blk(b'OBJS',u2(len(s.obj))+u2(1)+u2(1)+b''.join(u4(i+1)+u4(len(d))+d for i,d in enumerate(s.obj)))
        if res: # tunes: name, contents
            pos=2+sum(9+len(n) for n,_ in res); h=u2(len(res))
            for n,d in res: h+=u4(pos)+u4(len(d))+bytes([len(n)])+bytes(c^255 for c in n.encode()); pos+=len(d)
            o+=blk(b'MRES',h+b''.join(d for _,d in res))
        return o+blk(b'EOF ',b'')
