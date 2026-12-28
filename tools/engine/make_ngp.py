"""make_ngp.py : the first Neo Geo Pocket's maker (grey), called by make.py. The picture chip is the Color's (make_ngpc.py: two planes of 8 x 8 tiles with 3 colours and "see through", 512 tiles),
but there are only 8 greys, and each plane has TWO lists of 3 greys, for a whole scene. The pictures of the Dreamcast show are turned into grey with a curve for each scene ([tone]),
close greys are joined into flat areas, and the four lists of the planes and the grey behind them are found by trying every one. The film is made by make_ngpc.py's own film()"""
import os,json,shutil,itertools,numpy as np
from concurrent.futures import ProcessPoolExecutor
import make as M, film as F, sound, make_ngpc as N

W,H=N.W,N.H
S=np.array([[(2*i+1)*17]*3 for i in range(8)])     # what the emulator shows, dark to light; the console's own number is 7-i
NP=2
SCENES=['flight','race','crowd','battle','title','results']
def grey(a,L=None,k=0):
    """brightness, as television weighs red, green and blue; a scene can weigh them its own way (numbers 4 to 6 of its [tone]), where two things of the show are the same grey"""
    t=L['tone'][SCENES[k]] if L else []; return a@np.array(t[3:6] if len(t)>3 else [.299,.587,.114])
def tone(g,L,k):
    """brightness 0..255 -> shade 0..7. The curve: [what becomes black, what becomes white, bend]"""
    lo,hi,gm=L['tone'][SCENES[k]][:3]; return np.round(np.clip((g-lo)/(hi-lo),0,1)**gm*7).astype(np.uint8)
def median(g,d):
    """takes grain out: a point goes to the middle value of its 3 x 3 where that is near (under d), edges stay"""
    if not d: return g
    pad=np.pad(g,((0,0),(1,1),(1,1)),mode='edge'); m=np.median(np.stack([pad[:,y:y+g.shape[1],x:x+g.shape[2]] for y in range(3) for x in range(3)]),0)
    return np.where(np.abs(m-g)<d,m,g)
def calm(q,n):
    """a shade with fewer than n of its 8 neighbours like it, and one step from what most have, goes over to that: no single dots in flat areas, lines and eyes stay"""
    for _ in range(2 if n else 0):
        pad=np.pad(q,((0,0),(1,1),(1,1)),mode='edge'); nb=np.stack([pad[:,y:y+q.shape[1],x:x+q.shape[2]] for y in range(3) for x in range(3)])
        count=np.stack([(nb==s).sum(0) for s in range(8)]); best=count.argmax(0).astype(np.uint8); own=(nb==q).sum(0)-1
        q=np.where((own<n)&(np.abs(best.astype(int)-q)<=1),best,q)
    return q
def unbrick(a,g,L,k,steps):
    """a wall of small bricks is only blotches in 8 greys: the scene is drawn once more with the room alone, and the grain of its wall is taken off wherever the wall shows
    (also through the beam of light). Figures, microphone and the folds of the curtains stay as they are"""
    w=L.get('wall',{}).get(SCENES[k])
    if not w: return g
    room=M.render({**L,'show':{**L['show'],'draw_'+SCENES[k]:{**L['show'].get('draw_'+SCENES[k],{}),'LAYERS':w['layer']}}},k,steps); r=grey(room,L,k); n=w['size']//2
    pad=np.pad(r,((0,0),(n,n),(n,n)),mode='edge'); flat=np.concatenate([np.median(np.stack([pad[p:p+8,y:y+H,x:x+W] for y in range(2*n+1) for x in range(2*n+1)]),0) for p in range(0,len(r),8)])
    brick=room[...,1].astype(int)*w['not_red']>room[...,0]      # the curtains are red through and through
    return np.where(brick&(np.abs(g-r)<w['near']),g-(r-flat),g)
