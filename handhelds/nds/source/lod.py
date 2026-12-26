# lod.py MODELS.h TEXDIR OUT.h : the models of the Dreamcast version with as many triangles as the DS can take, as lists in the language of its 3D unit.
# Every closed or open piece (an ear, an eye, a string) gets its share; places in the picture and light come from the nearest spot of the original.
import re,sys,os,struct,numpy as np
sys.path.insert(0,os.environ.get("PYX","."))
import fast_simplification as fs
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
src=open(sys.argv[1]).read(); T=sys.argv[2]
# new name: (old name, triangles)
WANT=eval(open("lod.txt").read())
half=lambda h: struct.unpack("<f",struct.pack("<I",h<<16))[0]
V={}; S={}; P={}
for m in re.finditer(r"static const MV (\w+)_v\[\]=\{(.*?)\};",src,re.S):
    r=[]
    for q in re.findall(r"\{([^{}]*)\}",m[2]): x=q.replace("f,",",").split(","); u=int(x[3],16); r.append([float(x[0]),float(x[1]),float(x[2]),half(u>>16),half(u&65535),float(x[4].rstrip("f")),float(x[5].rstrip("f")),float(x[6].rstrip("f"))])
    V[m[1]]=np.array(r)
for m in re.finditer(r"static const u8 (\w+)_s\[\]=\{(.*?)\};",src,re.S): S[m[1]]=list(map(int,m[2].split(",")))
for m in re.finditer(r"static const Part (\w+)\[\]=\{(.*?)\};",src,re.S): P[m[1]]=[(int(a),int(b),int(c),[float(x.rstrip("f")) for x in d.split(",")]) for a,b,c,d in re.findall(r"\{\w+_v\+(\d+),\w+_s\+(\d+),(\d+),\{([^}]*)\}\}",m[2])]
def tris(n,part):
    f,s,k,at=part; t=[]
    for q in S[n][s:s+k]:
        for i in range(q-2): t.append((f+i,f+i+1,f+i+2))
        f+=q
    c=V[n][np.array(t)]; N=np.cross(c[:,1,:3]-c[:,0,:3],c[:,2,:3]-c[:,0,:3]); ok=np.linalg.norm(N,axis=1)>1e-9; c=c[ok]; N=N[ok]
    turn=(N*c[:,:,5:].sum(1)).sum(1)<0; c[turn]=c[turn][:,::-1]; return c
def cell(uv): # uv: n,2
    u,v=uv[:,0],uv[:,1]; return np.where(v>=.5,8+(v*8-4).astype(int)*8+(u*8).astype(int),np.where(u<.5,0,np.where(u<.75,1,2)))
def near(p,tri): # nearest spot of triangles: p (3), tri (n,3,3) -> index, weights
    a,b,c=tri[:,0],tri[:,1],tri[:,2]; ab=b-a; ac=c-a; ap=p-a; d00=(ab*ab).sum(1); d01=(ab*ac).sum(1); d11=(ac*ac).sum(1); d20=(ap*ab).sum(1); d21=(ap*ac).sum(1); D=np.maximum(d00*d11-d01*d01,1e-14); v=(d11*d20-d01*d21)/D; w=(d00*d21-d01*d20)/D
    W=np.clip(np.stack([1-v-w,v,w],1),0,1); W/=W.sum(1,keepdims=True); q=(W[...,None]*tri).sum(1); k=int(((q-p)**2).sum(1).argmin()); return k,W[k]
def strips(tri):
    edge={}
    for t,(a,b,c) in enumerate(tri):
        for e in ((a,b),(b,c),(c,a)): edge.setdefault(e,[]).append(t)
    free=set(range(len(tri))); out=[]
    def walk(t,r):
        a,b,c=(tri[t]*2)[r:r+3]; s=[a,b,c]; used=[t]; seen={t}
        while 1:
            e=(s[-1],s[-2]) if len(s)%2==1 else (s[-2],s[-1]); n=next((k for k in edge.get(e,()) if k in free and k not in seen),None)
            if n is None: return s,used
            s.append(next(v for v in tri[n] if v not in e)); used.append(n); seen.add(n)
    alone=lambda t: sum(1 for i in range(3) for k in edge.get((tri[t][(i+1)%3],tri[t][i]),()) if k in free)
    while free:
        cand=sorted(free,key=lambda t:(alone(t),t))[:6]; s,u=max((walk(t,r) for t in cand for r in range(3)),key=lambda x:len(x[1])); out.append(s); free-=set(u)
    return out
