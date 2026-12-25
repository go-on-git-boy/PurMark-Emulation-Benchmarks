#!/usr/bin/env python3
# cc.py : a small compiler. It reads the part of C that game.c is written in and gives Inform 6 (for the Z-machine and Glulx), C (for the check on a PC) or a tree for t3.py (TADS 3)
import re,sys
PREC=[["||"],["&&"],["==","!="],["<",">","<=",">="],["+","-"],["*","/","%"]]
class P:
    def __init__(s,src,defs,tables,drop=()):
        s.drop=drop
        src=re.sub(r"/\*.*?\*/","",src,flags=re.S); src=re.sub(r"^#.*$","",src,flags=re.M)
        s.t=re.findall(r'"[^"]*"|[A-Za-z_]\w*|0x[0-9a-f]+|\d+|&&|\|\||[=!<>]=|[-+*/%<>=!(){}\[\];,]',src); s.i=0; s.D=dict(defs)
        s.txt=[]; s.arr={k:list(v) for k,v in tables.items()}; s.zero={}; s.glob=[]; s.fun=[]; s.known={}
        while s.i<len(s.t): s.top()
    def text(s,v):
        if v not in s.known: s.known[v]=len(s.txt); s.txt+=[ord(c) for c in v]+[0]
        return s.known[v]
    def pk(s): return s.t[s.i]
    def nx(s,w=None):
        v=s.t[s.i]; assert w is None or v==w,(w,s.t[s.i-8:s.i+4]); s.i+=1; return v
    def top(s):
        s.nx("int"); n=s.nx()
        if s.pk()=="[": s.nx(); s.zero[n]=int(s.nx()); s.nx("]"); s.nx(";"); return
        if s.pk()==";": s.nx(); s.glob.append(n); return
        s.nx("("); a=[]
        while s.pk()!=")":
            if s.pk()==",": s.nx()
            s.nx("int"); a.append(s.nx())
        s.nx(); s.loc=list(a); b=s.block(); n in s.drop or s.fun.append((n,a,s.loc[len(a):],b))
    def block(s):
        s.nx("{"); o=[]
        while s.pk()!="}": o+=s.stmt()
        s.nx(); return o
    def body(s): return s.block() if s.pk()=="{" else s.stmt()
    def assign(s):
        e=s.un()
        if s.pk()=="=": s.nx(); assert e[0] in("var","idx"); return ("set",e,s.ex())
        assert e[0]=="call",e; return ("do",e)
    def stmt(s):
        k=s.pk()
        if k=="int": s.nx(); s.loc.append(s.nx()); s.nx(";"); return []
        if k=="return": s.nx(); e=s.ex(); s.nx(";"); return [("ret",e)]
        if k=="if":
            s.nx(); s.nx("("); c=s.ex(); s.nx(")"); a=s.body(); b=[]
            if s.i<len(s.t) and s.pk()=="else": s.nx(); b=s.body()
            return [("if",c,a,b)]
        if k=="while": s.nx(); s.nx("("); c=s.ex(); s.nx(")"); return [("while",c,s.body(),None)]
        if k=="for":
            s.nx(); s.nx("("); a=s.assign(); s.nx(";"); c=s.ex(); s.nx(";"); d=s.assign(); s.nx(")"); return [a,("while",c,s.body()+[d],None)]
        a=s.assign(); s.nx(";"); return [a]
    def ex(s,l=0):
        if l==len(PREC): return s.un()
        a=s.ex(l+1)
        while s.pk() in PREC[l]: o=s.nx(); a=s.fold(("op",o,a,s.ex(l+1)))
        return a
    def fold(s,e):
        _,o,a,b=e
        if a[0]=="num" and b[0]=="num":
            x,y=a[1],b[1]; q=lambda x,y:abs(x)//abs(y)*(1 if (x<0)==(y<0) else -1)
            if o in "+-*/%": return ("num",{"+":x+y,"-":x-y,"*":x*y,"/":q(x,y) if y else 0,"%":x-q(x,y)*y if y else 0}[o])
        return e
    def un(s):
        k=s.nx()
        if k=="-": e=s.un(); return ("num",-e[1]) if e[0]=="num" else ("neg",e)
        if k=="(": e=s.ex(); s.nx(")"); return e
        if k[0].isdigit(): return ("num",int(k,0))
        if k[0]=='"': return ("num",s.text(k[1:-1]))
        if s.pk()=="(":
            s.nx(); a=[]
            while s.pk()!=")":
                if s.pk()==",": s.nx()
                a.append(s.ex())
            s.nx(); return ("call",k,a)
        if s.pk()=="[": s.nx(); e=s.ex(); s.nx("]"); return ("idx",k,e)
        if k in s.D: v=s.D[k]; return ("num",s.text(v) if isinstance(v,str) else v)
        assert k in s.loc or k in s.glob,k; return ("var",k)
    def arrays(s): d=dict(s.arr); d["TXT"]=s.txt; return d