# ---- the lists of greys
def lists(hist,LS):
    """hist: cells x 8. Gives the grey behind, the back lists (2 x 3), the front lists (2 x 3)"""
    D=((LS[:,None]-LS[None])**2).sum(2).astype(np.float32); T=list(itertools.combinations(range(8),3)); R=np.stack([D[:,list(t)].min(1) for t in T])   # list x shade
    u,cnt=np.unique(hist,axis=0,return_counts=True); h=(u*cnt[:,None]**.85).astype(np.float32)
    pa,pb=np.triu_indices(len(T),0)
    def pair(R_,other):       # other: 2 x shade, what the other plane reaches; R_: list x shade, what a list of this plane reaches. The best two lists
        e=np.minimum(h@np.minimum(R_,other[0]).T,h@np.minimum(R_,other[1]).T)    # cells x list
        keep=np.argsort(e.sum(0))[:8].tolist()+list(range(len(T))); keep=np.unique(keep); tot=np.zeros(len(pa),np.float64)
        for i in range(0,len(h),500): tot+=np.minimum(e[i:i+500][:,pa],e[i:i+500][:,pb]).sum(0,dtype=np.float64)
        j=int(tot.argmin()); return float(tot[j]),[T[pa[j]],T[pb[j]]]
    best=None
    for back in range(8):
        Rb=np.minimum(R,D[:,back])
        for start in (((1,3,6),(2,4,7)),((0,2,4),(3,5,7))):
            front=list(start); last=1e99
            for _ in range(5):
                _,B=pair(Rb,np.stack([D[:,list(t)].min(1) for t in front])); e,front=pair(R,np.stack([np.minimum(D[:,list(t)].min(1),D[:,back]) for t in B]))
                if e>=last*.999: break
                last=e
            if best is None or e<best[0]: best=(e,back,B,front)
    return best[1:]
def plan(q,L):
    """q: pictures as shades 0..7. What every plane should show"""
    LS=F.lab(S,0.); c=F.cells(q,8,8); P,n,_=c.shape; hist=np.stack([(c==k).sum(2) for k in range(8)],2).reshape(-1,8)
    back,B,Fr=lists(hist,LS); D=((LS[:,None]-LS[None])**2).sum(2).astype(np.float32); bl=[[back,*t] for t in B]; fl=[[back,*t] for t in Fr]   # number 0 is "see through"
    bn=np.stack([D[:,t].min(1) for t in bl]); fn=np.stack([D[:,t[1:]].min(1) for t in fl]); E=np.minimum(bn[:,None],fn[None]).reshape(NP*NP,-1)
    h=hist.astype(np.float32); e=h@E.T; only=h@bn.T; k=e.argmin(1); a,f=k//NP,k%NP; use=only.min(1)-e[np.arange(len(e)),k]>L['budget'].get('front_gain',90.)*8
    a=np.where(use,a,only.argmin(1)).reshape(P,n); f=f.reshape(P,n); use=use.reshape(P,n)
    btab=np.stack([D[:,t].argmin(1) for t in bl]).astype(np.uint8); ftab=np.stack([D[:,t[1:]].argmin(1)+1 for t in fl]).astype(np.uint8)
    bi=btab[a[...,None],c]; fi=ftab[f[...,None],c]
    worse=D[c,np.array([x[1:] for x in fl])[f[...,None],np.maximum(fi.astype(int)-1,0)]]>=D[c,np.array(bl)[a[...,None],bi]]
    fi=np.where(worse|~use[...,None],0,fi).astype(np.uint8)
    return dict(S=S,LS=LS,back=back,bpal=np.array(bl),fpal=np.array(fl),bi=bi,fi=fi,ba=a,fa=np.where(use,f,0),target=LS[c].astype(np.float32),gain=float(np.mean(use.sum(1))),shift=13)
# ---- the pages: the art first, the letters onto the finished shades
def title_art(a,L):
    from PIL import Image
    im=a[0]; y0,y1,y,n=L['page']['title_cat']; part=im[y0:y1].copy(); cw=round(W*n/(y1-y0)); x=(W-cw)//2; bg=part[:,:1].copy(); im[y0:]=im[y0:][:,:1]
    small=np.asarray(Image.fromarray(part).resize((cw,n),Image.LANCZOS)); b=np.asarray(Image.fromarray(np.broadcast_to(bg,part.shape).copy()).resize((cw,n),Image.LANCZOS)); d=np.abs(small.astype(int)-b.astype(int)).sum(2)>30; im[y:y+n,x:x+cw][d]=small[d]
