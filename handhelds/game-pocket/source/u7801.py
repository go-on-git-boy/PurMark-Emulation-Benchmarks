# u7801.py: NEC's uPD7801 (and uPD78C06) for asm.py and mini.py. Conditions leave out the next order ("skip") instead of jumping.
# Variables lie in the 128 bytes inside the processor (page V), arrays and tables must not cross a page of 256 bytes.
from asm import Err
RR={n:i for i,n in enumerate(("v","a","b","c","d","e","h","l"))}; PP={"sp":0,"bc":1,"de":2,"hl":3}
ALUI=dict(ani=0x07,xri=0x16,ori=0x17,adinc=0x26,gti=0x27,suinb=0x36,lti=0x37,adi=0x46,oni=0x47,aci=0x56,offi=0x57,sui=0x66,nei=0x67,sbi=0x76,eqi=0x77)
W74=dict(anaw=0x88,xraw=0x90,oraw=0x98,addncw=0xA0,gtaw=0xA8,subnbw=0xB0,ltaw=0xB8,addw=0xC0,onaw=0xC8,adcw=0xD0,offaw=0xD8,subw=0xE0,neaw=0xE8,sbbw=0xF0,eqaw=0xF8)
WI=dict(aniw=0x05,oriw=0x15,gtiw=0x25,ltiw=0x35,oniw=0x45,offiw=0x55,neiw=0x65,mviw=0x71,eqiw=0x75)
ONE=dict(nop=0,ret=8,ex=0x10,exx=0x11,rets=0x18,block=0x31,jb=0x73,reti=0x62,table=0x21,stm=0x19)
TWO=dict(sll=0x34,slr=0x35,rll=0x30,rlr=0x31,ei=0x20,di=0x24,clc=0x2A,stc=0x2B,skncy=0x1A,skcy=0x0A,skz=0x0C,sknz=0x1C,rld=0x38,rrd=0x39,skitf2=0x03,sknitf2=0x13,skitft=0x01,skitf1=0x02)
IO=dict(pa=0,pb=1,pc=2,mk=3,mb=4,mc=5,tm0=6,tm1=7,s=8,tmm=9)
def enc(op,a,pc,ev,long):
    a=[x.strip() for x in a]; l=[x.lower() for x in a]; w=lambda s:(lambda v:[v&255,v>>8&255])(ev(s)); b=lambda s:ev(s)&255
    if op in ONE: return [ONE[op]]
    if op in TWO: return [0x48,TWO[op]+(2 if l==['c'] else 0)]
    if op in ALUI: 
        if l[0]=="a": return [ALUI[op],b(a[1])]
        return [0x64,{"ani":8,"xri":0x10,"ori":0x18,"adinc":0x20,"gti":0x28,"suinb":0x30,"lti":0x38,"adi":0x40,"oni":0x48,"aci":0x50,"offi":0x58,"sui":0x60,"nei":0x68,"sbi":0x70,"eqi":0x78}[op]+(RR[l[0]] if l[0] in RR else 0x80+IO[l[0]]),b(a[1])]
    if op in W74: return [0x74,W74[op],b(a[0])]
    if op in WI: return [WI[op],b(a[0]),b(a[1])]
    if op in("ldaw","staw","inrw","dcrw"): return [dict(ldaw=0x28,staw=0x38,inrw=0x20,dcrw=0x30)[op],b(a[0])]
    if op in("inr","dcr"): return [(0x41 if op=="inr" else 0x51)+"abc".index(l[0])]
    if op in("inx","dcx"): return [(2 if op=="inx" else 3)|PP[l[0]]<<4]
    if op=="lxi": return [4|PP[l[0]]<<4]+w(a[1])
    if op=="mvi": return [0x68+RR[l[0]],b(a[1])]
    if op=="mvix": return [0x48+PP[l[0]],b(a[1])]
    if op in("ldax","stax"): return [(0x28 if op=="ldax" else 0x38)+{"bc":1,"de":2,"hl":3,"de+":4,"hl+":5,"de-":6,"hl-":7}[l[0]]]
    if op=="mov":
        if l[0]=="a" and l[1] in RR and RR[l[1]]>1: return [0x08+RR[l[1]]]
        if l[1]=="a" and l[0] in RR and RR[l[0]]>1: return [0x18+RR[l[0]]]
        if l[0]=="a" and l[1] in IO: return [0x4C,0xC0+IO[l[1]]]
        if l[1]=="a" and l[0] in IO: return [0x4D,0xC0+IO[l[0]]]
        if l[0] in RR: return [0x70,0x68+RR[l[0]]]+w(a[1])
        return [0x70,0x78+RR[l[1]]]+w(a[0])
    if op in("lhld","ldedd","lbcd","lspd"): return [0x70,dict(lspd=0x0F,lbcd=0x1F,ldedd=0x2F,lhld=0x3F)[op]]+w(a[0])
    if op in("shld","sded","sbcd","sspd"): return [0x70,dict(sspd=0x0E,sbcd=0x1E,sded=0x2E,shld=0x3E)[op]]+w(a[0])
    if op in("push","pop"): return [0x48,(0x0E if op=="push" else 0x0F)|dict(va=0,bc=1,de=2,hl=3)[l[0]]<<4]
    for n,c in dict(ana=8,xra=0x10,ora=0x18,addnc=0x20,gta=0x28,subnb=0x30,lta=0x38,add=0x40,ona=0x48,adc=0x50,offa=0x58,sub=0x60,nea=0x68,sbb=0x70,eqa=0x78).items():
        if op==n: return [0x60,(0x80|c|RR[l[1]]) if l[0]=="a" else c|RR[l[0]]]
        if op==n+"x": return [0x70,0x80|c|{"bc":1,"de":2,"hl":3,"de+":4,"hl+":5,"de-":6,"hl-":7}[l[0]]]
    if op=="call": return [0x44]+w(a[0])
    if op=="jmp": # as short as it can be; "long" grows twice: the assembler knows only one step, so 1 byte or 3
        d=ev(a[0])-(pc+1)
        if not long:
            if -32<=d<32: return [0xC0|d&63]
            raise Err("long")
        return [0x54]+w(a[0])
    if op=="jre":
        d=ev(a[0])-(pc+2)
        if not long:
            if -256<=d<256: return [0x4F if d<0 else 0x4E,d&255]
            raise Err("long")
        return [0x54]+w(a[0])
    raise Err("unknown "+op+" "+str(a))
