# gen11.py : turns the steps of c16.py into code for the PDP-11 without extra arithmetic. The accumulator is R0
def gen(code):
    o=[]; e=lambda op,a="": o.append(f"\t{op}\t{a}".rstrip())
    N=lambda x: "v."+x[0]+(f"+{x[1]}" if x[1] else "")
    def src(k,x,r="R1"):        # a second number as operand, bytes over a register
        if k=="i": return f"#{x}"
        if k=="a": return "#"+N(x)
        if k=="w": return "@#"+N(x)
        if k=="b": e("CLR",r); e("BISB",f"@#{N(x)},{r}"); return r
        e("MOVB",f"@#{N(x)},{r}"); return r
    def ldi(k):
        if k=="w": e("MOV","(R0),R0")
        elif k=="c": e("MOVB","(R0),R0")
        else: e("MOVB","(R0),R0"); e("BIC","#0xFF00,R0")
    n=0; i=0
    while i<len(code):
        x=code[i]; p=x[0]; i+=1; nx=code[i][0] if i<len(code) else ""
        if p=="func": o.append("\tEVEN"); o.append("f."+x[1]+":")
        elif p=="label": o.append(x[1]+":")
        elif p=="ld":
            if x[1]=="i" and x[2]==0: e("CLR","R0")
            elif x[1] in "bc": src(x[1],x[2],"R0")
            else: e("MOV",src(x[1],x[2])+",R0")
        elif p=="ldi": ldi(x[1])
        elif p=="ldt": e("MOV","(SP),R0"); ldi(x[1])
        elif p=="st": e("MOV" if x[1]=="w" else "MOVB","R0,@#"+N(x[2]))
        elif p=="sti": e("MOV","(SP)+,R1"); e("MOV" if x[1]=="w" else "MOVB","R0,(R1)")
        elif p=="push": e("MOV","R0,-(SP)")
        elif p=="inc":
            k,v,z=x[1:]; b="" if k=="w" else "B"
            if abs(z)==1: e(("INC" if z>0 else "DEC")+b,"@#"+N(v))
            else: assert k=="w"; e("ADD",f"#{z&0xFFFF},@#{N(v)}")
        elif p=="neg": e("NEG","R0")
        elif p=="sext": e("MOVB","R0,R0")
        elif p=="jmp": e("JMPS",x[1])
        elif p in("jz","jnz"): e("TST","R0"); e("JEQ" if p=="jz" else "JNE",x[1])
        elif p=="call": e("JSR","PC,@#f."+x[1])
        elif p=="ret": e("RTS","PC")
        else:
            k=x[1]; v=x[2] if len(x)>2 else None
            if p in("shl","shru","shrs") and k=="i" and v<=15:
                if v>=8: 
                    if p=="shl": e("CLRB","R0"); e("SWAB","R0") if 0 else (o.pop(),e("SWAB","R0"),e("CLRB","R0"))
                    elif p=="shru": e("CLRB","R0"); e("SWAB","R0")
                    else: e("SWAB","R0"); e("MOVB","R0,R0")
                    v-=8
                for j in range(v):
                    if p=="shl": e("ASL","R0")
                    elif p=="shrs": e("ASR","R0")
                    elif j==0: e("CLC"); e("ROR","R0")
                    else: e("ASR","R0")
                continue
            if k=="s":
                if p in("add","mul","and","or","xor","eq","ne"): s="(SP)+"
                else: e("MOV","R0,R1"); e("MOV","(SP)+,R0"); s="R1"
            elif p=="and" and k=="i": e("BIC",f"#{~v&0xFFFF},R0"); continue
            else: s=src(k,v)
            if p in("add","sub","or"): e({"add":"ADD","sub":"SUB","or":"BIS"}[p],s+",R0")
            elif p=="and":
                if s!="R1": e("MOV",s+",R1")
                e("COM","R1"); e("BIC","R1,R0")
            elif p=="xor":
                if s!="R1": e("MOV",s+",R1")
                e("XOR","R1,R0")
            elif p in("mul","divu","divs","modu","mods","shl","shru","shrs"):
                if s!="R1": e("MOV",s+",R1")
                e("JSR","PC,@#h."+p)
            else:
                e("CMP","R0,"+s); j={"eq":"EQ","ne":"NE","lts":"LT","les":"LE","gts":"GT","ges":"GE","ltu":"LO","leu":"LOS","gtu":"HI","geu":"HIS"}[p]
                assert nx in("jz","jnz"); y=code[i][1]; i+=1; inv=dict(EQ="NE",NE="EQ",LT="GE",GE="LT",LE="GT",GT="LE",LO="HIS",HIS="LO",LOS="HI",HI="LOS")
                e("J"+(j if nx=="jnz" else inv[j]),y)
    return "\n".join(o)
