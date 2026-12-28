"""make.py CONSOLE.toml [OUT] [--draft] : from the Dreamcast show and one console's limits to a folder with everything a game needs: pictures as tiles and film, colours, words, music, the check number, and a program that plays it.
OUT/build.sh makes the game if engine/ has a part for this console; else it holds console_new.c with the few functions to fill in. --draft: only every 8th picture, to look at colours quickly.
preview.png in OUT is a drawing made by this computer: for the worker's eyes only, never show it as the console's picture"""
import os
for v_ in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'): os.environ.setdefault(v_,'1')
import sys,re,json,shutil,subprocess,tomllib,hashlib,tempfile,numpy as np
from concurrent.futures import ThreadPoolExecutor,ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import film as F, sound
SHOW=json.load(open(H+'/show/show.json')); NAMES=[s['name'] for s in SHOW['scenes']]
hexrgb=lambda h:np.array([int(h[i:i+2],16) for i in (0,2,4)],np.uint8)
def letters():
    r=re.findall(r'\{([\d,]+)\}',open(H+'/show/letters.h').read()); return np.array([[[int(v)>>x&1 for x in range(8)] for v in l.split(',')[2:10]] for l in r if l.count(',')==11],bool)[:96]
FONT=letters()
def settings(L,k):
    s=L['show']; e=dict(PLAIN='1')
    if k<4 and s.get('camera','still')=='still': e.update(CT='1',**({'LOOPK':'2'} if k==0 else {'LOOPK':'3'} if k==1 else {}))
    if k<4 and s.get('sparks',0): e['NOBITS']='1'
    if k==4: e['NOWORDS']='1'
    if k==2: e.update(SAT='1',GAIN_='1.2')
    e.update({a:str(b) for a,b in s.get('draw',{}).items()}); e.update({a:str(b) for a,b in s.get('draw_'+(NAMES+['TITLE','RESULTS'])[k].lower(),{}).items()}); return e
def render(L,k,steps):
    """the pictures of scene k (4: title, 5: result page) at these steps, n,h,w,3"""
    w,h=L['screen']['size']; every=steps[1]-steps[0] if len(steps)>1 else 1; e=settings(L,k); over=4 if w*h>=30000 else 6
    if L['screen'].get('fit')=='crop': vw=480*w*L['screen'].get('point_width',1)/h; e.update(VX=str((640-vw)/2),VW=str(vw))
    e.update(W=str(w),H=str(h),OVER=str(L['screen'].get('over',over))); key=hashlib.md5(json.dumps([k,steps[0],steps[-1],every,sorted(e.items()),os.path.getmtime(H+'/show/out/hostp')]).encode()).hexdigest()[:12]; C=os.environ.get('PURMARK_CACHE',os.path.join(tempfile.gettempdir(),'purmark-cache')); os.makedirs(C,exist_ok=True); f=f'{C}/{key}.npy'
    if not os.path.exists(f):
        # shared between processes: the later pictures need the steps before them, that is quick
        n=min(4,len(steps)) if len(steps)>8 else 1; parts=np.array_split(np.array(steps),n)
        def one(p): r=subprocess.run([H+'/show/out/hostp',str(k),str(p[0]),str(p[-1]),str(every)],env={**os.environ,**e},capture_output=True,check=True).stdout; return np.frombuffer(r,'u1').reshape(-1,h,w,4)[...,:3]
        with ThreadPoolExecutor(n) as X: a=np.concatenate(list(X.map(one,parts)))
        assert len(a)==len(steps); np.save(f+f'.{os.getpid()}.npy',a); os.replace(f+f'.{os.getpid()}.npy',f)
    return np.load(f).copy()
def write(im,col,row,s,c): # words in the picture, on places of tiles
    for i,ch in enumerate(s):
        g=FONT[ord(ch)-32]; y,x=int(row*8),(col+i)*8
        if 0<=x<=im.shape[1]-8 and y+8<=im.shape[0]: im[y:y+8,x:x+8][g]=c
