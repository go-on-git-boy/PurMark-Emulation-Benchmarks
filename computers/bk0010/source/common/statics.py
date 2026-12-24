# statics.py game.c > out.c : for small processors, gives every local variable of the functions a fixed place (nothing here calls itself)
import re,sys
s=open(sys.argv[1]).read(); o=[]; i=0; depth=0; T=re.compile(r"(const u8\*|const s8\*|char|u8|s8|u16|s16|u32|s32|pos)\s*(?=[\*a-z_])")
def split(t):
    r=[]; d=0; c=""
    for k in t:
        if k in "([{": d+=1
        if k in ")]}": d-=1
        if k=="," and d==0: r.append(c); c=""
        else: c+=k
    return r+[c]
prev=";"; comment=False
while i<len(s):
    c=s[i]
    if s.startswith("/*",i): j=s.index("*/",i)+2; o.append(s[i:j]); i=j; continue
    if c=="#" and (i==0 or s[i-1]=="\n"):
        j=s.index("\n",i)+1; o.append(s[i:j]); i=j; continue
    if c in "\"'":
        j=i+1
        while s[j]!=c: j+=2 if s[j]=="\\" else 1
        o.append(s[i:j+1]); i=j+1; prev="x"; continue
    m=T.match(s,i) if depth>=1 and prev in "{};" else None
    if m:
        j=s.index(";",i); body=s[m.end():j]; decl=[]; init=[]
        for v in split(body):
            n=v.split("=",1)
            decl.append(n[0])
            if len(n)>1: init.append(n[0].strip().lstrip("*")+"="+n[1]+";")
        o.append("static "+m.group(1)+" "+",".join(decl)+"; "+" ".join(init)); i=j+1; prev=";"; continue
    if c=="{":
        # not a table
        if prev=="=": 
            j=s.index("};",i); o.append(s[i:j+1]); i=j+1; prev="}"; continue
        depth+=1
    if c=="}": depth-=1
    if not c.isspace(): prev=c
    o.append(c); i+=1
print("".join(o))
