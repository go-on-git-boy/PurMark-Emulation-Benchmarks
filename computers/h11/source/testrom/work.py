# work.py FOLDER MAP : counts, in SIMH, the instructions of every step of the game (picture made and sent over a line of 9600 bits) and gives them as beats of 1/60 s at 170000 instructions a second
import sys,subprocess,re
d,m=sys.argv[1:3]; A={n:int(a,16) for a,n in (l.split()[:2] for l in open(m)) if n.startswith("f.")}; A={k.rstrip("_"):v for k,v in A.items()}
N=["f.flight","f.race","f.crowd","f.battle","f.gauge"]; get=lambda n:next(v for k,v in A.items() if k==n)
ini=[l for l in open(d+"/h11.ini").read().split("\n") if l and l[0]!=";" and not l.startswith(("set throttle","go"))]
for i,n in enumerate(N): ini.append(f"break {get(n):o};echo @{i};show time;go")
open(d+"/w.ini","w").write("\n".join(ini+["go"])+"\n")
r=subprocess.run(["timeout","-s","KILL","55","pdp11","w.ini"],cwd=d,capture_output=True,stdin=subprocess.DEVNULL).stdout
E=re.findall(rb"@(\d)\r?\n(?:.*\n)*?.*?Time:\s*([\d.]+)",r); print(len(r),len(E)); W=[[],[],[],[]]; c=0
for k,t in E:
    k=int(k); t=float(t)
    if k<4: s=k; a=t; c=1
    elif c: W[s].append(t-a); c=0
for n,w in zip(N,W):
    if w: print(n,"steps",len(w),"mean",round(sum(w)/len(w)*60/170000,1),"most",round(max(w)*60/170000,1),"first",round(w[0]*60/170000,1))