def bar(a,steps,w,h):
    b=SHOW['bar']; x0,x1=round(b['x']*w/640),round((b['x']+b['w'])*w/640); y0=round(b['y']*h/480); hh=max(4,round(b['h']*h/480)); 
    for im,s in zip(a,steps): im[y0:y0+hh,x0:x1]=hexrgb('140810'); im[y0+1:y0+hh-1,x0+1:x0+1+round((x1-x0-2)*s/SHOW['scene_steps'])]=hexrgb(SHOW['word_colors']['GOLD_'])
def pages(L,k,a):
    w,h=L['screen']['size']; W=w//8; Hh=h//8; C={n:hexrgb(c) for n,c in SHOW['word_colors'].items()}; mid=lambda s:(W-len(s))//2
    if k==4:
        used=set()
        tc=L.get('page',{}).get('title_cat'); from PIL import Image # very low screens: rows y0..y1 (the cat) drawn smaller at y..y+n, to make room for the lines under it
        if tc:
            y0,y1,y,n=tc; part=a[0][y0:y1].copy(); cw=round(w*n/(y1-y0)); x=(w-cw)//2; bg=part[:,:1].copy(); a[0][y0:]=a[0][y0:][:,:1] # the ground behind is bands from side to side
            small=np.asarray(Image.fromarray(part).resize((cw,n),Image.BOX)); b=np.asarray(Image.fromarray(np.broadcast_to(bg,part.shape).copy()).resize((cw,n),Image.BOX)); d=np.abs(small.astype(int)-b.astype(int)).sum(2)>24; a[0][y:y+n,x:x+cw][d]=small[d]
            if L['page'].get('title_flat'): a[0][y+n:]=a[0][y+n:y+n+1,:1] # one ground under the lines: an edge between two bands would strike a line through
        for y,s,c in ((78,'EMULATION BENCHMARKS','BONE_'),(404,L.get('title',L['name']).upper(),'BONE_'),(434,'YOU ARE BEING MEASURED','ROSE'),(462,'VERSION %d'%L.get('version',1),'GREY')):
            r=min(Hh-1,round(y*h/480/8))
            pr=L.get('page',{}).get('title_rows') # own rows for the name, the line under it and the version, where the usual ones touch the cat
            if pr and y>=404: r=pr[(404,434,462).index(y)]; write(a[0],mid(s) if c!='GREY' else L['page'].get('version_col',1),r,s,C[c]); continue
            while r in used: r+=1
            used.add(r)
            if len(s)>W: s=s.replace('YOU ARE BEING ','')
            write(a[0],mid(s) if c!='GREY' else 1,r,s,C[c])
    if k==5:
        pg=L.get('page',{}); cw=min(W,pg.get('width',24)); n=pg.get('height',14); x=(W-cw)//2; y0=max(0,(Hh-n)//2); a[0][y0*8:(y0+n)*8,x*8:(x+cw)*8]=hexrgb('1a0a12')
        if y0: a[0][y0*8:y0*8+2,x*8:(x+cw)*8]=C['ROSE']; a[0][(y0+n)*8-2:(y0+n)*8,x*8:(x+cw)*8]=C['ROSE']
        L['_text']=(x+pg.get('indent',1 if cw>=24 else 0),y0+1,cw)
