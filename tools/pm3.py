"""pm3.py : the 3D counterpart of pm.
  make CONSOLE [OUT]      source for the console, from the Dreamcast's files and engine3d/CONSOLE
  build CONSOLE [OUT]     make and build
  game CONSOLE [OUT]      make, build, check. One line if all is right
  check CORE ROM ...      the same as pm check
  package CONSOLE OUT [REPOSITORY]   folder for the public repository from a checked game
CONSOLE is a name in consoles3d/. OUT is made/CONSOLE if not given. CORES= folder with the emulator cores, SYSTEM= the emulator's system folder."""
import sys,os,shutil,subprocess,tomllib,json,glob,hashlib,zipfile
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D); DC=R+'/consoles/dreamcast/source'
SHARED=['scenes.h','load.h','models.h','colormap.h','jokes.h','font.h','music.adp','MUSIC-LICENSE.txt'] # the Dreamcast's own, unchanged
def limits(n): L=tomllib.load(open(f'{D}/consoles3d/{n}.toml','rb')); L['id']=n; return L
def make(L,O):
    E=f"{D}/engine3d/{L['engine']}"; S=O+'/src'; shutil.rmtree(S,ignore_errors=True); os.makedirs(S)
    for f in SHARED: shutil.copy(f'{DC}/{f}',S)
    for f in os.listdir(E):
        if f!='derive.py' and os.path.isfile(f'{E}/{f}'): shutil.copy(f'{E}/{f}',S)
    subprocess.run([sys.executable,E+'/derive.py',DC,S],check=True)
def build(L,O):
    make(L,O); g=f"{O}/{L['file']}"; subprocess.run(['bash',O+'/src/build.sh',g],check=True); return g
def check(L,O,g):
    if L['core']=='ryubing': return subprocess.run([sys.executable,D+'/run/check_switch.py',O+'/src',g,L['check'],O+'/check']).returncode
    if L['core']=='rpcs3': return subprocess.run([sys.executable,D+'/run/check_ps3.py',O+'/src',g,L['core'],L['check'],O+'/check']).returncode
    if L['core']=='xenia_edge': return subprocess.run([sys.executable,D+'/run/check_x360.py',O+'/src',g,L['core'],L['check'],O+'/check']).returncode
    if L['core']=='shadps4': return subprocess.run([sys.executable,D+'/run/check_ps4.py',O+'/src',g,L['core'],L['check'],O+'/check']).returncode
    a=[sys.executable,D+'/run/check.py',L['core'],g,'--expect',L['check'],'--opt',L['options'],'--fps',L.get('fps','60,60,60,60'),'--out',O+'/check','--title',L['file'].rsplit('.',1)[0]]
    if os.environ.get('SYSTEM'): a+=['--sys',os.environ['SYSTEM']]
    return subprocess.run(a).returncode
def package(L,O,repo):
    from PIL import Image
    K=O+'/check'; J=json.load(open(K+'/result.json')); g=f"{O}/{L['file']}"
    if J['faults']: sys.exit('not packed, first repair: '+'; '.join(J['faults']))
    if J['check']!=L['check'] or J['md5']!=hashlib.md5(open(g,'rb').read()).hexdigest(): sys.exit('not packed: check the game again (pm3 game)')
    P=f"{repo}/{L['group']}"; old=f"{P}/version-{L['version']-1}"
    if os.path.isdir(P+'/source') and not os.path.exists(old): # the version before moves into its own folder
        os.makedirs(old)
        for f in os.listdir(P):
            if not f.startswith('version-'): shutil.move(f'{P}/{f}',old)
    os.makedirs(P,exist_ok=True); shutil.rmtree(P+'/source',ignore_errors=True); shutil.copytree(O+'/src',P+'/source')
    lic=L.get('licenses') or []; lic=[lic] if isinstance(lic,str) else lic   # one file name or several
    for f_ in lic: shutil.copy(f"{old}/{f_}",P)
    z=f"{P}/{L.get('zip') or L['file'].rsplit('.',1)[0]+'.zip'}"
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for p in [g,f'{O}/src/MUSIC-LICENSE.txt']+[f"{P}/{f_}" for f_ in lic]:
            i=zipfile.ZipInfo(L.get('inside') if p==g and L.get('inside') else os.path.basename(p),(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; f.writestr(i,open(p,'rb').read())
        for n,as_ in (('LICENSE','LICENSE.txt'),('BUNDLING.md','BUNDLING.txt')):   # the licence travels with the game
            i=zipfile.ZipInfo(as_,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; f.writestr(i,open(f'{repo}/{n}','rb').read())
        for n,t in (L.get('extra') or {}).items():   # small files a game needs beside it
            i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; f.writestr(i,t)
    S=[Image.open(f'{K}/still-{i}.png').convert('RGB').resize((640,480),Image.LANCZOS) for i in (0,1,2,3,4)]+[Image.open(K+'/result.png').convert('RGB').resize((640,480),Image.LANCZOS)]
    im=Image.new('RGB',(3*640+24,2*480+16),(255,255,255))
    for i,p in enumerate(S): im.paste(p,(6+i%3*646,5+i//3*486))
    im.save(P+'/pictures.png',optimize=True); S[4].resize((320,240),Image.LANCZOS).save(P+'/preview.png',optimize=True)
    n=L['name']; url='https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/'+L['group']+'/'+os.path.basename(z).replace(' ','%20')
    open(P+'/README.md','w').write(f"""# {n} Benchmark, version {L['version']}

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download {os.path.basename(z)}]({url})** ({os.path.getsize(z)//1024} KB, for a {n})

Unpack it and start `{L.get('inside') or L['file']}`.

It plays by itself, needs no button and stays on its result page. A run takes about 46 seconds at full speed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.
SAME RUN CHECK has to be **{L['check']}**. Results of different versions can't be compared.

![The title page, the four scenes and the result page](pictures.png)

## Where it runs

A full run in {L.get('emulator','Dolphin (as a RetroArch core) on a computer')} gave the right number. **Not run on a handheld or on a real {n}.**

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The licenses of the music and the libraries are in the zip.

## Build
`bash source/build.sh "{L['file']}"` {L.get('needs','with devkitPro installed, or with Docker alone')}. It is made from the Dreamcast's files with `tools/pm3 game {L['id']}`.
""")
    if L.get('start'):   # how to start it, where "open the file" is not enough
        t=open(P+'/README.md').read(); a_=t.index('Unpack it'); b_=t.index('It plays by itself'); open(P+'/README.md','w').write(t[:a_]+L['start'].strip()+'\n\n'+t[b_:])
    import userpage; userpage.clean(P+'/README.md')
    print('packed into',P)
def main():
    c,*a=sys.argv[1:] or ['help']
    if c=='check': sys.exit(subprocess.run([sys.executable,D+'/run/check.py',*a]).returncode)
    if c not in('make','build','game','package') or not a: sys.exit(__doc__)
    L=limits(a[0]); O=os.path.abspath(a[1] if len(a)>1 else 'made/'+a[0])
    if c=='make': make(L,O)
    elif c=='build': build(L,O)
    elif c=='game': sys.exit(check(L,O,build(L,O)))
    else: package(L,O,os.path.abspath(a[2] if len(a)>2 else R))
main()
