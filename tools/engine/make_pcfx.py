"""make_pcfx.py : the part of make.py for the PC-FX. Its pictures are too large and too many for tiles: whole pictures of 256 colours, each as changes from the one before (LZ4 blocks, pack_pcfx.c), read from the disc while they play.
The same renderer, camera, bar and words as every console (make.py)."""
import os,sys,json,shutil,subprocess,tempfile,hashlib,numpy as np
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,H)
import make as M, film as F
W,HH=256,240; MUSIC_LBA=128; CHUNK=32768; RING=0x20000*2 # bytes of the voice's ring in picture memory

def packer():
    """pack_pcfx.c, built once"""
    c=H+'/engine/pack_pcfx.c'; t=os.path.join(tempfile.gettempdir(),'purmark-pack-'+hashlib.md5(open(c,'rb').read()).hexdigest()[:8])
    if not os.path.exists(t): subprocess.run(['gcc','-O3','-w',c,'-o',t+f'.{os.getpid()}'],check=True); os.replace(t+f'.{os.getpid()}',t)
    return t

def console_colours():
    """all 65536 colours of the colour chip as the screen shows them: number = Y<<8 | U<<4 | V"""
    n=np.arange(65536); y=(n>>8).astype(float); u=((n&0xF0)-128).astype(float); v=(((n&15)<<4)-128).astype(float)
    r=y+np.trunc(-0.000039457*u+1.139828*v); g=y+np.trunc(-0.394610*u-0.580501*v); b=y+np.trunc(2.032*u-0.000481*v)
    return np.clip(np.stack([r,g,b],1),0,255)

def palette(rgb,w,n,keep_black=True):
    """n colours of the console for colours rgb with weight w: their numbers"""
    S=console_colours(); LS=F.lab(S).astype(np.float32); L=F.lab(rgb).astype(np.float32); bb=(LS*LS).sum(1); snap=np.empty(len(L),int)
    for i in range(0,len(L),256): snap[i:i+256]=(bb-2*L[i:i+256]@LS.T).argmin(1)
    cand=np.unique(snap); pick=F.reduce(L.astype(float),w,n,F.lab(S[cand])); return cand[pick],S

