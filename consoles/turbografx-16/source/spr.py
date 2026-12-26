# spr.py SCENE : the things of a scene as sprites: when each gets a new picture, its cells, palettes, places. Writes /tmp/k/SCENE.spr (pickle)
import sys,numpy as np,pickle,subprocess
import os; SUB=os.environ.get('SUB',''); n=sys.argv[1]; Q=dict(f=5,r=4,c=3,b=5)[n]; TAU=dict(f=1.6e4,r=2.2e4,c=1.2e4,b=1.6e4)[n]*float(sys.argv[2] if len(sys.argv)>2 else 1); FULL=dict(f=.74,r=.74,c=.74,b=.74)[n]
a=np.fromfile('/tmp/k/%s.obj'%n,'u1').reshape(-1,2,240,256,4); J=len(a); h=np.fromfile('/tmp/k/%s.hook'%n,'<f4').reshape(-1,1500); hk=h[:,:300].reshape(-1,100,3); hk2=h[:,300:].reshape(-1,300,4)
MIN=dict(f=(30,20,15),r=(32,16,12),c=(6,6,9),b=(20,20,10))[n]
S=np.array([.4,.5]); T=np.arange(600)
def anchor(o): # screen place of a thing in every step, and whether it is there
    if n=='f':
        if o==90: return hk[:,90,:2]*S
        f=(T/60*.16).astype(int); i=o-1-f; ok=(i>=0)&(i<6); return np.where(ok[:,None],hk[T,np.clip(i,0,5),:2]*S,0)
    if n=='r': return hk[:,o if o>=90 else (o-10)//4*10+(o-10)%4,:2]*S
    if n=='c': return hk[:,o-1,:2]*S
    return hk[:,o-1 if o<10 else 10+o,:2]*S
def ident(j,o): return o+int(j*Q/60*.16) if n=='f' and o<90 else o
ids=sorted({ident(j,int(o)) for j in range(J) for o in np.unique(a[j,0,...,3]) if o})
def cut(j,o): # RGB and mask of a thing in picture j
    A=a[j,0,...,:3]; own=a[j,0,...,3]; oo=o-int(j*Q/60*.16) if n=="f" and o<90 else o; m=(own==oo)&(oo>0) if oo>0 else own<0
    if not m.any(): return None
    if n=='r' and o<90 and (o-10)%4==0: # shadows and puffs go with the lowest car
        d=np.abs(A.astype(int)-a[j,1,...,:3]).sum(2)>70; ys,xs=np.where(m); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); w=x1-x0; b=np.zeros_like(m); b[max(0,y1-w//3):y1+w//3+1,max(0,x0-w//2):x1+w//4]=1; m=m|(d&b&(own==0))
    k=m.copy(); k[1:]|=m[:-1]; k[:-1]|=m[1:]; k[:,1:]|=m[:,:-1]; k[:,:-1]|=m[:,1:]; m=m|(k&(own!=0)); return A,m
def blocks(m): # cells of 16 points, as few as possible, put together to bigger sprites
    ys,xs=np.where(m); y0,x0=ys.min(),xs.min(); H=ys.max()-y0+1; W=xs.max()-x0+1; best=None
    for oy in range(0,16,2):
        for ox in range(0,16,2):
            ch=-(-(H+oy)//16); cw=-(-(W+ox)//16); p=np.zeros((ch*16,cw*16),bool); p[oy:oy+H,ox:ox+W]=m[y0:y0+H,x0:x0+W]; c=p.reshape(ch,16,cw,16).sum((1,3)); k=(c>2).sum()+.01*(c>0).sum()
            if best is None or k<best[0]: best=(k,ox,oy,c>2)
    k,ox,oy,c=best; c=c.copy(); out=[]; ch,cw=c.shape
    for w,hh in ((2,4),(2,2),(2,1),(1,1)):
        for y in range(ch-hh+1):
            for x in range(cw-w+1):
                q=c[y:y+hh,x:x+w]
                if q.mean()>=(FULL if hh>1 else 1) and q.any(): out.append((x0-ox+x*16,y0-oy+y*16,w,hh)); q[:]=0
    return out
cells=[]; groups=[]; res={}; gi=0
for o in ids:
    an=anchor(o); keys=[]; cur=None; cum=0
    loop=n=='b' and o>=10
    frames=range(J) if not loop else range(60,66)
    if n=='r' and o<90 and ((o-10)//4+(o-10)%4)%3==2: # the green car turns head over heels, one turn in 17 steps: SIX pictures a turn, used again for SEG steps
        SEG=120; SIX=6 if o in (12,15) or SUB=='g/' else 4; ph=lambda t: (t/60*3.5)%1; lib={}; last=None
        for t in range(600):
            p=int(ph(t)*SIX); g=(t//SEG,p)
            if g==last: continue
            last=g
            if g not in lib:
                js=sorted((j for j in range(J) if j*Q//SEG==g[0]),key=lambda j:(round(abs((ph(j*Q)-(p+.5)/SIX+.5)%1-.5)*24),abs(j*Q-(g[0]+.5)*SEG))); lib[g]=None
                for j in js[:6]:
                    c=cut(j,o)
                    if c is None or c[1].sum()<6: continue
                    A,m=c; out=[]
                    for x,y,w,hh in blocks(m):
                        cs=[]
                        for v in range(hh):
                            for u in range(w):
                                q=np.zeros((16,16,4),'u1'); X,Y=x+u*16,y+v*16; ax,ay,bx,by=max(X,0),max(Y,0),min(X+16,256),min(Y+16,240)
                                if bx>ax and by>ay: q[ay-Y:by-Y,ax-X:bx-X,:3]=A[ay:by,ax:bx]; q[ay-Y:by-Y,ax-X:bx-X,3]=m[ay:by,ax:bx]
                                cs.append(len(cells)); cells.append(q); groups.append(gi)
                        out.append((x,y,w,hh,gi,cs)); gi+=1
                    lib[g]=(out,an[j*Q]); break
            c=cut(min(J-1,round(t/Q)),o); L=lib[g]
            if c is None or L is None:
                if keys and keys[-1][1]: keys.append((t,None))
                continue
            d=np.round(an[t]-L[1]).astype(int); keys.append((t,[(x+d[0],y+d[1])+r for (x,y,*r) in [(a_,b_,*z) for a_,b_,*z in L[0]] for r in [tuple(r)]]))
        res[o]=dict(keys=keys,an=an,loop=False); continue
    for j in frames:
        t=j*Q; c=cut(j,o)
        if c is None:
            if cur is not None: keys.append((t,None)); cur=None
            continue
        A,m=c
        if cur is not None and not loop:
            d=np.round(an[t]-cur[2]).astype(int); m0=np.zeros_like(m); A0=np.zeros_like(A); ys,xs=np.where(cur[1]); y2,x2=ys+d[1],xs+d[0]; k=(y2>=0)&(y2<240)&(x2>=0)&(x2<256); m0[y2[k],x2[k]]=1; A0[y2[k],x2[k]]=cur[0][ys[k],xs[k]]
            e=((A.astype(int)-A0)**2).sum(2)[m&m0].sum()+6000*((m!=m0).sum()); cum+=e*Q/60; nb=len(keys[-1][1])*0+cur[3]
            if cum<TAU*nb*.1 or t-keys[-1][0]<(MIN[0] if nb<3 else MIN[1] if nb<9 else MIN[2]): continue
        if m.sum()<6: 
            if cur is not None: keys.append((t,None)); cur=None
            continue
        bl=blocks(m); nc=sum(w*hh for _,_,w,hh in bl); out=[]
        for x,y,w,hh in bl:
            cs=[]
            for v in range(hh):
                for u in range(w):
                    p=np.zeros((16,16,4),'u1'); X,Y=x+u*16,y+v*16; ax,ay,bx,by=max(X,0),max(Y,0),min(X+16,256),min(Y+16,240)
                    if bx>ax and by>ay: p[ay-Y:by-Y,ax-X:bx-X,:3]=A[ay:by,ax:bx]; p[ay-Y:by-Y,ax-X:bx-X,3]=m[ay:by,ax:bx]
                    cs.append(len(cells)); cells.append(p); groups.append(gi)
            out.append((x,y,w,hh,gi,cs)); gi+=1
        keys.append((t,out)); cur=(A,m,an[t],nc); cum=0
    res[o]=dict(keys=keys,an=an,loop=loop)
c=np.stack(cells); open('/tmp/k/'+SUB+'%s.pin'%n,'wb').write(np.array([gi,len(c)],'<i4').tobytes()+np.array(groups,'<i4').tobytes()+c.tobytes())
print(n,subprocess.run(['./pal','/tmp/k/'+SUB+'%s.pin'%n,'/tmp/k/'+SUB+'%s.pout'%n,'15'],capture_output=True,text=True).stdout.strip())
b=open('/tmp/k/'+SUB+'%s.pout'%n,'rb').read(); pal=np.frombuffer(b[:512],'<u2').reshape(16,16); gp=np.frombuffer(b[512:512+gi],'u1'); ix=np.frombuffer(b[512+gi:],'u1').reshape(-1,16,16)
u=len({x.tobytes() for x in ix}); print(n,'things',len(ids),'pictures',sum(1 for r in res.values() for k in r['keys'] if k[1]),'cells',len(c),'different',u,'= %d KB'%(u/8),{o:len(r['keys']) for o,r in res.items()})
# how many at once
mx=0; mc=0
for t in range(0,600,5):
    s=0; q=0
    for r in res.values():
        k=[k for k in r['keys'] if k[0]<=t] if not r['loop'] else [r['keys'][0]]
        if k and k[-1][1]: s+=len(k[-1][1]); q+=sum(b[2]*b[3] for b in k[-1][1])
    mx=max(mx,s); mc=max(mc,q)
print(n,'most sprites at once',mx,'cells',mc); pickle.dump(dict(res=res,pal=pal,gp=gp,ix=ix,hk2=hk2),open('/tmp/k/'+__import__('os').environ.get('SUB','')+'%s.spr'%n,'wb'))