def title_words(q,L):
    ys=L['page']['title_rows']
    for y,s,c in ((ys[0],'EMULATION BENCHMARKS',7),(ys[1],'NEO GEO POCKET',7),(ys[2],'YOU ARE BEING MEASURED',5),(ys[3],'VERSION %d'%L.get('version',1),4)):
        N.words(q[0],N.center(s) if not s.startswith('VERSION') else 6,y,s,c,shadow=0)
def result_words(q,L):
    im=q[0]; x0,y0,x1,y1=N.PANEL; im[y0:y1,x0:x1]=0; im[y0-1,x0:x1]=5; im[y1,x0:x1]=5
    w=lambda x,y,s,c:N.words(im,x,y,s,c,shadow=None)
    w(N.center('YOU HAVE BEEN MEASURED'),13,'YOU HAVE BEEN MEASURED',7)
    w(14,28,'SCENE',4); w(58,28,'GAME FPS',4); w(110,28,'LOWEST',4)
    for k,s in enumerate(('FLIGHT','RACE','CROWD','BATTLE')): w(14,N.ROWS[k],s,6)
    w(N.center('SPEED % = 4203/SEC'),87,'SPEED % = 4203/SEC',6); w(N.center('SAME RUN CHECK'),101,'SAME RUN CHECK',4); w(N.center('NEO GEO POCKET'),136,'NEO GEO POCKET',4)