class Cpu:
    extern={}; W74={"+":"addw","-":"subw","&":"anaw","|":"oraw","^":"xraw"}; I={"+":"adi","-":"sui","&":"ani","|":"ori","^":"xri"}
    def __init__(s,far=()): s.far=set(far) # variables outside of page V
    def w(s,v): return v.split("+")[0] not in s.far
    def ld(s,m,q):
        if q[0]=="#": m.e(f"\tmvi a,{q[1]}")
        elif s.w(q[1]): m.e(f"\tldaw {q[1]}")
        else: m.e(f"\tmov a,{q[1]}")
    def st(s,m,v): m.e(f"\tstaw {v}" if s.w(v) else f"\tmov {v},a")
    def al(s,m,o,q): # o: name of the order with a variable
        if s.w(q[1]): m.e(f"\t{o} {q[1]}")
        else: m.e(f"\tlxi hl,{q[1]}\n\t{o[:-1]}x hl")
    def op(s,m,o,q):
        if q[0]=="#": m.e(f"\t{s.I[o]} a,{q[1]}")
        else: s.al(m,s.W74[o],q)
    def neg(s,m): m.e("\txri a,255\n\tadi a,1")
    def shift(s,m,k):
        for _ in range(abs(k)): m.e("\tsll a" if k>0 else "\tslr a")
    def asr(s,m,k):
        for _ in range(k): m.e("\tadi a,128\n\trlr a\n\tsui a,64" if 0 else "\tmov b,a\n\trll a\n\tmov a,b\n\trlr a")
    def lda(s,m,n): m.e(f"\tadi a,lo({n})\n\tmov l,a\n\tmvi h,hi({n})\n\tldax hl")
    ldt=lda
    def ldi(s,m,n,q): s.ld(m,q); s.lda(m,n)
    def sti(s,m,n,q): m.e("\tmov c,a"); s.ld(m,q); m.e(f"\tadi a,lo({n})\n\tmov l,a\n\tmvi h,hi({n})\n\tmov a,c\n\tstax hl")
    def sta(s,m,n,k): m.e(f"\tadi a,lo({n})\n\tmov l,a\n\tmvi h,hi({n})"); s.ld(m,("v",k)); m.e("\tstax hl")
    def br(s,m,k,q,l):
        if q[0]=="#":
            n=q[1]
            if k in("eq","ne"): m.e(f"\t{'nei' if k=='eq' else 'eqi'} a,{n}")
            elif n==0:
                if k=="ge": s.jmp(m,l)
                return
            else: m.e(f"\tgti a,{n-1}" if k=="lt" else f"\tlti a,{n}")
        else: s.al(m,dict(eq="neaw",ne="eqaw",lt="subnbw",ge="ltaw")[k],q)
        s.jmp(m,l)
    def brn(s,m,w,l): m.e(f"\t{'offi' if w else 'oni'} a,128"); s.jmp(m,l)
    def jmp(s,m,l): m.e(f"\tjmp {l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n): m.e(f"{n}:")
    def call(s,m,n): m.e(f"\tcall {n}")
    def ret(s,m): m.e("\tret")
    def inc(s,m,n,up):
        if s.w(n): m.e(f"\t{'inrw' if up else 'dcrw'} {n}\n\tnop")
        else: s.ld(m,("v",n)); m.e(f"\t{'adi' if up else 'sui'} a,1"); s.st(m,n)
    def loopdown(s,m,i,l): m.e(f"\tdcrw {i}\n\tjmp {l}")
    def add2(s,m,ah,al,bh,bl): m.e(f"\tldaw {al}\n\taddw {bl}\n\tstaw {al}\n\tldaw {ah}\n\tadcw {bh}\n\tstaw {ah}")
def tidy(text): # takes out loading what was just stored
    o=[]
    for l in text.split("\n"):
        p=o[-1] if o else ""
        if l.startswith("\tldaw ") and p=="\tstaw"+l[5:]: continue
        if l=="\tnop" and p.startswith(("\tinrw","\tdcrw")): o.append(l); continue
        o.append(l)
    # a jump over one order becomes nothing special; dead jumps to the next line go
    q=[]
    for i,l in enumerate(o):
        if l.startswith("\tjmp ") and i+1<len(o) and o[i+1]==l[5:]+":" and not (q and q[-1].split()[:1] and q[-1].split()[0] in SKIPS): continue
        q.append(l)
    return "\n".join(q)
SKIPS={"nei","eqi","gti","lti","neaw","eqaw","subnbw","ltaw","offi","oni","dcrw","inrw","neax","eqax","subnbx","ltax","neiw","eqiw"}
