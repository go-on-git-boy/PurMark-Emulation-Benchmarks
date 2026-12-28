# progs.py > progs.h : the graphics chip's two little programs (one for points, one for dots), written here in its own steps and turned into its numbers
import re,struct
VEC=dict(MOV=1,MUL=2,ADD=3,MAD=4,DP3=5,DPH=6,DP4=7,MIN=9,MAX=10,SLT=11,SGE=12,FRC=14); SCA=dict(RCP=2,RSQ=4)
FOP=dict(MOV=1,MUL=2,ADD=3,MAD=4,DP3=5,DP4=6,MIN=8,MAX=9,TEX=0x17,RCP=0x1A,RSQ=0x1B,POW=0x26,DIV=0x3A,DIVSQ=0x3B)
FIN=dict(pos=0,col0=1,col1=2,fog=3,**{f'tex{i}':4+i for i in range(10)}); C='xyzw'
def swz(s):
    s=s or 'xyzw'; s=s+s[-1]*(4-len(s)); return [C.index(c) for c in s]
def parse(line):
    line=line.split(';')[0].strip()
    if not line: return None
    op,rest=line.split(None,1); a=[x.strip() for x in re.split(r',(?![^{]*})',rest)]; r=[]
    for x in a:
        neg=x[0]=='-'; x=x[neg:]
        if x[0]=='{': r.append((neg,'k',[float(v) for v in x[1:-1].split(',')],[0,1,2,3],None)); continue
        n,_,s=x.partition('.'); m=re.match(r'([a-z]+?)(\d+)$',n); r.append((neg,n if n in FIN and op[0]!='#' else m[1] if m else n,int(m[2]) if m else 0,swz(s),s))
    return op,r
def mask(s): return [c in (s or C) for c in C]
def vertex(text):
    out=[]; L=[p for p in map(parse,text.split('\n')) if p]
    for i,(op,r) in enumerate(L):
        d,src=r[0],r[1:]; NONE=2|3<<8|2<<10|1<<12; f=[NONE]*3; inp=con=0
        slot={'ADD':[0,2],'RCP':[2],'RSQ':[2]}.get(op,[0,1,2])
        for k,(neg,t,n,s,_) in zip(slot,src):
            v=s[3]<<8|s[2]<<10|s[1]<<12|s[0]<<14|neg<<16
            if t=='r': v|=1|n<<2
            elif t=='v': v|=2; assert inp in (0,n); inp=n
            elif t=='c': v|=3; assert con in (0,n),(op,con,n); con=n
            f[k]=v
        sca=op in SCA; res=d[1]=='o'; m=mask(d[4]); mv=sum(b<<(3-j) for j,b in enumerate(m))
        w0=0x6C|7<<10|(0x3f if sca or res else d[2])<<15|(not sca and res)<<30
        w1=f[0]>>9|inp<<8|con<<12|(0 if sca else VEC[op])<<22|(SCA[op] if sca else 0)<<27
        w2=f[2]>>11|f[1]<<6|(f[0]&511)<<23
        w3=(i==len(L)-1)|(d[2] if res else 31)<<2|(d[2] if sca and not res else 0x3f)<<7|mv<<(17 if sca else 13)|(f[2]&2047)<<21
        out+=[w0,w1,w2,w3]
    return out
def turn(v): return (v>>16|v<<16)&0xFFFFFFFF
def fragment(text):
    out=[]; L=[p for p in map(parse,text.split('\n')) if p]; top=0
    for i,(op,r) in enumerate(L):
        op,_,sat=op.partition('_'); d,src=r[0],r[1:]; tex=0; at=0; k=None; f=[0x1C800<<0]*3
        f=[3<<15|2<<13|1<<11]*3
        if op=='TEX': tex=src.pop()[2]
        for j,(neg,t,n,s,_) in enumerate(src):
            v=s[0]<<9|s[1]<<11|s[2]<<13|s[3]<<15|neg<<17
            if t=='r': v|=n<<2
            elif t=='k': v|=2; k=n
            else: v|=1; assert at in (0,FIN[t]); at=FIN[t]
            f[j]=v
        m=mask(d[4]); top=max(top,d[2]+1); o=FOP[op]
        w=(i==len(L)-1)|d[2]<<1|sum(b<<(9+j) for j,b in enumerate(m))|at<<13|tex<<17|(o&63)<<24|(sat=='sat')<<31
        f[0]|=7<<18|1<<23|2<<25|3<<27
        out+=[turn(w),turn(f[0]),turn(f[1]|(o>>6)<<31),turn(f[2])]
        if k: out+=[turn(struct.unpack('>I',struct.pack('>f',x))[0]) for x in (k*4)[:4]]
    return out,max(top,2)
# c0: 1/320, -1/240, -1, 1    c1: 1/128, a smallest 1/depth    c2: haze (no haze: 1, 0)    c3: color of the haze
# The points arrive already turned and lit, on a screen of 640 by 480 with 1/depth; here they only get their real depth back, so that pictures on them lie right
points_v="""
MUL r0.xy, v0, c0
ADD r0.xy, r0, c0.zwzw
MAX r0.z, v0.z, c1.y
RCP r1.w, r0.z
MUL o0.xy, r0, r1.w
MOV o0.z, c1.x
MOV o0.w, r1.w
MOV o1, v2
MOV o7.xy, v1
MAD r2.x, r1.w, -c2.y, c2.x
MOV o8.x, r2.x
MOV o9, c3
"""
points_f="""
TEX r1, tex0, t0
MUL r1, r1, col0
MOV_sat r2.x, tex1.x
ADD r3.xyz, r1, -tex2
MAD r0.xyz, r3, r2.x, tex2
MOV r0.w, r1.w
"""
print('/* made by progs.py */')
def show(n,v): print(f'static const U32 {n}[]={{'+','.join(hex(x) for x in v)+'};')
show('pointvp',vertex(points_v)); v,t=fragment(points_f); show('pointfp',v); print(f'enum {{ pointregs={t} }};')