reg=lambda cols:bytes(7-int(c) for c in cols)
def of(v,k): return v[k] if isinstance(v,list) else v
def scene(job):
    L,k,draft=job; L={**L,'budget':{n:of(v,k) for n,v in L['budget'].items()}}; ev=L['show']['every'][k]*(8 if draft else 1) if k<4 else 1; steps=list(range(0,600,ev)) if k<4 else [120] if k==4 else [190]
    a=M.render(L,k,steps); out=N.Pieces()
    if k==4: title_art(a,L)
    g=unbrick(a,grey(a,L,k),L,k,steps)
    for _ in range(L['budget'].get('median_passes',1)): g=median(g,L['budget'].get('median',0))
    s=calm(tone(g,L,k),L['budget'].get('calm',0))
    if k==4: title_words(s,L)
    if k==5: result_words(s,L)
    q=plan(s,L)
    if k==5:
        q['last']=N.GLYPH_AT-1
        g=b''.join(N.tile16(np.pad(N.glyph(ch).astype(np.uint8),((0,1),(0,3)))) for ch in N.CHARS)
        for i in range(0,len(N.CHARS),8): n=min(8,len(N.CHARS)-i); out.put(int(N.GLYPH_AT+i|n<<9).to_bytes(2,'little')+g[i*16:(i+n)*16])
    r=N.film(q,out,L,ev,L['budget'].get('first_bytes',17*500) if k<4 else 1<<20)
    # front, back, behind; sprites: list 0 the sparks and the lower numbers (light grey), list 1 the time bar and the upper numbers (white, and black for the rest of the bar)
    pals=reg(q['fpal'][:,1:].ravel())+reg(q['bpal'][:,1:].ravel())+reg([q['back']])+reg([6,6,6,7,0,0])+b'\0'
    if k<4: out.put([4,0])
    shots=[N.see(q,r['frames'][i]) for i in ([len(steps)*j//8 for j in (1,3,5,7)] if k<4 else [0])]
    src=[S[s[len(s)*j//8]].astype(np.uint8) for j in (1,3,5,7)] if k<4 else [S[s[0]].astype(np.uint8)]
    return dict(k=k,data=out.p,pals=pals,facts={n:v for n,v in r.items() if n!='frames'},see=shots,src=src,every=ev,pictures=len(steps),front=q['gain'],lists=(q['back'],q['bpal'][:,1:].tolist(),q['fpal'][:,1:].tolist()))
def main(L,cfg,O,draft):
    from PIL import Image; H_=M.H
    with ProcessPoolExecutor(min(4,os.cpu_count())) as X: R=list(X.map(scene,[(L,k,draft) for k in range(6)]))
    sheet=np.zeros((6*H,8*W,3),np.uint8)
    for r in R:
        y=r['k']
        for i,(a,b) in enumerate(zip(r['see'],r['src'])): sheet[y*H:(y+1)*H,i*W:(i+1)*W]=a; sheet[y*H:(y+1)*H,(4+i)*W:(5+i)*W]=b
    os.makedirs(O+'/src',exist_ok=True); Image.fromarray(sheet).save(O+'/preview.png')
    for r in R: f=r['facts']; print(f"{(M.NAMES+['TITLE','RESULTS'])[r['k']]:7s} {r['pictures']} pictures, {sum(map(len,r['data']))//1024} KB, {f['uploads']:.0f} new tiles and {f['writes']:.0f} map places a picture, colour error {f['error']:.1f}, biggest picture {f['most']} bytes, front plane in {r['front']:.0f} of 380 cells, greys {r['lists']}"+(f", {f['full']*100:.0f} % of the pictures had to leave something out" if f['full']>.02 else ''))
    if draft: print('draft: look at',O+'/preview.png'); return
    bank=L['rom']['bank']; fm=F.Out(bank); at=[]
    for r in R:
        at.append(len(fm.d))
        for x in r['data']: fm.put(x)
    fm=fm.d
    snd=sound.make(L,H_); open(O+'/src/film.bin','wb').write(fm); open(O+'/src/music.bin','wb').write(snd); num=M.check_number(); pb=len(R[0]['pals']); c=lambda b:','.join(map(str,b)); total=65536+(len(snd)+bank-1)//bank*bank+len(fm)
    D=[f'/* data.h : made by make_ngp.py from {os.path.basename(cfg)} and the Dreamcast show, don\'t change it */','#define SCREEN_W 160','#define SCREEN_H 152','#define COLS 20','#define STRIDE 32','#define TILE_BYTES 16','#define MAP_BYTES 2','#define TILES 512',f'#define TILES_A_TICK {max(1,min(168,max(of(L["budget"]["bytes_a_picture"],k) for k in range(4))//16))}','#define SPARKS 1',f'#define EXPECT 0x{num}ul',f'#define BANK {bank}',f'#define PAL_BYTES {pb}',f'#define FILM_BYTES {len(fm)}ul',f'#define MUSIC_BYTES {len(snd)}ul','#define TEXT_X 0','#define TEXT_Y 0','#define TEXT_W 20',f'#define CONSOLE "{L["name"].upper()}"',
       '#define LETTER0 0','#define MAP_BIG_ENDIAN 0',f'#define GLYPH_AT {N.GLYPH_AT}',f'#define GLYPHS "{N.CHARS}"','#define R_FPS_X 64','#define R_LOW_X 116',f'#define R_ROWS {c(N.ROWS)}',f'#define RATE {L["sound"]["rate"]}',f'#define MUSIC_TICKS {int(len(snd)/L["sound"]["rate"]*59.95)}',f'#define MUSIC_AT 0x210000ul',f'#define FILM_BANK {1+(len(snd)+bank-1)//bank}',
       f'static const unsigned long film_at[6]={{{c(at)}}};',f'static const unsigned char film_every[4]={{{c(r["every"] for r in R[:4])}}};',f'static const unsigned char palettes[6][{pb}]={{{",".join("{"+c(r["pals"])+"}" for r in R)}}};']
    open(O+'/src/data.h','w').write('\n'.join(D)+'\n')
    for n in ['show.c','logic.h','console_ngpc.c','lib_ngpc.c','build_ngp.sh','build_ngpc.sh','start_ngpc.s','tlcs_ngpc.py']: shutil.copy(H_+'/engine/'+n,O+'/src/'+n)
    open(O+'/build.sh','w').write(f'#!/bin/bash\n# build.sh [OUT] : makes the game from src/\nset -e; O=$(realpath -m "${{1:-$(dirname "$0")/{L["file"]}}}"); cd "$(dirname "$0")/src"; bash build_ngp.sh "$O"\n'); os.chmod(O+'/build.sh',0o755)
    shutil.copy(cfg,O+'/limits.toml'); json.dump(dict(name=L['name'],file=L.get('file'),group=L.get('group'),core=L.get('core'),check=num,every=L['show']['every'],version=L.get('version',1),film=len(fm),music=len(snd),camera=L['show'].get('camera','still'),color_error=[round(r['facts']['error'],1) for r in R[:4]]),open(O+'/made.json','w'),indent=1)
    print(f"{L['name']}: film {len(fm)//1024} KB, music {len(snd)//1024} KB"+(f", TOO BIG: {total//1024} KB of {L['rom']['most']//1024}" if total>L['rom']['most'] else '')+f"; check number will be {num}; {O}")
