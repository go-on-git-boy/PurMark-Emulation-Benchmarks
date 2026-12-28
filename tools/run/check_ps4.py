"""check_ps4.py SOURCE ROM CORE EXPECT OUT : the check of the PlayStation 4 game. The shadPS4 core draws here without a graphics card and is too slow to film
in real time, so the source is built once more with -DDUMP (the game counts pictures and writes its sound and result to files), every new picture is taken from
the core, and they are turned into a video, six stills and the side by side. CORES=folder with shadps4_libretro.so. Needs a Vulkan driver (Mesa's is enough), ffmpeg."""
import sys,os,re,json,subprocess,tempfile,shutil,hashlib,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import check
def main(src,rom,core,expect,out):
    c=check.core(core) or sys.exit(f'no core "{core}" on this computer (CORES=folder)')
    os.makedirs(out,exist_ok=True); T=tempfile.mkdtemp(prefix='purmark-ps4-')
    dump=T+'/eboot.bin'; subprocess.run(['bash',src+'/build.sh',dump,'-DDUMP'],check=True)
    D=T+'/sys/shadPS4/data'; os.makedirs(T+'/sys')
    e=dict(os.environ,PACE='1',UNIQUE='1',SHRINK='2',CROP43='1',STOP=D+'/pm-end')
    subprocess.run([check.tool(),c,dump,T+'/r','3600',T+'/sys'],env=e,cwd=T,stdout=open(T+'/log.txt','w'),stderr=subprocess.STDOUT); bad=[]
    if not os.path.exists(D+'/pm-result.txt'): sys.exit('FAULT it did not run to the end, see '+T+'/log.txt')
    num=re.search(r'check ([0-9A-F]{8})',open(D+'/pm-result.txt').read())[1]
    if num!=expect: bad.append(f'check number {num}, should be {expect}')
    V=np.memmap(T+'/r.rgb','u1','r').reshape(-1,540,720,3)
    if not V[0].any(): V=V[1:]   # black, before the first picture
    n=len(V); full=240+4*630+300
    if n<full-5: bad.append(f'{n} pictures, a full run has {full}')
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x540','-r','60','-i','-','-f','s16le','-ar','48000','-ac','2','-i',D+'/pm-audio.pcm','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k',out+'/run.mp4'],input=V[:full].tobytes(),check=True)
    r=subprocess.run(['ffmpeg','-hide_banner','-i',out+'/run.mp4','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    lufs=float(r.split('Summary')[-1].split('I:')[1].split()[0])
    if abs(lufs+20)>2: bad.append(f'sound {lufs} LUFS, wanted -20')
    for k,t in enumerate((2.5,8,19,29.5,42,50)): Image.fromarray(np.asarray(V[min(n-1,int(t*60))])).save(out+f'/still-{k}.png')
    Image.fromarray(np.asarray(V[min(n,full)-2])).save(out+'/result.png')
    subprocess.run(['bash',H+'/../reference/compare.sh',out+'/run.mp4',out+'/side-by-side.jpg'],check=True)
    json.dump(dict(md5=hashlib.md5(open(rom,'rb').read()).hexdigest(),check=num,pictures=n,lufs=lufs,faults=bad),open(out+'/result.json','w'),indent=1)
    del V; shutil.rmtree(T,ignore_errors=True)
    print(f"PlayStation 4 Benchmark: {'ok' if not bad else 'FAULT'} | check {num} | {n} pictures | {lufs} LUFS"); [print('  FAULT',b) for b in bad]
    return 1 if bad else 0
sys.exit(main(*sys.argv[1:]))