swatch=[]; cmap=np.fromfile(T+"/map.rgba","u1").reshape(256,256,4)[...,:3].astype(int)
def less(c,want,car):
    if car: # every color is a piece of its own, so none runs into its neighbour
        o=np.stack([c[:,:,3]*256,c[:,:,4]*256],2).mean(1).astype(int)&255; o=cmap[o[:,1],o[:,0]]//24; paint=o[:,0]*65536+o[:,1]*256+o[:,2]
    key={}; idx=np.array([[key.setdefault(tuple(np.round(p[:3],3)),len(key)) for p in t] for t in c]) if not car else np.array([[key.setdefault((*np.round(p[:3],3),int(o)),len(key)) for p in t] for t,o in zip(c,paint)]); pts=np.array(list(key))[:,:3]; ok=(idx[:,0]!=idx[:,1])&(idx[:,1]!=idx[:,2])&(idx[:,0]!=idx[:,2]); c=c[ok]; idx=idx[ok]
    e=np.concatenate([idx[:,:2],idx[:,1:]]); n,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(pts),)*2),directed=False); lt=l[idx[:,0]]; comps=[np.nonzero(lt==k)[0] for k in range(n)]; comps=[k for k in comps if len(k)]
    area=np.array([np.linalg.norm(np.cross(c[k][:,1,:3]-c[k][:,0,:3],c[k][:,2,:3]-c[k][:,0,:3]),axis=1).sum()/2 for k in comps]); order=np.argsort(-area); most=max(1,want//5); keep=[i for i in order[:most]]
    have=np.array([len(comps[i]) for i in keep]); w=area[keep]**.5*have**.35; g=np.minimum(have,4).astype(float); room=want-g.sum()
    for _ in range(12):
        free=g<have; 
        if room<1 or not free.any(): break
        add=np.where(free,w,0); add=add/add.sum()*room; new=np.minimum(have,g+add); room-=(new-g).sum(); g=new
    out=[]
    for i,t in zip(keep,g):
        k=comps[i]; C=c[k]; I=idx[k]; u,inv=np.unique(I,return_inverse=True); p=pts[u].astype(np.float32); f=inv.reshape(-1,3).astype(np.int32)
        if t<len(f)-1:
            for hard in (4,7,8,9,10):
                q,h=fs.simplify(p,f,target_count=max(2,int(t)),agg=hard)
                if len(h)>1: p,f=q.astype(np.float32),h.astype(np.int32)
                if len(f)<=t*1.15+1: break
        und={}; 
        for a in f:
            for e in ((a[0],a[1]),(a[1],a[2]),(a[2],a[0])): und[tuple(sorted(e))]=und.get(tuple(sorted(e)),0)+1
        closed=all(v==2 for v in und.values()) and len(f)>3 or car; src3=C[:,:,:3]
        cc=None if car else cell(C[:,:,3:5].mean(1))
        for a in f:
            tr=p[a].astype(float); ctr=tr.mean(0); j,_=near(ctr,src3); sel=np.arange(len(C)) if car else np.nonzero(cc==cc[j])[0]; corner=[]
            if car:
                uv=C[j][:,3:5].mean(0); col=tuple(cmap[int(uv[1]*256)&255,int(uv[0]*256)&255]); bi=next((x for x,y in enumerate(swatch) if sum(abs(y[z]-col[z]) for z in range(3))<20),None)
                if bi is None: swatch.append(col); bi=len(swatch)-1
            fn=np.cross(tr[1]-tr[0],tr[2]-tr[0]); fn/=np.linalg.norm(fn)+1e-12
            for v in tr:
                q,W=near(v,src3[sel]); o=C[sel[q]]; m=(W[:,None]*o).sum(0); nn=m[5:]/(np.linalg.norm(m[5:])+1e-9)
                if car: nn=fn if nn@fn<.75 else nn
                uv=((bi&7)*8+4,(bi>>3)*8+4) if car else (m[3]*128,m[4]*128)
                corner.append((tuple(v),(round(uv[0]*4)/4,round(uv[1]*4)/4),tuple(np.round(nn*20)/20)))
            out.append((corner,closed))
    return out
def boxes(c,car,hexa): # far away a tooth is two boxes, a wheel one: as pieces with four corners
    key={}; idx=np.array([[key.setdefault(tuple(np.round(p[:3],3)),len(key)) for p in t] for t in c]); e=np.concatenate([idx[:,:2],idx[:,1:]]); n,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(key),)*2),directed=False); lt=l[idx[:,0]]; g=[np.nonzero(lt==k)[0] for k in range(n)] if not car else [np.arange(len(c))]; g=sorted([k for k in g if len(k)],key=lambda k:-np.ptp(c[k][:,:,:3].reshape(-1,3),axis=0).prod())[:2]; Q=[]
    for k in g:
        p=c[k][:,:,:3].reshape(-1,3); lo,hi=p.min(0),p.max(0); uv=np.median(c[k][:,:,3:5].reshape(-1,2),axis=0)
        if car:
            area=np.linalg.norm(np.cross(c[k][:,1,:3]-c[k][:,0,:3],c[k][:,2,:3]-c[k][:,0,:3]),axis=1); cols=[tuple(cmap[int(u[1]*256)&255,int(u[0]*256)&255]) for u in c[k][:,:,3:5].mean(1)]; tally={}
            for a,b in zip(area,cols): tally[b]=tally.get(b,0)+a
            tc=min(tally,key=lambda x:sum(x)-(tally[x]>area.sum()*.15)*1000); bi=next((x for x,y in enumerate(swatch) if sum(abs(y[z]-tc[z]) for z in range(3))<20),None)
            if bi is None: swatch.append(tc); bi=len(swatch)-1
            t=((bi&7)*8+4,(bi>>3)*8+4)
        else: t=(round(uv[0]*512)/4,round(uv[1]*512)/4)
        P=lambda q:tuple(hi[a] if q>>a&1 else lo[a] for a in range(3))
        for s,nn in (((0,2,3,1),(0,0,-1)),((5,7,6,4),(0,0,1)),((4,6,2,0),(-1,0,0)),((1,3,7,5),(1,0,0)),((2,6,7,3),(0,1,0))):
            if hexa and nn[0]==0 or car and nn[1]: continue
            Q.append([(P(q),t,nn) for q in s])
        if hexa:
            m=(lo+hi)/2; r=(hi[1]-lo[1])/2; a=[(m[1]+r*np.cos(i*np.pi/3+.5),m[2]+r*np.sin(i*np.pi/3+.5)) for i in range(7)]; Q=[]
            for i in range(6): nn=(0,round(float(np.cos(i*np.pi/3+1.02)),2),round(float(np.sin(i*np.pi/3+1.02)),2)); Q.append([((lo[0],*a[i]),t,nn),((hi[0],*a[i]),t,nn),((hi[0],*a[i+1]),t,nn),((lo[0],*a[i+1]),t,nn)])
            for x,s in ((lo[0],-1),(hi[0],1)):
                for q in ((0,1,2,3),(0,3,4,5)): v=[((x,*a[i]),t,(s,0,0)) for i in q]; Q.append(v if s>0 else v[::-1])
    return Q
