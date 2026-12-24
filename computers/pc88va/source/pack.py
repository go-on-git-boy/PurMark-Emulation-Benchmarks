# pack.py : packs a picture: a byte with two sizes (letters, repeated), the letters, how far back the repeated ones are; a size of 15 goes on in the next bytes
def pack(b):
    n=len(b); out=bytearray(); last={}; prev=[-1]*n; i=a=0
    def more(v):
        v-=15
        while v>=255: out.append(255); v-=255
        out.append(v)
    def put(lit,dist,ln):
        out.append(min(len(lit),15)<<4|(min(ln-4,15) if ln else 0))
        if len(lit)>=15: more(len(lit))
        out.extend(lit)
        if ln:
            out.extend(dist.to_bytes(2,"little"))
            if ln-4>=15: more(ln-4)
    def find(i):
        best=0; at=0; p=last.get(b[i:i+4],-1); k=0
        while p>=0 and i-p<65536 and k<24:
            if b[p+best:p+best+1]==b[i+best:i+best+1]:
                l=4; m=min(n-i,4096)
                while l+32<=m and b[p+l:p+l+32]==b[i+l:i+l+32]: l+=32
                while l<m and b[p+l]==b[i+l]: l+=1
                if l>best: best=l; at=i-p
                if l>=512: break
            p=prev[p]; k+=1
        return best,at
    def note(i): q=b[i:i+4]; prev[i]=last.get(q,-1); last[q]=i
    while i<n-4:
        l,d=find(i); note(i)
        if l<4: i+=1; continue
        l2,d2=find(i+1) if l<64 and i+5<n else (0,0)
        if l2>l+1: i+=1; continue
        put(b[a:i],d,l)
        for k in range(i+1,min(i+l,n-4)): note(k)
        i+=l; a=i
    put(b[a:],0,0); return bytes(out)
