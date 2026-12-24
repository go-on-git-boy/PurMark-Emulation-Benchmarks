# place.py: which routines and tables go into the lower and which into the upper half of the program: a call into the other half costs two bytes more
import re,random
def size(t):
    n=0
    for l in t.split("\n"):
        l=re.sub(r"^\S+:","",l.split(";")[0]).strip()
        if not l: continue
        o,_,a=l.partition(" "); a=a.strip()
        if o=="room": continue
        if o=="db": n+=a.count(",")+1; continue
        n+=2 if o in("call","jmp") or o[0]=="j" or o=="djnz" or "#" in a else 1
    return n
def place(bl,enc,D):
    rd=random.Random(1); N=len(bl); owner={}
    for i,b in enumerate(bl):
        for l in re.findall(r"^([A-Za-z_]\w*):",b,re.M): owner[l]=i
    use={}
    for i,b in enumerate(bl):
        for c in re.findall(r"\bcall (\w+)",b):
            j=owner.get(c)
            if j is not None and j!=i: k=(min(i,j),max(i,j)); use[k]=use.get(k,0)+2
    sz=[size(b) for b in bl]; print("bytes without far calls and jumps",sum(sz)); E=[[] for _ in bl]
    for (i,j),v in sorted(use.items()): E[i].append((j,v)); E[j].append((i,v))
    side=[0]*N; w=[1960,1990]
    def cost(): 
        s=[0,0]; x=0
        for i in range(N): s[side[i]]+=sz[i]
        for (i,j),v in use.items():
            if side[i]!=side[j]: x+=v; s[0]+=v//2; s[1]+=v//2
        return x+20*max(0,s[0]-w[0])+20*max(0,s[1]-w[1]),x,s
    cur=cost(); best=(cur,side[:]); T=60.
    for it in range(12000):
        i=rd.randrange(N); j=rd.randrange(N); old=side[:]; side[i]^=1
        if rd.random()<.5 and side[j]!=side[i] and j!=i: side[j]^=1
        c=cost()
        if c[0]<=cur[0] or rd.random()<2.718**((cur[0]-c[0])/T): cur=c
        else: side=old
        if cur[0]<best[0][0]: best=(cur,side[:])
        T=max(.5,T*.9995)
    print("far calls",best[0][1],"bytes; halves",best[0][2]); s=best[1]
    return [bl[i] for i in range(N) if not s[i]],[bl[i] for i in range(N) if s[i]]
def orders(low,high):
    rd=random.Random(2); yield low,high
    for _ in range(60): rd.shuffle(low); rd.shuffle(high); yield low[:],high[:]