class Inform:
    def __init__(s,p): s.p=p; s.o=[]; s.go()
    def v(s,n): return "l_"+n if n in s.loc else "g_"+n
    def e(s,x):
        k=x[0]
        if k=="num": return str(x[1]) if x[1]>=0 else f"({x[1]})"
        if k=="var": return s.v(x[1])
        if k=="idx": return f"(a_{x[1]}-->({s.e(x[2])}))"
        if k=="neg": return f"(-{s.e(x[1])})"
        if k=="call": return f"f_{x[1]}({','.join(map(s.e,x[2]))})"
        o={"!=":"~="}.get(x[1],x[1]); return f"({s.e(x[2])}{o}{s.e(x[3])})"
    def st(s,b,d):
        i=" "*d
        for x in b:
            if x[0]=="set": t=s.e(x[1]); t=t[1:-1] if t[0]=="(" else t; s.o.append(f"{i}{t}={s.e(x[2])};")
            elif x[0]=="do": s.o.append(i+s.e(x[1])+";")
            elif x[0]=="ret": s.o.append(f"{i}return {s.e(x[1])};")
            elif x[0]=="while": s.o.append(f"{i}while ({s.e(x[1])}) {{"); s.st(x[2],d+1); s.o.append(i+"}")
            else:
                s.o.append(f"{i}if ({s.e(x[1])}) {{"); s.st(x[2],d+1); s.o.append(i+"}")
                if x[3]: s.o.append(i+"else {"); s.st(x[3],d+1); s.o.append(i+"}")
    def go(s):
        for n in s.p.glob: s.o.append(f"Global g_{n};")
        for n,l in s.p.zero.items(): s.o.append(f"Array a_{n} --> {l};")
        for n,a,l,b in s.p.fun: s.loc=a+l; assert len(s.loc)<16,n; s.o.append(f"[ f_{n} {' '.join('l_'+x for x in s.loc)};"); s.st(b,1); s.o.append("];")
        for n,l in s.p.arrays().items():
            s.o.append(f"Array a_{n} static -->"); s.o+=["  "+" ".join(str(v) if v>=0 else f"({v})" for v in l[i:i+24]) for i in range(0,len(l),24)]; s.o[-1]+=";"
class C(Inform): # every result is checked: it has to fit into 16 bits
    def e(s,x):
        k=x[0]
        if k=="num": return str(x[1])
        if k=="idx": return f"a_{x[1]}[in({s.e(x[2])},{x[1]!r},sizeof a_{x[1]}/sizeof(int))]".replace("'",'"')
        if k=="op": return f"ck16({s.e(x[2])}{x[1]}{s.e(x[3])})"
        return super().e(x)
    def go(s):
        for n in s.p.glob: s.o.append(f"static int g_{n};")
        for n,l in s.p.zero.items(): s.o.append(f"static int a_{n}[{l}];")
        for n,l in s.p.arrays().items(): s.o.append(f"static const int a_{n}[{len(l)}]={{{','.join(map(str,l))}}};")
        for n,a,l,b in s.p.fun: s.o.append(f"int f_{n}({','.join('int l_'+x for x in a)});")
        for n,a,l,b in s.p.fun:
            s.loc=a+l; s.o.append(f"int f_{n}({','.join('int l_'+x for x in a)}) {{"); s.o+=[f" int l_{x}=0;" for x in l]; s.st(b,1); s.o.append("}")
    def st(s,b,d):
        for x in b:
            if x[0]=="set" and x[1][0]=="idx": s.o.append(" "*d+f"{s.e(x[1])}={s.e(x[2])};")
            else: super().st([x],d)