def tones(L,k,steps,a):
    """[tones] in the limits file, for consoles with very few shades: the light of every point becomes one of the shades by the limits of what it belongs to, so that figures stay apart from what is behind them.
    For every scene a list of [layers, [from which light the 2nd shade, the 3rd, the 4th]]; layers 0: everything, a later line wins where the layer alone shows the same point as the whole picture"""
    T=L['tones'][(NAMES+['TITLE','RESULTS'])[k].lower()]; n=L['color']['colors']; o=np.zeros(a.shape[:3],np.uint8); light=(a@np.array([.3,.59,.11])).astype(np.float32)
    for bits,lim in T:
        v=np.searchsorted(np.array(lim),light,side='right').astype(np.uint8)
        if not bits: o=v; continue
        N=(NAMES+['TITLE','RESULTS'])[k].lower(); b=render({**L,'show':{**L['show'],'draw_'+N:{**L['show'].get('draw_'+N,{}),'LAYERS':bits|65536}}},k,steps); own=(np.abs(b.astype(np.int16)-a).sum(-1)<4)&(b.sum(-1)>30); o[own]=v[own]
    return np.repeat((o*(255//(n-1)))[...,None],3,-1)
def scene(job):
    L,k,draft=job; w,h=L['screen']['size']; cw,ch=L['screen']['cell']
    ev=L['show']['every'][k]*(8 if draft else 1) if k<4 else 1; steps=list(range(0,600,ev)) if k<4 else [120] if k==4 else [190]; a=render(L,k,steps)
    if L.get('tones'): a=tones(L,k,steps,a)
    if k<4: bar(a,steps,w,h)
    pages(L,k,a); fixed=L['color'].get('palette'); fixed=[fixed] if fixed and not isinstance(fixed[0],list) else fixed; col={**L['color'],'even':L['page']['even']} if k==5 and 'even' in L.get('page',{}) else L['color'] # the result page may keep its panel black
    q=F.quantize(a,col,cw,ch,fixed); out=F.Out(L['rom']['bank']); l=L; t={}
    if k==5: # room for the letters
        S=q['S']; P=q['palettes']; d=lambda p,c:[((S[x]-hexrgb(c))**2).sum() for x in p]; pn=int(np.argmin([min(d(p,'f0e4c8'))+min(d(p,'1a0a12')) for p in P])); fg,bg=int(np.argmin(d(P[pn],'f0e4c8'))),int(np.argmin(d(P[pn],'1a0a12')))
        if L['color']['space']=='grey' and L['color']['mode']=='sets': # the greys are spread out: the ground of a letter is the grey the empty panel really became
            c0=L['_text'][1]*(w//cw)+L['_text'][0]; g0=P[q['pal'][0,c0]][int(np.bincount(q['idx'][0,c0].ravel()).argmax())]; pn=max((n for n,p in enumerate(P) if g0 in p),key=lambda n:max(P[n])); bg=P[pn].index(g0); fg=int(np.argmax(P[pn]))
        t=dict(text=L.pop('_text'),letter_pal=pn)
        g=[F.tilebytes(np.where(x,fg,bg),L['tiles']['format'],8,8) for x in FONT[:64]] if cw==8 and ch==8 else []
        if not L['tiles'].get('bitmap'): l={**L,'tiles':{**L['tiles'],'count':L['tiles']['count']-64}}; first=l['tiles']['count']; t['font']=first; [out.put(bytes([1,8])+int(first+i).to_bytes(2,'little')+b''.join(g[i:i+8])) for i in range(0,64,8)]
        else: t['glyphs']=b''.join(g)
    r=F.film(q,out,l,ev,L['budget'].get('first_bytes',28*L['budget']['bytes_a_picture']) if k<4 else 1<<30); see=[F.picture(q,r['frames'][i],h,w,cw,ch) for i in ([len(steps)*j//8 for j in (1,3,5,7)] if k<4 else [0])]
    return dict(k=k,data=bytes(out.d),pal=q['palettes'],S=q['S'],facts={n:v for n,v in r.items() if n!='frames'},see=see,every=ev,pictures=len(steps),**t)
def palbytes(L,pals,S):
    c=L['color']; o=b''
    for p in pals:
        for x in list(p)+[p[0]]*(c['colors']-len(p)):
            r,g,b=S[x]; q=lambda v,n:int(round(v*((1<<n)-1)/255)); s=c['space']
            if s=='rgb222': o+=bytes([q(r,2)|q(g,2)<<2|q(b,2)<<4])
            elif s=='rgb555': o+=(q(r,5)|q(g,5)<<5|q(b,5)<<10).to_bytes(2,'little')
            elif s=='rgb444': o+=(q(r,4)|q(g,4)<<4|q(b,4)<<8).to_bytes(2,'little')
            elif s=='rgb333': o+=(q(b,3)<<9|q(g,3)<<5|q(r,3)<<1).to_bytes(2,'big') # Mega Drive
            else: o+=bytes([c.get('numbers',list(range(len(S))))[x]&255])
    return o
def check_number():
    """what logic.h comes to on every console"""
    t=tempfile.mkdtemp(); open(t+'/a.c','w').write('#include <stdio.h>\ntypedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16;\n#define ZP\n#define NB 10\n#include "logic.h"\nint main(void){ck=ch=0; for (int k=0;k<4;k++){logic_start(k); while(step<600) logic();} printf("%04X%04X",ch,ck);}'); subprocess.run(['gcc','-w','-fwrapv','-I',H+'/engine',t+'/a.c','-o',t+'/a'],check=True); r=subprocess.run([t+'/a'],capture_output=True,text=True).stdout; shutil.rmtree(t); return r
def main():
    from PIL import Image; A=[a for a in sys.argv[1:] if not a.startswith('--')]; draft='--draft' in sys.argv; L=tomllib.load(open(A[0],'rb')); slug=os.path.basename(A[0])[:-5]; O=os.path.abspath(A[1] if len(A)>1 else 'made/'+slug); w,h=L['screen']['size']
    if not os.path.exists(H+'/show/out/hostp'): sys.exit('first: show/build.sh DREAMCAST_SOURCE')
    if not L.get('tiles'): sys.exit('no [tiles] in '+A[0]+': use figures.py (sprites, small cartridges) or lines.py (consoles that draw lines)')
    if os.path.exists(H+f"/engine/make_{L.get('engine')}.py"): sys.path.insert(0,H+'/engine'); return __import__('make_'+L['engine']).main(L,A[0],O,draft) # a console that can't do with tiles has its own maker
    with ProcessPoolExecutor(min(4,os.cpu_count())) as X: R=list(X.map(scene,[(L,k,draft) for k in range(6)]))
    W_=max(320,w)*0+w; sheet=np.zeros((5*h+12,4*w,3),np.uint8)
    for r in R[:4]: sheet[r['k']*h:(r['k']+1)*h]=np.hstack(r['see'])
    sheet[4*h:5*h,:w]=R[4]['see'][0]; sheet[4*h:5*h,w:2*w]=R[5]['see'][0]
    for i,s in enumerate('DRAWING BY THE COMPUTER, NOT THE CONSOLE'): 
        if i*8+8<=4*w: sheet[5*h+2:5*h+10,i*8:i*8+8][FONT[ord(s)-32]]=255
    os.makedirs(O+'/src',exist_ok=True); Image.fromarray(sheet).save(O+'/preview.png'); err=[r['facts']['error'] for r in R[:4]]
    for r in R[:4]: f=r['facts']; print(f"{NAMES[r['k']]:7s} {r['pictures']} pictures, {len(r['data'])//1024} KB, {f['uploads']:.0f} new tiles and {f['writes']:.0f} map places a picture, colour error {f['error']:.1f}"+(f", {f['full']*100:.0f} % of the pictures had to leave something out" if f['full']>.02 else ''))
    if draft: print('draft: look at',O+'/preview.png'); return
    D=F.Out(0); film=bytearray(); at=[]; bank=L['rom']['bank']
    for r in R: 
        film+=bytes(-len(film)%(bank or 4)); at.append(len(film)); film+=r['data']
    open(O+'/src/film.bin','wb').write(film); snd=sound.make(L,H); open(O+'/src/music.bin','wb').write(snd); total=len(film)+len(snd); most=L['rom']['most']; num=check_number(); T=R[5]; ts=R[0]['facts']['tile']; tx,ty,tw=T['text']
    c=lambda b:','.join(map(str,b)); pals=[palbytes(L,r['pal'],r['S']) for r in R]; pb=max(map(len,pals)); en=lambda n:F.entry(L['map'],T['font']+n,T['letter_pal']) if 'font' in T else b'\0'
    H_=[f'/* data.h : made by make.py from {os.path.basename(A[0])} and the Dreamcast show, don\'t change it */',f'#define SCREEN_W {w}',f'#define SCREEN_H {h}',f'#define COLS {w//L["screen"]["cell"][0]}',f'#define STRIDE {L["map"].get("stride",w//L["screen"]["cell"][0]) if not L["tiles"].get("bitmap") else w//L["screen"]["cell"][0]} /* map places from one row to the next */',f'#define TILE_BYTES {ts}',f'#define MAP_BYTES {L["map"]["bytes"] if not L["tiles"].get("bitmap") else 0}',f'#define TILES {L["tiles"].get("count",0)}',f'#define TILES_A_TICK {max(1,L["budget"]["bytes_a_picture"]//ts)}',f'#define SPARKS {int(bool(L["show"].get("sparks",0)))}',f'#define EXPECT 0x{num}ul',f'#define BANK {bank}',f'#define PAL_BYTES {pb}',f'#define FILM_BYTES {len(film)}ul',f'#define MUSIC_BYTES {len(snd)}ul',f'#define TEXT_X {tx}',f'#define TEXT_Y {ty}',f'#define TEXT_W {tw}',f'#define CONSOLE "{L["name"].upper()}"',
     f'static const unsigned long film_at[6]={{{c(at)}}};',f'static const unsigned char film_every[4]={{{c(r["every"] for r in R[:4])}}};',f'static const unsigned char palettes[6][{pb}]={{{",".join("{"+c(p+bytes(pb-len(p)))+"}" for p in pals)}}};']
    if 'font' in T: b0=en(0); step=int.from_bytes(en(1),L['map'].get('order','little'))-int.from_bytes(b0,L['map'].get('order','little')); H_+=[f'#define LETTER0 {int.from_bytes(b0,L["map"].get("order","little"))} /* map entry of the space; the next letter is one more */',f'#define MAP_BIG_ENDIAN {int(L["map"].get("order")=="big")}']; assert step==1
    else: H_.append(f'static const unsigned char glyphs[{len(T["glyphs"])}]={{{c(T["glyphs"])}}};')
    open(O+'/src/data.h','w').write('\n'.join(H_)+'\n'); eng=L.get('engine')
    b_=H+f'/engine/build_{eng}.sh'; z80=eng and os.path.exists(b_) and 'logic_z80' in open(b_).read()
    for n in ['show.c','logic.h']+(['logic_z80.s'] if z80 or not os.path.exists(b_) else [])+[f for f in os.listdir(H+'/engine') if eng and re.fullmatch(rf'(console|start|build|link)_{eng}\..*',f)]: shutil.copy(H+'/engine/'+n,O+'/src/'+n)
    if not eng or not os.path.exists(H+f'/engine/build_{eng}.sh'): shutil.copy(H+'/engine/console_new.c',O+'/src/console_new.c'); print('no engine part for this console yet: fill in',O+'/src/console_new.c')
    else: open(O+'/build.sh','w').write(f'#!/bin/bash\n# build.sh [OUT] : makes the game from src/\nset -e; O=$(realpath -m "${{1:-$(dirname "$0")/{L["file"]}}}"); cd "$(dirname "$0")/src"; bash build_{eng}.sh "$O"\n'); os.chmod(O+'/build.sh',0o755)
    shutil.copy(A[0],O+'/limits.toml'); json.dump(dict(name=L['name'],file=L.get('file'),group=L.get('group'),core=L.get('core'),check=num,every=L['show']['every'],version=L.get('version',1),film=len(film),music=len(snd),camera=L['show'].get('camera','still'),color_error=[round(e,1) for e in err]),open(O+'/made.json','w'),indent=1)
    print(f"{L['name']}: film {len(film)//1024} KB, music {len(snd)//1024} KB"+(f", TOO BIG for {most//1024} KB: raise [show] every or [budget] tolerance" if total>most-32768 else '')+f"; check number will be {num}; {O}")
if __name__=='__main__': main()