def quads(Q,shift):
    o=[]; cb=[]; ar=[]
    def cmd(c,*a):
        nonlocal cb,ar
        cb.append(c); ar+=a
        if len(cb)==4: o.append(cb[0]|cb[1]<<8|cb[2]<<16|cb[3]<<24); o.extend(ar); cb=[]; ar=[]
    cmd(0x29,31<<16|5<<24|1<<15|1|1<<6); cmd(0x40,1); lu=None
    for f in Q:
        n=f[0][2]; cmd(0x21,sum((max(-511,min(511,round(x*511)))&1023)<<(10*k) for k,x in enumerate(n)))
        for p,uv,_ in f:
            if uv!=lu: lu=uv; cmd(0x22,(round(uv[0]*16)&65535)|(round(uv[1]*16)&65535)<<16)
            q=[max(-32767,min(32767,round(x*4096/2**shift)))&65535 for x in p]; cmd(0x23,q[0]|q[1]<<16,q[2])
    while cb: cmd(0)
    return o,len(Q)*4
L=[]; defs=[]
def cmds(faces,shift,car):
    o=[]; cb=[]; ar=[]
    def cmd(c,*a):
        nonlocal cb,ar
        cb.append(c); ar+=a
        if len(cb)==4: o.append(cb[0]|cb[1]<<8|cb[2]<<16|cb[3]<<24); o.extend(ar); cb=[]; ar=[]
    nv=0
    for closed in (True,False):
        F=[f for f,k in faces if k==closed]
        if not F: continue
        key={}; tri=[tuple(key.setdefault(v,len(key)) for v in f) for f in F]; tri=[t for t in tri if len(set(t))==3]; vs=list(key); cmd(0x29,31<<16|5<<24|1<<15|1|(1 if closed else 3)<<6); st=strips(tri); single=[s for s in st if len(s)==3]; long=[s for s in st if len(s)>3]; ln=lu=None
        for grp,typ in ((single,0),(long,2)):
            if typ==0 and grp: cmd(0x40,0)
            for s in grp:
                if typ: cmd(0x40,2)
                for i in s:
                    p,uv,n=vs[i]; nv+=1
                    if n!=ln: ln=n; cmd(0x21,sum((max(-511,min(511,round(x*511)))&1023)<<(10*k) for k,x in enumerate(n)))
                    if uv!=lu: lu=uv; cmd(0x22,(round(uv[0]*16)&65535)|(round(uv[1]*16)&65535)<<16)
                    q=[max(-32767,min(32767,round(x*4096/2**shift)))&65535 for x in p]; cmd(0x23,q[0]|q[1]<<16,q[2])
    while cb: cmd(0)
    return o,nv
