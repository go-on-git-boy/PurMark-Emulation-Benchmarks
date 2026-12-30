"""check.py CORE ROM [--expect 1A2B3C4D] [--out FOLDER] [--sys FOLDER] [--opt "name=value;.."] [--fps a,b,c,d] [--quick] [--title TEXT]
Runs a benchmark without a window and checks it: the run, the times of the scenes, pictures a second, the check number, how loud it is, and how close every moment is to the Dreamcast version.
Prints one line, and one more for every fault. Everything else goes to FOLDER: run.mp4, side-by-side.jpg, six stills, result.json. --quick: no video, no side by side"""
import sys,os,re,json,argparse,subprocess,tempfile,shutil,hashlib,glob,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
SHOW=json.load(open(H+'/../show/show.json')); NAMES=[s['name'] for s in SHOW['scenes']]; SLOT=SHOW['scene_slot_pictures']/60; START=[s['start_second'] for s in SHOW['scenes']]+[SHOW['result_page_at_second']]
COREDIRS=[os.environ.get('CORES',''),'/usr/lib/x86_64-linux-gnu/libretro','/usr/lib/aarch64-linux-gnu/libretro','/usr/lib/libretro',os.path.expanduser('~/.config/retroarch/cores')]
def core(n):
    if os.path.exists(n): return os.path.abspath(n)
    for d in COREDIRS:
        for p in (f'{d}/{n}',f'{d}/{n}_libretro.so'):
            if d and os.path.isfile(p): return p
    return None
def tool():
    t=os.path.join(tempfile.gettempdir(),'purmark-host-'+hashlib.md5(open(H+'/host.c','rb').read()).hexdigest()[:8])
    if not os.path.exists(t): subprocess.run(['gcc','-O2','-w',H+'/host.c','-o',t+f'.{os.getpid()}','-ldl'],check=True); os.replace(t+f'.{os.getpid()}',t)
    return t
def run(c,rom,out,secs=54,sysd=None,opt=None,novideo=False):
    e=dict(os.environ); e.pop('NOVIDEO',None)
    own=os.path.dirname(os.path.abspath(rom))
    if not sysd and any(os.path.isfile(own+'/'+n) for n in ('pcfx.rom','aes.zip')): sysd=own # a game with its own start ROM beside it (PC-FX, Neo Geo)
    if opt: e['OPT']=opt
    if os.path.basename(c).startswith('play_'):   # Play! loses blocks of sound in this core and names no usable rate: play_sound.c keeps them, and a picture is a picture change, 60 a second
        k=out+'.keep.so'; subprocess.run(['gcc','-O2','-shared','-fPIC',H+'/play_sound.c','-o',k,'-ldl'],check=True); e['LD_PRELOAD']=k; e['FPS']='60'
    if novideo: e['NOVIDEO']='1'
    p=subprocess.run([tool(),c,rom,out,str(secs)]+([sysd] if sysd else []),env=e,capture_output=True,text=True,errors='replace',cwd=os.path.dirname(out))
    m=re.search(r'core=(.*?);fps=([\d.]+);rate=([\d.]+);w=(\d+);h=(\d+);pictures=(\d+);us=([\d.]+)',p.stdout)
    if p.returncode or not m: return None,(p.stderr or p.stdout or f'stopped with {p.returncode}').strip().splitlines()[-1][:200]
    return dict(core=m[1],fps=float(m[2]),rate=float(m[3]),w=int(m[4]),h=int(m[5]),n=int(m[6]),us=float(m[7])),None
def scenes(small,fps):
    """where the scenes begin: five jumps of the picture that stand one scene apart"""
    d=np.abs(np.diff(small.astype(int),axis=0)).mean((1,2)); d=np.concatenate([[0],d]); w=int(.75*fps); s=SLOT*fps
    pk=[i for i in np.argsort(d)[::-1][:400] if d[i]>1.5]; best=(-1,None)
    for c in pk:
        if c>fps*20: continue
        q=[c]; tot=min(d[c],25)
        for k in range(1,5):
            m=int(q[-1]+s); a,b=max(0,m-w),min(len(d),m+w)
            if b-a<2: break
            i=a+int(np.argmax(d[a:b])); q.append(i); tot+=min(d[i],25)
        if len(q)==5 and tot>best[0]+1e-6: best=(tot,q)
    return best[1]
def loud(pcm,rate):
    if len(pcm)<rate: return None,None
    r=subprocess.run(['ffmpeg','-hide_banner','-f','s16le','-ar',str(int(round(rate))),'-ac','2','-i','-','-af','ebur128','-f','null','-'],input=pcm.tobytes(),capture_output=True).stderr.decode(errors='replace')
    return float(r.split('Summary')[-1].split('I:')[1].split()[0]),20*np.log10(max(1,np.abs(pcm.astype(int)).max())/32768)
