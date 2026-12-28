"""make_ngpc.py : the Neo Geo Pocket Color's own maker, called by make.py. The console has two planes of 8 x 8 tiles with 3 colours and "see through",
16 lists of colours for each plane and one colour behind both. So every cell can show up to 7 colours: the back plane brings 3 and the colour behind, the front plane 3 more
where the back ones are not enough. 512 tiles for everything, turned over left-right and up-down as the map says. The film is made as film.py does it, for two planes"""
import os,json,shutil,re,numpy as np
from concurrent.futures import ProcessPoolExecutor
import make as M, film as F, sound

W,H=160,152; CW,CH=20,19; NC=CW*CH
FIRST_FREE=1; LAST_FREE=500            # slot 0: empty, 501..511: spark and time bar (console_ngpc.c)
GLYPH_AT=448                           # result page: letters for the numbers
NP=16
# ---- the letters, 5 x 7, for all words of the two pages
_G=dict(zip(" ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.%=/:,",
 "00000000000000 0E11111F111111 1E11111E11111E 0E11101010110E 1E11111111111E 1F10101E10101F 1F10101E101010 0E11101713110F 1111111F111111 0E04040404040E 0702020202120C 11121418141211 1010101010101F 111B1515111111 11111915131111 0E11111111110E 1E11111E101010 0E11111115120D 1E11111E141211 0F10100E01011E 1F040404040404 1111111111110E 11111111110A04 11111115151B11 11110A040A1111 11110A04040404 1F01020408101F 0E11131519110E 040C040404040E 0E11010204081F 1F02040201110E 02060A121F0202 1F101E0101110E 0608101E11110E 1F010204080808 0E11110E11110E 0E11110F01020C 00000000000404 18190204081303 00001F001F0000 01010204081010 00040400040400 00000000040408".split()))
def glyph(ch):
    v=_G[ch]; return np.array([[int(v[i*2:i*2+2],16)>>(4-x)&1 for x in range(5)] for i in range(7)],bool)
CHARS=" 0123456789.ABCDEFGHIJKLMNOPQRSTUVWXYZ"   # tiles of the result page, in this order
def words(im,x,y,s,c,pitch=6,shadow=(16,8,14)):
    for i,ch in enumerate(s):
        g=glyph(ch); X=x+i*pitch
        for d,col in (((1,1),shadow),((0,0),c)):
            if col is None: continue
            ys,xs=np.nonzero(g); im[y+ys+d[1],X+xs+d[0]]=col