for name,(old,want) in WANT.items():
    car=old[:3] in("car","far"); parts=P[old]; al=[tris(old,p) for p in parts]; tot=sum(len(a) for a in al); it=[]
    tiny=[]; far=name[:3]=="far"
    for p,c in zip(parts,al):
        if name[:4]=="tiny" and len(c)<max(map(len,al)): # its wheels don't turn: they are part of the body
            if len(c)>6: tiny+=[[(tuple(a+b-d for a,b,d in zip(v[0],p[3],parts[-1][3])),v[1],v[2]) for v in q] for q in boxes(c,car,False) if q[0][2][2]<=0]
            continue
        if far and len(c)<=6: continue
        w=want if len(parts)==1 else want[0] if len(c)==max(map(len,al)) else want[1]; form=w if isinstance(w,str) else None; f=[(q,1) for q in boxes(c,car,form=="hex")] if form else less(c,w,car); m=max(abs(x) for q,_ in f for v in q for x in v[0]); s=0
        while m/2**s>7.9: s+=1
        l,nv=quads([q for q,_ in f],s) if form else cmds(f,s,car); l+=quads(tiny,s)[0] if tiny else []; it.append(f"{{{len(L)},{len(l)},{s},{{{','.join('%.4ff'%x for x in p[3])}}}}}"); L+=l; print(name,"triangles",len(c),"->",len(f),"corners",nv,file=sys.stderr)
    defs.append(f"static const Part {name}[]={{{','.join(it)}}};")
open(sys.argv[3],"w").write("static const u32 lists[]={"+",".join(map(hex,L))+"};\n"+"\n".join(defs)+"\nstatic const u8 swatches[][3]={"+",".join("{%d,%d,%d}"%s for s in swatch)+"};\n")
