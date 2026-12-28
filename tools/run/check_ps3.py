"""check_ps3.py SOURCE ROM CORE EXPECT OUT : the check of the PlayStation 3 game. The RPCS3 core draws here without a graphics card and is too slow to film
in real time (it also drops pictures), so the source is built once more with -DDUMP (the game counts pictures and writes every picture, its sound and its result
to files), and they are turned into a video, six stills and the side by side. CORES=folder with shadps4_libretro.so. Needs Mesa's OpenGL, libopengl0, ffmpeg.
Nothing of Sony's is used: the core only looks whether a file named dev_flash/sys/external/liblv2.sprx is there, so a line of text stands in for it."""
import sys,os,re,json,subprocess,tempfile,shutil,hashlib,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import check
def main(src,rom,core,expect,out):
    c=check.core(core) or sys.exit(f'no core "{core}" on this computer (CORES=folder)')
    os.makedirs(out,exist_ok=True); T=tempfile.mkdtemp(prefix='purmark-ps3-')
    dump=T+'/dump.elf'; subprocess.run(['bash',src+'/build.sh',dump,'-DDUMP'],check=True)
    D=T+'/sys/rpcs3/dev_hdd0/tmp'; os.makedirs(T+'/sys/rpcs3/dev_flash/sys/external'); open(T+'/sys/rpcs3/dev_flash/sys/external/liblv2.sprx','w').write('stand-in\n')
    e=dict(os.environ,PACE='1',NOVIDEO='1',STOP=D+'/pm-end',OPT='rpcs3_renderer=opengl;rpcs3_frame_limit=Off;rpcs3_write_color_buffers=enabled',MESA_GL_VERSION_OVERRIDE='4.6',MESA_GLSL_VERSION_OVERRIDE='460')
    subprocess.run([check.tool(),c,dump,T+'/r','900',T+'/sys'],env=e,cwd=T,stdout=open(T+'/log.txt','w'),stderr=subprocess.STDOUT); bad=[]
    if not os.path.exists(D+'/pm-result.txt'): sys.exit('FAULT it did not run to the end, see '+T+'/log.txt')
    num=re.search(r'check ([0-9A-F]{8})',open(D+'/pm-result.txt').read())[1]
    if num!=expect: bad.append(f'check number {num}, should be {expect}')
    V=np.memmap(D+'/pm-video.rgb','u1','r'); V=V[:len(V)//(960*720*3)*(960*720*3)].reshape(-1,720,960,3)
    n=len(V); full=240+4*630+300
    if n<full-5: bad.append(f'{n} pictures, a full run has {full}')
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x720','-r','60','-i','-','-f','s16be','-ar','48000','-ac','2','-i',D+'/pm-audio.pcm','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k',out+'/run.mp4'],input=V[:full].tobytes(),check=True)
    r=subprocess.run(['ffmpeg','-hide_banner','-i',out+'/run.mp4','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    lufs=float(r.split('Summary')[-1].split('I:')[1].split()[0])
    if abs(lufs+20)>2: bad.append(f'sound {lufs} LUFS, wanted -20')
    for k,t in enumerate((2.5,8,19,29.5,42,50)): Image.fromarray(np.asarray(V[min(n-1,int(t*60))])).save(out+f'/still-{k}.png')
    Image.fromarray(np.asarray(V[min(n,full)-2])).save(out+'/result.png')
    subprocess.run(['bash',H+'/../reference/compare.sh',out+'/run.mp4',out+'/side-by-side.jpg'],check=True)
    json.dump(dict(md5=hashlib.md5(open(rom,'rb').read()).hexdigest(),check=num,pictures=n,lufs=lufs,faults=bad),open(out+'/result.json','w'),indent=1)
    del V; shutil.rmtree(T,ignore_errors=True)
    print(f"PlayStation 3 Benchmark: {'ok' if not bad else 'FAULT'} | check {num} | {n} pictures | {lufs} LUFS"); [print('  FAULT',b) for b in bad]
    return 1 if bad else 0
sys.exit(main(*sys.argv[1:]))
