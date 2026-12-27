"""tune.py CONSOLE.toml [OUT] : finds how many bytes a picture this console can really take: makes, builds and runs the game with more or less until all four scenes are just at 60 steps a second. Then sets how loud each scene is. Writes both into the limits file. --sound: only that. A minute or two, nothing to look at"""
import sys,os,re,subprocess,tempfile,tomllib
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/run'); import check as C
f=sys.argv[1]; L=tomllib.load(open(f,'rb')); A_=[a for a in sys.argv[1:] if a!='--sound']; O=os.path.abspath(A_[1] if len(A_)>1 else 'made/'+os.path.basename(f)[:-5]); txt=open(f).read(); T=tempfile.mkdtemp(); core=C.core(L['core']) or sys.exit('no core '+L['core'])
def fps(b):
    t=re.sub(r'(?m)^bytes_a_picture *= *\d+',f'bytes_a_picture = {b}',txt); p=T+'/'+os.path.basename(f); open(p,'w').write(t); r=subprocess.run([sys.executable,H+'/make.py',p,O],capture_output=True,text=True)
    if r.returncode: sys.exit(r.stderr[-600:])
    r=subprocess.run([O+'/build.sh',T+'/g'+os.path.splitext(L['file'])[1]],capture_output=True,text=True)
    if r.returncode: sys.exit((r.stdout+r.stderr)[-600:])
    F,e=C.run(core,T+'/g'+os.path.splitext(L['file'])[1],T+'/r',100,novideo=True)
    if e: sys.exit(e)
    m=open(T+'/r.ram','rb').read(); i=m.find(b'PMRK'); v=m[i+5:]; g=[(v[5+k*2]*256+v[6+k*2])/10 for k in range(4)] if i>=0 and v[0]==9 else [0]; print(f'{b} bytes: '+'/'.join('%g'%x for x in g),flush=True); return min(g)
def good(b): return fps(b)>=C.SHOW['pictures_a_second']*.994
b=L['budget']['bytes_a_picture']; lo=hi=None
if '--sound' in sys.argv: lo=hi=int(b/.95)+1
while lo is None or hi is None:
    if good(b): lo=b; b=int(b*1.3)
    else: hi=b; b=int(b/1.4)
    if b<60: sys.exit('not even 60 bytes a picture work: give every scene more steps a picture ([show] every), or make the console part faster')
    if lo and lo>L['budget'].get('enough',40000): hi=lo*2
while hi-lo>lo*.08 and lo<L['budget'].get('enough',40000):
    b=(lo+hi)//2
    if good(b): lo=b
    else: hi=b
lo=int(lo*.95); txt=re.sub(r'(?m)^bytes_a_picture *= *\d+',f'bytes_a_picture = {lo}',txt); fps(lo)
# the loudness of every scene: -20 LUFS in the emulator
import numpy as np
if L.get('sound',{}).get('chip','none')!='none':
    G=L['sound'].get('gain',[1.]*4)
    for turn in range(3):
        F,e=C.run(core,T+'/g'+os.path.splitext(L['file'])[1],T+'/r',46.5); p=np.fromfile(T+'/r.pcm','<i2').reshape(-1,2); r=F['rate']; l=[C.loud(p[int((4.6+10.5*k)*r):int((4.6+10.5*k+9)*r)],r)[0] for k in range(4)]; print('loudness '+'/'.join('%.1f'%x for x in l),flush=True)
        if max(abs(x+20) for x in l)<1 or turn==2: break
        G=[round(float(np.clip(g*10**((-20-x)/20),.02,40)),3) for g,x in zip(G,l)]; txt=re.sub(r'(?m)^gain *=.*\n','',txt); txt=txt.replace('[sound]\n',f'[sound]\ngain = {G}   # for each scene, set by tune.py\n'); fps(lo)
open(f,'w').write(txt); print(f"{L['name']}: bytes_a_picture = {lo}, written to {f}")