def like(a,b):
    """0 to 100: are light and colour in the same places? a, b: 12 x 16 x 3"""
    s=0
    for f,wt in ((lambda x:x@[.3,.59,.11],.7),(lambda x:x[...,0]-x[...,2],.3)):
        p,q=f(a.astype(float)),f(b.astype(float)); p=p-p.mean(); q=q-q.mean(); s+=wt*(p*q).sum()/max(1e-6,np.sqrt((p*p).sum()*(q*q).sum()))
    return round(100*max(0,s))
def main():
    P=argparse.ArgumentParser(); P.add_argument('core'); P.add_argument('rom'); P.add_argument('--expect'); P.add_argument('--out'); P.add_argument('--sys'); P.add_argument('--opt'); P.add_argument('--fps'); P.add_argument('--quick',action='store_true'); P.add_argument('--title'); P.add_argument('--secs',type=float,default=54); A=P.parse_args()
    T=tempfile.mkdtemp(prefix='purmark-'); 
    try: sys.exit(check(A,T))
    finally: shutil.rmtree(T,ignore_errors=True)
def check(A,T):
    from PIL import Image; bad=[]; R=dict(rom=os.path.basename(A.rom),md5=hashlib.md5(open(A.rom,'rb').read()).hexdigest()); name=A.title or R['rom']; c=core(A.core)
    if not c: print(f'{name}: FAULT no core "{A.core}" on this computer (CORES=folder)'); return 2
    F,err=run(c,os.path.abspath(A.rom),T+'/r',A.secs,A.sys,A.opt)
    if err: print(f'{name}: FAULT it did not run: {err}'); return 1
    w,h,n,fps=F['w'],F['h'],F['n'],F['fps']; V=np.memmap(T+'/r.rgb','u1','r').reshape(-1,h,w,3); n=len(V); pcm=np.fromfile(T+'/r.pcm','<i2').reshape(-1,2); log=[l.split() for l in open(T+'/r.log')]; hv=[l[1] for l in log]
    ys=((np.arange(12)+.5)*h/12).astype(int); xs=((np.arange(16)+.5)*w/16).astype(int); bh,bw=max(1,h//24),max(1,w//32)
    small=np.zeros((n,192,3),'f4'); 
    for i in range(-bh+1,bh,max(1,bh//2)):
        for j in range(-bw+1,bw,max(1,bw//2)): small+=V[:,np.clip(ys+i,0,h-1)][:,:,np.clip(xs+j,0,w-1)].reshape(n,192,3); 
    small/=len(range(-bh+1,bh,max(1,bh//2)))*len(range(-bw+1,bw,max(1,bw//2))); q=scenes(small,fps); R.update(core=F['core'],size=[w,h],display_fps=fps,processor_us_a_picture=F['us'])
    if q is None: bad.append('the four scenes and the result page were not found: does it start by itself and run to the end?'); q=[int((START[k])*fps) for k in range(5)]
    sec=[(q[k+1]-q[k])/fps for k in range(4)]; R['scene_seconds']=[round(s,2) for s in sec]; R['run_seconds']=round((q[4]-q[0])/fps,2)
    for k,s in enumerate(sec):
        if abs(s-SLOT)>.75: bad.append(f'{NAMES[k]} takes {s:.1f} s, the Dreamcast {SLOT}')
    ch=np.array([0]+[a!=b for a,b in zip(hv,hv[1:])]); pps=[]
    for k in range(4): a=q[k]+int(2*fps); b=min(n,a+int(7*fps)); pps.append(round(float(ch[a:b].sum()/7),1))
    R['pictures_a_second']=pps
    if abs((q[4]-q[0])/fps-4*SLOT)>.6: bad.append(f"the four scenes take {(q[4]-q[0])/fps:.1f} s, the Dreamcast {4*SLOT:.1f}")
    if A.fps:
        for k,f in enumerate(A.fps.split(',')):
            if pps[k]<float(f)*.95: bad.append(f'{NAMES[k]} shows {pps[k]} new pictures a second, should be {f}')
    # the check number: a block that starts with PMRK in the console's memory, else the number itself in memory, else what the result page says
    ram=open(T+'/r.ram','rb').read(); i=ram.find(b'PMRK'); num=how=None
    if i>=0 and ram[i+4]==1:
        v=list(ram[i+5:i+5+18]); num='%02X%02X%02X%02X'%tuple(v[1:5]); how='block'; R['done']=int(v[0]); R['game_fps']=[int(v[5+k*2]*256+v[6+k*2])/10 for k in range(4)]; R['lowest']=[int(x) for x in v[13:17]]
        if v[0]!=9: bad.append(f'the game stopped in part {v[0]} (9 is the end)')
        if A.fps:
            for k,f in enumerate(A.fps.split(',')):
                if R['game_fps'][k]<float(f)*.99: bad.append(f'{NAMES[k]}: the console itself is too slow, {R["game_fps"][k]} pictures a second, should be {f}')
    import read
    try: words=[s for s in read.lines(V[n-2]) if len(re.findall('[A-Za-z0-9]',s))>=4]
    except Exception: words=[]
    R['result_page']=words
    if not num:
        X=A.expect and bytes.fromhex(A.expect); 
        halves=lambda a,b:any(0<=ram.find(b,max(0,m.start()-32),m.start()+34) for m in re.finditer(re.escape(a),ram))
        if X and (any(x in ram for x in (X,X[::-1])) or halves(X[:2],X[2:]) or halves(X[1::-1],X[:1:-1])): num,how=A.expect,'memory'
        else:
            g=[m for s in words for m in re.findall(r'\b[0-9A-F]{8}\b',s)]
            if g: num,how=(A.expect if g.count(A.expect)>1 or g==[A.expect] else [x for x in g if x!=A.expect][-1]),'page' # SHOULD BE stands there too, so it has to be read twice
    R['check'],R['check_from']=num,how
    if not num: bad.append('check number not found, read it in result.png')
    elif A.expect and num!=A.expect.upper(): bad.append(f'check number {num}, should be {A.expect}')
    L=[]; r=F['rate']
    for k in range(4):
        a=int((q[k]/fps+.5)*r); l,p=loud(pcm[a:a+int(9*r)],r); L.append((l,p))
        if l is None or l<-60: bad.append(f'{NAMES[k]} is silent')
        elif abs(l+20)>4 or p>-1: bad.append(f'{NAMES[k]} sound {l:.1f} LUFS, peak {p:.1f} (wanted -20 +-1.5, peak under -4)')
    m=np.mean([l[0] for l in L if l[0] is not None] or [-20]); note=f' | in this core {abs(m+20):.1f} dB too '+('loud' if m>-20 else 'quiet') if abs(m+20)>1.5 else ''
    R['loudness']=[[None if x is None else round(float(x),1) for x in l] for l in L]
    R['faults']=bad
    if not A.quick:
        O=os.path.abspath(A.out or 'check-'+re.sub(r'\W+','-',name.rsplit('.',1)[0]).lower()); os.makedirs(O,exist_ok=True); lead=int(round(START[0]*fps))-q[0]; first=max(0,-lead); sh=first/fps
        big=max(1,round(480/h)); pad=f',tpad=start={lead}:color=black' if lead>0 else ''; aud=['-af',f'adelay={int(lead/fps*1000)}:all=1'] if lead>0 else []
        subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',f'{fps:.5f}','-ss',f'{sh:.4f}','-i',T+'/r.rgb','-f','s16le','-ar',str(int(round(r))),'-ac','2','-ss',f'{sh:.4f}','-i',T+'/r.pcm','-vf',f'scale=iw*{big}:ih*{big}:flags=neighbor{pad}',*aud,'-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-c:a','aac','-b:a','320k','-ar','48000','-t','51',O+'/run.mp4'],check=True)
        at=lambda t:int(np.clip(q[0]+(t-START[0])*fps,0,n-1)); pic=[2.5,8,19,29.5,42,50]
        for k,t in enumerate(pic): Image.fromarray(np.asarray(V[at(t)])).save(O+f'/still-{k}.png')
        Image.fromarray(np.asarray(V[n-2])).save(O+'/result.png')
        ref=H+'/../reference'
        if os.path.exists(ref+'/dreamcast-stills.tgz'):
            subprocess.run(['bash',ref+'/compare.sh',O+'/run.mp4',O+'/side-by-side.jpg'],check=True); S=T+'/dc-stills'; os.mkdir(S); subprocess.run(['tar','xzf',ref+'/dreamcast-stills.tgz','-C',S],check=True); m={}
            for t in range(1,50):
                f=f'{S}/dreamcast-{t:02d}.png'
                if os.path.exists(f) and START[0]<t<START[4] and all(not -.4<t-x<.9 for x in START): m[t]=like(small[at(t)].reshape(12,16,3),np.asarray(Image.open(f).convert('RGB').resize((16,12),Image.BOX)))
            R['likeness']=m; R['least_like']=sorted(m,key=m.get)[:4]
        json.dump(R,open(O+'/result.json','w'),indent=1); R['out']=O
    print(f"{name}: {'ok' if not bad else str(len(bad))+' FAULT'+('S' if len(bad)>1 else '')} | check {num} ({how}) | {R['run_seconds']} s | new pictures a second {'/'.join('%g'%round(x) for x in pps)} | LUFS {'/'.join('-' if l[0] is None else '%.0f'%l[0] for l in L)}{note}"+(f" | likeness {round(np.mean(list(R['likeness'].values())))}, look at second {', '.join(f'{t} ({R['likeness'][t]})' for t in R['least_like'][:3])}" if 'likeness' in R else ''))
    for b in bad: print('  FAULT',b)
    return 1 if bad else 0
if __name__=='__main__': main()