def center(s,pitch=6): return (W-(len(s)*pitch-1))//2
C=lambda h:tuple(int(h[i:i+2],16) for i in (0,2,4))
BONE,GOLD,ROSE,GREY=C('f0e4c8'),C('ffd040'),C('e0708c'),C('b8a8b0')
# ---- the pages
def title(a,L):
    from PIL import Image
    im=a[0]; p=L['page']
    y0,y1,y,n=p['title_cat']; part=im[y0:y1].copy(); cw=round(W*n/(y1-y0)); x=(W-cw)//2; bg=part[:,:1].copy(); im[y0:]=im[y0:][:,:1]
    small=np.asarray(Image.fromarray(part).resize((cw,n),Image.LANCZOS)); b=np.asarray(Image.fromarray(np.broadcast_to(bg,part.shape).copy()).resize((cw,n),Image.LANCZOS)); d=np.abs(small.astype(int)-b.astype(int)).sum(2)>30; im[y:y+n,x:x+cw][d]=small[d]
    # one shade behind each row of cells, so that no cell has to show a step of the gradient beside a figure or a letter
    ground=im[:,0].astype(int).copy()
    for r in range(H//8):
        g=ground[r*8:r*8+8].mean(0).round()
        for yy in range(r*8,r*8+8):
            d=np.abs(im[yy].astype(int)-ground[yy]).sum(1)<=14; im[yy][d]=g
    ys=p['title_rows']
    for yy,s,c in ((ys[0],'EMULATION BENCHMARKS',BONE),(ys[1],'NEO GEO POCKET COLOR',BONE),(ys[2],'YOU ARE BEING MEASURED',ROSE)): words(im,center(s),yy,s,c)
    words(im,6,ys[3],'VERSION %d'%L.get('version',1),GREY)
PANEL=(10,6,150,146); ROWS=(40,51,62,73)
def results(a,L):
    im=a[0]; x0,y0,x1,y1=PANEL; im[y0:y1,x0:x1]=C('1a0a12'); im[y0-1,x0:x1]=ROSE; im[y1,x0:x1]=ROSE
    w=lambda x,y,s,c:words(im,x,y,s,c,shadow=None)
    w(center('YOU HAVE BEEN MEASURED'),13,'YOU HAVE BEEN MEASURED',GOLD)
    w(14,28,'SCENE',GREY); w(58,28,'GAME FPS',GREY); w(110,28,'LOWEST',GREY)
    for k,s in enumerate(('FLIGHT','RACE','CROWD','BATTLE')): w(14,ROWS[k],s,BONE)
    s='SPEED % = 4203/SEC'; w(center(s),87,s,BONE)
    s='SAME RUN CHECK'; w(center(s),101,s,GREY)
    s='NEO GEO POCKET COLOR'; w(center(s),136,s,GREY)
# ---- colours of a scene
def D2(a,b): return ((a[:,None]-b[None])**2).sum(2)
def greedy(D,h,base,n):
    """n colours that bring the most: D colour to colour, h how often each colour is wanted, base: how far it is from what is there already"""
    t=[]; cur=base.copy()
    for _ in range(n):
        g=(h[:,None]*np.maximum(0,cur[:,None]-D)).sum(0) if np.ndim(cur) else None
        g[t]=-1; k=int(g.argmax()); t.append(k); cur=np.minimum(cur,D[:,k])
    return t
def two_planes(hist,ML,rng):
    """hist: cells x colours. Gives backdrop, back lists (16 x 3), front lists (16 x 3)"""
    D=D2(ML,ML); tot=hist.sum(0); back=int((tot*(1+1.5*(ML[:,0]<25))).argmax())
    hs=hist[rng.permutation(len(hist))[:6000]]**.85; N=len(hs); base=D[:,back]
    def fit(assign,bases,old):
        T=[]
        for k in range(NP):
            m=assign==k
            if not m.any(): T.append(greedy(D,hs[rng.integers(N)],base,3)); continue
            h=hs[m].sum(0)
            if bases is None: T.append(greedy(D,h,base,3)); continue
            # each cell has its own other plane: the colours that bring the most to all of them
            cur=bases[m].copy(); w=hs[m]; t=[]
            for _ in range(3):
                g=np.zeros(len(ML))
                for i in range(0,len(w),1500): g+=(w[i:i+1500,:,None]*np.maximum(0,cur[i:i+1500,:,None]-D[None])).sum((0,1))
                g[t]=-1; c=int(g.argmax()); t.append(c); cur=np.minimum(cur,D[None,:,c])
            T.append(t)
        return T
    def near3(T,with_back): return np.stack([np.minimum(base,D[:,t].min(1)) if with_back else D[:,t].min(1) for t in T])
    best=None
    a=np.argsort(np.argsort(hs@ML[:,0]/hs.sum(1)))*NP//N
    for _ in range(7):
        B=fit(a,None,None); e=hs@near3(B,True).T; a=e.argmin(1)
    bb=near3(B,True)[a]                       # N x colours: what the back plane of each cell reaches
    res=(hs*bb).sum(1); fa=np.argsort(np.argsort(hs@ML[:,1]/hs.sum(1)))*NP//N
    far=np.argsort(-res)[:NP*40]; Fr=[greedy(D,hs[far[rng.integers(len(far))]],base,3) for _ in range(NP)]
    for it in range(6):
        fn=near3(Fr,False)
        for i in range(0,N,1500): fa[i:i+1500]=(hs[i:i+1500,None,:]*np.minimum(bb[i:i+1500,None,:],fn[None])).sum(2).argmin(1)
        Fr=fit(fa,bb,Fr)
    for it in range(4):
        fn=near3(Fr,False); bn=near3(B,True); E=np.minimum(bn[:,None],fn[None]).reshape(NP*NP,-1); k=np.concatenate([(hs[i:i+1500]@E.T).argmin(1) for i in range(0,N,1500)]); a,fa=k//NP,k%NP
        B=fit(a,fn[fa],B); bn=near3(B,True); Fr=fit(fa,bn[a],Fr)
    return back,B,Fr
# ---- a scene as tiles
def flips(p): t=p.reshape(8,8); return (t,t[:,::-1],t[::-1],t[::-1,::-1])
def tile16(p):
    t=p.reshape(8,8).astype(np.uint16); w=sum(t[:,x]<<(14-2*x) for x in range(8)).astype('<u2'); return w.tobytes()
def calm(q,ML,d):
    """shades that are close (under d) go over to the one most of their neighbours have: flat areas stay flat, edges stay"""
    if not d: return q
    P,h,w=q.shape; near=D2(ML,ML)<d*d
    for _ in range(2):
        pad=np.pad(q,((0,0),(1,1),(1,1)),mode='edge'); n=np.stack([pad[:,y:y+h,x:x+w] for y in range(3) for x in range(3)])
        count=np.stack([(n==n[i]).sum(0) for i in range(9)]); best=np.take_along_axis(n,count.argmax(0)[None],0)[0]
        q=np.where(near[q,best]&(count.max(0)>(n==q).sum(0)),best,q)
    return q
def plan(pics,L):
    """the colours of all pictures of a scene and what every plane should show"""
    S=F.space(L['color']); LS=F.lab(S); code=(pics[...,0].astype(np.uint32)<<16)|(pics[...,1].astype(np.uint32)<<8)|pics[...,2]; u,inv,cnt=np.unique(code,return_inverse=True,return_counts=True); inv=inv.reshape(code.shape)
    lu=F.lab(np.stack([u>>16,u>>8&255,u&255],1)); mp=F.reduce(lu,cnt**L['color'].get('weigh',.62),min(L['color'].get('candidates',56),len(S)),LS); ML=LS[mp]; q=calm(F.near(lu,ML)[inv],ML,L['budget'].get('calm',0)); c=F.cells(q,8,8); P,N,_=c.shape
    hist=np.stack([(c==k).sum(2) for k in range(len(mp))],2).astype(np.float32)
    back,B,Fr=two_planes(hist.reshape(-1,len(mp)),ML,np.random.default_rng(1))
    D=D2(ML,ML).astype(np.float32); bl=[[back]+t for t in B]; fl=[[back]+t for t in Fr]      # front: number 0 is "see through"
    bn=np.stack([D[:,t].min(1) for t in bl]); fn=np.stack([D[:,t[1:]].min(1) for t in fl])
    E=np.minimum(bn[:,None],fn[None]).reshape(NP*NP,-1); h=hist.reshape(-1,len(mp)); e=h@E.T; only=h@bn.T
    k=e.argmin(1); a,f=k//NP,k%NP; gain=only.min(1)-e[np.arange(len(e)),k]; use=gain>L['budget'].get('front_gain',90.)*8
    a=np.where(use,a,only.argmin(1)); a=a.reshape(P,N); f=f.reshape(P,N); use=use.reshape(P,N)
    btab=np.stack([D[:,t].argmin(1) for t in bl]).astype(np.uint8); ftab=np.stack([D[:,t[1:]].argmin(1)+1 for t in fl]).astype(np.uint8)
    bi=btab[a[...,None],c]; fi=ftab[f[...,None],c]
    worse=D[c,np.array([x[1:] for x in fl])[f[...,None],np.maximum(fi.astype(int)-1,0)]]>=D[c,np.array(bl)[a[...,None],bi]]
    fi=np.where(worse|~use[...,None],0,fi).astype(np.uint8)
    pal=lambda T:np.array([[mp[x] for x in t] for t in T])
    return dict(S=S,LS=LS,back=mp[back],bpal=pal(bl),fpal=pal(fl),bi=bi,fi=fi,ba=a,fa=np.where(use,f,0),target=LS[np.array(mp)][c].astype(np.float32),gain=float(np.mean(use.sum(1))))
def errors(col,tar,wt):
    """how far each tile of col (C x 64 x 3, as one list of colours draws it) is from each cell of tar (E x 64 x 3), counting the points with weight wt (E x 64)"""
    A=(col*col).sum(2); return wt@A.T-2*(tar*wt[...,None]).reshape(len(tar),-1)@col.reshape(len(col),-1).T+((tar*tar).sum(2)*wt).sum(1)[:,None]
def front_errors(col,seen,tar,back):
    """the same for the front plane: where a tile is empty (seen 0, C x 64), the back plane (E x 64 x 3) shows"""
    under=((back-tar)**2).sum(2); A=(col*col).sum(2)*seen
    return (A.sum(1)[None]-2*tar.reshape(len(tar),-1)@(col*seen[...,None]).reshape(len(col),-1).T+((tar*tar).sum(2)-under)@seen.T)+under.sum(1)[:,None]
def film(q,out,L,every,first):
    """one scene as changes. Entries 0: the front plane, 1: the back one. All tiles share 500 places; new ones are chosen so that together they bring the most"""
    B_=L['budget']; tol=B_.get('tolerance',10.)*64; U=max(1,int(every*B_['bytes_a_picture']//17)); U0=int(first//17); V=int(B_.get('at_the_change',100)); P,N,_=q['bi'].shape; last=q.get('last',LAST_FREE)
    S=512; name=[None]*S; where={}; used=np.full(S,-1); where[bytes(64)]=0; name[0]=bytes(64)
    var=np.zeros((S,4,64),np.uint8); slot=np.full((2,N),-1); flp=np.zeros((2,N),int); cpal=np.zeros((2,N),int); pals=[q['LS'][q['fpal']].astype(np.float32),q['LS'][q['bpal']].astype(np.float32)]
    frames=[]; up=0; er=[]; full=0; wr=0; sizes=[]
    for p in range(P):
        start=len(out.d); tar=q['target'][p]; want=[q['fi'][p],q['bi'][p]]; wp=[np.where((want[0]==0).all(1),0,q['fa'][p]),q['ba'][p]]
        keys=[[None]*N,[None]*N]; turn=np.zeros((2,N),int)
        for pl in (0,1):
            v=want[pl].reshape(N,8,8); vs=[v,v[:,:,::-1],v[:,::-1],v[:,::-1,::-1]]
            for c in range(N):
                bs=[x[c].tobytes() for x in vs]; t=min(range(4),key=lambda i:bs[i]); keys[pl][c]=bs[t]; turn[pl,c]=t
        wapp=[pals[pl][wp[pl][:,None],want[pl]] for pl in (0,1)]
        covered=want[0]!=0; wt=[np.ones((N,64),np.float32),(~covered).astype(np.float32)]
        def view(sl,fl_,pa):
            b=pals[1][pa[1][:,None],var[np.maximum(sl[1],0),fl_[1]]]; fi_=var[np.maximum(sl[0],0),fl_[0]]; return np.where((fi_!=0)[...,None],pals[0][pa[0][:,None],fi_],b)
        e_now=((view(slot,flp,cpal)-tar)**2).sum((1,2)) if p else None
        # entries that need something: not there as wanted, and what they hold is no longer good enough
        miss=[[],[]]
        for pl in (0,1):
            if p: held=pals[pl][cpal[pl][:,None],var[np.maximum(slot[pl],0),flp[pl]]]
            for c in range(N):
                if keys[pl][c] in where: continue
                if p and slot[pl,c]>=0 and cpal[pl,c]==wp[pl][c] and (((held[c]-wapp[pl][c])**2).sum(1)*wt[pl][c]).sum()<tol: continue
                miss[pl].append(c)
            miss[pl]=np.array(miss[pl],int)
        visible=np.zeros(S,bool); visible[slot[slot>=0]]=True; visible[0]=True
        for pl in (0,1):
            for c in range(N):
                if keys[pl][c] in where: visible[where[keys[pl][c]]]=True
        free=np.where(~visible[:last+1])[0]; free=free[np.argsort(used[free],kind='stable')]
        # places that are on the screen now, but only in cells that change: they can be written at the very moment of the change (V of them fit into that pause)
        keeps=np.zeros(S,bool)
        for pl in (0,1):
            ms=set(miss[pl].tolist())
            for c in range(N):
                k=keys[pl][c]
                if k in where: keeps[where[k]]=True
                elif c not in ms and slot[pl,c]>=0: keeps[slot[pl,c]]=True
        keeps[0]=True; dead=np.where(visible&~keeps)[0]; dead=dead[dead<=last][:V if p else 0]
        cand=list(dict.fromkeys([keys[pl][c] for pl in (0,1) for c in miss[pl]]))
        m=min(len(cand),len(free)+len(dead),U if p else U0); chosen=[]
        if cand and m:
            safe=np.where(keeps)[0]; sv=var[safe].reshape(-1,64); cv=np.stack([np.stack([x.ravel() for x in flips(np.frombuffer(k,np.uint8))]) for k in cand]).reshape(-1,64)
            E=[]; base=[]
            for pl in (1,0):
                Eb=np.zeros((len(miss[pl]),len(cand)),np.float32); bb=np.zeros(len(miss[pl]),np.float32)
                for pn in np.unique(wp[pl][miss[pl]]):
                    i=np.where(wp[pl][miss[pl]]==pn)[0]; cs=miss[pl][i]
                    for tiles,dst in ((cv,0),(sv,1)):
                        col=pals[pl][pn][tiles]
                        d=errors(col,tar[cs],wt[1][cs]) if pl==1 else front_errors(col,(tiles!=0).astype(np.float32),tar[cs],wapp[1][cs])
                        if dst==0: Eb[i]=d.reshape(len(cs),-1,4).min(2)
                        else: bb[i]=d.min(1)
                E.append(Eb); base.append(bb)
            E=np.concatenate(E); base=np.concatenate(base)
            if p and not len(dead): base=np.minimum(base,np.concatenate([e_now[miss[1]],e_now[miss[0]]]))
            left=np.ones(len(cand),bool)
            for _ in range(m):
                g=np.maximum(0,base[:,None]-E).sum(0); g[~left]=-1; j=int(g.argmax())
                if g[j]<=tol*.5: break
                chosen.append(j); left[j]=False; base=np.minimum(base,E[:,j])
        full+=len(chosen)==(min(U,len(free)) if p else U0) and len(cand)>len(chosen)
        early=F.together(free,min(len(chosen),len(free))); late=np.sort(dead[:len(chosen)-len(early)]); f=np.concatenate([early,late]).astype(int); new={}
        for j,sl in zip(chosen,f):
            k=cand[j]; sl=int(sl)
            if name[sl] is not None: where.pop(name[sl],None)
            name[sl]=k; where[k]=sl; h=np.frombuffer(k,np.uint8); var[sl]=np.stack([x.ravel() for x in flips(h)]); new[sl]=tile16(h)
        def send(at):
            for a,n in F.runs(at,8): out.put(int(a|n<<9).to_bytes(2,'little')+b''.join(new[s] for s in range(a,a+n)))
        send(early); gone=np.isin(slot,late)
        loaded=np.array([s for s in range(S) if name[s] is not None]); lv=var[loaded].reshape(-1,64); ns=slot.copy(); nf=flp.copy(); npal=cpal.copy()
        for pl in (1,0):
            for c in range(N):
                k=keys[pl][c]
                if k in where: ns[pl,c]=where[k]; nf[pl,c]=turn[pl,c]; npal[pl,c]=wp[pl][c]
            ms=np.array([c for c in miss[pl] if keys[pl][c] not in where],int)
            if not len(ms): continue
            for pn in np.unique(wp[pl][ms]):
                cs=ms[wp[pl][ms]==pn]; col=pals[pl][pn][lv]
                if pl==1: d=errors(col,tar[cs],wt[1][cs])
                else: d=front_errors(col,(lv!=0).astype(np.float32),tar[cs],pals[1][npal[1,cs][:,None],var[np.maximum(ns[1,cs],0),nf[1,cs]]])
                j=d.argmin(1); ns[pl,cs]=loaded[j//4]; nf[pl,cs]=j%4; npal[pl,cs]=pn
        changed=(ns!=slot)|(nf!=flp)|(npal!=cpal)
        if p:   # an entry that would look worse than what is there stays
            e_new=((view(ns,nf,npal)-tar)**2).sum((1,2)); changed&=~((e_new>e_now+tol*.25)&~gone.any(0))
            ns=np.where(changed,ns,slot); nf=np.where(changed,nf,flp); npal=np.where(changed,npal,cpal)
        out.put([4,0])
        slot,flp,cpal=ns,nf,npal
        # row by row from the top, so that the writing stays ahead of the picture being drawn: the waiting tiles a row needs first, then the row's map places
        top={int(x):min([int(c)//CW for pl in (0,1) for c in np.nonzero(changed[pl]&(slot[pl]==x))[0]] or [0]) for x in late}
        for y in range(CH):
            send(np.array([x for x in late if top[int(x)]==y],int))
            runs=[(pl,a,n) for pl in (1,0) for a,n in F.runs(np.nonzero(changed[pl][y*CW:(y+1)*CW])[0]+y*CW,20,int(B_.get('map_gap',1)))]
            if not runs: continue
            out.put([6,0])
            for pl,a,n in runs:
                ent=b''
                for c in range(a,a+n): ent+=int(slot[pl,c]|cpal[pl,c]<<q.get('shift',9)|((flp[pl,c]>>1)&1)<<14|(flp[pl,c]&1)<<15).to_bytes(2,'little')
                out.put(int((pl*1024+a//CW*32+a%CW)|n<<11).to_bytes(2,'little')+ent)
            out.put([9,0])
        out.put([6,0])
        out.put([0,0]); used[np.unique(slot)]=p; up+=len(chosen); wr+=int(changed.sum()); sizes.append(len(out.d)-start)
        now=view(slot,flp,cpal); er.append(((now-tar)**2).mean()*3)
        frames.append((var[slot[0],flp[0]].copy(),cpal[0].copy(),var[slot[1],flp[1]].copy(),cpal[1].copy()))
    return dict(frames=frames,uploads=up/P,writes=wr/P,error=float(np.mean(er))**.5,full=full/P,most=max(sizes[1:] or [0]))
def see(q,fr):
    """a picture as the console will draw it (for the worker's eyes only)"""
    fi,fa,bi,ba=fr; col=np.where((fi!=0),q['fpal'][fa[:,None],fi],q['bpal'][ba[:,None],bi]); return F.uncells(q['S'][col].astype(np.uint8),H,W,8,8)
def words12(S,cols): return b''.join((int(round(S[c][0]/17))|int(round(S[c][1]/17))<<4|int(round(S[c][2]/17))<<8).to_bytes(2,'little') for c in cols)
def w12(h): r,g,b=C(h); return (round(r/17)|round(g/17)<<4|round(b/17)<<8).to_bytes(2,'little')
def of(v,k): return v[k] if isinstance(v,list) else v   # a limit: one number, or one for each scene, title and result page
# the film: every piece begins with a word of 16 bits. In the tile parts: place | how many << 9, then the tiles. In the map part: place | how many << 11, then the entries.
# A word with "how many" 0 is a sign: 4 the picture may change now, 6 the map begins, 9 tiles again, 3 go on in the next 64 KB, 0 end of the picture
class Pieces:
    """the film of one scene as its pieces; main puts all of them one after the other, none over the end of a 64 KB bank, no room left between scenes"""
    def __init__(s): s.p=[]; s.d=b''
    def put(s,b): s.p.append(bytes(b)+b'\0'*(len(b)&1)); s.d=range(sum(map(len,s.p)))
def scene(job):
    L,k,draft=job; L={**L,'color':{**L['color'],'candidates':of(L['color'].get('candidates',56),k)},'budget':{n:of(v,k) for n,v in L['budget'].items()}}; ev=L['show']['every'][k]*(8 if draft else 1) if k<4 else 1; steps=list(range(0,600,ev)) if k<4 else [120] if k==4 else [190]
    a=M.render(L,k,steps); out=Pieces()
    if k==4: title(a,L)
    if k==5: results(a,L)
    q=plan(a,L)
    if k==5:
        q['last']=GLYPH_AT-1
        g=b''.join(tile16(np.pad(glyph(ch).astype(np.uint8),((0,1),(0,3)))) for ch in CHARS)
        for i in range(0,len(CHARS),8): n=min(8,len(CHARS)-i); out.put(int(GLYPH_AT+i|n<<9).to_bytes(2,'little')+g[i*16:(i+n)*16])
    r=film(q,out,L,ev,L['budget'].get('first_bytes',17*500) if k<4 else 1<<20)
    S=q['S']; bright=int(np.argmax(S[q['bpal'].ravel()]@[.3,.59,.11]));
    pals=words12(S,q['fpal'].ravel())+words12(S,q['bpal'].ravel())+words12(S,[q['back']])
    pals+=b'\0\0'+words12(S,[q['bpal'].ravel()[bright]])*3+b'\0\0'+w12('ffd040')+w12('140810')+w12('000000')+b'\0\0'+w12('f0e4c8')*3+b'\0\0'+w12('ffd040')*3
    if k<4: out.put([4,0])   # behind the last picture: the console asks for more tiles in the last steps of a scene, there are none
    shots=[see(q,r['frames'][i]) for i in ([len(steps)*j//8 for j in (1,3,5,7)] if k<4 else [0])]
    return dict(k=k,data=out.p,pals=pals,facts={n:v for n,v in r.items() if n!='frames'},see=shots,src=[a[len(a)*j//8] for j in (1,3,5,7)] if k<4 else [a[0]],every=ev,pictures=len(steps),front=q['gain'])
def main(L,cfg,O,draft):
    from PIL import Image; H_=M.H
    with ProcessPoolExecutor(min(4,os.cpu_count())) as X: R=list(X.map(scene,[(L,k,draft) for k in range(6)]))
    sheet=np.zeros((6*H,8*W,3),np.uint8)
    for r in R:
        y=r['k']
        for i,(a,b) in enumerate(zip(r['see'],r['src'])): sheet[y*H:(y+1)*H,i*W:(i+1)*W]=a; sheet[y*H:(y+1)*H,(4+i)*W:(5+i)*W]=b
    os.makedirs(O+'/src',exist_ok=True); Image.fromarray(sheet).save(O+'/preview.png')
    for r in R: f=r['facts']; print(f"{(M.NAMES+['TITLE','RESULTS'])[r['k']]:7s} {r['pictures']} pictures, {sum(map(len,r['data']))//1024} KB, {f['uploads']:.0f} new tiles and {f['writes']:.0f} map places a picture, colour error {f['error']:.1f}, biggest picture {f['most']} bytes, front plane in {r['front']:.0f} of 380 cells"+(f", {f['full']*100:.0f} % of the pictures had to leave something out" if f['full']>.02 else ''))
    if draft: print('draft: look at',O+'/preview.png'); return
    bank=L['rom']['bank']; fm=F.Out(bank); at=[]
    for r in R:
        at.append(len(fm.d))
        for x in r['data']: fm.put(x)
    fm=fm.d
    snd=sound.make(L,H_); open(O+'/src/film.bin','wb').write(fm); open(O+'/src/music.bin','wb').write(snd); num=M.check_number(); pb=len(R[0]['pals']); c=lambda b:','.join(map(str,b)); total=65536+(len(snd)+bank-1)//bank*bank+len(fm)
    D=[f'/* data.h : made by make_ngpc.py from {os.path.basename(cfg)} and the Dreamcast show, don\'t change it */','#define SCREEN_W 160','#define SCREEN_H 152','#define COLS 20','#define STRIDE 32','#define TILE_BYTES 16','#define MAP_BYTES 2','#define TILES 512',f'#define TILES_A_TICK {max(1,min(168,max(of(L["budget"]["bytes_a_picture"],k) for k in range(4))//16))}','#define SPARKS 1',f'#define EXPECT 0x{num}ul',f'#define BANK {bank}',f'#define PAL_BYTES {pb}',f'#define FILM_BYTES {len(fm)}ul',f'#define MUSIC_BYTES {len(snd)}ul','#define TEXT_X 0','#define TEXT_Y 0','#define TEXT_W 20',f'#define CONSOLE "{L["name"].upper()}"',
       '#define LETTER0 0','#define MAP_BIG_ENDIAN 0',f'#define GLYPH_AT {GLYPH_AT}',f'#define GLYPHS "{CHARS}"','#define R_FPS_X 64','#define R_LOW_X 116',f'#define R_ROWS {c(ROWS)}',f'#define RATE {L["sound"]["rate"]}',f'#define MUSIC_TICKS {int(len(snd)/L["sound"]["rate"]*59.95)}',f'#define MUSIC_AT 0x210000ul',f'#define FILM_BANK {1+(len(snd)+bank-1)//bank}',
       f'static const unsigned long film_at[6]={{{c(at)}}};',f'static const unsigned char film_every[4]={{{c(r["every"] for r in R[:4])}}};',f'static const unsigned char palettes[6][{pb}]={{{",".join("{"+c(r["pals"])+"}" for r in R)}}};']
    open(O+'/src/data.h','w').write('\n'.join(D)+'\n')
    for n in ['show.c','logic.h','console_ngpc.c','lib_ngpc.c','build_ngpc.sh','start_ngpc.s','tlcs_ngpc.py']: shutil.copy(H_+'/engine/'+n,O+'/src/'+n)
    open(O+'/build.sh','w').write(f'#!/bin/bash\n# build.sh [OUT] : makes the game from src/\nset -e; O=$(realpath -m "${{1:-$(dirname "$0")/{L["file"]}}}"); cd "$(dirname "$0")/src"; bash build_ngpc.sh "$O"\n'); os.chmod(O+'/build.sh',0o755)
    shutil.copy(cfg,O+'/limits.toml'); json.dump(dict(name=L['name'],file=L.get('file'),group=L.get('group'),core=L.get('core'),check=num,every=L['show']['every'],version=L.get('version',1),film=len(fm),music=len(snd),camera=L['show'].get('camera','still'),color_error=[round(r['facts']['error'],1) for r in R[:4]]),open(O+'/made.json','w'),indent=1)
    print(f"{L['name']}: film {len(fm)//1024} KB, music {len(snd)//1024} KB"+(f", TOO BIG: {total//1024} KB of {L['rom']['most']//1024}" if total>L['rom']['most'] else '')+f"; check number will be {num}; {O}")
