"""check_switch.py SOURCE ROM EXPECT OUT : the check of the Switch game. There is no libretro core for the Switch, so the source is built once more with -DDUMP
(every picture and its sound go to the memory card), run in Ryubing on a hidden screen, and the pictures are turned into a video, six stills and the side by side.
RYUBING=path of the Ryujinx program. Needs Xvfb, ffmpeg, ImageMagick, numpy, pillow; Ryubing must not run as root (RYUBING_USER=name, default "ryu", when this does)."""
import sys,os,re,json,subprocess,tempfile,shutil,hashlib,time,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__))
def main(src,rom,expect,out):
    ry=os.environ.get('RYUBING') or shutil.which('Ryujinx') or sys.exit('RYUBING= is not set')
    os.makedirs(out,exist_ok=True); T=tempfile.mkdtemp(prefix='purmark-switch-'); os.chmod(T,0o755); home=T+'/home'; os.makedirs(home+'/.config')
    nro=T+'/dump.nro'; subprocess.run(['bash',src+'/build.sh',nro,'-DDUMP'],check=True)
    pre=[]
    if os.getuid()==0:   # the emulator refuses root and opens the file for writing
        u=os.environ.get('RYUBING_USER','ryu'); subprocess.run(['chown','-R',u,T],check=True); pre=['setpriv',f'--reuid={u}',f'--regid={u}','--clear-groups']
    x=subprocess.Popen(['Xvfb',':97','-ac','-screen','0','1280x720x24'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    e=dict(os.environ,HOME=home,XDG_RUNTIME_DIR=home,DOTNET_SYSTEM_GLOBALIZATION_INVARIANT='1',SDL_AUDIODRIVER='dummy',SDL_VIDEODRIVER='x11',DISPLAY=':97')
    log=T+'/log.txt'
    p=subprocess.Popen(pre+[ry,'--no-gui','--graphics-backend','Vulkan','--memory-manager-mode','SoftwarePageTable',nro],env=e,cwd=T,stdout=open(log,'w'),stderr=subprocess.STDOUT)
    end=time.time()+1800
    while time.time()<end and p.poll() is None and b'PMRK END' not in open(log,'rb').read(): time.sleep(5)
    p.kill(); x.kill(); D=home+'/.config/Ryujinx/sdcard/pm'; bad=[]
    if not os.path.exists(D+'/result.txt'): sys.exit('FAULT it did not run to the end, see '+log)
    num=re.search(r'check ([0-9A-F]{8})',open(D+'/result.txt').read())[1]
    if num!=expect: bad.append(f'check number {num}, should be {expect}')
    V=np.memmap(D+'/frames.rgb','u1','r').reshape(-1,720,960,3); n=len(V)
    if n!=240+4*630+300: bad.append(f'{n} pictures, a full run has {240+4*630+300}')
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x720','-r','60','-i',D+'/frames.rgb','-f','s16le','-ar','48000','-ac','2','-i',D+'/audio.pcm','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k',out+'/run.mp4'],check=True)
    r=subprocess.run(['ffmpeg','-hide_banner','-i',out+'/run.mp4','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    lufs=float(r.split('Summary')[-1].split('I:')[1].split()[0])
    if abs(lufs+20)>2: bad.append(f'sound {lufs} LUFS, wanted -20')
    for k,t in enumerate((2.5,8,19,29.5,42,50)): Image.fromarray(np.asarray(V[min(n-1,int(t*60))])).save(out+f'/still-{k}.png')
    Image.fromarray(np.asarray(V[n-2])).save(out+'/result.png')
    subprocess.run(['bash',H+'/../reference/compare.sh',out+'/run.mp4',out+'/side-by-side.jpg'],check=True)
    json.dump(dict(md5=hashlib.md5(open(rom,'rb').read()).hexdigest(),check=num,pictures=n,lufs=lufs,faults=bad),open(out+'/result.json','w'),indent=1)
    del V; shutil.rmtree(T,ignore_errors=True)
    print(f"Switch Benchmark: {'ok' if not bad else 'FAULT'} | check {num} | {n} pictures | {lufs} LUFS"); [print('  FAULT',b) for b in bad]
    return 1 if bad else 0
sys.exit(main(*sys.argv[1:]))