def scene(job):
    L,k,draft=job; ev=L['show']['every'][k]*(8 if draft else 1) if k<4 else 1; steps=list(range(0,600,ev)) if k<4 else [120] if k==4 else [190]
    a=M.render(L,k,steps)
    if k==4: a[:,:-4]=a[:,4:].copy() # the title a little higher: the name stays clear of the cat's chin
    if k<4: M.bar(a,steps,W,HH)
    if k==4: M.pages({**L,'screen':{**L['screen'],'size':[W,232]}},k,a[:,4:236]) # the console shows 232 of its 240 lines: the title's words stay inside them
    else: M.pages(L,k,a)
    code=(a[...,0].astype(np.uint32)<<16)|(a[...,1].astype(np.uint32)<<8)|a[...,2]; u,inv,cnt=np.unique(code,return_inverse=True,return_counts=True); inv=inv.reshape(code.shape)
    rgb=np.stack([u>>16,u>>8&255,u&255],1).astype(float); w=cnt**.62
    if k==5: # the two colours of the letters have to be there
        extra=np.array([[0xf0,0xe4,0xc8],[0x1a,0x0a,0x12]],float); rgb=np.concatenate([rgb,extra]); w=np.concatenate([w,[w.sum(),w.sum()]])
    pal,S=palette(rgb,w,L['color']['colors']); lab=F.lab(S[pal]); near=F.near(F.lab(rgb),lab); idx=(near[inv]+1).astype(np.uint8)
    err=float(np.sqrt(((F.lab(rgb[:len(u)])-lab[near[:len(u)]])**2).sum(1)@cnt/cnt.sum()))
    show=np.concatenate([[0],S[pal].astype(int)@[65536,256,1]]) # colour of each number, to draw preview.png
    out=dict(k=k,every=ev,pictures=len(steps),pal=np.concatenate([[0x0088],pal,np.full(255-len(pal),0x0088)]).astype('<u2').tobytes(),err=err,
             see=[np.stack([(show[idx[len(steps)*j//8]]>>s)&255 for s in (16,8,0)],-1).astype(np.uint8) for j in ((1,3,5,7) if k<4 else (0,))])
    if k==5:
        ink=lambda c:int(F.near(F.lab(np.array([c],float)),lab)[0])+1
        out['ink']=(ink([0xf0,0xe4,0xc8]),ink([0x1a,0x0a,0x12])); out['text']=L.pop('_text')
    if not draft:
        # the left point of two is the high byte of the 16 bits. Every line is kept mirrored, and the console writes it from its end to its start: no byte has to be swapped,
        # and a picture that has moved by one point is still the same bytes, moved by one
        idx=idx.copy(); idx[:,:4]=0; idx[:,-4:]=0 # the console shows 232 lines: nothing is spent on the others
        sw=idx[:,:,::-1].reshape(len(steps),HH*W); d=bytearray(); big=0
        trade=[(v if isinstance(v,list) else [v]*4)[min(k,3)] for v in (L['budget'].get('cycles_a_byte',25),L['budget'].get('cycles_a_run',110))]
        o=subprocess.run([packer(),*map(str,trade)],input=sw.tobytes(),capture_output=True,check=True).stdout; at=0
        for f,p in enumerate(sw):
            n=int.from_bytes(o[at:at+4],'little'); c=o[at+4:at+4+n]; at+=4+n
            # which pieces of 32 points differ from the picture three before: that one is still in the KING buffer this one goes to
            bits=(p!=sw[f-3]).reshape(-1,32).any(1) if f>=3 else np.ones(HH*W//32,bool)
            d+=n.to_bytes(4,'little')+np.packbits(bits,bitorder='little').tobytes()+c+bytes(-n%4); big=max(big,n)
        assert big+248<=CHUNK,'a picture is larger than the console part can take'
        out['data']=bytes(d); out['largest']=big
    return out

def adpcm(x):
    """4 bits a sample, as the KING chip's voice decodes it (with its straight line between two samples). Low 4 bits first"""
    STEP=[16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552]; MOVE=[-1,-1,-1,-1,2,4,6,8]
    p=i=0; o=bytearray(len(x))
    for n,v in enumerate(x):
        d=v-p; s=8 if d<0 else 0; st=STEP[i]; q=int(abs(d)/st-.5); q=7 if q>7 else 0 if q<0 else q; e=((st*(q+1))>>1)*2
        p+=-e if s else e; p=16383 if p>16383 else -16384 if p<-16384 else p; i+=MOVE[q]; i=0 if i<0 else 48 if i>48 else i; o[n]=s|q
    while len(o)%4: o.append(8 if len(o)&1 else 0)
    a=np.frombuffer(bytes(o),np.uint8).reshape(-1,4).astype(np.uint16); return (a[:,0]|a[:,1]<<4|a[:,2]<<8|a[:,3]<<12).astype('<u2').tobytes()

def music(L):
    s=L['sound']; G=s.get('gain',[1.]*4)
    w=os.environ.get('MUSIC') or H+'/show/out/music.wav'; assert os.path.exists(w),'the recording is missing: show/build.sh puts it at show/out/music.wav'
    f='volume='+'+'.join(f"{G[k]}*between(t\\,{a}\\,{b})" for k,(a,b) in enumerate(((0,14.5),(14.5001,25),(25.0001,35.5),(35.5001,60))))+':eval=frame,alimiter=limit=0.85:level=false'
    r=subprocess.run(['ffmpeg','-v','error','-i',w,'-t','46','-ac','1','-ar',str(s['rate']),'-af',f,'-f','s16le','-'],capture_output=True,check=True).stdout
    x=(np.frombuffer(r,'<i2').astype(int)//2).tolist(); x+=[0]*(46*s['rate']-len(x))
    x+=[0]*32768 # quiet after the end, so that the ring has nothing old to play
    return adpcm(x)

def main(L,limits,O,draft):
    from PIL import Image
    w,h=L['screen']['size']; assert (w,h)==(W,HH)
    with ProcessPoolExecutor(min(4,os.cpu_count())) as X: R=list(X.map(scene,[(L,k,draft) for k in range(6)]))
    sheet=np.zeros((5*h+12,4*w,3),np.uint8)
    for r in R[:4]: sheet[r['k']*h:(r['k']+1)*h]=np.hstack(r['see'])
    sheet[4*h:5*h,:w]=R[4]['see'][0]; sheet[4*h:5*h,w:2*w]=R[5]['see'][0]
    for i,c in enumerate('DRAWING BY THE COMPUTER, NOT THE CONSOLE'):
        if i*8+8<=4*w: sheet[5*h+2:5*h+10,i*8:i*8+8][M.FONT[ord(c)-32]]=255
    os.makedirs(O+'/src',exist_ok=True); Image.fromarray(sheet).save(O+'/preview.png')
    for r in R[:4]: print(f"{M.NAMES[r['k']]:7s} {r['pictures']} pictures"+(f", {len(r['data'])//1024} KB, largest {r['largest']}" if 'data' in r else '')+f", colour error {r['err']:.1f}")
    if draft: print('draft: look at',O+'/preview.png'); return
    T=R[5]; fg,bg=T['ink']; tx,ty,tw=T['text']
    order=[4,0,1,2,3,5]; film=b''.join(R[k]['data'] for k in order); snd=music(L)
    pad=lambda b:b+bytes(-len(b)%CHUNK); snd_p=pad(snd); open(O+'/src/music.bin','wb').write(snd_p); open(O+'/src/film.bin','wb').write(pad(film))
    glyphs=b''.join(np.where(x,fg,bg).astype(np.uint8).tobytes() for x in M.FONT[:64]); c=lambda b:','.join(map(str,b)); num=M.check_number()
    D=[f'/* data.h : made by make_pcfx.py from {os.path.basename(limits)} and the Dreamcast show, don\'t change it */',f'#define SCREEN_W {w}',f'#define SCREEN_H {h}','#define COLS 32','#define STRIDE 32','#define TILE_BYTES 64','#define MAP_BYTES 0','#define TILES 0','#define TILES_A_TICK 1','#define SPARKS 0',f'#define EXPECT 0x{num}ul','#define BANK 0','#define PAL_BYTES 512',
       *[f'#define NOTE{i+1} "{t}"' for i,t in enumerate(L.get('page',{}).get('note',[]))],f'#define TEXT_X {tx}',f'#define TEXT_Y {ty}',f'#define TEXT_W {tw}',f'#define CONSOLE "{L["name"].upper()}"',f'#define MUSIC_LBA {MUSIC_LBA}',f'#define MUSIC_CHUNKS {len(snd_p)//CHUNK}',f'#define FILM_CHUNKS {len(pad(film))//CHUNK}',
       f'static const unsigned short pictures_in[6]={{{c(R[k]["pictures"] for k in range(6))}}};','static const unsigned long film_at[6]={0,1,2,3,4,5};',f'static const unsigned char film_every[4]={{{c(r["every"] for r in R[:4])}}};',
       f'static const unsigned char palettes[6][512] __attribute__((aligned(4)))={{{",".join("{"+c(r["pal"])+"}" for r in R)}}};',f'static const unsigned char glyphs[{len(glyphs)}]={{{c(glyphs)}}};']
    open(O+'/src/data.h','w').write('\n'.join(D)+'\n')
    for n in ['show.c','logic.h']+[f for f in os.listdir(H+'/engine') if f.split('.')[0] in('console_pcfx','start_pcfx','build_pcfx','link_pcfx')]: shutil.copy(H+'/engine/'+n,O+'/src/'+n)
    open(O+'/build.sh','w').write(f'#!/bin/bash\n# build.sh [OUT.cue] : makes the game from src/ (with it the .bin beside it and pcfx.rom)\nset -e; O=$(realpath -m "${{1:-$(dirname "$0")/{L["file"]}}}"); cd "$(dirname "$0")/src"; bash build_pcfx.sh "$O"\n'); os.chmod(O+'/build.sh',0o755)
    shutil.copy(limits,O+'/limits.toml'); json.dump(dict(name=L['name'],file=L.get('file'),group=L.get('group'),core=L.get('core'),check=num,every=L['show']['every'],version=L.get('version',1),film=len(film),music=len(snd),camera=L['show'].get('camera','still'),color_error=[round(r['err'],1) for r in R[:4]]),open(O+'/made.json','w'),indent=1)
    print(f"{L['name']}: film {len(film)//1024} KB ({len(film)/46/1024:.0f} KB a second), music {len(snd)//1024} KB; check number will be {num}; {O}")
