# noix.py in.asm > out.asm : the ZX81 needs ix and iy for its picture. SDCC finds a function's values on the stack with ix; this does it with hl and a place in memory for each function
import re,sys
L=open(sys.argv[1]).read().split("\n"); data=[]; area=None; S=[]
for i,l in enumerate(L):
    m=re.match(r"\s*\.area\s+(\w+)",l)
    if m: area=m.group(1)
    if area=="_CODE" and re.match(r"_\w+::?$",l): S.append(i)
S.append(len(L)); out=L[:S[0]]
bare=lambda l:re.sub(r"\s+"," ",re.sub(r";.*","",l).strip())
for a,b in zip(S,S[1:]):
    F=[]; name=L[a].rstrip(":")
    for l in L[a:b]: F+=["\tpush\tix","\tld\tix,#0","\tadd\tix,sp"] if bare(l)=="call ___sdcc_enter_ix" else [l]
    if not any("ix" in bare(l) for l in F): out+=F; continue
    data.append(f"f{name}:\t.ds 2")
    for l in F:
        c=bare(l)
        if "iy" in c: sys.exit("noix: "+name+": "+c)
        if c=="push ix": out.append("\tpush\taf")
        elif c=="ld ix,#0": pass
        elif c=="add ix,sp": out.append(f"\tld\t(f{name}),sp")
        elif re.match(r"ld sp, ?ix$",c): out.append(f"\tld\tsp,(f{name})")
        elif c=="pop ix": out+=["\tinc\tsp","\tinc\tsp"]
        elif "(ix)" in c:
            n=int(re.search(r"(-?\d+) \(ix\)",c).group(1)); g=re.sub(r"-?\d+ \(ix\)","(hl)",c); w=["\tpush\thl",f"\tld\thl,(f{name})"]+["\tinc\thl" if n>0 else "\tdec\thl"]*abs(n)
            if re.match(r"ld [hl], ?\(hl\)$",g): out+=["\tpush\taf"]+w+["\tld\ta,(hl)","\tpop\thl",f"\tld\t{g[3]},a","\tpop\taf"]
            elif re.match(r"ld \(hl\), ?[hl]$",g): out+=["\tpush\taf",f"\tld\ta,{g[-1]}"]+w+["\tld\t(hl),a","\tpop\thl","\tpop\taf"]
            else: out+=w+["\t"+g,"\tpop\thl"]
        elif "ix" in c: sys.exit("noix: "+name+": "+c)
        else: out.append(l)
print("\t.area _DATA\n"+"\n".join(data)+"\n"+re.sub(r"\bjr\b","jp","\n".join(out)))
