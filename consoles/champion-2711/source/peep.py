# peep.py : shortens what mini.py makes: values that are still in r0, places that are still in r1
import re
def ops(l):
    t=l.split(";")[0].strip().split(None,1); return (t[0],[a.strip() for a in t[1].split(",")] if len(t)>1 else []) if t else ("",[])
def peep(text):
    L=[l for l in text.split("\n") if l.strip()]; out=[]; r0=None; r1=None; i=0
    while i<len(L):
        l=L[i]; m=re.match(r"^\s*([@\w]+):(.*)$",l)
        if m: r0=r1=None; out.append(l); i+=1; continue
        o,a=ops(l); n,b=ops(L[i+1]) if i+1<len(L) else ("",[])
        if o=="mvi" and a[1]=="r1" and n=="addi" and b[1]=="r1" and b[0][0]=="#":       # r1 = base + variable
            want=(a[0],b[0][1:])
            if r1 and r1[0]==want[0]:
                if r1!=want: out.append(f"\taddi #{want[1]}-{r1[1]},r1")
            elif r0==a[0]: out+=["\tmovr r0,r1",L[i+1]]
            else: out+=[l,L[i+1]]
            r1=want; i+=2; continue
        if o=="mvi" and a[1]=="r0" and r0==a[0]: i+=1; continue
        out.append(l); i+=1
        if o=="mvi" and a[1]=="r0": r0=a[0]
        elif o=="mvo" and a[0]=="r0":
            r0=None if ";" in l else a[1]
            if r1 and r1[0]==a[1]: r1=None
        elif o=="mvo@": 
            if r0 and "+" in r0: r0=None
        elif o in("tstr","cmpi","cmp","cmpr") or o[0]=="b" and o!="b": pass
        elif o in("jsr","j","b"): r0=r1=None
        else:
            if a and a[-1]=="r0" or o in("sll","slr","sar","swap") and a[0]=="r0": r0=None
            if a and a[-1]=="r1" or a and a[0]=="r1" and o not in("mvi@","mvo@","addr","andr"): r1=None
    return "\n".join(out)+"\n"
# two much used values stay in registers that nothing else needs
def regs(text,R):
    out=[]; L=text.split("\n"); i=0
    while i<len(L):
        l=L[i]; o,a=ops(l)
        k=[x[0:1] and ops(L[i+j])[0] for j,x in enumerate(L[i:i+4])] if i+4<=len(L) else []
        if o=="mvi" and a[0] in R:
            r=R[a[0]]
            if k[1:3]==["decr","mvo"] or k[1:3]==["incr","mvo"]:
                if ops(L[i+2])[1]==["r0",a[0]]: 
                    out.append(f"\t{k[1]} {r}"); i+=3
                    if ops(L[i])[0]!="bpl" and not L[i].rstrip().endswith(":"): out.append(f"\tmovr {r},r0")
                    continue
            out.append(f"\tmovr {r},{a[1]}")
        elif o=="mvo" and a[1] in R:
            if ";" in l: out.append("\tandi #255,r0")
            out.append(f"\tmovr {a[0]},{R[a[1]]}")
        elif o in("add","sub","cmp","and","xor") and a[0] in R: out.append(f"\t{o}r {R[a[0]]},{a[1]}")
        else: out.append(l)
        i+=1
    return "\n".join(out)
def last(text): return text.replace("\tmovr r2,r0\n\tmvo@ r0,r1\n","\tmvo@ r2,r1\n")
