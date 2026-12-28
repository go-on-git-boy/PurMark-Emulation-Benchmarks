"""check_x360.py SOURCE ROM CORE EXPECT OUT : the check of the Xbox 360 game. The Xenia core draws here without a graphics card and hands on only the pictures
it is in time for, so the source is built once more with -DDUMP (the game counts pictures, holds each one long enough to be seen, and writes its number, its sound
and at the end its result into the black at the left of the picture), and they are read from the emulator's picture and turned into a video, six stills and the
side by side. A picture that is missing is a fault. CORES=folder with xenia_edge_libretro.so. Needs Mesa's Vulkan driver, libvulkan-dev, ffmpeg.
Nothing of Microsoft's is used."""
import sys,os,re,json,subprocess,tempfile,shutil,hashlib,time,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import check
def main(src,rom,core,expect,out):
    c=check.core(core) or sys.exit(f'no core "{core}" on this computer (CORES=folder)')
    os.makedirs(out,exist_ok=True); T=tempfile.mkdtemp(prefix='purmark-x360-')
    dump=T+'/dump.xex'; subprocess.run(['bash',src+'/build.sh',dump,'-DDUMP'],check=True)
    host=T+'/host'; subprocess.run(['gcc','-O2','-w','-I'+H,H+'/host.c','-o',host,'-ldl','-DVK','-lvulkan','-lpthread'],check=True)
    os.makedirs(T+'/sys'); os.mkfifo(T+'/r.rgb')
    e=dict(os.environ,PACE='1',UNIQUE='1'); e.pop('NOVIDEO',None); e.pop('SHRINK',None)
    log=open(T+'/log.txt','w'); p=subprocess.Popen([host,c,dump,T+'/r','7200',T+'/sys'],env=e,cwd=T,stdout=log,stderr=subprocess.STDOUT)
    full=240+4*630+300; bad=[]; size=1280*720*3; last=-1; n=0; lost=0; sound=bytearray(); text=''; keep={}
    stills={int(t*60):k for k,t in enumerate((2.5,8,19,29.5,42,50))}
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x720','-r','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',T+'/video.mp4'],stdin=subprocess.PIPE)
    with open(T+'/r.rgb','rb') as f:
        while True:
            b=f.read(size)
            if len(b)<size: break
            a=np.frombuffer(b,'u1').reshape(720,1280,3); d=a[:8,:160].reshape(-1)
            if not (d[0]==0xA5 and d[1]==0x5A and d[2]==0xC3): continue
            if d[6]: break
            i=int(d[3])<<16|int(d[4])<<8|int(d[5])
            if i<=last: continue
            lost+=i-last-1; last=i; game=a[:,160:1120]
            if d[7]: text=bytes(d[3209:3209+int(d[7])]).decode('ascii','replace')
            if n<full:
                enc.stdin.write(game.tobytes()); sound+=d[9:3209].tobytes()
                if i in stills: Image.fromarray(game.copy()).save(out+f'/still-{stills[i]}.png')
                keep={'last':keep.get('now'),'now':game.copy()}
            n+=1
            if not n%300: print('picture',n,flush=True)
    p.kill(); p.wait(); enc.stdin.close(); enc.wait()
    if not text: sys.exit('FAULT it did not run to the end, see '+T+'/log.txt')
    num=re.search(r'check ([0-9A-F]{8})',text)[1]
    if num!=expect: bad.append(f'check number {num}, should be {expect}')
    if n<full-5: bad.append(f'{n} pictures, a full run has {full}')
    if lost: bad.append(f'{lost} pictures were not seen')
    Image.fromarray(keep['last']).save(out+'/result.png')
    open(T+'/sound.pcm','wb').write(sound)
    subprocess.run(['ffmpeg','-v','error','-y','-i',T+'/video.mp4','-f','s16le','-ar','48000','-ac','2','-i',T+'/sound.pcm','-c:v','copy','-c:a','aac','-b:a','128k',out+'/run.mp4'],check=True)
    r=subprocess.run(['ffmpeg','-hide_banner','-i',out+'/run.mp4','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    lufs=float(r.split('Summary')[-1].split('I:')[1].split()[0])
    if abs(lufs+20)>2: bad.append(f'sound {lufs} LUFS, wanted -20')
    subprocess.run(['bash',H+'/../reference/compare.sh',out+'/run.mp4',out+'/side-by-side.jpg'],check=True)
    json.dump(dict(md5=hashlib.md5(open(rom,'rb').read()).hexdigest(),check=num,pictures=n,lufs=lufs,faults=bad,text=text),open(out+'/result.json','w'),indent=1)
    shutil.rmtree(T,ignore_errors=True)
    print(f"Xbox 360 Benchmark: {'ok' if not bad else 'FAULT'} | check {num} | {n} pictures | {lufs} LUFS"); [print('  FAULT',b) for b in bad]
    return 1 if bad else 0
sys.exit(main(*sys.argv[1:]))
