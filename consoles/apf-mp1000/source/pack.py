"""pack.py: the pictures -> two sets of codes of different length (Huffman): how far to the next changed sign, and what it becomes"""
import heapq,numpy as np; from collections import Counter
END=0; FAR=33; KIND=0x78 # steps 1 to 32; 33: 32 further and read again. KIND+0 to +4: as a neighbour
def chip(v): v=np.asarray(v); return np.where(v&15,0x80|np.array([4,1,5,0,6,3,2,0,7])[v>>4]<<4|v&15,0x80)
class Ring: # for every column the newest sign and the low half of its place in the memory, as the program keeps them
    def __init__(s): s.v=[0]*32; s.p=[0]*32
def steps(l,R):
    o=[]
    for a,b in zip(l,l[1:]):
        r=[]; at=-1; last=None
        for j in np.flatnonzero(a!=b):
            j=int(j); g=j-at; c=j&31
            while g>32: r.append((FAR,None)); g-=32
            v=int(b[j]); left=(last if last is not None and g==1 and at==j-1 else int(a[j-1])) if j else -1
            up=R.v[c] if R.p[c]==(j-32)&255 else int(a[j-32]) if j>31 else -1
            K=[left,up,int(a[j+1]) if j<511 else -1,int(a[j+32]) if j<480 else -1,last if last is not None else -1]
            r.append((g,next((KIND+n for n,q in enumerate(K) if q==v),v))); R.v[c]=v; R.p[c]=j&255; last=v; at=j
        o.append(r)
    return o
BLACK=np.full(512,0x80)
def still(v,R): return steps([BLACK,v],R)[0]
def lengths(C):
    h=[(n,i,(s,)) for i,(s,n) in enumerate(sorted(C.items()))]; heapq.heapify(h); L=Counter(); k=len(h)
    while len(h)>1:
        a,b=heapq.heappop(h),heapq.heappop(h); k+=1
        for s in a[2]+b[2]: L[s]+=1
        heapq.heappush(h,(a[0]+b[0],k,a[2]+b[2]))
    return L
def code(C):
    """-> symbols in order, how many of each length, the code of each symbol as text"""
    L=lengths(C); S=sorted(L,key=lambda s:(L[s],-C[s],s)); n=[0]*max(L.values()); c=0; o={}; last=0
    for s in S: c<<=L[s]-last; last=L[s]; o[s]=format(c,f'0{L[s]}b'); c+=1; n[L[s]-1]+=1
    return S,n,o
def pack(P):
    A=Counter(); B=Counter()
    for p in P:
        for g,s in p:
            A[g]+=1
            if s is not None: B[s]+=1
        A[END]+=1
    a,b=code(A),code(B); t=''
    for p in P:
        for g,s in p: t+=a[2][g]+(b[2][s] if s is not None else '')
        t+=a[2][END]
    t+='0'*(-len(t)%8); return bytes(int(t[i:i+8],2) for i in range(0,len(t),8)),a,b
if __name__=='__main__':
    import pickle; L=[[chip(v) for v in l] for l in pickle.load(open('film.pkl','rb'))]; P=[]; R=Ring()
    for l in L: P+=[still(l[0],R)]+steps(l,R)
    s,a,b=pack(P); print('stream',len(s),'steps',a[1],'signs',b[1],len(b[0]),'longest picture',max(len(p) for l in L for p in steps(l,R)))
