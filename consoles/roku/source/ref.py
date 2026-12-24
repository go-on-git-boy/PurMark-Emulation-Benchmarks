# ref.py : second way to the check number. Turns the parts of main.brs that move things into Python, line by line, and runs them without any emulator
import re,os,runpy,tempfile,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__)); s=open(H+"/main.brs").read()
class I(int): pass
def div(a,b): q=abs(a)//abs(b); return q if (a<0)==(b<0) else -q       # to zero, as BrightScript does
class L(list):
    push=list.append
    count=list.__len__
class G: pass
def expr(e):
    if e.startswith("return "): return "return "+re.sub(r"(?<![<>!=])=(?!=)","==",expr(e[7:]))
    e=re.sub(r" and (\d+)",r" & \1",e).replace("<>","!=").replace(" mod "," % ").replace("[0, 0, 0, 0]","L([0,0,0,0])").replace("[]","L()")
    while "\\" in e:          # a \ b : the left side is a name, a call or something in brackets, with what is multiplied before it
        k=e.index("\\"); i=k-1; d=0
        while i>=0:
            c=e[i]
            if c in ")]": d+=1
            elif c in "([":
                if d==0: break
                d-=1
            elif d==0 and (c in "+=<>," or (c=="-" and e[i-1]==" ")): break
            i-=1
        j=k+2; d=0
        while j<len(e) and (d or e[j].isalnum() or e[j] in "._([" ): d+=(e[j] in "([")-(e[j] in ")]"); j+=1
        e=e[:i+1]+f" div({e[i+1:k].strip()},{e[k+1:j].strip()})"+e[j:]
    return e
o=[]; t=0
for l in s.split("\n"):
    l=l.split("'")[0].rstrip() if '"' not in l else l; q=l.strip()
    if not q: continue
    m=re.match(r"(?:sub|function) (\w+)\((.*?)\)",q); P=lambda x: o.append("    "*t+x)
    if m: P(f"def {m[1]}({', '.join(a.split(' as ')[0].strip() for a in m[2].split(','))}):"); t+=1; P("pass"); continue
    if re.match(r"end (sub|function|if|for|while)",q): t-=1; continue
    m=re.match(r"for (\w+) = (.*) to (.*)",q)
    if m: P(f"for {m[1]} in range({expr(m[2])}, ({expr(m[3])})+1):"); t+=1; continue
    if q.startswith("for each"): P("for _ in ():"); t+=1; P("pass"); continue
    m=re.match(r"while (.*)",q)
    if m: P(f"while {expr(m[1])}:"); t+=1; continue
    c=lambda x: re.sub(r"(?<![<>!=])=(?!=)","==",expr(x))
    m=re.match(r"(else )?if (.*?) then$",q)
    if m:
        if m[1]: t-=1
        P(("elif " if m[1] else "if ")+c(m[2])+":"); t+=1; continue
    if q=="else": t-=1; P("else:"); t+=1; continue
    m=re.match(r"if (.*?) then (.*?)(?: else (.*))?$",q)
    if m: P(f"if {c(m[1])}: {expr(m[2]).replace('exit for','break').replace('exit while','break')}"); m[3] and P(f"else: {expr(m[3])}"); continue
    P({"exit for":"break","exit while":"break"}.get(q) or expr(q))
src="\n".join(o); want=("Rand","Add","SceneSum","FlightIn","Flight","RaceIn","Race","CrowdIn","Crowd","BattleIn","Free","Battle")
parts=re.split(r"(?m)^(?=def )",src); code="".join(p for p in parts if re.match(r"def (\w+)",p) and re.match(r"def (\w+)",p)[1] in want).replace("].toStr()","]").replace("k.toStr()","str(k)")
ns=dict(L=L,div=div,CreateObject=lambda *a:0,true=True); exec(code,ns)
T=tempfile.mkdtemp(); subprocess.run([sys.executable,H+"/gen.py",T],check=True); tb=open(T+"/source/tables.brs").read(); subprocess.run(["rm","-r",T]); A=[L(map(int,x.split(","))) for x in re.findall(r"return \[(.*?)\]",tb)]
class Any(dict): __missing__=lambda s,k:0; __getattr__=lambda s,k:0
g=G(); g.sn,g.mz=A; g.a=g.b=0; g.pic=Any()
for k,n in enumerate(("Flight","Race","Crowd","Battle")):
    g.rs=k*7919+1; g.k=k; ns[n+"In"](g)
    for st in range(630):
        g.step=st; ns[n](g)
        if st%30==29: ns["SceneSum"](g)
    print(f"{n}: {g.a:04X}{g.b:04X}")
