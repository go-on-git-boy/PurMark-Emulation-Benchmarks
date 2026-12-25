# sasm.py : a small assembler for the SHARC signal processor (ADSP-21062), own work: just the commands that dsp.s uses.
# One line is one step of the processor: a multiplication, a sum and a way to or from the memory can stand in one line, with commas between them
import re,struct
COND="eq lt le ac av mv ms sv sz f0 f1 f2 f3 tf bm nl ne ge gt nac nav nmv nms nsv nsz nf0 nf1 nf2 nf3 ntf nbm always".split()
def flt(x): return struct.unpack(">I",struct.pack(">f",x))[0]
def ureg(n):
    m=re.fullmatch(r"([rfimlb])(\d+)",n)
    if m: return {"r":0,"f":0,"i":0x10,"m":0x20,"l":0x30,"b":0x40}[m[1]]+int(m[2])
    return {"px":0xDB,"px1":0xDC,"px2":0xDD,"lcntr":0x68,"mode1":0x7B}.get(n)
def dreg(n):
    m=re.fullmatch(r"[rf](\d+)",n)
    return int(m[1]) if m else None
def assemble(text,org,names):
    names={k.lower():v for k,v in names.items()}; lines=[]; at=org
    for raw in text.split("\n"):
        s=raw.split(";")[0].strip().lower()
        while (m:=re.match(r"(\w+):\s*",s)):
            if m[1] in names: raise SystemExit("twice: "+m[1])
            names[m[1]]=at; s=s[m.end():]
        if s: lines.append((at,s,raw)); at+=1
    def val(e):
        e=e.strip()
        return flt(eval(e[1:],{},names))&0xFFFFFFFF if e[0]=="!" else int(eval(e,{},names))&0xFFFFFFFF
    def compute(c):
        """number of a sum or product, None if it is something else"""
        if m:=re.fullmatch(r"comp\(([rf])(\d+),([rf])(\d+)\)",c): return ("alu",0xA if m[1]=="r" else 0x8A,0,int(m[2]),int(m[4]))
        if not (m:=re.fullmatch(r"([rf])(\d+)=(.+)",c)): return None
        n,e,fl=int(m[2]),m[3],m[1]=="f"
        if m:=re.fullmatch(r"([rf])(\d+)([+\-*])([rf])(\d+)",e):
            if m[3]=="*": assert m[1]=="f",c; return ("mul",0x30,n,int(m[2]),int(m[5]))
            return ("alu",{"r+":1,"r-":2,"f+":0x81,"f-":0x82}[m[1]+m[3]],n,int(m[2]),int(m[5]))
        if m:=re.fullmatch(r"r(\d+) (and|or|xor) r(\d+)",e): return ("alu",dict(zip(("and","or","xor"),(0x40,0x41,0x42)))[m[2]],n,int(m[1]),int(m[3]))
        if m:=re.fullmatch(r"(max|min)\(([rf])(\d+),[rf](\d+)\)",e): return ("alu",{"minr":0x61,"maxr":0x62,"minf":0xE1,"maxf":0xE2}[m[1]+m[2]],n,int(m[3]),int(m[4]))
        if m:=re.fullmatch(r"(recips|abs|pass|-|float|fix) ?([rf])(\d+)(?: by r(\d+))?",e):
            by=m[4]; op={"recips":0xC4,"abs":0xB0,"pass":0xA1 if m[2]=="f" else 0x21,"-":0xA2 if m[2]=="f" else 0x22,"float":0xDA if by else 0xCA,"fix":0xD9 if by else 0xC9}[m[1]]
            return ("alu",op,n,int(m[3]),int(by or 0))
        if m:=re.fullmatch(r"r(\d+)([+-])1",e): return ("alu",0x29 if m[2]=="+" else 0x2A,n,int(m[1]),0)
        return None
    out=[]
    for at,s,raw in lines:
        try:
            cond=31
            if m:=re.match(r"if (\w+) ",s): cond=COND.index(m[1]); s=s[m.end():]
            s=re.sub(r"\s*([=+\-*,()])\s*",r"\1",s)
            if s=="nop": out.append(0); continue
            if s=="rts": out.append(0x0A<<40|cond<<33); continue
            if m:=re.fullmatch(r"(jump|call) (\w+)",s): out.append(0x06<<40|(m[1]=="call")<<39|cond<<33|names[m[2]]); continue
            if m:=re.fullmatch(r"do (\w+) times (.+)",s):
                rel=names[m[2] if 0 else m[1]]-at&0xFFFFFF; u=ureg(m[2]); assert names[m[1]]-at>=3
                out.append(0x0D<<40|u<<32|rel if u is not None else 0x0C<<40|val(m[2])<<24|rel); continue
            if m:=re.fullmatch(r"modify\(i(\d+),(.+)\)",s): out.append(0x16<<40|int(m[1])<<32|val(m[2])); continue
            if m:=re.fullmatch(r"r(\d+)=(lshift|ashift|bset) r(\d+) ?by ?(.+)",s):
                d=val(m[4])&0xFF; out.append(0x02<<40|cond<<33|{"lshift":0,"ashift":1,"bset":0x30}[m[2]]<<16|d<<8|int(m[1])<<4|int(m[3])); continue
            parts=[]; depth=0; cur=""
            for ch in s:
                depth+=(ch=="(")-(ch==")")
                if ch=="," and not depth: parts.append(cur); cur=""
                else: cur+=ch
            parts.append(cur); comp=[]; move=None
            for p in parts:
                c=compute(p)
                if c: comp.append(c)
                else: assert move is None; move=p
            word=0
            if len(comp)==2:
                a,b=(comp if comp[0][0]=="mul" else comp[::-1]); assert a[0]=="mul" and b[0]=="alu" and b[1] in (0x81,0x82)
                assert a[3]<4 and 4<=a[4]<8 and 8<=b[3]<12 and b[4]>=12,"banks"
                word=1<<22|(0x18 if b[1]==0x81 else 0x19)<<16|a[2]<<12|b[2]<<8|a[3]<<6|(a[4]-4)<<4|(b[3]-8)<<2|(b[4]-12)
            elif comp: k,op,n,x,y=comp[0]; word=(1<<20 if k=="mul" else 0)|op<<12|n<<8|x<<4|y
            if move is None: out.append(0x01<<40|cond<<33|word); continue
            l,r=move.split("=",1); store=l.startswith("dm("); mem,reg=(l,r) if store else (r,l); u=ureg(reg)
            if mem.startswith("dm("):
                e=mem[3:-1]
                if m:=re.fullmatch(r"i(\d+),m(\d+)",e): out.append(2<<45|1<<44|int(m[1])<<41|int(m[2])<<38|cond<<33|store<<31|u<<23|word); continue
                if m:=re.fullmatch(r"(.+),i(\d+)",e):
                    d=val(m[1]); d=d-(1<<32) if d>>31 else d; assert -32<=d<32,"too far"; assert dreg(reg) is not None
                    out.append(6<<44|int(m[2])<<41|store<<39|cond<<33|(d&63)<<27|dreg(reg)<<23|word); continue
                assert not word and cond==31; out.append((0x11 if store else 0x10)<<40|u<<32|val(e)); continue
            assert not store; v=ureg(r)
            if v is not None: out.append(7<<44|v<<36|cond<<31|u<<23|word); continue
            assert not word and cond==31; out.append(0x0F<<40|u<<32|val(r))
        except SystemExit: raise
        except Exception as e: raise SystemExit(f"line: {raw.strip()}  ({type(e).__name__} {e})")
    return out,names
