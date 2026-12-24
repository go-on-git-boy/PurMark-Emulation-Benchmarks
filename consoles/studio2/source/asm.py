# asm.py: a small assembler for several processors. Every processor gives a function enc(op, args, pc, ev, long) that returns the values of one line.
# Lines: "label: op a,b ; remark", "name = value", org, db, dw, ds, align. Runs over the text until no place moves any more.
import re
class Err(Exception): pass
def split(s):
    o=[];d=0;c="";q=False
    for ch in s:
        if ch=="'": q=not q
        if not q:
            if ch in "([": d+=1
            if ch in ")]": d-=1
            if ch=="," and d==0: o.append(c.strip()); c=""; continue
        c+=ch
    if c.strip() or o: o.append(c.strip())
    return o
def tidy(e): # $12 and %101 and 'A'
    e=re.sub(r"\$([0-9A-Fa-f]+)",r"0x\1",e); e=re.sub(r"(?<![\w)])%([01]+)",r"0b\1",e); return re.sub(r"'(.)'",lambda m:str(ord(m.group(1))),e)
def assemble(text,enc,unit=8,big=True,syms=None):
    lines=[]
    for n,l in enumerate(text.split("\n")):
        r=re.sub(r";(?=(?:[^']*'[^']*')*[^']*$).*","",l).rstrip()
        if not r.strip(): continue
        m=re.match(r"^\s*([A-Za-z_@.][\w@.]*)\s*=\s*(.+)$",r)
        if m: lines.append((n,l,None,"=",[m.group(1),m.group(2)])); continue
        lab=None; m=re.match(r"^\s*([A-Za-z_@.][\w@.]*):(.*)$",r)
        if m: lab=m.group(1); r=m.group(2)
        p=r.strip().split(None,1); lines.append((n,l,lab,p[0].lower() if p else None,split(p[1]) if len(p)>1 else []))
    S=dict(syms or {}); long=set(); base=dict(__builtins__={},lo=lambda v:v&255,hi=lambda v:(v>>8)&255,min=min,max=max)
    for run in range(40):
        pc=0; new=dict(syms or {}); out={}; bad=[]; missing=False; scope=""
        for i,(n,l,lab,op,args) in enumerate(lines):
            def ev(e):
                nonlocal missing
                e=tidy(e).replace("@",scope+"__"); 
                try: return int(eval(e,base,Env))
                except NameError as x: missing=str(x)+" in "+l; return pc
            class E2(dict):
                def __missing__(s,k): 
                    if k=="here": return pc
                    raise KeyError(k)
            Env=E2(S)
            if lab:
                if lab.startswith("@"): lab=scope+"__"+lab[1:]
                else: scope=lab
                new[lab]=pc
            if op is None: continue
            if op=="=": new[args[0]]=ev(args[1]); S[args[0]]=new[args[0]]; continue
            if op=="org": pc=ev(args[0]); continue
            if op=="ds": pc+=ev(args[0]); continue
            if op=="align":
                a=ev(args[0]); pc=(pc+a-1)//a*a; continue
            if op=="room": # room n: the next n bytes must lie in one page
                a=ev(args[0]); pc=pc if pc%256+a<=256 else (pc+255)//256*256; continue
            if op=="db" or (op=="dw" and unit>8): v=[ev(a) for a in args]
            elif op=="dw": v=sum(([x>>8&255,x&255] if big else [x&255,x>>8&255] for x in map(ev,args)),[])
            else:
                try: v=enc(op,args,pc,ev,i in long)
                except Err as x:
                    if str(x)=="long" and i not in long: long.add(i); v=enc(op,args,pc,ev,True)
                    elif S: bad.append(f"{x}: {l.strip()} (line {n+1})"); v=[0]
                    else: v=[0,0]
            for x in v:
                if pc in out: bad.append(f"twice at {pc:x}: {l}")
                out[pc]=x&((1<<unit)-1); pc+=1
        if new==S and not missing: break
        dif=[(k,S.get(k),new[k]) for k in new if S.get(k)!=new[k]]; S=new
    else: raise SystemExit("assembler: does not settle "+str(missing)+str(dif[:9]))
    if missing: raise SystemExit("assembler: "+missing)
    if bad: raise SystemExit("assembler:\n"+"\n".join(bad[:20]))
    return out,S
def image(out,a,b,fill=0xFF): return bytes(out.get(i,fill)&255 for i in range(a,b))
